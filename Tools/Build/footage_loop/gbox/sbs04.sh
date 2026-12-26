#!/bin/bash
# sbs04.sh OUT T0_A LEFT_A : BEFORE (left) | AFTER (right) Scarab films after the squad left, 3x game speed, 60 s, labels from the logs
FF=$(python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())")
C=D:/FootageLoop/clips-fix04; OUT=$1; S=${SCRATCH:-/tmp}
mkdir -p $S
python gen_ass.py $S/fz04.ass 3 D:/FootageLoop/trailer-fix04/director-before.log 275.9 275.5 "Scarab Reef  BEFORE (4a270de, old rules)" \
  D:/FootageLoop/trailer-fix04/director-after.log $2 $3 "Scarab Reef  AFTER (780d9d5, one Frenzy rule)"
cp $S/fz04.ass ./fz04.ass
"$FF" -v error -y -i $C/fz04-b-scarab.mp4 -i $C/fz04-a-scarab.mp4 -filter_complex \
 "[0:v]setpts=PTS/1.5,scale=960:540,setsar=1[l];[1:v]setpts=PTS/1.5,scale=960:540,setsar=1[r];[l][r]hstack=inputs=2,ass=fz04.ass[v]" \
 -map "[v]" -an -t 60 -r 30 -c:v libx264 -preset slow -crf 24 -maxrate 2.4M -bufsize 5M -pix_fmt yuv420p -movflags +faststart "$OUT"
echo "out $OUT $(stat -c %s "$OUT") bytes"
