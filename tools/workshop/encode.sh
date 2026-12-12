#!/bin/bash
# encode.sh name  (reads trim from fix json)
n=$1; read t0 t1 < <(python3 -c "import json;d=json.load(open('/home/claude/work/${n}_fix.json'));print(*d['trim'])")
mkdir -p /home/claude/work/out
ffmpeg -v error -y -ss $t0 -to $t1 -i /home/claude/work/raw/$n.mp4 -vf "setpts=PTS-STARTPTS,subtitles=/home/claude/work/$n.ass:fontsdir=/root/.fonts" -af "asetpts=PTS-STARTPTS" -c:v libx264 -preset veryfast -crf 21 -maxrate 2600k -bufsize 5200k -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart /home/claude/work/out/$n.mp4 && echo "$n encoded $(stat -c%s /home/claude/work/out/$n.mp4)" 
