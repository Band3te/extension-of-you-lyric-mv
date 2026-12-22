"""Mux a local song with the silent public cut. Optional timed UTF-8 LRC."""
import json, os, subprocess, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
cfg = json.loads((root/'config.json').read_text(encoding='utf8'))
audio = Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root/'音频与歌词/song.wav'
lrc = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else root/'音频与歌词/song.lrc'
if not audio.is_file():
    sys.exit('Missing audio / 请提供自己的音频文件')
cmd = [os.getenv('FFMPEG','ffmpeg'),'-n','-i',cfg['picture'],'-i',str(audio)]
subs = []
if lrc.is_file():
    cmd += ['-f','lrc','-i',str(lrc)]
    subs = ['-map','2:s:0','-c:s','mov_text']
cmd += ['-map','0:v:0','-map','1:a:0',*subs,'-c:v','copy','-c:a','aac',
        '-b:a','256k','-t',str(cfg['duration']),'-movflags','+faststart','export/local.mp4']
subprocess.run(cmd,cwd=root,check=True)
