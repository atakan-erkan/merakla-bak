#!/bin/sh
# v3 son adım: görüntü (frames.mp4) + seslendirme (vo.wav) + müzik/efekt (bed.wav) → video_v3.mp4
# Kullanım: sh sablon/v3/mix.sh episodes/<NNN-konu>/v3
set -e
cd "$1"
ffmpeg -y -loglevel error -i frames.mp4 -i vo.wav -i bed.wav \
  -filter_complex "[1:a]aresample=44100,volume=1.6[vo];[2:a]volume=1.0[bed];[vo][bed]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 160k -shortest video_v3.mp4
echo "ok $(ffprobe -v error -show_entries format=duration -of csv=p=0 video_v3.mp4) sn"
