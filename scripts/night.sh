#!/bin/zsh
# The whole overnight run. Safe to stop and start again: finished runs are skipped.
# usage: scripts/night.sh            stop cleanly: touch STOP (checked between runs)
set -u
export PATH=/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:$PATH
LAB=${0:A:h:h}; cd $LAB
. scripts/servers.sh
R=$LAB/runs/2026-12-07-qwen4-vs-qwen38-27b
LOG=$R/night.log
TASKS=(t1-symptom t2-since t3-ci t4-refactor t5-tests t6-rounding t7-format t8-speed)
OLLAMA=http://localhost:11434 LLAMA=http://localhost:$LLAMA_PORT OMLX=http://localhost:$OMLX_PORT
mkdir -p $R/tier1 $R/tier2 $R/tier3 $R/servers

say() { echo "$(date '+%H:%M:%S') $*" | tee -a $LOG; }
check_stop() { [[ -f $LAB/STOP ]] && { say "STOP file found, exiting"; stop_all_but_ollama; exit 0; } }
snap() { scripts/snapshot.sh $1 $R/system > /dev/null; }

task() {  # task SETUP MODEL BASE TASK RUN
  check_stop
  [[ -f $R/tier3/$1/$4/$5/check.json ]] && return
  ensure_ollama
  say "tier3 $1 $4 $5"
  scripts/run-task.sh $1 $2 $3 $4 $5 $R/tier3 > /dev/null 2>&1
  say "  $(python3 -c "import json;d=json.load(open('$R/tier3/$1/$4/$5/check.json'));print('PASS' if d['pass'] else 'FAIL', [k for k,v in d['checks'].items() if not v])" 2>/dev/null || echo 'no check result')"
}

all_tasks() {  # all_tasks SETUP MODEL BASE RUN
  for t in $TASKS; do task $1 $2 $3 $t $4; done
}

