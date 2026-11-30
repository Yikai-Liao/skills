#!/usr/bin/env bash
# Wait until the codex-run.py run in RUN_DIR ends, then print its status, log tail and final message.
run=${1:?usage: codex-wait.sh RUN_DIR}
while [ "$(cat "$run/status" 2>/dev/null)" = running ] || [ ! -f "$run/status" ]; do
  kill -0 "$(cat "$run/pid" 2>/dev/null)" 2>/dev/null || break
  sleep 30
done
echo "status: $(cat "$run/status" 2>/dev/null || echo 'driver died')"
tail -n 15 "$run/log.txt" 2>/dev/null
echo '--- out.md'
cat "$run/out.md" 2>/dev/null
