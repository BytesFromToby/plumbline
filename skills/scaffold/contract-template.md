# [Project Name]

One line: *what this is and why it exists.* ← from the brief / project name; `architect` refines it if thin.

Plumbline: v1.2

## Stack
[pending — `architect` fills this when it writes the first spec; the stack is a consequence of *what* gets built]

## Commands
- Test: `[pending — architect]`
- Run/demo: `[pending — architect; must be real, inspector depends on it]`
- Style: `[pending — architect]` (the language's standard style, e.g. PEP 8)
- Lint: `[pending — architect]` (the command that checks it, e.g. `ruff check .`, or `none` with a reason)
- Shell/OS: `[scaffold fills — e.g. PowerShell on Windows]` — write all Test and Run commands in this dialect

## History
Mode: **git**   (git or none)

- **git**: history is the git log. `scaffold` ran `git init`, every change ends in a commit, and there is no changelog.
- **none**: history is the dated trail in `Plumbline/` (decisions, reports, blueprint stamps). A full audit trail, without per-file diffs.

*Why* a non-obvious choice was made always goes to `Plumbline/decisions/`, in either mode.

## Where things live
The tree splits in two: `Planning/` is **human intent**, `Plumbline/` is **everything the workflow generates**. Code lives wherever the stack puts it, outside both.

| Path | Holds |
|------|-------|
| `Planning/specs/` | **Source of truth for behavior** — one `[feature]_spec.md` per feature, inline **Done when:** |
| `Planning/reference/` | Shared definitions specs cite (data models, constants) — fills as specs need it |
| `Plumbline/blueprints/` | `foreman`'s per-feature build plans |
| `Plumbline/decisions/` | Why a non-obvious choice was made (`[feature]_YYYY-MM-DD.md`, append-only) |
| `Plumbline/` reports | Skill output — `inspect/` (inspector proofs), `deviations/` (builder), `surveys/` (surveyor), `walkthrough/` (logs + recommendations), `homeowner/` (run logs) |
| `Plumbline/architecture.md` | The as-built system map, written once modules need one |

## Specs
`architect` writes them. The `**Done when:**` format (tagged `[automated]` / `[human-required]`) is authoritative in the `architect` skill.

## Change rules
Every code/data/structure change picks a path. Each path ends by **recording** the change — a commit in `git` mode; in `none` mode the saved files are the record (plus a decision doc when the change is non-obvious).

**Quick Path** — no files added/removed/renamed (new *test* files excepted — those are
Quick Path), no schema/core-logic change, nothing a future reader needs explained:
1. Write/edit the code  2. Run the test command  3. Commit (`git` mode)

**Full Path** — everything else:
1. Update the spec (if the change reshapes it, run `architect`)  2. Write/edit the code
3. Run the test command  4. Run `inspector` if tracked by a blueprint
5. Update this file's "Where things live" if files moved
6. Write a decision doc to `Plumbline/decisions/` if a non-obvious choice was made
7. Commit (`git` mode)

## How to work here
- Write in plain, clear language.
- Ask clarifying questions before assuming; when unsure, say so.
- The spec is truth — where code and spec disagree, fix one deliberately.

## Skills
`scaffold` (done) → `architect` (spec) → `foreman` (blueprint) → `builder` (code) → `inspector` (proof that each **Done when:** item holds, by running it). The Plumbline README explains each.
