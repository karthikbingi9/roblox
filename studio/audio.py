"""Derive edit, facial and caption clocks from the rendered voice samples."""
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
from pathlib import Path
import os
import subprocess as sp
import wave
import numpy as np

RATE=24000
def speak(folder,text,profile,mood):
    voice,pitch=profile[1:3]
    speed,shift={'shock':(1.09,1.09),'angry':(1.04,.95),'doubt':(.94,1.04),'dry':(.91,.96),'happy':(1,1)}[mood]
    pitch*=shift
    (folder/'words.txt').write_text(text,encoding='utf8')
    data=sp.check_output(['ffmpeg','-v','error','-f','lavfi','-i',f'flite=textfile=words.txt:voice={voice}',
        '-af',f'aresample={RATE},asetrate={int(RATE*pitch)},aresample={RATE},atempo={speed/pitch},highpass=f=85',
        '-f','f32le','-'],cwd=folder,timeout=30)
    x=np.frombuffer(data,'<f4')
    voiced=np.flatnonzero(abs(x)>.009)
    if len(voiced)<100: raise ValueError('empty voice')
    x=x[max(0,voiced[0]-720):voiced[-1]+2200]
    x=x.copy()
    x[-240:]*=np.linspace(1,0,min(len(x),240))
    return np.tanh(x*.14/max(.001,np.sqrt(np.mean(x*x))))*.81

def stamp(t):
    cs=round(t*100)
    return f'0:{cs//6000:02}:{cs//100%60:02}.{cs%100:02}'

def captions(folder,board,w,h):
    height=1920 if w<h else 1080
    size=76 if w<h else 64
    head=f"""[Script Info]
ScriptType: v4.00+
PlayResX: {1080 if w<h else 1920}
PlayResY: {height}
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Main,DejaVu Sans,{size},&H00FFFFFF,&H00FFFFFF,&H00201615,&H80000000,-1,0,0,0,100,100,0,0,1,7,4,2,75,75,{int(height*.18)},1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    for a in board:
        groups=[]
        for word in a['text'].split():
            if not groups or len(groups[-1])+len(word)>17: groups.append(word)
            else: groups[-1]+=' '+word
        t=a['start']
        for group in groups:
            end=t+(a['stop']-a['start'])*len(group)/sum(map(len,groups))
            before,_,key=group.upper().rpartition(' ')
            head+=f'Dialogue: 0,{stamp(t)},{stamp(end)},Main,,0,0,0,,'
            head+=r'{\fscx87\fscy87\t(0,90,\fscx100\fscy100)}'+before+(' ' if before else '')+r'{\c&H38DCFF&}'+key+'\n'
            t=end
    (folder/'edit.ass').write_text(head,encoding='utf8')

def tone(track,t,f,length,gain,bend=0):
    i=int(t*RATE)
    out=track[i:i+int(length*RATE)]
    x=np.arange(len(out))/RATE
    out+=gain*np.sin(2*np.pi*(f*x+bend*x*x))*np.exp(-4*x/length)*np.minimum(1,x*120)

def produce(folder,story,cast,w,h,fps,workers=3):
    lines=story['lines']
    def synthesize(pair):
        i,text=pair
        with TemporaryDirectory(dir=folder) as tmp:
            return speak(Path(tmp),text,cast[i%2],moods[i])

    moods=[]
    board=[]
    for i,text in enumerate(lines):
        mood=('dry' if i==len(lines)-1 else 'shock' if '!' in text else 'doubt' if '?' in text else 'angry' if i%5==1 else 'happy')
        moods.append(mood)
    cores=len(os.sched_getaffinity(0)) if hasattr(os,"sched_getaffinity") else os.cpu_count() or 1
    with ThreadPoolExecutor(max_workers=min(workers,cores)) as pool:
        voices=list(pool.map(synthesize,enumerate(lines)))
    for i,(text,mood,speech) in enumerate(zip(lines,moods,voices)):
        shot=['wide','medium','close','shoulder','reaction','medium','zoom'][i%7]
        if i and shot=='medium' and mood=='shock': shot='close'
        if i==len(lines)-1: shot='zoom'
        action=['turn','wave','idle','turn','wave','idle','wave'][i%7]
        if mood=='doubt' and action=='idle': action='turn'
        if shot=='wide' and i: action='walk'
        if mood=='shock' and shot=='wide': action='jump'
        amp=np.pad(speech,(0,480-len(speech)%480)).reshape(-1,480)
        mouth=np.clip(np.sqrt(np.mean(amp**2,axis=1))*5,0,1)
        board.append(dict(text=text,side=2*(i%2)-1,emotion=mood,shot=shot,action=action,mouth=mouth.round(2).tolist()))
    gap=max(.26,(30.4-sum(map(len,voices))/RATE)/len(lines))
    if gap>1: raise ValueError('add dialogue')
    t=.07
    for i,(a,voice) in enumerate(zip(board,voices)):
        end=t+len(voice)/RATE
        a.update(start=t,stop=end,end=end+gap+(.32 if i>=len(lines)-2 else 0))
        t=a['end']
    if t>60: raise ValueError('shorten script')
    frames=int(np.ceil(t*fps))
    audio=np.zeros(round(frames*RATE/fps),dtype=np.float32)
    for i in range(int(t/.375)):
        f=[196,294,392,494,220,330,440,523,175,262,349,440,165,247,330,392][i%16]
        tone(audio,i*.375,f,.37,.022)
        if i%4==0: tone(audio,i*.375,f/2,1.1,.034)
    for a,v in zip(board,voices):
        i=round(a['start']*RATE)
        audio[i:i+len(v)]+=v
        if a['shot']=='zoom': tone(audio,a['start'],165,.48,.14,-145)
        if a['emotion']=='shock': tone(audio,a['stop'],430,.29,.085,970)
        if a['action']=='walk':
            for j in range(4): tone(audio,a['start']+j*(a['end']-a['start'])/4,98,.105,.09,-140)
    tone(audio,board[-1]['stop'],650,.4,.08,230)
    with wave.open(str(folder/'mix.wav'),'wb') as out:
        out.setparams((1,2,RATE,0,'NONE',''))
        out.writeframes((audio*28400/max(1,abs(audio).max())).astype('<i2').tobytes())
    captions(folder,board,w,h)
    return board,frames
