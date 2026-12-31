set -e
S=/tmp/claude-0/s/859119705592/scratchpad
export PREVIEW=1 STORY=ep2b/story.py LINES=lines2.json VOICE=voice2 EPISODE=2 WORK=$S/ep2b/work
cd $S/flat/ep2 && ../../v/bin/python ep2d.py ${1:-all} 2>&1 | grep -v "word not" | tail -2
[ "$1" = stills ] && exit 0
cd $S && FRAMES=$WORK/frames OUT=$WORK/full.mp4 v/bin/python ep1/post.py 2>&1 | tail -2
cd $WORK && ffmpeg -v error -y -i full.mp4 -c:v libx264 -preset slow -b:v 500k -maxrate 1200k -bufsize 2400k -pix_fmt yuv420p -af volume=-1.5dB -c:a aac -b:a 96k -movflags +faststart 2-17-ep2-preview.mp4
ffmpeg -v error -y -i 2-17-ep2-preview.mp4 -vf "fps=1/10,scale=320:180,tile=6x10" -frames:v 1 -q:v 3 vsheet.jpg
ls -l 2-17-ep2-preview.mp4
