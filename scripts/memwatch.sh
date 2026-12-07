#!/bin/zsh
# usage: scripts/memwatch.sh OUTFILE   (samples every 2s until killed)
# columns: epoch, used GB (active+wired+compressed), swap used MB
page=$(sysctl -n hw.pagesize)
while true; do
  vm_stat | awk -v ps=$page -v t=$(date +%s) '
    /Pages active/ {a=$3} /Pages wired down/ {w=$4} /occupied by compressor/ {c=$5}
    END {gsub(/\./,"",a); gsub(/\./,"",w); gsub(/\./,"",c); printf "%s,%.2f,", t, (a+w+c)*ps/1e9}' >> $1
  sysctl -n vm.swapusage | awk '{gsub(/M/,"",$6); print $6}' >> $1
  sleep 2
done
