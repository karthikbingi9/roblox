"""Technical gates plus transparent proxies. No audience prediction."""
import hashlib,re,subprocess as sp,json
import numpy as np
from .story import read,write,check
from .audio import stamp

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def inspect(folder,minimum=85,filename='draft.mp4'):
    path=folder/filename
    job=read(folder/'board.json')
    story=read(folder/'story.json')
    cast=check(story)
    lines=job['lines']
    w,h,fps,n=job['format']
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)],timeout=30))
    v,a=info['streams']
    duration=float(v['duration'])
    num,den=map(int,v['avg_frame_rate'].split('/'))
    raw=sp.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),'-vf','scale=64:64:flags=fast_bilinear','-pix_fmt','gray','-f','rawvideo','-'],timeout=300)
    frames=np.frombuffer(raw,np.uint8).reshape(-1,4096)
    # Overlap one frame across batches so no transition escapes the gate.
    if len(frames)<2:
        raise ValueError("insufficient decoded frames")
    delta=np.concatenate([
        np.abs(np.diff(frames[i:i+65].astype(np.int16),axis=0)).mean(axis=1)
        for i in range(0,len(frames)-1,64)
    ])
    pcm=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),'-vn','-ar','24000','-ac','1','-f','f32le','-'],timeout=60),'<f4')
    caption=(folder/'edit.ass').read_text(encoding='utf8')
    cues=[x.split(',',9) for x in caption.splitlines() if x.startswith('Dialogue:')]
    words=' '.join(re.sub(r'\{[^}]*\}','',x[9]).strip() for x in cues)
    corr=[]
    for line in lines:
        i=round(line['start']*24000)
        count=len(line['mouth'])
        env=pcm[i:i+count*480].reshape(-1,480)
        rms=np.sqrt(np.mean(env**2,axis=1))
        corr.append(float(np.corrcoef(rms,line['mouth'])[0,1]) if rms.std()>.0001 and np.std(line['mouth'])>.001 else 0.)
    gates={
        'format':(v['width'],v['height'],num/den,v['codec_name'],a['codec_name'])==(w,h,fps,'h264','aac'),
        'duration':30<=duration<=60.01 and len(frames)==n and abs(len(pcm)/24000-duration)<.1,
        'light':frames.mean(axis=1).min()>12 and all(frames[i:i+64].std(axis=1).min()>6 for i in range(0,len(frames),64)),
        'motion':np.convolve((delta>.23).astype(int),np.ones(fps),'valid').min()>0,
        'voice':.018<np.sqrt(np.mean(pcm**2))<.35 and abs(pcm).max()<1 and max(l['end']-l['stop'] for l in lines)<1.5,
        'mouth':min(corr)>.60,
        'captions':words==' '.join(story['lines']).upper() and all(any(c[1]==stamp(l['start']) for c in cues) and any(c[2]==stamp(l['stop']) for c in cues) for l in lines),
        'cast':cast==job['cast'] and [x['side'] for x in lines]==[2*(i%2)-1 for i in range(len(lines))],
        'hook':lines[0]['stop']<=2.05,
        'script':[l['text'] for l in lines]==story['lines'] and story['place']==job['place']
    }
    scores={
        'animation':int(gates['motion'])*(15+min(10,2*len({l['action'] for l in lines}))),
        'story':int(gates['script'])*(12+min(5,sum('?' in l['text'] for l in lines))),
        'delivery':int(gates['voice'])*(8+min(5,len({l['emotion'] for l in lines}))),
        'identity':10*int(gates['cast']),
        'visual':int(gates['light'])*min(10,6+min(w,h)//270),
        'engagement':int(gates['hook'])*min(9,3+len({l['shot'] for l in lines})),
        'sync':5*int(gates['mouth'] and gates['captions']),
        'originality':5*int(len(set(story['lines']))==len(lines))}
    total=sum(scores.values())
    report=dict(technicalScore=10*sum(bool(v) for v in gates.values()),score=total,proxies=scores,checks={k:bool(b) for k,b in gates.items()},passed=bool(all(gates.values()) and total>=max(85,minimum)),
                frames=n,seconds=duration,minEnvelopeCorrelation=round(min(corr),3),sha256=digest(path),
                limits='Structural proxies only. No semantic, audience, collision or perceptual certification.')
    write(folder/'quality.json',report)
    return report
