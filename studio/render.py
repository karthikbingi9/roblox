import subprocess as sp
import json,sys,os
from pathlib import Path
from . import scene,gl

def render(folder):
    job=json.loads((folder/'board.json').read_text())
    w,h,fps,frames=job['format']
    print(gl.start(w,h,job['device']),flush=True)
    profile=job.get('profile','balanced')
    threads={'low':1,'performance':min(os.cpu_count() or 1,8)}.get(profile,4)
    preset,crf=('medium','15') if profile=='quality' else ('veryfast','17')
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-i','mix.wav',
         '-vf','vflip,eq=saturation=1.07:gamma=1.04,ass=edit.ass,format=yuv420p','-c:v','libx264','-threads',str(threads),'-preset',preset,'-crf',crf,
         '-af','loudnorm=I=-16:TP=-1.5:LRA=9','-ar','48000','-c:a','aac','-b:a','160k','-movflags','+faststart','encoding.mp4']
    with sp.Popen(cmd,cwd=folder,stdin=sp.PIPE) as proc:
        for i in range(frames):
            proc.stdin.write(scene.frame(job['lines'],job['cast'],job['place'],i/fps,w,h,stream=True))
        proc.stdin.close()
        if proc.wait(): raise RuntimeError('encode failed')
    (folder/'encoding.mp4').replace(folder/'draft.mp4')

if __name__=='__main__':
    render(Path(sys.argv[1]))
