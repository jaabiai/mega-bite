#!/usr/bin/env bash
# Final assembly: channel intro (user's 8 s HLG 4K clip) + main film chunks + audio.
# usage: assemble.sh INTRO_SRC.mp4 INTRO_FRAMES_DIR SONG.mp3 CHUNK_DIR OUT.mp4
#   INTRO_SRC.mp4     the supplied intro (only its sound track is used)
#   INTRO_FRAMES_DIR  its tonemapped 1080p/24 RGB frames after intro_fix/fix_intro.py (f_001.png ...)
set -euo pipefail
INTRO=$1; FR=$2; SONG=$3; CH=$4; OUT=$5; T=$(mktemp -d)
# 1) intro: cleaned frames (typo fixed, corner mark removed), 0.7 s fade to black; same x264 settings as render.py
ffmpeg -v error -y -framerate 24 -i "$FR/f_%03d.png" -vf "scale=in_range=pc:out_range=tv:in_color_matrix=bt709:out_color_matrix=bt709:flags=lanczos,format=yuv420p,fade=t=out:st=7.3:d=0.7:color=black" -r 24 \
  -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -profile:v high -g 48 -bf 2 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 "$T/intro_v.mp4"
ffmpeg -v error -y -i "$INTRO" -vn -af "afade=t=out:st=7.25:d=0.75" -ar 48000 -ac 2 "$T/intro_a.wav"
# 2) video = intro + chunks (stream copy)
{ echo "file '$T/intro_v.mp4'"; for i in 0 1 2 3; do echo "file '$(realpath "$CH")/c$i.mp4'"; done; } > "$T/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$T/list.txt" -c copy "$T/video.mp4"
# 3) audio = intro's own sound (8 s) + the song itself, nothing else
ffmpeg -v error -y -i "$T/intro_a.wav" -i "$SONG" -filter_complex \
 "[0:a]atrim=0:8.0,asetpts=PTS-STARTPTS,aresample=48000[a0];[1:a]aresample=48000,apad=whole_dur=369.5,atrim=0:369.5,asetpts=PTS-STARTPTS[a1];[a0][a1]concat=n=2:v=0:a=1[a]" \
 -map "[a]" -c:a aac -b:a 320k -ar 48000 -ac 2 "$T/audio.m4a"
ffmpeg -v error -y -i "$T/video.mp4" -i "$T/audio.m4a" -map 0:v:0 -map 1:a:0 -c copy -movflags +faststart "$OUT"
rm -rf "$T"
