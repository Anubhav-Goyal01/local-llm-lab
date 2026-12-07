#!/bin/zsh
# usage: scripts/snapshot.sh <label> <outdir>
label=$1; out=$2
f="$out/$(date +%Y%m%d-%H%M%S)-$label.txt"
{
  echo "# $label  $(date '+%Y-%m-%d %H:%M:%S')"
  echo "\n## disk"; df -h / /System/Volumes/Data | tail -n +1
  echo "\n## memory"; memory_pressure | grep -E "System-wide memory free percentage|Pages (free|active|inactive|wired|occupied by compressor)"
  echo "\n## swap"; sysctl -n vm.swapusage
  echo "\n## gpu wired limit"; sysctl -n iogpu.wired_limit_mb
  echo "\n## model dirs"; du -sh ~/.ollama/models ~/.lmstudio/models ~/.cache/huggingface ~/.cache/llama.cpp ~/.omlx 2>/dev/null
  echo "\n## brew"; brew list --versions ollama llama.cpp uv 2>/dev/null
  echo "\n## casks"; brew list --cask --versions 2>/dev/null | grep -iE "lm-studio|ollama|omlx|unsloth" 
} > "$f"
echo "$f"
