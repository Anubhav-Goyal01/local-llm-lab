#!/bin/zsh
# Detached overnight start: waits for any task already running, keeps the Mac awake,
# runs night.sh and autosave. usage: nohup scripts/start-night.sh &
LAB=${0:A:h:h}; cd $LAB
while pgrep -f "scripts/run-task.sh" > /dev/null; do sleep 20; done
# runs cut off by a shutdown or sleep have no check.json: remove them so they run again
for d in runs/*/tier3/*/*/r[0-9]; do [[ -f $d/check.json ]] || rm -rf $d; done
pgrep -f "scripts/autosave.sh" > /dev/null || { nohup scripts/autosave.sh > /dev/null 2>&1 & }
caffeinate -dims scripts/night.sh
git add runs scripts && git commit -qm "night run finished" && git push -q
