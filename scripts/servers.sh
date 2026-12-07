# Start and stop the local servers. Source this file: . scripts/servers.sh
# Every start_* waits until the server answers, or gives up after LOAD_TIMEOUT seconds.

LAB=${LAB:-${0:A:h:h}}
HF=~/.cache/huggingface/hub
LOAD_TIMEOUT=${LOAD_TIMEOUT:-600}
LLAMA_PORT=8081 OMLX_PORT=8000 MLXVLM_PORT=8082

gguf() {  # gguf REPO_DIR FILE_GLOB -> path of the first matching file
  ls $HF/models--$1/snapshots/*/$~2 2>/dev/null | head -1
}

wait_url() {  # wait_url URL
  local t=0
  until curl -sf -o /dev/null $1; do
    sleep 3; t=$((t + 3))
    (( t >= LOAD_TIMEOUT )) && return 1
  done
  return 0  # the loop's own status is the last body command, not success
}

ollama_unload_all() {
  local m
  for m in $(curl -s localhost:11434/api/ps | python3 -c 'import json,sys; print(" ".join(x["name"] for x in json.load(sys.stdin).get("models", [])))'); do
    curl -s localhost:11434/api/generate -d "{\"model\":\"$m\",\"keep_alive\":0}" > /dev/null
  done
}

ollama_load() {  # ollama_load MODEL
  ensure_ollama
  ollama_unload_all
  curl -s localhost:11434/api/generate -d "{\"model\":\"$1\",\"prompt\":\"hi\",\"stream\":false,\"options\":{\"num_predict\":1}}" > /dev/null
}

start_llama() {  # start_llama LOGFILE MODEL_PATH [extra llama-server flags...]
  local log=$1 model=$2; shift 2
  stop_all_but_ollama; ollama_unload_all
  llama-server -m $model --port $LLAMA_PORT -c ${CTX:-65536} -ngl 99 -fa on --jinja --alias local "$@" > $log 2>&1 &
  wait_url localhost:$LLAMA_PORT/health
}

start_omlx() {  # start_omlx LOGFILE
  stop_all_but_ollama; ollama_unload_all
  /Applications/oMLX.app/Contents/MacOS/omlx-cli serve --model-dir $LAB/models-cache/omlx --port $OMLX_PORT --headless > $1 2>&1 &
  wait_url localhost:$OMLX_PORT/v1/models
}

start_mlxvlm() {  # start_mlxvlm LOGFILE MODEL_DIR
  stop_all_but_ollama; ollama_unload_all
  $LAB/.venv/bin/python -m mlx_vlm.server --model $2 --port $MLXVLM_PORT > $1 2>&1 &
  wait_url localhost:$MLXVLM_PORT/health || wait_url localhost:$MLXVLM_PORT/v1/models
}

stop_all_but_ollama() {
  pkill -f "llama-server .*--port $LLAMA_PORT" 2>/dev/null
  pkill -f "omlx-cli serve" 2>/dev/null
  pkill -f "mlx_vlm.server" 2>/dev/null
  sleep 5
}

ensure_ollama() {  # start Ollama if it is not running (64K context, 30 min keep-alive)
  curl -sf -o /dev/null localhost:11434/api/version && return
  OLLAMA_CONTEXT_LENGTH=65536 OLLAMA_KEEP_ALIVE=30m nohup ollama serve >> $LAB/runs/ollama-serve.log 2>&1 &
  wait_url localhost:11434/api/version
}
