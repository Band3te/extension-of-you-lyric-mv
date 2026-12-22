import json, pathlib, re
root=pathlib.Path(__file__).resolve().parents[1]
def read(name):
    return (root/name).read_text(encoding="utf8")
cfg=json.loads(read('config.json'))
assert (root/cfg['picture']).stat().st_size>1000000
beats=json.loads(read('data/beat_timing.json'))
assert all(0<=a<b<=cfg['musicEnd'] for a,b in beats)
for p in root.rglob('*.md'):
    for link in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf8')):
        if not link.startswith(('https://','#')):
            assert (p.parent/link.split('#')[0]).exists(),(p,link)
print('OK',len(beats),'beat intervals')
