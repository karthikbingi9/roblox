"""Studio CLI. Run at repository root with Python 3.11+."""
from contextlib import contextmanager
import argparse,json,os,shutil,sqlite3,subprocess as sp,sys,time,uuid
from pathlib import Path
from studio.story import read,write,check,plan
from studio.audio import produce
from studio.quality import inspect,digest

ROOT=Path(__file__).resolve().parent
OUT=Path('output')

def log(kind,**fields):
    event=json.dumps(dict(time=time.time(),event=kind,**fields))
    print(event,flush=True)
    with (OUT/'events.jsonl').open('a') as f: print(event,file=f)

@contextmanager
def worker():
    """The OS releases this checkout lock even on a disruptive exit."""
    with (OUT/'worker.lock').open('a+b') as handle:
        handle.seek(0)
        try:
            if os.name=='nt':
                import msvcrt
                msvcrt.locking(handle.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError as exc:
            raise RuntimeError("another worker is active") from exc
        yield

def settings(args):
    cfg=read('config/default.json')
    if args.config: cfg.update(read(args.config))
    profile='preview' if args.preview else args.profile or cfg.get('profile','balanced')
    if profile not in ('low','balanced','performance','quality','preview'):
        raise ValueError('unknown profile')
    cfg['profile']=profile
    if profile=='preview': cfg.update(width=360,height=640,fps=15)
    if args.landscape: cfg['width'],cfg['height']=max(cfg['width'],cfg['height']),min(cfg['width'],cfg['height'])
    if args.device: cfg['device']=args.device
    integers=('width','height','fps','retries','interval','reserveMB','candidates','maxSeconds','minimum')
    if not all(type(cfg[k]) is int for k in integers):
        raise ValueError('integer limits required')
    if not (0<=cfg['reserveMB'] and 1<=cfg['maxSeconds']<=86400 and 85<=cfg['minimum']<=100):
        raise ValueError('invalid resource or quality limits')
    if not (1<=args.count<=100 and 0<=cfg['retries']<=5 and 1<=cfg['candidates']<=8 and cfg['interval']>=1
            and 12<=cfg['fps']<=60 and cfg['device'] in ('cpu','auto','gpu')
            and all(320<=cfg[k]<=4096 and cfg[k]%2==0 for k in ['width','height'])):
        raise ValueError('invalid configuration')
    return cfg

def doctor(cfg):
    from studio import gl,scene
    from studio.audio import speak
    import tempfile
    for cmd in ('ffmpeg','ffprobe'):
        print(sp.check_output([cmd,'-version']).decode().splitlines()[0])
    for kind,required in [('-filters',[' ass ',' flite ',' loudnorm ']),('-encoders',[' libx264 ',' aac '])]:
        listing=sp.check_output(['ffmpeg','-hide_banner',kind],text=True)
        for name in required:
            if name not in listing: raise RuntimeError('missing FFmpeg capability '+name)
    print('CPU threads',os.cpu_count(),'free MB',shutil.disk_usage('.').free//10**6,'GL',gl.start(360,640,cfg['device']))
    cast=check(read('examples/stories.json')[0])
    with tempfile.TemporaryDirectory() as tmp:
        for voice in ('slt','rms','awb'): speak(Path(tmp),'Testing one two.',[None,voice,1],'happy')
    pixels=scene.frame([dict(start=0,end=1,side=-1,shot='wide',mouth=[.4]*50,emotion='happy',action='turn')],cast,'school',.5,360,640)
    if len(set(pixels))<40: raise RuntimeError('blank scene')
    print('Toolchain OK. Local model and publishing are separate opt-ins.')

def database():
    db=sqlite3.connect(OUT/'studio.sqlite',timeout=15)
    db.execute('CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, story TEXT, state TEXT)')
    db.execute('CREATE TABLE IF NOT EXISTS uploads (hash TEXT PRIMARY KEY, job TEXT UNIQUE, slot TEXT UNIQUE, video TEXT)')
    return db

def metadata(s):
    return dict(title=s['title'],tags=['animation','comedy',s['place'],'Shorts'],description=s['lines'][0]+' '+ ' and '.join(s['cast'])+' in an original animated comedy. #Shorts #Animation #Comedy',
                thumbnail='Freeze the reaction to “'+s['lines'][0]+'” in the '+s['place']+'.')

def render(folder,s,cfg):
    cast=check(s)
    w,h,fps=[cfg[k] for k in ('width','height','fps')]
    write(folder/'story.json',s)
    write(folder/'metadata.json',metadata(s))
    cache=folder/'board.json'
    assets=('mix.wav','edit.ass','board.json')
    stamp=folder/'checkpoint.json'
    def fingerprint():
        return dict(version=2,profile=cfg.get('profile','balanced'),story=s,cast=cast,format=[w,h,fps],device=cfg['device'],
                    files={name:digest(folder/name) for name in assets})
    try:
        reusable=read(stamp)==fingerprint()
    except (OSError,ValueError):
        reusable=False
    if not reusable:
        (folder/'draft.mp4').unlink(missing_ok=True)
        stamp.unlink(missing_ok=True)
        lines,n=produce(folder,s,cast,w,h,fps,1 if cfg.get('profile')=='low' else 3)
        write(cache,dict(lines=lines,format=[w,h,fps,n],profile=cfg.get('profile','balanced'),cast=cast,place=s['place'],device=cfg['device']))
        write(stamp,fingerprint())
    if not (folder/'draft.mp4').exists():
        sp.run([sys.executable,'-m','studio.render',str(folder)],check=True,timeout=cfg['maxSeconds'])
    report=inspect(folder,cfg['minimum'])
    if not report['passed']:
        if not all(report['checks'][k] for k in ('voice','mouth','captions','cast','script')):
            stamp.unlink(missing_ok=True)
        raise ValueError(f"inspection failed: {report}")
    (folder/'draft.mp4').replace(folder/'final.mp4')
    return report

def run_job(db,args,cfg):
    with db:
        db.execute('BEGIN IMMEDIATE')
        recovering=args.automation and db.execute("SELECT 1 FROM jobs WHERE state='pending'").fetchone()
        if args.resume or recovering:
            row=db.execute("SELECT id,story FROM jobs WHERE state IN ('pending','failed') ORDER BY state='failed',rowid LIMIT 1").fetchone()
            if not row: raise ValueError('nothing to resume')
            uid,raw=row
            s=json.loads(raw)
        else:
            history=[json.loads(x[0]) for x in db.execute('SELECT story FROM jobs ORDER BY rowid')]
            s=read(args.script) if args.script else plan(cfg,history,args.idea)
            check(s,history)
            uid=uuid.uuid4().hex[:12]
            db.execute('INSERT INTO jobs VALUES (?,?,?)',(uid,json.dumps(s),'pending'))
    if len(uid)!=12 or any(c not in '0123456789abcdef' for c in uid):
        raise ValueError('invalid job ID')
    folder=OUT/uid
    folder.mkdir(exist_ok=True)
    for attempt in range(cfg['retries']+1):
        try:
            if shutil.disk_usage('.').free<cfg['reserveMB']*10**6: raise RuntimeError('disk reserve reached')
            log('render',job=uid,attempt=attempt)
            report=render(folder,s,cfg)
            with db: db.execute('UPDATE jobs SET state="ready" WHERE id=?',(uid,))
            log('ready',job=uid,score=report['score'],path=str(folder/'final.mp4'))
            return uid
        except Exception as e:
            log('failure',job=uid,reason=str(e)[:600])
            for file in ['draft.mp4','encoding.mp4']: (folder/file).unlink(missing_ok=True)
            if attempt==cfg['retries']:
                with db: db.execute("UPDATE jobs SET state='failed' WHERE id=?",(uid,))
                raise
            time.sleep(2**attempt)

def main():
    p=argparse.ArgumentParser()
    group=p.add_mutually_exclusive_group(required=True)
    for flag in ('doctor','generate','batch','automation','resume','dry-run','analytics'):
        group.add_argument('--'+flag,action='store_true')
    for flag in ('script','idea','publish','inspect'): group.add_argument('--'+flag)
    p.add_argument('--count',type=int,default=1)
    p.add_argument('--device',choices=['auto','gpu','cpu'])
    p.add_argument('--preview',action='store_true')
    p.add_argument('--profile',choices=['low','balanced','performance','quality','preview'])
    p.add_argument('--landscape',action='store_true')
    p.add_argument('--config')
    p.add_argument('--approve',help='SHA256 from the reviewed report')
    args=p.parse_args()
    if Path.cwd().resolve()!=ROOT: p.error('run from repository root')
    cfg=settings(args)
    if args.doctor: return doctor(cfg)
    if args.dry_run:
        history=[]
        for _ in range(args.count):
            s=plan(cfg,history)
            history.append(s)
            print(json.dumps(s,indent=2))
        return
    OUT.mkdir(exist_ok=True)
    db=database()
    if args.analytics or args.publish:
        from studio.youtube import dispatch
        with worker():
            return dispatch(db,cfg,args.publish,args.approve)
    if args.inspect:
        if not db.execute('SELECT id FROM jobs WHERE id=?',(args.inspect,)).fetchone(): p.error('unknown job')
        with worker():
            result=inspect(OUT/args.inspect,cfg['minimum'],'final.mp4')
        print(result)
        if not result['passed']: sys.exit(1)
        return
    failures=0
    while True:
        for _ in range(args.count):
            try:
                with worker():
                    run_job(db,args,cfg)
                failures=0
            except Exception as e:
                log('stopped',reason=str(e)[:600])
                failures+=1
                if not args.automation or not cfg['model'] or failures>=3: raise
                break
        if not args.automation: break
        time.sleep(cfg['interval'])

if __name__=='__main__': main()
