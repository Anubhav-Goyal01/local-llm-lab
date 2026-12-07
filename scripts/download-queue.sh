#!/bin/zsh
# downloads one at a time, logs each, snapshots RAM/SSD after each
run=runs/2026-12-07-qwen4-vs-qwen38-27b
hf=.venv/bin/hf
log=$run/system/downloads.log
step() { name=$1; echo "$(date +%H:%M:%S) start $name" >> $log; shift; "$@" > /dev/null 2>&1 && r=ok || r=FAIL; echo "$(date '+%H:%M:%S') $r" >> $log; scripts/snapshot.sh "after-$name-$r" $run/system > /dev/null; }
step unsloth-qwen4-UD-Q4_K_XL   $hf download unsloth/Qwen4-35B-A3B-GGUF --include "UD-Q4_K_XL/*"
step unsloth-qwen38-27b-UD-Q4_K_XL $hf download unsloth/Qwen3.8-27B-GGUF Qwen3.8-27B-UD-Q4_K_XL.gguf
step mlx-qwen4-4bit-text        $hf download mlx-community/Qwen4-35B-A3B-4bit-text
step mlx-qwen38-27b-4bit        $hf download mlx-community/Qwen3.8-27B-4bit
step unsloth-qwen4-MTP          $hf download unsloth/Qwen4-35B-A3B-GGUF --include "MTP/*"
step unsloth-qwen4-UD-IQ4_XS    $hf download unsloth/Qwen4-35B-A3B-GGUF --include "UD-IQ4_XS/*"
step ollama-qwen4-q4_K_M        ollama pull qwen4:35b-a3b-q4_K_M
step bartowski-qwen4-IQ4_XS     $hf download bartowski/Qwen4-35B-A3B-GGUF Qwen4-35B-A3B-IQ4_XS.gguf
step unsloth-qwen4-UD-Q6_K      $hf download unsloth/Qwen4-35B-A3B-GGUF --include "UD-Q6_K/*"
echo "$(date '+%H:%M:%S') queue done" >> $log
