#!/bin/bash
# usage: render_r.sh cfg.json outdir audio.mp4 out.mp4
cd /tmp/claude-0/s/921603813878/scratchpad
CFG=$1; OUT=$2; AUD=$3; MP4=$4
NF=$(python3 -c "import json;print(json.load(open('$CFG'))['n'])")
rm -rf $OUT; mkdir -p $OUT
for k in 0 1 2 3; do
  python3 tools/compose_r.py $CFG $OUT $(python3 -c "print(','.join(str(i) for i in range($k,$NF,4)))") > $OUT.$k.log 2>&1 &
done
wait
ls $OUT | wc -l
ffmpeg -y -loglevel error -framerate 30 -i $OUT/%04d.jpg -i $AUD -map 0:v -map 1:a \
  -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -profile:v high -movflags +faststart \
  -c:a aac -b:a 256k -shortest $MP4
ffprobe -v error -show_entries format=duration:stream=width,height -of compact $MP4
