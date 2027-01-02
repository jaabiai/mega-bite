# make everything, batch by batch; safe to start again at any time
cd /tmp/claude-0/s/859119705592/scratchpad/full
export HF_HUB_DISABLE_XET=1
for B in "2 3" "4 5 6" "7 8" "9 10 11 12" "13 14" "15 16" "17 18"; do
  tag=$(echo $B | tr ' ' '-')
  [ -f out/batch_$tag.mp4 ] && continue
  ../qv/bin/python voices.py $B >> voices.log 2>&1 || { echo FAIL voices $B; exit 1; }
  ../v/bin/python pics.py $B >> pics.log 2>&1 || { echo FAIL pics $B; exit 1; }
  ../v/bin/python kf.py $B >> kf.log 2>&1 || { echo FAIL kf $B; exit 1; }
  ../v/bin/python render.py $B >> render.log 2>&1 || { echo FAIL render $B; exit 1; }
  echo READY out/batch_$tag.mp4; exit 0     # stop so the batch can be checked; next run continues
done
echo ALL DONE
