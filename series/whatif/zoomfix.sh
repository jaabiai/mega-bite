#!/bin/sh
# Replace animated clips that came out distorted with a slow zoom on the still picture.
# Run from the folder holding sc/ (pictures) and mv/ (clips): sh zoomfix.sh 021 031 ...
mkdir -p mv_bad
for i in "$@"; do
  [ -f mv/$i.mp4 ] && mv mv/$i.mp4 mv_bad/
  ffmpeg -v error -y -i sc/$i.png -vf "scale=2816:1664,zoompan=z='1+0.0011*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=73:s=704x416:fps=24" -frames:v 73 -c:v libx264 -crf 18 -pix_fmt yuv420p mv/$i.mp4
done
# used for video 1: 021 031 042 044 047 096 101 112 119
