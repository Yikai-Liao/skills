---
name: delegate-to-codex
description: >-
  Use when a lead agent decides whether to hand work to Codex (or another CLI coding agent), writes the task brief, runs and steers the worker, or accepts its result. Covers separate playbooks for scarce-quota and ample-quota leads, separate write and review sessions, how specific the brief must be, and how to keep the worker from adding defensive code, over-engineering, prose for people, visual effects, or unmeasured performance ideas. Not for one-line or mechanical edits the lead can make directly.
---

# Delegating to Codex

The lead agent owns requirements, decisions, acceptance, and all text written for people. Codex does well-specified work that can run on its own. Every run has a fixed cost: Codex starts with no context and reads the repository to orient itself.

## What to delegate

| Delegate | Keep |
|---|---|
| Implementation, migration, tests, lint and type fixes, once goal and acceptance are clear | Clarifying requirements, choosing between approaches, roadmap |
| Architecture audits, simplification searches, and option analysis with a design skill | Adopting design findings |
| Code searches, log digging, bisecting; running builds, benchmarks, and profilers and summarizing the numbers | Finding performance bottlenecks and choosing optimizations |
| Bug review (`codex exec review`); fact-gathering before documentation; brainstorming; mathematical and algorithmic analysis | Visual decisions, static and dynamic |
| An independent diagnosis after the lead's own debugging stalls for two rounds | Text for people, code comments included |
| Implementing a chosen optimization or a settled visual design | Irreversible actions: commit, push, delete, deploy |

Bug reviews, searches, facts, and analysis can be relayed as they are, attributed to Codex. Design findings are proposals the lead decides on; performance ideas count only with measurements. Code changes are accepted only after the lead reads the diff and runs the tests.

## Pick the playbook for the lead

The lead's quota sets the strategy. A scarce-quota lead (for example Claude Code) spends its own tokens only where its judgment is needed and delegates the rest, reviews included. An ample-quota lead that over-engineers when it writes code (for example Antigravity) delegates writing because of that habit, not to save quota, and spends its quota on checking.

| Stage | Scarce-quota lead | Ample-quota lead |
|---|---|---|
| When to delegate | Work larger than the run's fixed cost; do only a few minutes' work yourself | Every non-trivial code change; edit yourself only one-line fixes, renames, and other mechanical changes |
| Architecture | Decide; have Codex audit and propose options first | Design it yourself; Codex review as a second view |
| Over-engineering and bug review | Codex only, fresh session; decide on its findings, reading only the cited lines | Read the full diff yourself, then a Codex review |
| Monitoring | Background wait plus sparse spot-checks; read log tails, not full logs | Spot-check freely; read diffs mid-run |
| Performance | Find bottlenecks and choose optimizations yourself, or hand that to an ample-quota lead (Antigravity has done better here than Claude Code) | Find bottlenecks and choose optimizations yourself |
| Acceptance | Report, deviation list, `git diff --stat`, key diffs, acceptance commands | All of that plus every changed line |

For an unknown lead, start with the ample-quota playbook and compare the lead's own diffs against the non-goals in [task-brief.md](references/task-brief.md); switch if it does not over-engineer and quota is tight.

## Write and review in separate sessions

Codex over-engineers when it writes but reliably names over-engineering when it reviews, especially when it applies a design skill such as `software-design-philosophy`. Use both sides:

1. The lead settles the design and writes the brief.
2. Codex implements in one session.
3. A **fresh** Codex session reviews the diff against the brief's settled decisions and non-goals, using the design skill. Never `--resume` the implementing session for this: it defends its own choices.
4. The lead reads the review, decides which findings to adopt, and sends only those back to the implementing session as an explicit list.
5. The lead accepts (below).

