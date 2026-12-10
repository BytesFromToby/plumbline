---
name: adopt
description: Bootstrap Plumbline into an existing project — lay the Plumbline/ machinery and Planning/ skeleton non-destructively, detect and fill Stack/Commands from the real code, and record where the project's spec docs live so architect can ingest them. The brownfield counterpart to scaffold. Run once at onboarding.
license: MIT
compatibility: Any agent host that reads Agent Skills and can read and write files; tested in Claude Code, where it ships in the plumbline plugin. Uses git unless the project sets History mode to none. Reads the project's own build and config files to detect its stack.
metadata:
  version: "1.3"
---

## Contract terms — read first

Before anything else, read your slice of the Plumbline contract at **`references/terms.md`** in this skill's folder (beside this `SKILL.md`) — generated from Plumbline's `TERMS.md`, it holds every shared token, status line, and file-naming pattern this skill reads or writes. Reproduce them **verbatim**. **If you cannot load it, stop and report; do not guess the contract.**

---

## When to use this skill
- Onboarding an **existing** codebase to Plumbline — real code is already here, but there's no Plumbline structure (`Planning/` + a project contract) yet.
- The brownfield counterpart to `scaffold`. `scaffold` starts an empty project; `adopt` wraps Plumbline around one that already exists.

**Not for greenfield** (use `scaffold`) and **not for a project already on Plumbline** (`Planning/` + a project contract present — just run the normal flow). Run once, at first onboarding.

The guiding rule: **adopt is non-destructive.** It adds Plumbline's own folders and a contract; it never moves, rewrites, or deletes the project's existing code or docs. The project's spec docs stay exactly where they are — adopt only records where they are so `architect` can read them.

---

## What it creates

The same skeleton `scaffold` lays — `Planning/{specs,reference}` + the single `Plumbline/` machinery folder — added *alongside* the existing project. The difference is everything adopt can **fill from the real code** instead of leaving pending:

- **Stack and Commands** — a brownfield project already has a real test command and a stack. adopt detects them and writes them into the project contract (not `[pending — architect]`). This is the whole advantage of adopting over scaffolding: the contract is complete from the start.
- **History mode** — if the root is already a git repo, History is `git`; otherwise ask, defaulting to `git`.
- **Spec source location** — the path(s) where the project's existing spec/requirement/design docs live, recorded for `architect` to ingest.

---

## Step 1 — Confirm this is a brownfield adoption

List the project root and classify it:

- **Already on Plumbline** — `Planning/` and a project contract both present → **stop.** Nothing to adopt; tell the caller to run the normal flow (`architect` for a new feature).
- **Empty / greenfield** — no real source code, no build files → **stop and point at `scaffold`.** adopt is for projects that already have code.
- **Brownfield** — real source code present, but no `Planning/` + project contract → proceed.

A project contract is a root file carrying the `Plumbline:` stamp, found by TERMS §8 (**Finding it**). A `CLAUDE.md` or `AGENTS.md` without that stamp is the project's own instruction file, not a contract yet: adopt appends the contract's sections to it in Step 5.

Never overwrite an existing file at any step. If a partial Plumbline structure exists, fill only what's missing.

---

## Step 2 — Locate the project's spec docs

Ask the caller: **where are this project's spec / requirement / design docs stored?** Accept a folder, a glob, or a set of files (e.g. `docs/specs/`, `spec/`, `requirements/`, `README.md`, an ADR folder). If the caller already told you, confirm it exists.

- If the project genuinely has **no** spec docs, record that — `architect` (adapt mode) will then derive specs from the **code alone**, which is weaker (behavior without stated intent). Note it as a risk for the human, don't block on it.
- Do **not** read or rewrite these docs here. adopt only records the location; ingesting them is `architect`'s job in Step 6.

---

## Step 3 — Detect the stack and the real commands

Read the project's own build/config files to learn the stack and, above all, the **real test command** and run/demo command. Do not invent them — a made-up test command poisons every downstream stage. Look at, as they apply:

