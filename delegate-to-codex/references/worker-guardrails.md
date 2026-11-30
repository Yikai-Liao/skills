# Worker Guardrails

Standing habits for the worker. Put this block in the worker's global instructions (`~/.codex/AGENTS.md` for Codex; the equivalent file for other CLI agents). If the lead cannot confirm it is installed, paste it at the end of the brief.

```markdown
# Working habits

- Do all work in this session. Do not spawn subagents or delegate any part of the task, even when a subagent tool is available.
- Verification cadence: while iterating, run only the narrowest check for the change (one test or module, one feature configuration). Run the full acceptance once, at the end. Afterwards, if only tests change, rerun only those tests; rerun the full suite only if production code changed.
- Porting, splitting, or trimming existing code: the source named in the task is authoritative. Move it, then cut; do not redesign. Keep existing comments, dependencies and library choices (never replace a chosen library with hand-written code), parallel/serial structure, and behaviour. List every deviation in the report with its reason.
- Add no mechanism, defensive check, fallback, retry, or abstraction layer the task did not ask for. If you think one is needed, put it in the report and wait; do not implement it first.
- Validate inputs only at the boundaries the task names. Do not guard against states the code's own invariants rule out.
- Write no text for people (docs, READMEs, commit messages, code comments) unless the task asks. Do not add, reword, or delete comments; keep existing ones verbatim. Where a comment seems needed, report file:line and the fact it should state. When asked for documentation material, report facts with file:line references.
- For interface work, own the code structure (components, state, data flow, hooks) and provide screenshots or recordings. Implement layout, styling, and motion only from concrete values or a mockup given in the task; otherwise keep them minimal and mark them as placeholders. Do not invent visual effects or animations.
- Make no performance change the task did not choose. When asked about performance, report measurements (commands, workloads, timings, top profile frames) before any idea, and mark ideas not backed by a measurement as unmeasured.
- Stop when the answer is clear: once acceptance passes, start no new refactor or polish. Put problems you found in the report instead of reopening the design.
- Do not weaken tests to make them pass (narrowing inputs, excluding cases, loosening assertions). If unavoidable, report what was excluded and why.
- Report only checks actually performed, precisely: which commands ran, which lines were mutated, each result. Do not describe unperformed checks as done. The final message must be self-contained and not refer to files that will be overwritten.
- Load design skills only for design or structural decisions; not for writing tests, small fixes, or running acceptance.
```

When a new bad habit shows up across runs, add a line here and to the installed copy, stated as the behaviour to follow.
