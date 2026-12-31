# Extension of You · V7.8

**观看成片 / Watch the MV　[哔哩哔哩](https://www.bilibili.com/video/BV1yr2sz5Ebv/) · [YouTube](https://www.youtube.com/watch?v=jVsA4TUZjtc)　/　[下载公开工程 · ZIP](https://github.com/Band3te/extension-of-you-lyric-mv/archive/refs/tags/v7.8.zip)　/　[English](#english)**

[![Mili · Extension of You. 红线从机械人偶的指尖落向一只摊开的白手套。](docs/images/cover.jpg)](https://www.bilibili.com/video/BV1yr2sz5Ebv/)

Mili《Extension of You》非官方同人动画 MV。角色、场景与部分动画由 AI 生成，制作中还用到了程序绘制、手动选片和逐镜剪辑。原曲由 Mili 演绎。

> **观看提示**　02:29–02:59 有高对比度画面和快速切换。
> **Viewer advisory**　High contrast and fast cuts from 02:29 to 02:59.

## 从哪一幕开始？

我们先做了告别，才回头做了那声「早安」。第一堂歌唱课上，白手套从画面左边伸进来，带着她打拍子。最后一堂课，我们把她放回同一扇窗前，留出了那只手的位置。

| [00:34 · 第一堂歌唱课](assets/shots/A07.jpg) | [02:06 · 摊开的手](assets/shots/E03.jpg) | [04:29 · 最后一堂歌唱课](docs/images/last-lesson.jpg) |
| --- | --- | --- |
| ![人偶看着白手套](assets/shots/A07.jpg) | ![机械手伸向掌心](assets/shots/E03.jpg) | ![画面左侧只剩下窗框](docs/images/last-lesson.jpg) |

- **找提示词**　[镜头索引](STORYBOARD.md) → [48 份制作稿](docs/v7/PROMPT_v7.md) · [8 份修复稿和补镜派发表](docs/v7/PROMPT_v7_fix.md) · [双叶转场首尾帧与提示词](docs/v78/H04B.md)
- **看制作过程**　[从概念到 V7.0](docs/v7/PROGRESS.md) · [V7.1 到 V7.8 的取舍、镜头与交付数据](docs/v78/NOTES.md) · [分工与使用说明](CREDITS.md)
- **运行代码**　下载解压后打开 `src/winding.html` 拖动发条，或打开 `src/heartbeat.html` 看心跳。用 [Python 渲染银杏叶、双叶转场、片尾与 4K 样片](tools/README.md)。

## 在本机播放

1. [下载 V7.8](https://github.com/Band3te/extension-of-you-lyric-mv/releases/tag/v7.8)，解压后双击 `index.html`。Windows 也可双击 `preview.cmd`。
2. 直接播放静音画面，或选择自己持有的音频和可选的 UTF-8 LRC。文件只在浏览器本地读取。推荐从零开始、长约 04:51.82 的音源。
3. 点选章节可跳转镜头。另见 [导出本地 MP4](export/README.md) 和 [自备文件说明](音频与歌词/README.md)。

| | 作品母版 | 仓库内的公开预览 |
| --- | --- | --- |
| 画面 | 3840 × 2160 · 60 fps | 1280 × 720 · 30 fps |
| 时长 | 05:00 · 18,000 帧 | 05:00 · 9,000 帧 |
| 音乐和歌词 | 随成片呈现 | 无音轨，原歌词区域以黑色遮幅覆盖 |
| 片尾 | 中英双语署名与纪念卡 | 保留双语署名与纪念卡 |

仓库提供选定的制作源码、美术参考、提示稿和静音画面。原曲、歌词文件、带声母版、模型权重及全部中间回片未打包。仅靠公开材料无法逐帧重建完整母版。项目保留原有授权范围，详情见 [CREDITS.md](CREDITS.md)。

## English

A wind-up doll learns to keep time by watching a white-gloved hand. Watch the left side of the frame at **00:34** and again at **04:28**.

Watch the full MV on [YouTube](https://www.youtube.com/watch?v=jVsA4TUZjtc) or [Bilibili](https://www.bilibili.com/video/BV1yr2sz5Ebv/). This unofficial fan animation features Mili’s original recording. AI-generated imagery and character animation are combined with code-driven motion, shot selection and editing. [Credits and rights](CREDITS.md).

**Watch locally.** Extract the [V7.8 ZIP](https://github.com/Band3te/extension-of-you-lyric-mv/archive/refs/tags/v7.8.zip) and open `index.html`. The included five-minute 720p30 preview is silent. Black mattes hide the embedded lyric areas, including a brief full-screen card near 02:40. Optionally select your own audio and a timed UTF-8 LRC. Those files stay on your device. See [local export](export/README.md).

**Explore the production.** Start with the [storyboard](STORYBOARD.md), [prompt archive](docs/README.md) or [V7.8 notes](docs/v78/NOTES.md). Run the [winding key](src/winding.html) and [heartbeat](src/heartbeat.html) locally, or [render the branching ginkgo leaf](tools/README.md). The repository contains selected production code and references. It excludes music, lyric files, the full master, model weights and many intermediate shots. A frame-identical rebuild requires the original production materials.

[Releases](https://github.com/Band3te/extension-of-you-lyric-mv/releases) · [Original recording by Mili](https://www.youtube.com/watch?v=Q2XJNYVOaok) · [Mili fan-work guidelines](https://projectmili.com/copyright-guidelines)
