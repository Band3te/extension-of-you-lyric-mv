# Extension of You — 歌词 MV · Lyric MV

Mili《Extension of You》非官方同人作品 · An unofficial fan-made music video

![一枚红银杏，一颗发条心](docs/images/cover.jpg)

**[中文](#中文)　/　[English](#english)　/　[提示词 · Prompts](docs/README.md)　/　[Releases](https://github.com/Band3te/extension-of-you-lyric-mv/releases/latest)**

> [!IMPORTANT]
> **提示词在这里 · Looking for the prompts?**
>
> [制作提示词 · 48 份](docs/v7/PROMPT_v7.md) ｜ [重制与修复 · 8 份及补镜派发表](docs/v7/PROMPT_v7_fix.md) ｜ [逐轮制作记录](docs/v7/PROGRESS.md)
>
> 从第一张人偶设定到最后一次校正胸针，按镜头编号查找留存的制作稿。想了解同一段动画为什么做了三遍，可以从 [B02 的三张参考图](docs/README.md#b02) 开始。三份文档可以在 [Releases](https://github.com/Band3te/extension-of-you-lyric-mv/releases/latest) 单独下载。
>
> The [prompt guide](docs/README.md) maps shot IDs to Chinese animation prompts, English art briefs, revisions and production notes. These are saved production files, not chat transcripts.

> [!WARNING]
> 片中有高对比切换，尤其是 02:29–02:59 的断线与坠落段。光敏感观众请谨慎观看。
>
> High-contrast cuts, particularly during the fall at 02:29–02:59. Viewer discretion is advised.

## 中文

创造者教会一个发条人偶吃饭、打拍子、唱歌。等到创造者离开，她还记得下一拍。

全片用象牙白、墨黑和朱红讲故事。创造者只露出手。人偶没有五官，情绪藏在机械指节、停顿和红线的松紧里。胸针上的双环发条在心跳里旋转，最后又出现在片尾。

| [整理衣领](assets/character/start.jpg) | [发条钥匙](assets/character/brooch.jpg) | [护住心口](assets/character/end.jpg) |
| --- | --- | --- |
| ![](assets/character/start.jpg) | ![](assets/character/brooch.jpg) | ![](assets/character/end.jpg) |

### 本地观看

1. [下载工程 ZIP](https://github.com/Band3te/extension-of-you-lyric-mv/archive/refs/heads/main.zip) 并解压。直接双击 `index.html`，Windows 也可以运行 `preview.cmd`。
2. 点击「音频」选择自己持有的原曲，点击「歌词」选择带时间戳的 UTF-8 LRC，然后播放。文件只在本机读取。播放器使用 LRC 自带时间，建议使用约 04:51.82 的版本。
3. 可以单独打开 [心跳动画](src/heartbeat.html) 查看 Canvas 绘制的发条、心电线与同心刻度。想输出本地 MP4，请看 [导出说明](export/README.md)。

**公开版范围**　V7.0 本地母版为 3840×2160、60 fps，时长 05:00。仓库提供 1280×720、30 fps 的[静音画面轨](assets/visual.mp4)、分镜图、源动画示例和本地工具。原片字幕已烘焙进画面，公开轨用黑色留白覆盖对应区域，02:40–02:42 的整屏歌词用黑场替代。没有附带原曲、歌词文本、带声母版、各轮废片或全部中间工程。下载后可重新配乐，无法逐帧重建母版。

[分镜时间表](STORYBOARD.md) · [制作人员与使用说明](CREDITS.md) · [自备文件](音频与歌词/README.md) · [技术参数](config.json)

## English

A wind-up puppet learns to keep time. When her maker is gone, she still knows when to sing.

Download and extract the project. Open `index.html` in a modern browser, choose your own recording and optionally a timestamped UTF-8 LRC, then press play. The files stay local. Windows users can double-click `preview.cmd`. For a local server, run `npm run preview` with Python 3 and open http://127.0.0.1:8080.

The five-minute public cut is silent 720p30. Black mattes cover the original subtitles and a two-second full-screen lyric card. The private 4K60 master includes a 17,509-frame main film and a closing production card. This archive includes selected artwork, a Canvas heartbeat study, [storyboard](STORYBOARD.md), [prompts](docs/README.md) and [local export tools](export/README.md). It does not include the recording, lyric text or every intermediate needed for a bit-identical rebuild.

Please credit Mili for the original song and Band3te for this fan project. See [credits and reuse](CREDITS.md).
