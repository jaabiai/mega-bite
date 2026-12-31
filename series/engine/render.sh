set -e
S=/tmp/claude-0/s/859119705592/scratchpad
cd $S/flat/ep2 && rm -rf frames && ../../v/bin/python ep2d.py all 2>&1 | grep -v "word not" | tail -2
cd $S && FRAMES=$S/flat/ep2/frames OUT=$S/flat/ep2/full.mp4 v/bin/python ep1/post.py 2>&1 | tail -2
cd $S/flat/ep2 && ffmpeg -v error -y -i full.mp4 -c:v libx264 -preset slow -b:v 500k -maxrate 1200k -bufsize 2400k -pix_fmt yuv420p -af volume=-1.5dB -c:a aac -b:a 96k -movflags +faststart 2-17-ep1-v3.mp4 && ls -l 2-17-ep1-v3.mp4
