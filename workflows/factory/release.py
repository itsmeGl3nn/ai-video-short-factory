"""Offline plans and single-attempt authorized releases. No network on render."""
import http.client, json, os, re
from datetime import datetime,timezone
from urllib.parse import urlsplit,urlencode
from .pipeline import approved,deliverable,verify
from .model import require,inside
from workflows.core.files import read_json,save,digest

def current(root,job,target):
    b,doc,variants,rev=approved(root,job)
    require(b['publishing'] is True and target in b['platforms'],'Publishing disabled or wrong target')
    folder=deliverable(root,job,rev,target)
    identity=verify(folder,rev)
    return folder,identity,rev

def plan(root,job,target,info):
    folder,identity,rev=current(root,job,target)
    fb=target=='facebook_reels'
    require(re.fullmatch(r'[0-9]{4,30}' if fb else r'UC[\w-]{22}',info['destination'],re.ASCII),'Exact Page or channel ID required')
    if fb:require(info['when']=='immediate','Facebook release is immediate only')
    else:future(info['when'])
    require(all(type(info[k]) is bool for k in ('made_for_kids','synthetic')),'Review disclosures')
    if fb:require(not info['made_for_kids'] and not info['synthetic'],'Manual Meta disclosure review required for this cut')
    where=inside(job,'release',rev,target)
    where.mkdir(parents=True,exist_ok=False)
    save(where/'plan.json',dict(job=job.name,target=target,manifest=identity,revision=rev,
        video=digest(folder/'video.mp4'),post=read_json(folder/'post.json'),**{k:info[k] for k in ('destination','when','made_for_kids','synthetic')}))
    return dict(plan=str(where/'plan.json'),plan_sha256=digest(where/'plan.json'))

def future(when):
    dt=datetime.fromisoformat(when)
    require(dt.tzinfo and dt>datetime.now(timezone.utc),'Provide a future ISO timestamp with UTC offset')

def send(method,url,auth,body=None,extra=None):
    u=urlsplit(url)
    require(u.scheme=='https' and u.port in (None,443) and u.hostname in
            ('graph.facebook.com','rupload.facebook.com','www.googleapis.com','youtube.googleapis.com'),'Unexpected upload host')
    conn=http.client.HTTPSConnection(u.hostname,timeout=180)
    try:
        conn.request(method,u.path+('?' + u.query if u.query else ''),body,{'Authorization':auth,**(extra or {})})
        response=conn.getresponse()
        raw=response.read()
        require(response.status in (200,201),f'HTTP {response.status}. Reconcile manually.')
        return response.headers,json.loads(raw) if raw else {}
    finally:conn.close()

def upload(plan,path,journal):
    post=plan['post']
    size=str(path.stat().st_size)
    dest=plan['destination']
    if plan['target']=='facebook_reels':
        version=os.environ['FACTORY_META_VERSION']
        require(re.fullmatch(r'v\d+\.\d+',version),'Specify the configured Meta API version')
        auth='Bearer '+os.environ['FACTORY_PAGE_TOKEN']
        base='https://graph.facebook.com/'+version+'/me'
        require(send('GET',base+'?fields=id',auth)[1]['id']==dest,'Page mismatch')
        url=base+'/video_reels'
        def phase(**values):
            return send('POST',url,auth,urlencode(values).encode(),{'Content-Type':'application/x-www-form-urlencoded'})[1]
        start=phase(upload_phase='start')
        vid=start['video_id']
        save(journal,dict(stage='started',id=vid))
        require(urlsplit(start['upload_url']).hostname=='rupload.facebook.com','Unexpected Meta host')
        with path.open('rb') as f:
            ok=send('POST',start['upload_url'],'OAuth '+os.environ['FACTORY_PAGE_TOKEN'],f,
                 {'offset':'0','file_size':size,'Content-Length':size,'Content-Type':'application/octet-stream'})[1]
        require(ok.get('success') is True,'Upload not accepted')
        result=phase(upload_phase='finish',video_id=vid,video_state='PUBLISHED',title=post['title'],description=post['description'])
        require(result.get('success') is True,'Reconcile Meta upload')
    else:
        future(plan['when'])
        auth='Bearer '+os.environ['FACTORY_YOUTUBE_TOKEN']
        base='https://www.googleapis.com'
        rows=send('GET',base+'/youtube/v3/channels?mine=true&part=id',auth)[1]['items']
        require(len(rows)==1 and rows[0]['id']==dest,'Channel mismatch')
        data=dict(snippet={k:post[k] for k in ('title','description','tags') if k in post},
            status=dict(privacyStatus='private',publishAt=plan['when'],selfDeclaredMadeForKids=plan['made_for_kids'],containsSyntheticMedia=plan['synthetic']))
        h,_=send('POST',base+'/upload/youtube/v3/videos?part=snippet,status&uploadType=resumable',auth,
                 json.dumps(data).encode(),{'Content-Type':'application/json','X-Upload-Content-Length':size,'X-Upload-Content-Type':'video/mp4'})
        url=h['location']
        require(urlsplit(url).hostname in ('www.googleapis.com','youtube.googleapis.com'),'Unexpected YouTube host')
        with path.open('rb') as f:
            vid=send('PUT',url,auth,f,{'Content-Type':'video/mp4','Content-Length':size})[1]['id']
    return dict(stage='submitted',id=vid,platform=plan['target'])

def publish(root,job,target,authorization):
    folder,identity,rev=current(root,job,target)
    where=inside(job,'release',rev,target)
    p=read_json(where/'plan.json')
    a=read_json(where/'approval.json')
    require(authorization==digest(where/'plan.json')==a['plan_sha256'] and p['manifest']==identity and
            p['video']==digest(folder/'video.mp4')==a['video_sha256'] and p['post']==read_json(folder/'post.json')
            and p['revision']==rev and p['job']==job.name and p['target']==target==a['target']
            and p['when']==a['when'] and p['destination']==a['destination'],'Release no longer matches review')
    require(a['reviewer'].strip() and all(a[k] is True for k in ('approved','rights','qa','disclosures')),'Operator approval required')
    journal=where/'upload.json'
    with journal.open('x',encoding='utf8') as handle:
        json.dump(dict(stage='attempting',plan=authorization),handle)
    result=upload(p,folder/'video.mp4',journal)
    save(journal,result)
    return result
