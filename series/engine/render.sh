cd /tmp/claude-0/s/859119705592/scratchpad
unset PREVIEW
for h in 0 1; do v/bin/python ep1/film.py $h 100000 2 > r$h.log 2>&1 & done
wait
ls ep1/frames/*.jpg | wc -l
grep -A8 -m1 Traceback r0.log r1.log | head
