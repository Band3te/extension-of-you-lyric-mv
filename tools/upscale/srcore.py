# -*- coding: utf-8 -*-
"""
srcore.py  -  Extension of You V7.6 · Gemini 4K 超分实验  核心算法

所有处理在 GPU 上以 float16/float32 (BT.709 R'G'B') 完成。
输入/输出均为 [1,3,H,W] float32 tensor, 值域 0..1。

支持方法:
  lanczos      : 传统高质量 Lanczos3 2x (精确相位可分离卷积, 基准方案)
  ajn          : 2x_AnimeJaNai_HD_V3_Compact 纯 AI 输出
  ajn_uc       : 2x_AnimeJaNai_HD_V3_UltraCompact 纯 AI 输出
  ajn_sharp    : 2x_AnimeJaNai_HD_V3Sharp1_Compact 纯 AI 输出
  hfa2k_avc    : 2xHFA2kAVCCompact (针对 H.264/AVC 压缩训练的 2x Compact) 纯 AI 输出
  span_modern  : 2x_ModernSpanimationV1 (SPAN 64ch 注意力架构) 纯 AI 输出
  rplksr_soft  : 2x-AnimeSharpV2_RPLKSR_Soft (RealPLKSR 柔和版) 纯 AI 输出
  esr          : realesr-animevideov3 (x4) + 抗混叠降采样到 2x
  hybrid       : 面向剪纸/版画纸纹风格的自适应混合方案 ——
                 * 线稿/机械结构/红线/字幕等边缘区: AI 精修 + 局部值域钳制(防白边过冲)
                 * 象牙白纸张与暗部平坦区: 保留无振铃 Lanczos3 的原生纤维纹理与色彩
                 * 可选运动门控时序残差稳定: 仅在源静止区平滑 AI 高频残差, 零拖影消除线稿微闪
"""

import os
import math
import torch
import torch.nn.functional as F


# ----------------------------------------------------------------------------
# Lanczos3 2x  (align_corners=False 相位: 输出像素 j 对应源坐标 j/2 - 0.25)
# ----------------------------------------------------------------------------
def _lanczos(x, a=3):
    if x == 0:
        return 1.0
    if abs(x) >= a:
        return 0.0
    px = math.pi * x
    return a * math.sin(px) * math.sin(px / a) / (px * px)


def _phase_taps(phase, a=3):
    ns = list(range(-a, a + 1))
    w = [_lanczos(n - phase, a) for n in ns]
    s = sum(w)
    return [v / s for v in w]


class Lanczos2x:
    def __init__(self, device, dtype=torch.float32, a=3):
        self.a = a
        self.te = _phase_taps(-0.25, a)
        self.to = _phase_taps(+0.25, a)

    def __call__(self, x):
        # 显式 7-tap 可分离平移累加: 与 F.conv2d 数学完全等价, 避免 cuDNN 分配 6GB 临时 workspace
        n, c, h, w = x.shape
        a = self.a
        xp = F.pad(x.float(), (a, a, 0, 0), mode="replicate")
        eh = torch.zeros((n, c, h, w), dtype=torch.float32, device=x.device)
        oh = torch.zeros((n, c, h, w), dtype=torch.float32, device=x.device)
        for i in range(2 * a + 1):
            sl = xp[:, :, :, i : i + w]
            eh.add_(sl, alpha=self.te[i])
            oh.add_(sl, alpha=self.to[i])
        yh = torch.stack([eh, oh], dim=4).reshape(n, c, h, w * 2)
        yp = F.pad(yh, (0, 0, a, a), mode="replicate")
        ev = torch.zeros((n, c, h, w * 2), dtype=torch.float32, device=x.device)
        ov = torch.zeros((n, c, h, w * 2), dtype=torch.float32, device=x.device)
        for i in range(2 * a + 1):
            sl = yp[:, :, i : i + h, :]
            ev.add_(sl, alpha=self.te[i])
            ov.add_(sl, alpha=self.to[i])
        return torch.stack([ev, ov], dim=3).reshape(n, c, h * 2, w * 2)


