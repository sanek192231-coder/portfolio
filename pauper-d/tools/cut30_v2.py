# 30 s best-of edit of the Pauper D clip, frame-exact, cuts on 7.5 s lyric cycles
import subprocess, sys
SRC='/tmp/claude-0/s/921603813878/scratchpad/clip/src.mp4'
pre = int(sys.argv[1]) if len(sys.argv)>1 else 916   # audio start frame (916=30.533s squeak; 896=29.867 full break)
out = sys.argv[2] if len(sys.argv)>2 else 'cut30.mp4'
FPS=30
# (audio_in_frame, n_frames, video_clamp_min)
segs=[(pre, 989-pre, 930),      # DJ scratch -> stands "FAITHFUL"
      (89, 174, 0),             # song title card -> drop -> fans walking to stadium (NINERS / ALL THE FAITHFUL / SUPPORT)  (-30s)
      (1163, 289, 0),           # Golden Gate KEEP ON GO STRONG -> FAITHFUL plate -> Bay Bridge + blimp                     (+30s)
      ]
used=sum(n for _,n,_ in segs); segs.append((552, 900-used, 0))  # fans at KEEP ON GO RISE sign -> Pauper D close-up -> players / touchdown (-30s)
fc=[]; 
for i,(a,n,vmin) in enumerate(segs):
    v0=max(a,vmin); hold=v0-a
    fc.append(f"[0:v]trim=start_frame={v0}:end_frame={a+n},setpts=PTS-STARTPTS"+(f",tpad=start={hold}:start_mode=clone" if hold else "")+f"[v{i}]")
    fc.append(f"[0:a]atrim=start={a/FPS}:end={(a+n)/FPS},asetpts=PTS-STARTPTS,afade=t=in:d=0.006,afade=t=out:st={n/FPS-0.006}:d=0.006[a{i}]")
k=len(segs)
fc.append(''.join(f'[v{i}][a{i}]' for i in range(k))+f"concat=n={k}:v=1:a=1[cv][ca]")
fc.append("[ca]afade=t=in:d=0.03,afade=t=out:st=28.8:d=1.2[ao]")
fc.append("[1:v]format=rgba,fade=t=in:st=27.0:d=0.35:alpha=1[ec];[cv][ec]overlay=enable='gte(t,27.0)'[vo]")
cmd=['ffmpeg','-v','error','-y','-i',SRC,'-loop','1','-t','30','-i','/tmp/claude-0/s/921603813878/scratchpad/edit/endcard_169.png',
     '-filter_complex',';'.join(fc),'-map','[vo]','-map','[ao]','-r','30','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p',
     '-c:a','aac','-b:a','192k','-t','30',out]
print(segs); subprocess.run(cmd,check=True)
