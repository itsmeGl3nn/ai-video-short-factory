from pathlib import Path
from workflows.core.media import run
from workflows.core.files import save,read_json,digest
HERE=Path(__file__).parent
def visuals(job,spec):
    cast=[0,1,2,0,2,0,0,0,0,0,2,1,0,0]
    save(job/'cast.json',cast)
    src={p.relative_to(HERE.parent).as_posix():digest(p) for p in HERE.iterdir() if p.is_file()}
    run(['node',HERE/'render.mjs',job,'assets'])
    assets=read_json(job/'art.json')
    paths=[job/'assets/visual'/a['name'] for a in assets]+[job/'out/cover.png',job/'out/thumbnail.png']
    if len(assets)!=19 or not all(p.stat().st_size>100 for p in paths):raise ValueError('Missing artwork.')
    save(job/'03_visual_manifest.json',dict(style='japanese_classic_manga',beats=spec['beats'],styleIds=spec['styleIds'],engine='Remotion / GSAP / SVG',origin='Original procedural ink drawings. Anton OFL and Permanent Marker Apache 2.0.',renderer=src,assets=assets))
    return [job/'03_visual_manifest.json',job/'cast.json',job/'art.json',*paths]

