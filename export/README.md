# 导出 · Export

在仓库根目录执行，需 Python 3.9+ 和包含 AAC、LRC 及 mov_text 支持的 FFmpeg。可用环境变量 FFMPEG 指向可执行文件。

    python tools/export.py
    python tools/export.py "my song.wav" "my lyrics.lrc"

输出 export/local.mp4。保留静音版的视频流，加入本地音频，可选歌词作为可开关的字幕轨。默认拒绝覆盖已有文件。音频早于片尾结束时余下部分静音。

Run either command from the repository root. The first uses the default files in the local input folder. Output keeps the public picture track with AAC audio and optional soft subtitles. Existing output is protected.
