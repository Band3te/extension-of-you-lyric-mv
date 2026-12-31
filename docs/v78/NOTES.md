# 从指尖到片尾 · The last eight revisions

观看成片 / Watch the MV　[Bilibili](https://www.bilibili.com/video/BV1yr2sz5Ebv/) · [YouTube](https://www.youtube.com/watch?v=jVsA4TUZjtc) · [镜头索引](../../STORYBOARD.md) · [早期记录](../v7/PROGRESS.md) · [代码入口](../../tools/README.md)

## 02:12 · 谁牵着谁？

镜头 E03 中，白手套摊开，停在半空。到 E04，红线从黑色机械指尖向掌心伸去。特意留着的那一小段距离，让观众有时间看清是谁先动了手。

V7.1 到 V7.3 对刷牙、光波、接钥匙和手部色彩做过不同处理。V7.4 回到 V7.0 的剪辑，保留离别段的手部修色。V7.5 再分别处理光波、指尖、纸面接缝和尾奏起拍。旧版提示词中的一些动作只出现在试片里。

## 04:26 · 同一扇窗

| [起点](../../assets/shots/H04B-start.jpg) | [落点](../../assets/shots/H04B-end.jpg) | [回到第一堂课的机位](../images/last-lesson.jpg) |
| --- | --- | --- |
| ![相依的叶柄](../../assets/shots/H04B-start.jpg) | ![随窗格一起上移](../../assets/shots/H04B-end.jpg) | ![等待起拍](../images/last-lesson.jpg) |

V7.6 采用 3910 双叶回片。两片叶子和窗框一起向上移动，叶柄相接的位置跟着纸面走。接近尾帧时对相邻帧先做竖向补偿，再混合，减轻双影。最后用 12 帧把两段画面的差值逐步归零。

[双叶首尾帧提示词](H04B.md) · [110 帧过渡源码](../../tools/leaves.py)

## 04:44 · 双语署名

![V7.8 片尾实帧](../images/credits.jpg)

V7.7 使用 V7.6 的 1080p60 剪辑做 4K 超分。平坦的纸纹区域以 Lanczos3 为主，墨线与字幕边缘按局部对比度混入神经网络增强，并限制边缘过冲。最后八秒在 4K 画布上重新排字。V7.8 只替换 04:44–04:52 的 480 帧，在每个中文职务下方加英文。

| V7.8 母版时间 | 帧号，从 0 起，含首尾 | 与 V7.7 的关系 |
| --- | --- | --- |
| 00:00–04:44 | 0–17,039 | 直接复制 |
| 04:44–04:52 | 17,040–17,519 | 英文职务逐行淡入 |
| 04:52–05:00 | 17,520–17,999 | 原生 4K 纪念卡，直接复制 |

交付时核对了两版母版的 17,520 个未改动视频包及 14,064 个音频包，内容和时间戳一致。仓库中的 720p30 文件单独转码，只有静音画面，校验值见 [config.json](../../config.json)。

![制作纪念卡](../images/record.jpg)

- 17,509 帧正片、11 帧过渡黑场、480 帧制作卡，共 18,000 帧。
- 80 小时是制作投入估计。228M+ tokens 含缓存读取，统计范围覆盖后期协作工具。计数与片尾四个 AI 的署名范围不同，不能按此推算费用。
- [4K 参数](../../tools/upscale/v78.json) · [片尾图层](../../src/credits/) · [授权范围](../../CREDITS.md)

## English

At 02:12 the creator waits. Watch which fingertip sends the thread across the gap. Near 04:26 the leaves move with the paper, leading back to the window from the first lesson. The new shot uses 98 retimed frames and a 12-frame handoff to the original cut.

V7.4 restored the original edit with a hand-color correction. V7.5 refined the pulses, fingertips, paper seam and the timing of the raised hand. V7.6 introduced the two-leaf transition. V7.7 combined edge-aware upscaling with a native 4K end card. V7.8 added English role labels underneath the Chinese credits.

The five-minute 60 fps master contains 17,509 story frames, 11 black transition frames and a 480-frame card. The production hours are estimated. The token count includes cache reads and additional finishing tools. The public 30 fps preview is a separate, silent encode.
