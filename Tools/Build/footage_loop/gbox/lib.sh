#!/bin/bash
# lib.sh : run the library takes in order.txt; 10 min cap each; no take starts after 06:36 ET; encode + share in background
cd /c/Claude/footage-loop/scripts-latest
L=/c/Claude/footage-loop/trailer-latest/director.log; IN=/c/Claude/footage-loop/trailer-latest/inbox
for n in $(tr -d '\r' < order.txt); do
  [ -n "$ONLY" ] && ! echo " $ONLY " | grep -q " $n " && continue
  now=$(date +%H%M); if [ $now -ge 0636 ]; then echo "SKIP $n: too late ($now)"; continue; fi
  t0=$(date +%s); cp $n.txt $IN/$n.txt
  ok=0; for i in $(seq 1 120); do grep -q "=== end $n" $L && { ok=1; break; }; sleep 5; done
  sed -n "/=== script $n.txt/,/=== end $n.txt/p" $L | grep -v "/720\|/900" > log-$n.txt
  fr=$(ls ../trailer-latest/raw/$n 2>/dev/null | wc -l)
  echo "take $n: end=$ok $(( $(date +%s)-t0 ))s frames=$fr errors=$(grep -ci 'error\|unknown\|fail\|exception\|not found\|no such' log-$n.txt)"
  [ $ok = 0 ] && { echo "TIMEOUT $n"; break; }
  [ $fr -gt 0 ] && ( ./enc.sh $n >> enc.log 2>&1 && ./share8.sh $n >> enc.log 2>&1; echo "encoded $n" >> enc.log ) &
done
wait; echo LIBDONE $(date +%H:%M)