# ----------------------------------------------------------------------------
# 基础滤波与掩码工具
# ----------------------------------------------------------------------------
def gaussian_kernel1d(sigma, device, dtype):
    r = max(1, int(math.ceil(sigma * 3)))
    xs = torch.arange(-r, r + 1, device=device, dtype=dtype)
    k = torch.exp(-(xs**2) / (2 * sigma * sigma))
    return k / k.sum()


def gblur(x, sigma):
    if sigma <= 0:
        return x
    n, c, h, w = x.shape
    k = gaussian_kernel1d(sigma, x.device, x.dtype)
    r = (k.numel() - 1) // 2
    y = x.reshape(n * c, 1, h, w)
    y = F.conv2d(F.pad(y, (r, r, 0, 0), mode="replicate"), k.view(1, 1, 1, -1))
    y = F.conv2d(F.pad(y, (0, 0, r, r), mode="replicate"), k.view(1, 1, -1, 1))
    return y.reshape(n, c, h, w)


def luma(x):
    return 0.2126 * x[:, 0:1] + 0.7152 * x[:, 1:2] + 0.0722 * x[:, 2:3]


def smoothstep(e0, e1, x):
    t = ((x - e0) / (e1 - e0)).clamp(0, 1)
    return t * t * (3 - 2 * t)


