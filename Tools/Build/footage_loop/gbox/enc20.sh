#!/bin/bash
# enc19.sh NAME : raw frames + cut game audio -> clips-e020/NAME.mp4 (1280x720 60fps crf 19, AAC 192k) + NAME.sheet.jpg
FF=$(python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())")
n=$1; R=D:/FootageLoop/trailer-e020/raw/$n; C=D:/FootageLoop/clips-e020; S=C:/Claude/footage-loop/scripts-e020
cnt=$(ls $R/f*.png | wc -l); step=$(( cnt/16 > 0 ? cnt/16 : 1 ))
python $S/aud.py $n || echo "NOAUDIO $n"
if [ -f $R/audio.wav ]; then AIN=(-i "$R/audio.wav"); AOPT=(-map 0:v -map 1:a -af "loudnorm=I=-16:TP=-1.5" -c:a aac -b:a 192k -ar 48000); else AIN=(); AOPT=(); fi
"$FF" -v error -y -framerate 60 -i "$R/f%05d.png" "${AIN[@]}" -vf "scale=1280:720:flags=lanczos" -r 60 -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p "${AOPT[@]}" -movflags +faststart "$C/$n.mp4" || exit 1
"$FF" -v error -y -framerate 60 -i "$R/f%05d.png" -vf "select='not(mod(n\,$step))',scale=480:270,tile=4x4" -frames:v 1 -q:v 3 "$C/$n.sheet.jpg"
"$FF" -hide_banner -i "$C/$n.mp4" -af volumedetect -vn -f null - 2>&1 | grep -E "mean_volume|max_volume" | tr '\n' ' ' | sed "s/^/vol $n: /"; echo
echo "enc $n $(stat -c %s $C/$n.mp4) bytes, $cnt frames"
