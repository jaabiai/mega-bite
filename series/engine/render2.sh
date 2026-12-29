# Render every shot whose voice exists; safe to rerun (finished frames are skipped).
cd /tmp/claude-0/s/859119705592/scratchpad
export PREVIEW=1
for h in 0 1; do v/bin/python ep1/film_soft.py $h 1000000 2 > s$h.log 2>&1 & done
wait
ls ep1/frames | grep -c '\.jpg$'
grep -A8 -m1 Traceback s0.log s1.log | head
