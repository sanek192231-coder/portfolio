# frame-exact cut of the Pauper D clip; segs jump by multiples of 7.5 s so beat + lyrics stay continuous
import subprocess, sys, json
SRC='/tmp/claude-0/s/921603813878/scratchpad/clip/src.mp4'; FPS=30
segs=json.loads(sys.argv[1]); total=int(sys.argv[2]); out=sys.argv[3]
used=sum(n for _,n,_ in segs[:-1]); segs[-1][1]=total-used
fc=[]
for i,(a,n,vmin) in enumerate(segs):
    v0=max(a,vmin); hold=v0-a
    fc.append(f"[0:v]trim=start_frame={v0}:end_frame={a+n},setpts=PTS-STARTPTS"+(f",tpad=start={hold}:start_mode=clone" if hold else "")+f"[v{i}]")
    fc.append(f"[0:a]atrim=start={a/FPS}:end={(a+n)/FPS},asetpts=PTS-STARTPTS,afade=t=in:d=0.006,afade=t=out:st={n/FPS-0.006}:d=0.006[a{i}]")
k=len(segs); T=total/FPS
fc.append(''.join(f'[v{i}][a{i}]' for i in range(k))+f"concat=n={k}:v=1:a=1[cv][ca]")
fc.append(f"[ca]afade=t=in:d=0.03,afade=t=out:st={T-0.5}:d=0.5[ao]")
subprocess.run(['ffmpeg','-v','error','-y','-i',SRC,'-filter_complex',';'.join(fc),'-map','[cv]','-map','[ao]','-r','30','-c:v','libx264','-crf','10','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',str(T),out],check=True)
print(segs)
