#!/bin/zsh
# 2026-12-10 night: Strata vs llama.cpp on the same Qwen4 file (UD-Q4_K_XL), Claude Code jobs.
# Safe to stop and start again: finished runs are skipped. Stop cleanly: touch STOP (checked between runs).
set -u
export PATH=$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:$PATH
LAB=${0:A:h:h}; cd $LAB
. scripts/servers.sh
R=$LAB/runs/2026-12-10-strata
LOG=$R/night.log
TASKS=(t1-symptom t2-since t3-ci t4-refactor t5-tests t6-rounding t7-format t8-speed)
STRATA=http://localhost:8080 LLAMA=http://localhost:$LLAMA_PORT
SMODEL=qwen4-35b-a3b-ud-q4_k_xl
Q4_XL=$(gguf unsloth--Qwen4-35B-A3B-GGUF 'UD-Q4_K_XL/*00001-of-*.gguf')
Q4_DIR=${Q4_XL:h}
mkdir -p $R/tier3 $R/speed $R/servers $R/system

say() { echo "$(date '+%H:%M:%S') $*" | tee -a $LOG; }
check_stop() { [[ -f $LAB/STOP ]] && { say "STOP file found, exiting"; strata_stop; stop_all_but_ollama; exit 0; } }
snap() { scripts/snapshot.sh $1 $R/system > /dev/null; }

task() {  # task SETUP MODEL BASE TASK RUN   (no Ollama here: it must stay off)
  check_stop
  [[ -f $R/tier3/$1/$4/$5/check.json ]] && return
  say "tier3 $1 $4 $5"
  scripts/run-task.sh $1 $2 $3 $4 $5 $R/tier3 > /dev/null 2>&1
  say "  $(python3 -c "import json;d=json.load(open('$R/tier3/$1/$4/$5/check.json'));print('PASS' if d['pass'] else 'FAIL', [k for k,v in d['checks'].items() if not v])" 2>/dev/null || echo 'no check result')"
}
all_tasks() { for t in $TASKS; do task $1 $2 $3 $t $4; done }

bench() {  # bench LABEL BASE MODEL
  check_stop
  [[ -f $R/speed/$1.json ]] && return
  say "bench $1"
  scripts/memwatch.sh $R/speed/$1.mem.csv & local mw=$!
  python3 scripts/bench.py $1 $2 $3 $R/speed >> $LOG 2>&1
  kill $mw 2>/dev/null
}

strata_stop() { strata launch --stop >> $R/servers/strata.log 2>&1; sleep 5; }
strata_start() {  # strata_start MTP(on|off)
  strata_stop
  strata launch --model-path $Q4_DIR --model ud-q4_k_xl --family qwen4-35b-a3b --context 128k --vision off \
    --tune skip --access local --port 8080 --no-api-key --mtp $1 --yes --no-tui >> $R/servers/strata.log 2>&1
  wait_url localhost:8080/v1/models
}

say "night run start"; snap night-start
pkill -x ollama 2>/dev/null; pkill -f "ollama serve" 2>/dev/null

# 1. Strata with MTP (its Mac default for this build: --mtp mtp-rt --spec 3), speed then 8 jobs x 3
if strata_start on; then
  bench strata-ud-q4kxl $STRATA $SMODEL
  for r in r1 r2 r3; do all_tasks strata-ud-q4kxl $SMODEL $STRATA $r; done
else say "  FAILED to start Strata (MTP on)"; fi
strata_stop; snap after-strata

# 2. llama.cpp, same file, 128K, 8 jobs x 3
if CTX=131072 LOAD_TIMEOUT=300 start_llama $R/servers/llama-128k.log $Q4_XL; then
  bench llama-ud-q4kxl-128k $LLAMA local
  for r in r1 r2 r3; do all_tasks llama-ud-q4kxl-128k local $LLAMA $r; done
else say "  FAILED to start llama.cpp"; fi
stop_all_but_ollama; snap after-llama

# 3. Strata with drafting off, speed then 8 jobs x 1
if strata_start off; then
  bench strata-ud-q4kxl-nomtp $STRATA $SMODEL
  all_tasks strata-ud-q4kxl-nomtp $SMODEL $STRATA r1
else say "  FAILED to start Strata (MTP off)"; fi
strata_stop; snap after-strata-nomtp

say "night run done"
