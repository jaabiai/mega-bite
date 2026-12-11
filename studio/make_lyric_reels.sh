#!/bin/bash
# Render the three LYRIC Reels (no footage):  make_reels.sh SONG.mp3 OUTDIR WORKDIR
# Each reel = 4 parallel chunk renders (render_lyric.py) -> concat -> mux with the song's own audio (cut at phrase boundaries, short fades).
set -e
MP3="$1"; OUT="$2"; WORK="$3"; HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$OUT" "$WORK"
: > "$WORK/jobs.txt"
for n in 1 2 3; do
  F=$(python3 "$HERE/render_lyric.py" info $n | python3 -c "import sys,json; print(json.load(sys.stdin)['frames'])")
  Q=$(( (F + 3) / 4 ))
  for k in 0 1 2 3; do
    a=$(( k * Q )); b=$(( (k + 1) * Q )); [ $b -gt $F ] && b=$F
    echo "python3 $HERE/render_lyric.py range $n $a $b $WORK/r${n}_c${k}.mp4" >> "$WORK/jobs.txt"
  done
done
xargs -P4 -I{} bash -c "{}" < "$WORK/jobs.txt" 2>&1 | grep -v "Broken pipe" || true
for n in 1 2 3; do
  eval "$(python3 "$HERE/render_lyric.py" info $n | python3 -c "
import sys,json; d=json.load(sys.stdin)
print(f\"A={d['a']} B={d['b']} FO={d['fo']} TOT={d['total']} FR={d['frames']} SLUG='{d['slug']}'\")")"
  : > "$WORK/cat$n.txt"; for k in 0 1 2 3; do echo "file 'r${n}_c${k}.mp4'" >> "$WORK/cat$n.txt"; done
  ffmpeg -y -v error -f concat -safe 0 -i "$WORK/cat$n.txt" -c copy "$WORK/r${n}_video.mp4"
  DUR=$(python3 -c "print($B-$A)"); FST=$(python3 -c "print($DUR-$FO)"); T=$(python3 -c "print($FR/24)")
  ffmpeg -y -v error -i "$WORK/r${n}_video.mp4" -i "$MP3" -filter_complex \
    "[1:a]atrim=start=$A:end=$B,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.04,afade=t=out:st=$FST:d=$FO,apad=whole_dur=$T[a]" \
    -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 256k -ar 48000 -ac 2 -t $T -movflags +faststart "$OUT/$SLUG.mp4"
  echo "done $SLUG"
done
