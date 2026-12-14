from pathlib import Path
from workflows.core.media import run
from workflows.core.files import save,digest
HERE=Path(__file__).parent
def visuals(job,spec):
    cast=[0,1,2,0,1,0,2,0,1,0,2,0,0,2] if spec['beats'][0]['action']=='street02' else [0,1,2,0,2,0,0,0,0,0,2,1,0,0]
    save(job/'cast.json',cast)
    src={p.relative_to(HERE.parent).as_posix():digest(p) for p in [*HERE.iterdir(),*(HERE.parent/'duel'/f for f in ['Anton.ttf','Anton-OFL.txt','align.py','speech.ps1','mix.py'])] if p.is_file()}
    run(['node',HERE/'render.mjs',job,'assets'])
    paths=[job/'out/cover.png',job/'out/thumbnail.png']
    if not all(p.stat().st_size>1000 for p in paths):raise ValueError('Missing artwork.')
    save(job/'03_visual_manifest.json',dict(style='Underground / midnight street racing',beats=spec['beats'],styleIds=spec['styleIds'],engine='Remotion, Three.js, FFmpeg',origin='Procedural original cars, stadium, ball, lighting and effects. Anton SIL OFL 1.1.',renderer=src,assets=['Chip','Vex','Gus','match ball','street arena','goal','scoreboard','podium']))
    return [job/'03_visual_manifest.json',job/'cast.json',*paths]
