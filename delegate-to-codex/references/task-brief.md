# Writing the Task Brief

## The specificity test

A brief is specific enough when two competent workers given it would produce diffs of the same shape: same files touched, same dependencies, same structure, same tests, same report. Specify each decision where they could diverge and you would care which way. Leave choices you would accept either way, such as local variable names and helper order inside a function.

Too vague: the worker fills gaps with its own defaults, which lean toward defensive checks, new abstractions, and redesign.
Too detailed: when the brief dictates code line by line, writing it cost more than doing it; do the work yourself.

## Template

Write the brief to `<run>/task.md`. Drop sections that do not apply.

```markdown
## Goal
<One or two sentences: the outcome, not the steps.>
Files: <paths the work touches>

## Source of truth
<For ports, splits, trims: one source per file, as branch + path.>
Port and trim; do not redesign. Other material is for reading only.

## Settled decisions (do not change)
- Dependencies: <crates/packages that stay; never replace a chosen library with local code>
- Structure: <what stays parallel or serial, which module owns what>
- Public behaviour: <APIs, output formats, error contracts that stay>

## Non-goals
- No new validation, fallback, retry, or error path beyond: <list, or "none">
- No new helper layers, config flags, or generic interfaces.
- No text for people: docs, READMEs, commit messages, new code comments of any kind. Keep existing comments verbatim and carry them along. List places that need a comment in the report instead.
- <Task-specific exclusions>

## Constraints
- Do all work in this session; spawn no subagents.
- No commits, pushes, or deletions. No changes to unrelated files.
- Load: <build parallelism, e.g. CARGO_BUILD_JOBS=4, make -j2>; no local benchmark sampling; no background commands.

## Verification
While iterating, run only the narrowest check: <one test / one module / one feature set>.
Run the full acceptance once, at the end: <exact commands>.
After that, if only tests change, rerun only those tests; rerun the full suite only if production code changed.
For each new fallback or edge-case branch, name a mutation that some test must catch: <branch → mutation>.
For scripts and CI: an end-to-end dry run with fakes.

## Report (final message, self-contained)
- What changed, by file.
- Checks run, with commands and results. Only checks actually run.
- Comment candidates: file:line and the fact a comment there should state (invariant, workaround, reason). Write "none" if empty.
- Deviation list: every place the result differs from the source or baseline (behaviour, dependencies, parallelism, removed comments, added checks), each with its reason. Write "none" if empty.
```

For a plan-first task, add: "Write a plan only; change no files." Before approving the plan, reject any dependency replacement, any mechanism not in the source, and any behaviour change not asked for.

## Anti-patterns

| Brief says | Worker does | Write instead |
|---|---|---|
| "Make it robust" / "production-ready" | Validation and fallbacks everywhere | The specific failure to handle, where, and its test |
| "Clean up" / "improve" | Rewrites and renames across files | Which smell, in which file, and what stays |
| A pile of references plus "justify complexity" | Redesign from scratch | One source per file; "port and trim" |
| "Find the bottleneck and speed it up" | Micro-optimizations and unmeasured guesses | "Run <profiler command> on <workload>; report the top N frames and timings", or "Implement <chosen change> in <function>; measure with <benchmark command>" |
| "Keep it fast" | Parallelizes everything, or nothing | Which loop is parallel, which is serial |
| "Add overflow safety" | Checked arithmetic on every integer | Which values, which code, what limit |
| A UI described as a list of sentences | Equal-weight paragraphs | Data and states only, or a mockup with exact values |
| "Make it feel smooth" / "add some animation" | Generic fades and bounces everywhere | Which element, which property, duration, easing; or nothing |
| "Document the module" | Padded, over-claiming prose | "List behaviour and edge cases with file:line"; the lead writes |

## Review brief

Run the review in a new session, not the implementing one. Codex reviews well when the brief gives it the standard to judge against, not only the diff.

```markdown
## Goal
Review the uncommitted changes in <repository> (`git diff <base>`) for over-engineering, defensive code, and deviations from the brief below. Read-only: change no files.

## Standard
Use the `software-design-philosophy` skill (installed for Codex, or read <path>/SKILL.md).
The implementation brief, including settled decisions and non-goals:
<paste the implementation brief or its path>

## Look for
- Layers, flags, generic interfaces, or abstractions with one caller or no stated need.
- Validation, fallbacks, retries, or error paths the brief did not list.
- Changes to settled decisions: dependencies, parallel/serial structure, public behaviour.
- Rewrites where the brief said port and trim.
- New or reworded comments and prose.

## Report
Findings ranked most severe first. Each: file:line, the problem, what removing or simplifying it would cost, and the needed change in one or two lines. Then what you checked and found fine.
```
