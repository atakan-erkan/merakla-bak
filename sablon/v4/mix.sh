#!/bin/sh
# part0+part1 + ses + müzik → video_v4.mp4
set -e; cd "$(dirname "$0")"; printf "file part0.mp4\nfile part1.mp4\n" > list.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -i vo.wav -i bed.wav -filter_complex "[1:a]highpass=f=70,acompressor=threshold=-18dB:ratio=2.5:attack=8:release=120,volume=1.7,apad[v];[2:a]volume=1.0[b];[v][b]amix=inputs=2:duration=shortest:normalize=0,loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart video_v4.mp4
