#!/bin/zsh
# One task, one model, one run, through Claude Code headless.
# usage: scripts/run-task.sh SETUP MODEL BASE_URL TASK RUN_ID OUTDIR
#   SETUP     label, e.g. ollama-default
#   MODEL     model name the server expects, e.g. qwen4
#   BASE_URL  Anthropic-compatible endpoint, e.g. http://localhost:11434
set -u
setup=$1 model=$2 base=$3 task=$4 rid=$5 outdir=$6
lab=${0:A:h:h}
svc=$lab/tasks/orders-service
out=${outdir:A}/$setup/$task/$rid
mkdir -p $out
work=$(mktemp -d /tmp/orders-XXXX)/work
python3 $svc/tools/make_variant.py $task $work

# clean Claude Code config: no user CLAUDE.md, memory, hooks or plugins
cfg=$lab/.claude-clean
mkdir -p $cfg

$lab/scripts/memwatch.sh $out/mem.csv & mw=$!
t0=$(python3 -c 'import time; print(time.time())')
(
  cd $work
  CLAUDE_CONFIG_DIR=$cfg \
  ANTHROPIC_BASE_URL=$base ANTHROPIC_AUTH_TOKEN=local ANTHROPIC_API_KEY= \
  ANTHROPIC_DEFAULT_OPUS_MODEL=$model ANTHROPIC_DEFAULT_SONNET_MODEL=$model ANTHROPIC_DEFAULT_HAIKU_MODEL=$model \
  CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 DISABLE_AUTOUPDATER=1 \
  timeout 1800 claude -p "$(cat $svc/prompts/$task.txt)" \
    --model $model \
    --output-format stream-json --verbose \
    --max-turns 60 \
    --allowedTools "Read,Edit,Write,Glob,Grep,Bash(python3:*),Bash(ls:*),Bash(cat:*),Bash(git diff:*),Bash(git status:*),Bash(mkdir:*),Bash(git mv:*),Bash(git rm:*),Bash(mv:*)" \
    --disallowedTools "WebFetch,WebSearch" \
    < /dev/null 2> $out/stderr.txt | python3 $lab/scripts/stamp.py > $out/stream.jsonl
  echo $? > $out/exit_code
)
t1=$(python3 -c 'import time; print(time.time())')
kill $mw 2>/dev/null

python3 $svc/hidden/check.py $task $work > $out/check.json 2> $out/check_err.txt
(cd $work && git status --short > $out/changed_files.txt && git add -A && git diff --cached > $out/diff.patch)
printf '{"setup":"%s","model":"%s","task":"%s","run":"%s","wall_s":%.1f,"workdir":"%s"}\n' \
  $setup $model $task $rid $(( t1 - t0 )) $work > $out/meta.json
cat $out/check.json
