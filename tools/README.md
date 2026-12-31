# 镜头实验与制作工具 · Production tools

[项目首页](../README.md) · [分镜](../STORYBOARD.md) · [版本记录](../docs/v78/NOTES.md)

从仓库根目录运行示例。所有素材在本地读取。除导出工具外，下面的命令只输出画面。运行前请确保有对应输入文件的使用权。

Run from the repository root. The browser demos need no install. Video tools accept local files. Use fresh output names. Only the optional [export tool](../export/README.md) takes audio.

## 1 · 双击即可运行 / Browser demos

- [上弦](../src/winding.html) — 拖动时间条观察三次转动、回弹和红线的松紧。直接打开文件时加载预分离的纸面与钥匙。经本地服务器打开时，`prep()` 会从 [原始画面](../assets/shots/OP01.png) 重新分层。
- [心跳](../src/heartbeat.html) — 复用制作中的发条、心电线与脉冲绘制函数，人物以一张参考图代替连续动画。
- Open the HTML files locally. The winding study has a frame slider. The heartbeat study loops automatically. To serve a **clean public checkout** on localhost, run `npm run preview` and open http://127.0.0.1:8080.

## 2 · 银杏与双叶 / Ginkgo and leaves

Python 3.10+，FFmpeg 和 ffprobe。可将两个可执行程序加入 PATH，或分别设置环境变量 `FFMPEG` 和 `FFPROBE` 为绝对路径。推荐在独立虚拟环境中安装依赖。

```sh
python -m pip install -r tools/requirements.txt
python tools/ginkgo.py export/ginkgo.mp4
```

[D02](ginkgo.py) 通过递归分叉和沿叶脉推进的遮罩生成 337 帧，1280×720、60 fps。随机纸纹使用固定种子。无需下载模型或原片。

[H04B](leaves.py) takes a local 1080p60 plate starting at master frame 15,970 (at least 110 frames) and a 1280×720 motion clip (at least 121 frames). It outputs 110 silent frames. Original motion inputs are not bundled. To exercise the algorithm with the generated leaf instead, make a short stand-in plate first.

```sh
ffmpeg -n -i export/ginkgo.mp4 -t 2 -vf scale=1920:1080 -an export/plate.mp4
python tools/leaves.py export/plate.mp4 export/ginkgo.mp4 export/transition.mp4
```

这是可验证算法的替代输入。原镜头的 [首尾帧与运动提示词](../docs/v78/H04B.md) 另存于制作档案。

## 3 · 片尾图层 / Credits

[排字脚本](credits.py) 使用 FFmpeg 的 libass 和本机字体。英文原排版为 Georgia，中文为宋体和微软雅黑。字体不随仓库分发，系统替代字体可能改变字宽。默认使用 NVIDIA HEVC 编码器，无 NVIDIA 显卡时可加 `--cpu`，需要 libx265。

```sh
python tools/credits.py card export/card.mp4
python tools/credits.py credits export/credits.mp4 --input clean-outro.mp4
python tools/credits.py english export/english.mp4 --input chinese-outro.mp4
```

- `card` draws the eight-second 4K production record from the two original ASS layers. No input is required.
- `credits` expects a clean 3840×2160, 60 fps, eight-second shot beginning at 04:44. It adds both language layers. Use `english` instead if the Chinese roles are already present.
- [字幕图层](../src/credits/) 只含署名及纪念卡。公开预览已经包含中英署名，请勿在它上面重复叠字。

## 4 · 可选 4K 后期 / Optional GPU finishing

[原始混合算法](upscale/srcore.py) · [正式参数](upscale/v78.json) · [单段渲染入口](upscale/render.py)

需要 NVIDIA CUDA、支持 HEVC Main10 的 NVENC、FFmpeg 的 zscale 滤镜及可用的 CUDA 版 PyTorch。先在独立环境中安装适合设备的 PyTorch 与 torchvision，再安装 `tools/upscale/requirements.txt`。项目制作环境使用 PyTorch 2.11.0+cu128 和 spandrel 0.4.2。模型权重另备，只使用可信来源且有权使用的文件。

The renderer accepts a **local 1920×1080, 60 fps BT.709 limited-range source**. The 720p public preview is not an input to this stage. The release runner processes one contiguous range. The original production run used 30 ranges of 600 frames. Start with a short test. `--lanczos` still requires CUDA but loads no weights.

```sh
python -m pip install -r tools/upscale/requirements.txt
python tools/upscale/render.py export/plate.mp4 export/baseline.mp4 --lanczos --frames 12
python tools/upscale/render.py export/plate.mp4 export/hybrid.mp4 --frames 12
```

For the second command that renders video, set `EOY_MODELS` to a folder containing both files below, or place them in the ignored `models/` folder. The hybrid run blends matching parameters 50/50, then uses a spatial mask to protect flat paper areas.

- `2x_AnimeJaNai_HD_V3_Compact.pth`
- `2x_AnimeJaNai_HD_V3Sharp1_Compact.pth`

## 5 · 发布与校验 / Checks

```sh
python tools/check.py
python tools/check.py --media
```

The first checks the bundled video hash, links and cue ranges. The second needs FFmpeg and ffprobe. It decodes all 9,000 frames, confirms there is no audio or subtitle stream and samples luma across the masked regions. Check frame content visually before distributing any new encode.

[静音转码脚本](public_cut.py) 仅适用本项目 V7.8 母版，公开预览已经制作完成。遮幅坐标和时间不能用于其他影片。脚本不下载任何素材。使用本地母版时可运行 `python tools/public_cut.py master.mp4 export/proxy.mp4 --cuda`。去掉 `--cuda` 可改用软件解码与缩放。不同编码环境产生的文件哈希可能不同。
