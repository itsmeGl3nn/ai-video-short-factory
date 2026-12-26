"""YouTube sports puzzles using the shared stickman on the unified factory stage."""
from contextlib import contextmanager, ExitStack
from pathlib import Path
import json
import os
import subprocess
import numpy as np

from PIL import Image
from workflows.core.files import digest, read_json, save
from workflows.core.stickman import ACTIONS
from . import media, model, pipeline
from .model import require

PROFILE = 'sports-mystery-v1'
TEMPLATE = media.ROOT / 'workflows/shorts-factory/briefs/sports-mystery.json'
STAGE = Path(__file__).with_name('sports-stage.cjs')
BEATS = ('hook', 'guess', 'test', 'clue', 'replay', 'reveal', 'proof', 'reaction')
CAMERAS = ('wide', 'reaction', 'detail', 'replay', 'trace')
SPORTS = ('football', 'basketball', 'tennis', 'baseball')


def starter(overrides):
    spec = read_json(TEMPLATE)
    spec.update(overrides)
    validate(spec)
    return spec


def validate(b):
    require(b.get('choreography') == PROFILE and b.get('renderer') == 'stage'
            and b.get('platforms') == ['youtube_shorts'] and not b.get('series')
            and list(b.get('cast', {})) == ['Milo'], 'Use the YouTube stickman sports template')
    require(b.get('sport') in SPORTS, 'Unknown sports set')
    require(b.get('research') and len(set(b['angles'])) == len(b['angles']) in (2, 3)
            and all(a.strip() for a in b['angles']), 'Supply research and two or three distinct angles')
    story = b['story']
    require([row[0] for row in story] == list(BEATS), 'Check mystery beat order')
    for beat, seconds, camera, pose, note in story:
        require(2 <= seconds <= (3 if beat == 'hook' else 6) and seconds*10 == round(seconds*10)
                and camera in CAMERAS and pose in ACTIONS and note.strip(), 'Check blocking for '+beat)
    require(20 <= b['total_duration_s'] < 45 and
            abs(sum(row[1] for row in story)-b['total_duration_s']) < .01, 'Expected 20 to under 45 seconds')


def direction(job):
    b, signature = model.direction(job)
    if b.get('choreography') == PROFILE:
        validate(b)
    return b, signature


def check(job):
    b, signature = direction(job)
    validate(b)
    return dict(template=PROFILE, sport=b['sport'], seconds=b['total_duration_s'], brief=signature)


def outline(job):
    b, signature = direction(job)
    validate(b)
    choice = read_json(job/'direction.json')
    require(choice['brief'] == signature and choice['angle'] in b['angles'], 'Review the changed direction')
    require(not (job/'scenes.json').exists(), 'Keep existing scenes. Edit them in place.')
    scenes = []
    for i, (beat, seconds, camera, pose, note) in enumerate(b['story'], 1):
        scenes.append(dict(id=i, beat=beat, duration_s=seconds, camera=camera, pose=pose,
                           action='pose', characters=['Milo'], speaker='Milo',
                           visual=note, background=b['sport'], props=[], line='', on_screen_text=''))
    save(job/'scenes.json', dict(angle=choice['angle'], scenes=scenes,
         cuts=dict(youtube_shorts=dict(title='', description='', changes={}))))
    return dict(angle=choice['angle'], edit='Fill the lines, visuals, labels and YouTube copy in scenes.json')


def assemble(root, job):
    b, doc, assets, variants, revision = model.assemble(root, job)
    if b.get('choreography') != PROFILE:
        return b, doc, assets, variants, revision
    validate(b)
    require(doc.get('angle') == read_json(job/'direction.json')['angle'], 'Wrong story direction')
    files = [STAGE.with_name("gym-cast.cjs"), STAGE, Path(__file__)]
    sources = {p.relative_to(media.ROOT).as_posix(): digest(p) for p in files}
    art = []
    if b['sport'] == 'baseball':
        for name,ids in [('stadium',list(range(1,9))),('equipment',[2,5,7,8])]:
            path = model.inside(root,'assets','projects',job.name,'art-baseball-'+name+'_v1.png')
            require(path.is_file(), 'Supply the cleared generated baseball '+name+' artwork')
            rel = path.relative_to(root).as_posix()
            sources[rel] = digest(path)
            assets.append(dict(id='art-baseball-'+name, type='art', version=1, source='ImageGen',
                               status='provided', file=rel, used_in_scenes=ids, sha256=sources[rel]))
            art.append(str(path))
    for scenes in variants.values():
        require(len(scenes) == len(BEATS), 'Missing story beats')
        for scene, row in zip(scenes, b['story']):
            require([scene[k] for k in ('beat','duration_s','camera','pose')] == row[:4]
                    and scene['background'] == b['sport'] and scene['characters'] == ['Milo']
                    and scene['action'] == 'pose' and not scene['props'] and not scene.get('image'),
                    'Match the reviewed sports blocking')
            require(len(scene['line'].split()) <= 14 and 0 < len(scene['on_screen_text'].strip()) <= 26,
                    'Keep lines to 14 words and labels to 26 characters')
            if 'phrases' in scene:
                require(' '.join(scene['phrases']) == scene['line'] and
                        all(1 <= len(p.split()) <= 5 for p in scene['phrases']), 'Check caption phrases')
            scene['_assets']['sports-stage'] = sources
            scene['_art'] = art
    for a in assets:
        if a['type'] in ('char','bg','captions','music'):
            path = files[{'char':0,'music':2}.get(a['type'],1)].relative_to(media.ROOT).as_posix()
            a.update(file=path, sha256=sources[path])
    return b, doc, assets, variants, media.key([revision, sources])


