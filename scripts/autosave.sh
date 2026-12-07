#!/bin/zsh
# Commit and push anything new under runs/ every 5 minutes.
# usage: scripts/autosave.sh   (stop with kill)
cd ${0:A:h:h}
while true; do
  if [[ -n $(git status --porcelain runs scripts) ]]; then
    git add runs scripts
    git commit -qm "autosave $(date '+%Y-%m-%d %H:%M')" && git push -q
  fi
  sleep 300
done
