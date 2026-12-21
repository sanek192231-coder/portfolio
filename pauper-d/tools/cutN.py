# frame-exact cut of the Pauper D clip; segs jump by multiples of 7.5 s so beat + lyrics stay continuous
import subprocess, sys, json
SRC='/tmp/claude-0/s/921603813878/scratchpad/clip/src.mp4'; FPS=30
segs=json.loads(sys.argv[1]); total=int(sys.argv[2]); out=sys.argv[3]
FADE=float(sys.argv[4]) if len(sys.argv)>4 else None
CURVE=sys.argv[5] if len(sys.argv)>5 else "qsin"
used=sum(sg[1] for sg in segs[:-1]); segs[-1][1]=total-used
fc=[]
for i,sg in enumerate(segs):
    a,n,vmin=sg[:3]; aa=sg[3] if len(sg)>3 else a  # optional 4th: audio source frame
    v0=max(a,vmin); hold=v0-a
    fc.append(f"[0:v]trim=start_frame={v0}:end_frame={a+n},setpts=PTS-STARTPTS"+(f",tpad=start={hold}:start_mode=clone" if hold else "")+f"[v{i}]")
    fc.append(f"[0:a]atrim=start={aa/FPS}:end={(aa+n)/FPS},asetpts=PTS-STARTPTS,afade=t=in:d=0.006,afade=t=out:st={n/FPS-0.006}:d=0.006[a{i}]")
k=len(segs); T=total/FPS
fc.append(''.join(f'[v{i}][a{i}]' for i in range(k))+f"concat=n={k}:v=1:a=1[cv][ca]")
fs=FADE if FADE is not None else T-0.5
fc.append(f"[ca]afade=t=in:d=0.03,afade=t=out:st={fs}:d={T-fs}:curve={CURVE}[ao]")
subprocess.run(['ffmpeg','-v','error','-y','-i',SRC,'-filter_complex',';'.join(fc),'-map','[cv]','-map','[ao]','-r','30','-c:v','libx264','-crf','10','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',str(T),out],check=True)
print(segs)
