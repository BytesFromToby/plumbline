# Plumbline: agent entry file

This repo is Plumbline itself: a Claude Code plugin of spec-driven skills (scaffold, adopt, architect, foreman, builder, inspector, surveyor, and the homeowner and walkthrough orchestrators). This file routes; the content lives in the files it points to.

## Where things live

| Path | Holds |
|---|---|
| `skills/<name>/SKILL.md` | Each skill's behavior (the authority for what it does). `inspector/` also has `slice.md` and `final.md`; `scaffold/` has `contract-template.md`, the `CLAUDE.md` every project gets. |
| `agents/<name>.md` | Thin worker agents that delegate to their skill. Claude Code subagent format. |
| `TERMS.md` | The cross-skill contract: every shared token, status line, path and invariant. The one source of truth. |
| `terms/<skill>.md` | Per-skill slices of TERMS.md, **generated**. Never edit them by hand. |
| `tools/audit.py`, `tools/auditor.md` | The deterministic contract audit (CI) and the judgment-pass runbook. `tools/README.md` explains both. |
| `.claude-plugin/` | `plugin.json` (holds the suite version) and `marketplace.json`. |
| `testbed/` | Briefs Plumbline builds from, each with a grader the build never sees; `RESULTS.md` holds the grades. |
| `examples/mdtoc/` | A real homeowner run, kept as a worked example. |
| `docs/plans/` | Change lists for upcoming versions. `docs/known-issues/` for open bugs. |
| `README.md`, `DIRECTIONS.md` | For people: what Plumbline is, and how to install and run it. |

## Rules when editing Plumbline

- **TERMS.md wins.** A skill that disagrees with TERMS is the thing to fix.
- After any edit to TERMS.md, run `python tools/audit.py --write-terms` and commit the regenerated `terms/` with it.
- Before committing, run `python tools/audit.py`. It must end `OK - clean`.
- One suite version everywhere: `plugin.json`, `TERMS.md`, the contract template's `Plumbline:` stamp, and each skill's `metadata.version`. The audit checks they match.
- Skill headers use only the six Agent Skills fields (`name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`).
- Public docs (README, DIRECTIONS, examples, tools, testbed) use no em-dashes.
- Never edit a file under `testbed/*/grader/` from inside a trial build, and never show it to one.

## Where to go for a task

| Task | Start here |
|---|---|
| Change what a skill does | its `skills/<name>/SKILL.md`, then check TERMS for any token it emits or reads |
| Add or rename a shared token or status | `TERMS.md` (with its audience line), then the producer and every consumer skill, then `--write-terms` |
| Change what every project's `CLAUDE.md` holds | `skills/scaffold/contract-template.md`, TERMS §10, and the skills that read the field |
| Check a change didn't break Plumbline's output | run a testbed trial (`testbed/README.md`) |
| Release | bump the version in all four places, update README's Version section, run the audit |
