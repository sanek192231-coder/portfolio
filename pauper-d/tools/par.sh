#!/bin/bash
# par.sh <script> <outdir> <nproc>  — render all 450 frames in parallel chunks
S=/tmp/claude-0/s/921603813878/scratchpad; cd $S; rm -rf $2; mkdir -p $2; n=$3
for k in $(seq 0 $((n-1))); do
  fr=$(python3 -c "print(','.join(str(i) for i in range($k,450,$n)))")
  models/venv26/bin/python tools/$1 $2 $fr > $2.log$k 2>&1 &
done
wait; ls $2 | wc -l