- **Python** — `pyproject.toml`, `setup.py`, `setup.cfg`, `requirements.txt`, `tox.ini`, `pytest.ini`
- **JS/TS** — `package.json` (`scripts.test`, `scripts.start`)
- **Go** — `go.mod` (`go test ./...`); **Rust** — `Cargo.toml` (`cargo test`); **Ruby** — `Gemfile`, `Rakefile`; **JVM** — `pom.xml`, `build.gradle`
- A `Makefile`, `justfile`, or CI config (`.github/workflows/*`) often names the canonical test invocation

Also look for the project's **style and lint** setup: `ruff`/`flake8`/`black` config in `pyproject.toml`, `setup.cfg` or `.flake8`; `.eslintrc*`/`eslint.config.*` or `.prettierrc*`; a `lint` script in `package.json`; `golangci-lint` config; a lint step in CI. The command the project already uses becomes **Lint**, and its style becomes **Style**. If the project has none, Lint is `none` with that reason; don't invent a linter it never used.

Confirm the test command actually runs if you can. If the stack or test command is ambiguous or you find none, **ask the caller** rather than guessing — this is the one field that must be real.

---

## Step 4 — Lay the skeleton (non-destructive) and init history

Create any missing folders — `Planning/specs/`, `Planning/reference/`, and `Plumbline/{blueprints,decisions,inspect,deviations,surveys,walkthrough,homeowner}` — following the same **What it creates** conventions as `scaffold` (self-labeling `.gitkeep` lines in git mode). Touch nothing that already exists.

**History mode.** If the root is already a git repo, History is `git` — do **not** re-init; the project has its own history. Just add the new skeleton and commit it (message like `Adopt: add Plumbline structure + contract`). If it is not a git repo, ask; default `git` (then `git init` as scaffold does), or `none` if the caller declines git.

---

## Step 5 — Write the project contract, filled from detection

Create the project contract from **`assets/contract-template.md`** in this skill's folder (the canonical contract — a generated copy of the one scaffold uses; do not re-invent it). Unlike scaffold, **fill Stack and Commands from Step 3's detection** — a brownfield project has real ones. Set:

- **Project name / identity** — from the repo (folder name, `package.json` name, `pyproject` name).
- **Shell/OS** — the environment you're running in.
- **Stack** and **Commands** — the detected stack, test command, run command, Style and Lint. Only leave a field `[pending — architect]` if you genuinely could not detect it and the caller couldn't supply it.
- **History Mode** — from Step 4.

**Which file.** Same rule as scaffold, the **Contract file** order in TERMS §10: an existing root instruction file is kept (a brownfield project often has a `CLAUDE.md` or `AGENTS.md` already: append only the missing sections there and never touch existing content; a `CLAUDE.md` that is a pointer means the file it names); else the file a caller or a loaded workspace rule names; else `AGENTS.md`. When the contract file is not `CLAUDE.md` and no `CLAUDE.md` exists, also write `CLAUDE.md` as the single line `@<file>`.

---

## Step 6 — Record the handoff (do not invoke architect)

adopt does not write specs, and — like every Plumbline stage — **it never invokes the next stage itself.** Coordination is by convention, not by call: adopt records what architect will need and reports a status; the **caller** (a human, or an orchestrator) runs architect next. Do not spawn a subagent from here.

Record for the handoff:
- the **spec source location** from Step 2 (or "none — derive from code"),
- the project root.

When the caller later runs **architect** in *adapt mode* against that source, architect reads the existing docs and the code as raw material and writes clean Plumbline specs — with tagged `**Done when:**` items — into `Planning/specs/`, leaving the originals untouched as reference. That ingest is what turns a described project into a Plumbline-verifiable one — but it is architect's job, on the caller's turn, not yours.

---

## Step 7 — Report

State:
- what was detected (stack, test command, run command) and what — if anything — was left `[pending]`,
- the spec source location recorded,
- the folders created vs. already present,
- the History mode.

Then tell the caller the next step: **run `architect` in adapt mode** against the recorded spec source to ingest specs into `Planning/specs/`, then `foreman` → `builder` → `inspector` as usual.

End the report with your status line (TERMS §4), as its last line: `ADOPTED`, or `ADOPT_STOPPED: <reason>` when you stopped to ask the caller (no real test command, the git choice) or the contract slice would not load.
