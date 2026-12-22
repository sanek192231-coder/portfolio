#!/bin/bash
# render all ten variants (450 frames each, 4 workers) and mux them with the teaser audio
S=/tmp/claude-0/s/921603813878/scratchpad; cd $S; source tools/mux.sh; mkdir -p v10out
NM=(x timessquare blimp shopwindow concert projection arcade boombox truck busstop handheld)
for k in 1 2 3 4 5 6 7 8 9 10; do
  rm -rf v10f/$k; mkdir -p v10f/$k
  for w in 0 1 2 3; do fr=$(python3 -c "print(','.join(str(i) for i in range($w,450,4)))"); LIP=own models/venv26/bin/python -I tools/v10.py $k v10f/$k $fr > v10f/log$k.$w 2>&1 & done; wait
  mux v10f/$k v10out/pauper-d_15s_916_draft_$(printf %02d $k)_${NM[$k]}.mp4 && echo "done $k $(ls v10f/$k | wc -l)"
done