def edge_mask(x, t0, t1, dil=2, soft=1.2, pre_sigma=0.6):
    """在 1080p 源上计算线稿/字幕/红线边缘掩码 (0..1), 纸张弱纤维梯度保持接近 0。
    同时取 RGB 三通道最大 Sobel 梯度, 确保朱红色细线与红字演职员表也能被可靠保护。"""
    xb = gblur(x.float(), pre_sigma)
    sx = (
        torch.tensor(
            [[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], device=x.device, dtype=torch.float32
        )
        / 8.0
    )
    sy = sx.t().contiguous()
    n, c, h, w = xb.shape
    y = F.pad(xb.reshape(n * c, 1, h, w), (1, 1, 1, 1), mode="replicate")
    gx = F.conv2d(y, sx.view(1, 1, 3, 3))
    gy = F.conv2d(y, sy.view(1, 1, 3, 3))
    g = torch.sqrt(gx * gx + gy * gy).reshape(n, c, h, w).amax(dim=1, keepdim=True)
    m = smoothstep(t0, t1, g)
    if dil > 0:
        m = F.max_pool2d(m, 2 * dil + 1, stride=1, padding=dil)
    if soft > 0:
        m = gblur(m, soft)
    return m.clamp(0, 1)


def local_range(x, r=1):
    k = 2 * r + 1
    mx = F.max_pool2d(x.float(), k, stride=1, padding=r)
    mn = -F.max_pool2d(-x.float(), k, stride=1, padding=r)
    return mn, mx


def up2_bilinear(x):
    return F.interpolate(x, scale_factor=2, mode="bilinear", align_corners=False)


# ----------------------------------------------------------------------------
# 模型注册表
# ----------------------------------------------------------------------------
MODEL_FILES = {
    "ajn": os.path.join(
        os.environ.get("EOY_MODELS", "models"), "2x_AnimeJaNai_HD_V3_Compact.pth"
    ),
    "ajn_uc": os.path.join(
        os.environ.get("EOY_MODELS", "models"), "2x_AnimeJaNai_HD_V3_UltraCompact.pth"
    ),
    "ajn_sharp": os.path.join(
        os.environ.get("EOY_MODELS", "models"), "2x_AnimeJaNai_HD_V3Sharp1_Compact.pth"
    ),
    "hfa2k_avc": os.path.join(
        os.environ.get("EOY_MODELS", "models"), "2xHFA2kAVCCompact.pth"
    ),
    "span_modern": os.path.join(
        os.environ.get("EOY_MODELS", "models"), "2x_ModernSpanimationV1.pth"
    ),
    "rplksr_soft": os.path.join(
        os.environ.get("EOY_MODELS", "models"), "2x-AnimeSharpV2_RPLKSR_Soft.pth"
    ),
    "esr": os.path.join(
        os.environ.get("EOY_MODELS", "models"), "realesr-animevideov3.pth"
    ),
}

# 默认需要分块推理以控制 8GB 显存占用的重模型 (0 表示整帧推理, 零拼接风险)
DEFAULT_TILES = {
    "ajn": 0,
    "ajn_uc": 0,
    "ajn_sharp": 0,
    "ajn_mid50": 0,
    "hfa2k_avc": 0,
    "span_modern": 640,
    "rplksr_soft": 512,
    "esr": 640,
}


def load_model(name, device):
    import spandrel

    if name == "ajn_mid50":
        # 50/50 同源权重插值: 0.5 * AnimeJaNai_HD_V3_Compact + 0.5 * AnimeJaNai_HD_V3Sharp1_Compact
        # 两模型架构完全一致且权重余弦相似度均值 0.9832 (最小 0.9478), 处于同一参数盆地
        d1 = spandrel.ModelLoader(device="cpu").load_from_file(MODEL_FILES["ajn"])
        d2 = spandrel.ModelLoader(device="cpu").load_from_file(MODEL_FILES["ajn_sharp"])
        sd1, sd2 = d1.model.state_dict(), d2.model.state_dict()
        sd_mid = {
            k: (0.5 * sd1[k].float() + 0.5 * sd2[k].float()).to(sd1[k].dtype)
            for k in sd1
        }
        d1.model.load_state_dict(sd_mid)
        m = d1.model.eval().half().to(device)
        try:
            m = m.to(memory_format=torch.channels_last)
        except Exception:
            pass
        return m, d1.scale
    desc = spandrel.ModelLoader(device=device).load_from_file(MODEL_FILES[name])
    m = desc.model.eval().half().to(device)
    try:
        m = m.to(memory_format=torch.channels_last)
    except Exception:
        pass
    return m, desc.scale


def run_tiled(model, mscale, x, tile, pad=32):
    """重叠羽化分块推理, 仅在模型显存需求较大时启用"""
    _, c, h, w = x.shape
    out = torch.zeros((1, c, h * 2, w * 2), dtype=torch.float32, device=x.device)
    wgt = torch.zeros((1, 1, h * 2, w * 2), dtype=torch.float32, device=x.device)
    step = tile - pad * 2
    ys = list(range(0, max(1, h - tile + 1), step))
    if ys[-1] + tile < h:
        ys.append(max(0, h - tile))
    xs = list(range(0, max(1, w - tile + 1), step))
    if xs[-1] + tile < w:
        xs.append(max(0, w - tile))
    for y0 in ys:
        y1 = min(h, y0 + tile)
        for x0 in xs:
            x1 = min(w, x0 + tile)
            patch = x[:, :, y0:y1, x0:x1].half()
            try:
                patch = patch.contiguous(memory_format=torch.channels_last)
            except Exception:
                pass
            yp = model(patch).float()
            if mscale == 4:
                yp = F.interpolate(
                    yp,
                    scale_factor=0.5,
                    mode="bicubic",
                    antialias=True,
                    align_corners=False,
                )
            ph, pw = yp.shape[2], yp.shape[3]
            wy = torch.ones((ph,), device=x.device, dtype=torch.float32)
            wx = torch.ones((pw,), device=x.device, dtype=torch.float32)
            ov = pad * 2
            if y0 > 0:
                wy[:ov] = torch.linspace(0, 1, ov, device=x.device)
            if y1 < h:
                wy[-ov:] = torch.linspace(1, 0, ov, device=x.device)
            if x0 > 0:
                wx[:ov] = torch.linspace(0, 1, ov, device=x.device)
            if x1 < w:
                wx[-ov:] = torch.linspace(1, 0, ov, device=x.device)
            wm = (wy[:, None] * wx[None, :]).view(1, 1, ph, pw)
            out[:, :, y0 * 2 : y1 * 2, x0 * 2 : x1 * 2] += yp * wm
            wgt[:, :, y0 * 2 : y1 * 2, x0 * 2 : x1 * 2] += wm
    return out / wgt.clamp_min(1e-6)


class Upscaler:
    def __init__(self, method, device="cuda", model_name=None, params=None):
        self.method = method
        self.device = device
        self.p = dict(
            t0=0.015,
            t1=0.048,  # 边缘掩码阈值 (Sobel/8 梯度)
            pre_sigma=0.6,  # 梯度前轻度高斯抑制纸纹微噪
            dil=2,
            soft=1.2,  # 掩码膨胀/羽化 (1080p 像素)
            strength=1.0,  # 边缘区 AI 强度 (0=Lanczos, 1=AI)
            clamp_r=1,
            clamp_eps=0.012,  # 局部值域钳制: 防止 AI 过冲白边
            ar_base=0.0,  # 基底抗振铃权重 (0=纯Lanczos3, 1=Lanczos3亦做局部钳制)
            flat_ai=0.0,  # 平坦区 AI 混入比例
            t_stab=0.0,  # 运动门控时序残差稳定强度 (0=关闭, 如 0.45)
            t_m0=0.004,
            t_m1=0.018,  # 运动阈值 (源相邻帧差, <t_m0 视为静止, >t_m1 视为运动直通)
            tile=None,  # None 则按模型默认决定
        )
        if params:
            self.p.update(params)
        self.lz = Lanczos2x(device)
        self.model = None
        self.mscale = 1
        self.model_name = None
        mn = model_name
        if mn is None and method in MODEL_FILES:
            mn = method
        if mn is None and method == "hybrid":
            mn = "ajn"
        if mn is not None:
            self.model_name = mn
            self.model, self.mscale = load_model(mn, device)
        self.last_mask = None
        self._prev_x = None
        self._prev_delta = None

    def reset(self):
        self._prev_x = None
        self._prev_delta = None

    @torch.inference_mode()
    def ai(self, x):
        tile = self.p["tile"]
        if tile is None:
            tile = DEFAULT_TILES.get(self.model_name, 0)
        if tile and tile > 0:
            return run_tiled(self.model, self.mscale, x, tile=tile, pad=32)
        inp = x.half()
        try:
            inp = inp.contiguous(memory_format=torch.channels_last)
        except Exception:
            pass
        y = self.model(inp).float()
        if self.mscale == 4:
            y = F.interpolate(
                y, scale_factor=0.5, mode="bicubic", antialias=True, align_corners=False
            )
        elif self.mscale != 2:
            raise ValueError(f"unsupported scale {self.mscale}")
        return y

    @torch.inference_mode()
    def __call__(self, x):
        """x: [1,3,1080,1920] float32 0..1 -> [1,3,2160,3840] float32 0..1"""
        if self.method == "lanczos":
            return self.lz(x).clamp(0, 1)
        if self.method != "hybrid":
            return self.ai(x).clamp(0, 1)
        p = self.p
        up = self.lz(x)
        ai = self.ai(x)
        # 1) 局部值域钳制 (以源 3x3 邻域的 min/max 为界, 允许少量 eps) —— 抑制过冲白边/黑边
        mn, mx = local_range(x, p["clamp_r"])
        mn_u = up2_bilinear(mn) - p["clamp_eps"]
        mx_u = up2_bilinear(mx) + p["clamp_eps"]
        ai_c = torch.maximum(torch.minimum(ai, mx_u), mn_u)
        if p["ar_base"] > 0:
            up_c = torch.maximum(torch.minimum(up, mx_u), mn_u)
            up = up + p["ar_base"] * (up_c - up)
        # 2) 边缘掩码: 线稿/字幕/红线 -> AI ; 纸张平坦区 -> Lanczos (保留原生颗粒, 时序与源完全一致)
        m = edge_mask(x, p["t0"], p["t1"], p["dil"], p["soft"], p["pre_sigma"])
        M = up2_bilinear(m)
        self.last_mask = M
        w_ai = M * p["strength"] + (1.0 - M) * p["flat_ai"]
        delta = w_ai * (ai_c - up)
        # 3) 可选运动门控时序残差稳定 (仅对 AI 高频残差生效, 场景切换与运动区完全直通, 零拖影)
        if p["t_stab"] > 0:
            if self._prev_x is not None and self._prev_x.shape == x.shape:
                diff = (x - self._prev_x).abs().amax(dim=1, keepdim=True)
                # 切镜检测: 全帧平均变化 > 0.08 则直接重置
                if diff.mean().item() < 0.08:
                    diff_s = gblur(diff, 0.8)
                    still = 1.0 - smoothstep(p["t_m0"], p["t_m1"], diff_s)
                    still_u = up2_bilinear(still)
                    beta = p["t_stab"] * still_u
                    delta = delta * (1.0 - beta) + self._prev_delta * beta
            self._prev_x = x.detach().clone()
            self._prev_delta = delta.detach().clone()
        return (up + delta).clamp(0, 1)
