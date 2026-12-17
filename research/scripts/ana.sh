#!/bin/bash
# 영상별: 컷 감지, 1fps 컨택트 시트, 처음/끝 프레임, 오디오 16k mono wav
cd "$(dirname "$0")"
export PATH=/opt/homebrew/bin:$PATH
mkdir -p ana
for f in vids/*.mp4; do
  id=$(basename "$f" .mp4)
  mkdir -p ana/$id
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
  # 컷 감지
  ffmpeg -v error -i "$f" -vf "scale=270:480,select='gt(scene,0.30)',metadata=print:file=ana/$id/cuts.txt" -an -f null - 2>/dev/null
  # 1초 간격 시트 (6열)
  ffmpeg -v error -y -i "$f" -vf "fps=1,scale=216:384,drawtext=text='%{pts\:hms}':x=4:y=4:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=6x5" -frames:v 1 ana/$id/sheet1fps.jpg
  # 0~3초 4fps (훅)
  ffmpeg -v error -y -t 3 -i "$f" -vf "fps=4,scale=270:480,tile=6x2" -frames:v 1 ana/$id/hook.jpg
  # 처음/끝 프레임
  ffmpeg -v error -y -ss 0.3 -i "$f" -frames:v 1 -vf scale=540:960 ana/$id/first.jpg
  ffmpeg -v error -y -sseof -0.4 -i "$f" -frames:v 1 -vf scale=540:960 ana/$id/last.jpg
  ffmpeg -v error -y -i "$f" -vn -ac 1 -ar 22050 ana/$id/audio.wav
  echo "$id $dur cuts=$(grep -c pts_time ana/$id/cuts.txt)"
done