bench() {  # bench DIR LABEL BASE MODEL [EXTRA_JSON]
  check_stop
  [[ -f $1/$2.json ]] && return
  say "bench $2"
  scripts/memwatch.sh $1/$2.mem.csv & local mw=$!
  local extra='{}'; (( $# >= 5 )) && extra=$5
  python3 scripts/bench.py $2 $3 $4 $1 --extra "$extra" >> $LOG 2>&1
  kill $mw 2>/dev/null
}

load_fail() { say "  FAILED to load: $1"; echo "{\"label\":\"$1\",\"ok\":false,\"error\":\"server did not come up in ${LOAD_TIMEOUT}s\"}" > $2/$1.json; }

Q4_XL=$(gguf unsloth--Qwen4-35B-A3B-GGUF 'UD-Q4_K_XL/*00001-of-*.gguf')
Q4_IQ4=$(gguf unsloth--Qwen4-35B-A3B-GGUF 'UD-IQ4_XS/*00001-of-*.gguf')
Q4_Q6=$(gguf unsloth--Qwen4-35B-A3B-GGUF 'UD-Q6_K/*00001-of-*.gguf')
Q4_MTP=$(gguf unsloth--Qwen4-35B-A3B-GGUF 'MTP/*.gguf')
Q4_BART=$(gguf bartowski--Qwen4-35B-A3B-GGUF '*IQ4_XS.gguf')
B27_XL=$(gguf unsloth--Qwen3.8-27B-GGUF '*UD-Q4_K_XL.gguf')

say "night run start"; snap night-start

# 1. head to head, Ollama defaults, 8 tasks x 3 runs each
for r in r1 r2 r3; do all_tasks ollama-default qwen4 $OLLAMA $r; done
snap after-h2h-qwen4
all_tasks ollama-default-27b qwen3.8:27b $OLLAMA r1
snap after-h2h-27b-r1

# 2. tier 1 speed, every app and copy
T1=$R/tier1
for m in qwen4 qwen4:35b-a3b-q4_K_M qwen3.8:27b; do
  ollama_load $m; bench $T1 ollama-${m//[:.]/-} $OLLAMA $m
done
ollama_unload_all
for pair in "llama-qwen4-UD-Q4_K_XL $Q4_XL" "llama-qwen4-UD-IQ4_XS $Q4_IQ4" "llama-qwen4-bartowski-IQ4_XS $Q4_BART" \
            "llama-qwen4-UD-Q6_K $Q4_Q6" "llama-27b-UD-Q4_K_XL $B27_XL"; do
  label=${pair%% *} gguf_file=${pair#* }
  [[ -f $T1/$label.json ]] && continue
  check_stop
  if LOAD_TIMEOUT=300 start_llama $R/servers/$label.log $gguf_file; then bench $T1 $label $LLAMA local; else load_fail $label $T1; fi
  stop_all_but_ollama
done
for pair in "qwen4-mlx-4bit mlx-community--Qwen4-35B-A3B-4bit-text" "qwen38-27b-mlx-4bit mlx-community--Qwen3.8-27B-4bit"; do
  label=${pair%% *} model_id=${pair#* }
  [[ -f $T1/omlx-$label.json ]] && continue
  check_stop
  if start_omlx $R/servers/omlx-$label.log; then bench $T1 omlx-$label $OMLX $model_id; else load_fail omlx-$label $T1; fi
  stop_all_but_ollama
done
if [[ ! -f $T1/mlxvlm-qwen4-mlx-4bit.json ]]; then
  if start_mlxvlm $R/servers/mlxvlm.log $LAB/models-cache/omlx/qwen4-mlx-4bit; then
    bench $T1 mlxvlm-qwen4-mlx-4bit http://localhost:$MLXVLM_PORT $LAB/models-cache/omlx/qwen4-mlx-4bit
  else load_fail mlxvlm-qwen4-mlx-4bit $T1; fi
  stop_all_but_ollama
fi
snap after-tier1

# 2b. rest of the head to head (the 27B is slow, so speed numbers come first)
for r in r2 r3; do all_tasks ollama-default-27b qwen3.8:27b $OLLAMA $r; done
snap after-h2h-27b

# 4. tier 2 settings, llama.cpp with Unsloth UD-Q4_K_XL, one change at a time
T2=$R/tier2
t2() {  # t2 LABEL [llama-server flags...]
  local label=$1; shift
  [[ -f $T2/$label.json ]] && return
  check_stop
  if start_llama $R/servers/t2-$label.log $Q4_XL "$@"; then bench $T2 $label $LLAMA local; else load_fail $label $T2; fi
  stop_all_but_ollama
}
t2 default
t2 kv-q8_0 -ctk q8_0 -ctv q8_0
t2 mtp --spec-type draft-mtp -md $Q4_MTP
t2 mlock --load-mode mlock
CTX=32768 t2 ctx-32k
CTX=131072 t2 ctx-128k
t2 reasoning-off --reasoning off
for e in low high; do t2 reasoning-$e --reasoning-effort $e; done
snap after-tier2

# 3. the other setups in Claude Code, 8 tasks x 1 run
all_tasks ollama-q4km qwen4:35b-a3b-q4_K_M $OLLAMA r1
ollama_unload_all
if start_llama $R/servers/t3-llama-qwen4.log $Q4_XL; then all_tasks llama-qwen4-UD-Q4_K_XL local $LLAMA r1; fi
stop_all_but_ollama
if start_omlx $R/servers/t3-omlx.log; then
  all_tasks omlx-qwen4 mlx-community--Qwen4-35B-A3B-4bit-text $OMLX r1
fi
stop_all_but_ollama


# the slow 27B setups last
if start_omlx $R/servers/t3-omlx-27b.log; then
  all_tasks omlx-27b mlx-community--Qwen3.8-27B-4bit $OMLX r1
fi
stop_all_but_ollama
if start_llama $R/servers/t3-llama-27b.log $B27_XL; then all_tasks llama-27b-UD-Q4_K_XL local $LLAMA r1; fi
stop_all_but_ollama
snap after-other-setups


say "night run done"
