"""Media contract for the original, jointed Gym Bros Stick V2 cast."""
import json
import os
import subprocess
from pathlib import Path
import numpy as np
from workflows.core.files import digest

HERE = Path(__file__).parent
MODULES = ('gym-cast.cjs', 'gym-stage.cjs', 'gym-render.cjs', 'gym_ink.py')
ART = Path('assets/series/gym-bros-stick/art')

def source_files():
    return {name: digest(HERE / name) for name in MODULES}

def describe(root, info, variants, assets):
    """Bind this specific renderer and plate to each relevant shot and the review."""
    if not info.get('ink_v2'):
        return
    sources = source_files()
    plate = root / ART / 'sunlit-gym_v2.png'
    art = root / ART / 'lineup_v2.png'
    for p in (plate, art):
        if p.resolve() != p or not p.is_file():
            raise ValueError(f'Missing local art reference {p.name}')
    plate_hash = digest(plate)
    concept_hash = digest(art)
    for row in assets:
        kind = row['type']
        if kind not in ('bg', 'char', 'prop', 'captions'):
            continue
        row['version'] = 2
        module = 'gym-cast.cjs' if kind == 'char' else 'gym-stage.cjs'
        row.update(file='workflows/factory/' + module, sha256=sources[module])
        if kind == 'bg':
            row.update(plate=plate.relative_to(root).as_posix(), plate_sha256=plate_hash)
        if kind == 'char':
            row.update(status='needs_review', reference=art.relative_to(root).as_posix(),
                       reference_sha256=concept_hash)
    for scenes in variants.values():
        for scene in scenes:
            scene['_assets']['cast_v2'] = dict(sources=sources, plate=plate_hash)
            scene['_plate'] = str(plate)

def speech_curve(samples, frame_count, fps, rate):
    values = []
    for i in range(frame_count):
        left = max(0, round((i-.25)*rate/fps))
        block = samples[left:round((i+.82)*rate/fps)]
        amp = float(np.sqrt(np.mean(block**2))) if len(block) else 0
        values.append(round(min(1, max(0, (amp-.016)*7.8)), 3))
    return values

def encode(ffmpeg, path, width, height, fps, frames, info, scene, words,
           size, end, voice, rate):
    env = os.environ.copy()
    bundled = (Path.home() / '.cache/codex-runtimes/codex-primary-runtime'
               / 'dependencies/node/node_modules')
    if bundled.is_dir():
        env['NODE_PATH'] = os.pathsep.join(filter(None, [str(bundled), env.get('NODE_PATH')]))
    task = dict(width=width, height=height, fps=fps, target=info['target'],
                scene={k:v for k,v in scene.items() if not k.startswith('_')},
                cast={k:{'color':v['color']} for k,v in info['cast'].items()},
                words=words, groupSize=size, end=end, background=scene['_plate'],
                motion=speech_curve(voice, frames, fps, rate))
    data = json.dumps(task, ensure_ascii=False).encode('utf8')
    with subprocess.Popen(['node', str(HERE/'gym-render.cjs')], env=env,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as painter:
        opts = [ffmpeg,'-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{width}x{height}',
                '-r',str(fps),'-i','pipe:0','-an','-c:v','libx264','-threads','4','-preset','veryfast',
                '-crf','16','-pix_fmt','yuv420p',str(path)]
        with subprocess.Popen(opts, stdin=painter.stdout) as encoder:
            painter.stdout.close()
            painter.stdin.write(data)
            painter.stdin.close()
            if painter.wait() or encoder.wait():
                raise RuntimeError(f'Ink renderer failed on scene {scene["id"]}')

