#!/bin/bash
# run.sh NAME.. : send scripts-e020/NAME.txt to the director, wait for its end marker, log, encode in background
cd /c/Claude/footage-loop/scripts-e020; L=/d/FootageLoop/trailer-e020/director.log; IN=/d/FootageLoop/trailer-e020/inbox
for n in "$@"; do
  now=$(date +%H%M); if [ $now -ge 0620 ]; then echo "SKIP $n: too late"; continue; fi
  k0=$(grep -c "=== end $n.txt" $L); cp $n.txt $IN/$n.txt; t0=$(date +%s)
  for i in $(seq 1 400); do k=$(grep -c "=== end $n.txt" $L); [ $k -gt $k0 ] && break; sleep 3; done
  sed -n "/=== script $n.txt/,/=== end $n.txt/p" $L | grep -v "/[0-9][0-9]0 \|volume" > log-$n.txt
  echo "== $n $(( $(date +%s)-t0 ))s"; grep -hE "recorded|FAILED|unknown|estatus|escort|waitescort|subject" log-$n.txt | cut -c1-260
  for r in $(grep -oE "record [a-z0-9-]+" $n.txt | awk '{print $2}'); do
    [ -d /d/FootageLoop/trailer-e020/raw/$r ] && ( ./enc20.sh $r >> enc.log 2>&1 ) &
  done
done
wait
