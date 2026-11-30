# Running Codex

`<skill>` below is the absolute path of the directory that contains this skill's `SKILL.md` (for example the path the agent loaded it from). `<run>` is one directory per run, outside the repository (a scratch or temp location).

`scripts/codex-run.py` drives one turn through `codex app-server`, so instructions can be inserted while the turn runs. `codex exec` cannot do this: a queued message is read only at the next turn.

## Launch

Check load first. On a shared machine, run only one heavy build at a time.

```sh
pgrep -af "codex (exec|app-server)" | grep -v pgrep
```

```sh
setsid nice -n 10 python3 <skill>/scripts/codex-run.py \
  --cwd <repository or worktree> --task <run>/task.md --dir <run> \
  </dev/null > <run>/driver.txt 2>&1 &
```

- The driver starts `codex app-server --disable apps`: app connector tool definitions add tens of thousands of input tokens to every request and coding work does not use them.
- `setsid` keeps the run alive if the lead's session restarts. Keep `</dev/null`.
- Sandbox: by default omit `--sandbox` and use the Codex configuration. `read-only` and `workspace-write` usually cut network access, so package managers fail to resolve dependencies; pass one only for work that needs no network, such as a review of local files. Put write limits in the brief either way.
- Model: the configured default. Pass `--model` with a stronger model only for very hard problems.
- `--resume $(cat <run>/thread)` continues the same session; write the new instruction to a new task file.
- Parallel runs must not change the same files; otherwise give each its own git worktree.

About a minute after launch, read `<run>/log.txt` to confirm progress. Startup errors appear in `driver.txt` and `stderr.txt`.

## Run directory

| File | Content |
|---|---|
| `status` | `running`, `completed`, `failed`, or `interrupted` |
| `log.txt` | One line per action: commands with exit codes, edited files, Codex messages, delivered steering |
| `thread` | Session id, for `--resume` |
| `pid` | Driver process id |
| `out.md` | Final message (overwritten by each turn) |

## Check, steer, interrupt

- **Check:** read the end of `log.txt`; run `git diff --stat` in the worktree. Neither interrupts Codex.
- **Steer:** write the instruction to any file in `<run>/inbox/`. Within seconds it is inserted into the current turn, and Codex follows it after the command in hand. `steer sent` in `log.txt` confirms delivery. Say what to change and why.
- **Interrupt:** `touch <run>/inbox/STOP`. Then `--resume` with a new task.

## Spot-check on a timer

Do not only wait for completion. Check at an interval set by size: small fix or test task, 5 min; normal implementation, 10 min; large port or design, 15 min, plus one check right after the plan is written.

```sh
sleep <seconds>; echo "status=$(cat <run>/status)"; grep -v ' say  *$' <run>/log.txt | tail -8
```

Steer at once on:

- Subagent calls (`subagent` lines in `log.txt`): tell it to stop delegating and do the work itself.
- Off-scope exploration: redesign, new mechanisms, unrequested experiments.
- Defensive additions or new layers appearing in the diff.
- Loops: the same edit or test repeated, or full acceptance rerun after cosmetic edits.
- Polishing after the answer is clear: tell it to finish and report.
- Stalls: no log line for over 5 min, or reconnect errors.

## Wait

`scripts/codex-wait.sh <run>` blocks until the run ends, then prints status, log tail, and the final message.

- If the lead's harness notifies when a background command finishes, run the waiter and the spot-check timer in the background and re-arm the timer after each check.
- Otherwise, run `timeout <seconds> <skill>/scripts/codex-wait.sh <run>` in the foreground with the spot-check interval as the timeout. Each time it returns, do the spot-check, then call it again until `status` is no longer `running`.

Do not wait with `pgrep -f <run path>`: the waiting command's own command line matches and never ends.

## Interface screenshots

For interface work, have Codex take screenshots at fixed viewport sizes into `<run>`, and short recordings or frame sequences for animations and transitions. The lead judges them, then either writes the visual changes itself or gives Codex exact values to apply.

## One-off small tasks

A short task that needs no steering can use `codex exec` directly:

```sh
codex exec -C <repository> -o <run>/out.md "$(cat <run>/task.md)" </dev/null
```

Use `--add-dir` for directories outside `-C` that it must write. Continue with `codex exec resume <session id> "<instruction>"`; the id is on the `session id:` line at the start of the output. Do not use `--last` when runs are parallel.

For a bug review of the current changes: `codex exec review`.
