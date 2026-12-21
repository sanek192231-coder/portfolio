#!/bin/bash
# render 900 frames in 4 parallel chunks, then mux with V2 audio
cd /tmp/claude-0/s/921603813878/scratchpad
rm -rf out916; mkdir -p out916
for k in 0 1 2 3; do
  python3 -c "print(','.join(str(i) for i in range($k,900,4)))" > /tmp/claude-0/s/921603813878/scratchpad/fl$k.txt
  python3 tools/compose916.py v2f out916 $(cat fl$k.txt) > rend$k.log 2>&1 &
done
wait
ls out916 | wc -l
ffmpeg -y -loglevel error -framerate 30 -i out916/%04d.jpg -i edit/v2_raw.mp4 -map 0:v -map 1:a \
  -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -profile:v high -movflags +faststart \
  -c:a aac -b:a 256k -shortest edit/pauper-d_30s_916_v2warm.mp4
ffprobe -v error -show_entries format=duration:stream=width,height,codec_name -of compact edit/pauper-d_30s_916_v2warm.mp4