Design findings are mostly right, but the lead decides. The review brief is in [task-brief.md](references/task-brief.md#review-brief).

## How specific the brief must be

Codex cannot see the conversation. Write a brief that states every decision where two competent workers would diverge and the outcome matters: source of truth, settled dependencies and structure, scope, non-goals, verification cadence, acceptance commands, and report format. Leave local implementation choices to Codex. If the brief would have to dictate line-level code, do the work yourself.

Use the template and the anti-patterns in [task-brief.md](references/task-brief.md). For large tasks, ask for a plan first and check it against the settled decisions line by line before letting Codex implement.

## Control the recurring failures

**Defensive code.** Codex adds validation, fallbacks, retries, and try/catch for states that cannot happen. The brief says: validate only at named boundaries; no new fallback or error path unless listed; every new branch needs a test that a named mutation breaks. At acceptance, treat each unlisted check or fallback as a deviation to approve or remove.

**Over-engineering.** Codex adds helper layers, config flags, generic interfaces, and rewrites when it ports. Name one source per file and say "port and trim; do not redesign". List non-goals explicitly. Give every adjective a scope ("the merge loop is serial; initial counting stays parallel"); give every benefit a limit ("overflow-safe for counts up to 2^32 in `merge`"). At acceptance, diff a port against its source: anything large and unexplained is a rewrite, so send it back.

**Bad documentation and comments.** Codex writes prose that is generic, padded, or claims more than it checked, and that includes code comments: it restates the code, narrates the change, or explains the wrong thing. It writes no text for people, comments included. Ask it for facts instead: code behaviour, commands and outputs, edge cases, and places that need a comment (a non-obvious invariant, a workaround, a reason), each with file and line. The lead writes the document and the comments from those facts. Existing comments count as code: Codex keeps them verbatim and carries them along when porting; it does not reword them.

**Poor visual effects.** Codex structures frontend code well: components, state, data flow, framework hooks. It does not design good visual effects, static (layout, hierarchy, type, colour, spacing) or dynamic (animation, transitions, easing, scroll and hover behaviour). Given visual intent in prose, it renders a list of sentences as equal-weight paragraphs and invents generic motion. Split by decision, not by file:

- Codex: component structure, state and data flow, hooks, fixtures, a local preview server, and screenshots or recordings at fixed sizes.
- Codex may implement visual work only from a settled, concrete design: a mockup or Figma frame, design tokens, or exact CSS values, durations, and easing curves. Otherwise its styling and motion are placeholders.
- The lead (or the human) makes the visual decisions and does visual acceptance. Do not iterate on Codex's visual choices through steering; specify the values or write them yourself.
- The brief lists the data and states the interface needs, not the look.

**Weak performance ideas.** Codex is much weaker than the leads at finding bottlenecks and proposing optimizations. Its guesses tend toward micro-optimizations and changes the profile does not support. Use it for the mechanical parts: run named benchmarks and profilers, report the numbers and top frames as facts, implement the optimization the lead chose, and measure it with the same commands. Treat performance suggestions in its reviews as low-value unless backed by a measurement.

## Worker habits

Codex needs standing habits on top of each brief: no subagents (feature flags do not remove the tool, so only instructions control it), narrow checks while iterating, no unasked mechanisms, no weakened tests, stop once acceptance passes, report only what was run. Copy the block in [worker-guardrails.md](references/worker-guardrails.md) into the worker's global instructions (for Codex, `~/.codex/AGENTS.md`). If you cannot confirm it is there, paste it into the brief. When a new bad habit appears, add it to that block, not to each brief.

## Run, steer, accept

[codex-runtime.md](references/codex-runtime.md) covers launching with `scripts/codex-run.py`, steering and interrupting mid-run, timed spot-checks, and waiting with or without background notifications.

Acceptance, in order:

1. Read the final report and its deviation list; approve or reject each entry. Check that the adopted review findings were applied.
2. Read `git diff --stat` and the key diffs; look for unlisted checks, layers, flags, and new files.
3. Run the acceptance commands yourself.
4. Trust reported mutation results; mutate yourself only when a new branch has none or the result contradicts the diff.
5. Commit, push, and write all text for people yourself.

Other CLI coding agents can use the same brief, guardrails, and acceptance; only the runtime commands change. If such a worker has no global instruction file, paste the guardrails block into every brief.