@contextmanager
def painter():
    """One offline Canvas worker per invocation. Use the normal shot cache and encoder."""
    env = os.environ.copy()
    modules = Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules'
    if modules.is_dir():
        env['NODE_PATH'] = os.pathsep.join(filter(None, [str(modules), env.get('NODE_PATH')]))
    with subprocess.Popen(['node', str(STAGE)], env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
        def frame(s, time, caption, scale):
            request = [s['background'], s['pose'], s['camera'], s['duration_s'],
                       s['on_screen_text'], time, caption, scale, s['beat'], s.get('_art',[]),
                       sum(start<=time for word,start in s.get('_words',[]))-1, s.get('_cues',[])]
            proc.stdin.write((json.dumps(request)+'\n').encode())
            proc.stdin.flush()
            size = (540*scale, 960*scale)
            buf = proc.stdout.read(size[0]*size[1]*4)
            require(len(buf) == size[0]*size[1]*4, 'Incomplete sports frame')
            return Image.frombytes('RGBA', size, buf).convert('RGB')
        try:
            yield frame
        finally:
            proc.stdin.close()


def cues(scene, words, end):
    phrases = scene.get('phrases') or [' '.join(w for w,_ in words[i:i+4]) for i in range(0,len(words),4)]
    start = 0
    result = []
    for phrase in phrases:
        stop = start + len(phrase.split())
        until = words[stop][1] if stop < len(words) else end
        require(until > words[start][1], 'Check word timing')
        result.append((words[start][1], until, phrase))
        start = stop
    return result


def ballpark(scene, mix):
    # Short local effects land on the two dirt contacts. Crowd swells on the run.
    t = np.arange(len(mix))/media.RATE
    noise = np.random.default_rng(scene['id']).normal(size=len(t))
    bed = np.convolve(noise, np.ones(13)/13, mode='same')
    win = scene['beat']=='reaction'
    mix = mix + bed*(.008 + (.030 if win else 0)*np.clip((t-1.38)*2,0,1))
    if win:
        rng = np.random.default_rng(32)
        for start in rng.uniform(1.4,scene['duration_s'],int(scene['duration_s']*12)):
            u = t-start
            mix += .022*noise*np.exp(-55*abs(u))
    if scene['beat'] in ('guess','replay'):
        u = t - (1.15 if scene['beat']=='guess' else 2.14)
        mix += .23*(np.sin(2*np.pi*105*u)+.26*noise)*np.exp(-22*abs(u))
    return .66*np.tanh(mix*2.25)


@contextmanager
def profile():
    # Same scoped extension pattern as Walk Back. Keep historical renderer hashes intact.
    original = pipeline.direction, pipeline.assemble, media.frame, media.soundtrack, pipeline.render
    with ExitStack() as stack:
        paint = None
        def frame(b, s, time, caption, mouth, scale, wide):
            nonlocal paint
            if b.get('choreography') != PROFILE:
                return original[2](b, s, time, caption, mouth, scale, wide)
            if paint is None:
                paint = stack.enter_context(painter())
            caption = next((line for start,end,line in s['_cues'] if start<=time<end), '')
            return paint(s, time, caption, scale)
        def track(b, scene):
            mix, vo, words, end = original[3](b, scene)
            if b.get('choreography') == PROFILE:
                scene['_words'] = words
                scene['_cues'] = cues(scene, words, end)
                if b['sport']=='baseball':
                    mix = ballpark(scene, mix)
            return mix, vo, words, end
        def render(job, b, scenes, output, draft):
            result = original[4](job,b,scenes,output,draft)
            if b.get('choreography') == PROFILE:
                subtitles, offset = [], 0
                for s in scenes:
                    for start,end,line in s['_cues']:
                        span = media.stamp(start+offset)+' --> '+media.stamp(end+offset)
                        subtitles.append(f'{len(subtitles)+1}\n{span}\n{line}\n\n')
                    offset += s['duration_s']
                (output/'captions.srt').write_text(''.join(subtitles),encoding='utf8')
            return result
        try:
            pipeline.direction, pipeline.assemble, media.frame = direction, assemble, frame
            media.soundtrack, pipeline.render = track, render
            yield
        finally:
            pipeline.direction, pipeline.assemble, media.frame, media.soundtrack, pipeline.render = original
