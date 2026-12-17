"""Explicitly approved, fail-closed scheduled uploads via installed-app OAuth."""
import os,datetime as dt
from pathlib import Path
from zoneinfo import ZoneInfo
from .story import read,write
from .quality import inspect

def slot(cfg,used,now):
    tz=ZoneInfo(cfg['timezone'])
    for i in range(366):
        day=now.astimezone(tz).date()+dt.timedelta(days=i)
        for text in sorted(cfg['slots']):
            local=dt.datetime.combine(day,dt.time.fromisoformat(text),tz)
            utc=local.astimezone(dt.timezone.utc)
            if utc.astimezone(tz)!=local: continue
            if utc>now+dt.timedelta(minutes=30) and utc.isoformat() not in used:
                return utc.isoformat()
    raise ValueError('no free slot')

def service(cfg):
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    token=Path(os.environ['STUDIO_OAUTH']).expanduser().resolve(strict=True)
    if token.is_relative_to(Path.cwd()) or (os.name=='posix' and token.stat().st_mode & 0o077):
        raise ValueError('store OAuth outside checkout with owner-only permissions')
    client=build('youtube','v3',credentials=Credentials.from_authorized_user_file(str(token)))
    mine=client.channels().list(part='id',mine=True).execute()['items']
    if [x['id'] for x in mine]!=[cfg['channel']]: raise ValueError('wrong channel')
    return client

def dispatch(db,cfg,job,approval):
    if not cfg['channel']: raise ValueError('configure channel ID')
    if not job:
        api=service(cfg)
        records=[]
        for uid,video in db.execute('SELECT job,video FROM uploads WHERE video IS NOT NULL ORDER BY rowid DESC LIMIT 20'):
            items=api.videos().list(part='statistics',id=video).execute()['items']
            if items: records.append(dict(title=read(Path('output')/uid/'story.json')['title'],stats=items[0]['statistics']))
        write('output/feedback.json',records)
        return
    if cfg['publish'] is not True or not all(type(cfg[k]) is bool for k in ('madeForKids','synthetic')):
        raise ValueError('enable publishing and set both disclosures')
    if not db.execute("SELECT id FROM jobs WHERE id=? AND state='ready'",(job,)).fetchone():
        raise ValueError('job not approved by technical checks')
    folder=Path('output')/job
    if read(folder/'board.json')['format'][:3]==[360,640,15]:
        raise ValueError('preview uploads disabled')
    saved=read(folder/'quality.json')
    if not approval or saved['sha256']!=approval or not saved['passed']: raise ValueError('review required')
    report=inspect(folder,cfg['minimum'],'final.mp4')
    if not report['passed'] or report['sha256']!=approval: raise ValueError('failed recheck')
    from googleapiclient.http import MediaFileUpload
    api=service(cfg)
    meta=read(folder/'metadata.json')
    with db:
        db.execute('BEGIN IMMEDIATE')
        when=slot(cfg,{r[0] for r in db.execute('SELECT slot FROM uploads')},dt.datetime.now(dt.timezone.utc))
        db.execute('INSERT INTO uploads VALUES (?,?,?,NULL)',(approval,job,when))
    body=dict(snippet=dict(title=meta['title'],description=meta['description'],tags=meta.get('tags',[]),categoryId='1'),
              status=dict(privacyStatus='private',publishAt=when,selfDeclaredMadeForKids=cfg['madeForKids'],
                          containsSyntheticMedia=cfg['synthetic']))
    media=MediaFileUpload(str(folder/'final.mp4'),mimetype='video/mp4',resumable=True,chunksize=8388608)
    req=api.videos().insert(part='snippet,status',body=body,media_body=media,notifySubscribers=False)
    result=None
    while result is None:
        _,result=req.next_chunk(num_retries=2)
    with db: db.execute('UPDATE uploads SET video=? WHERE hash=?',(result['id'],approval))
    items=api.videos().list(part='status',id=result['id']).execute()['items']
    status=items[0]['status'] if items else {}
    scheduled=status.get('publishAt')
    if (status.get('privacyStatus')!='private' or not scheduled
            or dt.datetime.fromisoformat(scheduled)!=dt.datetime.fromisoformat(when)
            or status.get('uploadStatus') in ('failed','rejected','deleted')):
        raise RuntimeError('upload recorded, verify schedule in Studio before retrying')
    print(result['id'],status)
