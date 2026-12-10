# Plumbline TERMS — the cross-skill contract

**Version:** v1.3 (tracks the skill suite version)

Single source of truth for every term, token, and status string shared by more than one
Plumbline skill. One skill **produces** a token; one or more others **consume** it. When
producer and consumer disagree on the exact string, the chain breaks silently — this file
keeps them identical.

**Rules of use**
- **Tokens are literal.** Reproduce them verbatim — exact case, punctuation, spacing.
  `**Done when:**` (spec) and `**Done When:**` (blueprint step) are *different* tokens.
- **This file wins.** Where a skill's prose describes a token differently than defined here,
  this file is canonical and the skill is the thing to fix.
- **Cross-skill only.** A term used inside one skill stays in that skill. This is a registry to
  match against, not a narrative — see the README for what each skill *does*.
- **Referencing.** At runtime each skill reads its **generated slice** of this contract —
  `references/terms.md` in its own skill folder, holding only the sections whose
  `<!-- audience: ... -->` line names that skill. Regenerate the slices with
  `python tools/audit.py --write-terms`; the audit fails while they are stale, so a slice
  can never silently drift from this file. A skill that cannot load its slice must stop
  and report, never guess the contract.

---

## §1 — Spec tokens
<!-- audience: architect, foreman, builder, inspector, surveyor, homeowner -->

Producer: **architect** · Consumers: **foreman, builder, inspector, surveyor, homeowner**

The spec (`Planning/specs/[feature]_spec.md`) is the source of truth. These strings are read literally.

| Token | Meaning |
|---|---|
| `**Done when:**` | Heading above a feature's acceptance criteria. **Lowercase `when`.** Distinct from the blueprint step's `**Done When:**` (§2). |
| `[automated]` | Tag on a Done-when item: a committed test judges it. Means *a test exists*, not an improvised check. |
| `[human-required]` | Tag on a Done-when item: only a person can judge it. inspector captures evidence but never grades it. |
| `## Scope` | Section with a `Does:` line and at least one hard `Does NOT:` line. |
| `## Feature: [Name]` | One block per feature; every block must carry a `**Done when:**` section. |
| `## Assumptions` | Low-surprise, cheap-to-change defaults made where a brief was silent. **Non-blocking.** Omitted when none. Each line starts with `[output]` (a different default would change what the software does or outputs) or `[form]` (build or presentation only). |
| `## Open Questions` | A genuine fork that could not be safely defaulted. **Blocking** (§6). Omitted when none. |

Every Done-when line carries **exactly one** tag — `[automated]` or `[human-required]`. No untagged criteria.

---

## §2 — Blueprint tokens
<!-- audience: foreman, builder, inspector -->

Producer: **foreman** · Consumers: **builder, inspector**

Blueprint: `Plumbline/blueprints/[feature]_BP.md`, or part files past 10 slices (§8).

| Token | Meaning |
|---|---|
| `**Scope:**` | One-sentence slice scope — what the codebase can do once the slice is done. |
| `**Build:**` | What a step must achieve: exact file paths and identifiers, the tests to write (inputs and expected results as data) or turn green, and constraints. Never implementation code; the builder writes the code. |
| `**Test:**` | The runnable check for a step — the project's *real* test command (from the project contract). |
| `**Done When:**` | A step's observable pass condition. **Capital `When`.** Step-level — distinct from the spec's `**Done when:**` (§1). |
| `**Stuck If:**` | The condition under which a step requires human input. |
| `- [ ] Complete` | A step's checkbox. builder flips `[ ]` → `[x]`. |
| `[inspect]` | Slice-heading flag marking inspection is due (§5 for the trigger list). |
| `- [ ] **Fully inspected**` | Blueprint-level completion box. **Only inspector ticks it** (§3). |

---

## §3 — Marks written into the blueprint
<!-- audience: foreman, builder, inspector, walkthrough -->

| Token | Producer → Consumers | Meaning |
|---|---|---|
| `**Deviation:** [what changed and why]` | builder → inspector, foreman, walkthrough | A behavior-preserving change to *how* a step was done (§6). Logged under the step's checkbox. |
| `**Red:** seen — [failure line]` / `**Red:** import only — [failure line]` / `**Red:** n/a — [reason]` | builder → inspector | Red-before-green record under a test step's checkbox: the new test was run before the code and failed on an assertion for the expected reason (`seen`), failed only because the code didn't exist yet (`import only`), or could not be (`n/a`, with why: `already built by [step]`, `negative test: [names]`, `stub: [why]`, `guard test: proven by sabotage in [step]`, `sabotage step`). A test step without one is a fidelity finding (§6). |
| `**Fix:** [item] — [what changed] (YYYY-MM-DD)` | builder (fix mode) → inspector | A repair logged under the affected slice. |
| `**STALE — spec changed YYYY-MM-DD**` | foreman → builder, inspector | Marks a slice whose spec basis changed on regeneration; the slice is rewritten, its prior stamp kept. |
| `✅ Inspector: PASS — YYYY-MM-DD HH:MM` | inspector → builder, foreman, inspector | Dated pass stamp on a slice or the final checkpoint. **Colon in the time** (`HH:MM`). |
| `❌ Inspector: FAIL — YYYY-MM-DD HH:MM — off spec: [criterion] — expected [x], observed [y]` | inspector → builder (fix mode) | Dated fail stamp; names the violated criterion + expected-vs-observed. A final fail appends `— see Plumbline/inspect/Inspect_[feature]_Final_[date]_[HH-MM].md`. |
| `- [x] **Fully inspected**` | inspector only | Ticked only when every `[inspect]` slice **and** the final sign-off passed. Never ticked by hand or while any item failed. |

These are the **only** writes inspector and builder make to the blueprint's structure; they record results, never change a step, Done-When, or scope.

---

## §4 — Status lines (the routing vocabulary)
<!-- audience: scaffold, adopt, architect, foreman, builder, inspector, homeowner, walkthrough -->

Producer: each skill (last line of its report) · Consumers: **homeowner, walkthrough, the human caller**

Orchestrators route on the **exact** string. A rename here silently mis-routes a run.

| Skill | Status line | Routes to |
|---|---|---|
| scaffold | `SCAFFOLDED` | proceed (architect) |
| scaffold | `SCAFFOLD_STOPPED: <reason>` | **halt** — it found existing code or a full skeleton, or could not load its contract |
| adopt | `ADOPTED` | proceed (architect in adapt mode) |
| adopt | `ADOPT_STOPPED: <reason>` | **halt** — it needs the caller (no real test command found, git choice, contract not loaded) |
| architect | `READY` | proceed (foreman) |
| architect | `READY · ASSUMPTIONS: N` | proceed; assumptions non-blocking, surfaced to human |
| architect | `OPEN_QUESTIONS: N` | **halt** — architect's only blocking status |
| architect | `+ SIZE_FLAGGED` | append to any status above; never blocks |
| foreman | `BLUEPRINT_READY` | proceed (builder) |
| foreman | `BLUEPRINT_BLOCKED: <reason>` | **halt** |
| builder | `SLICE_DONE: N` | continue to next slice (no inspection due; orchestrator-internal) |
| builder | `SLICE_DONE_INSPECT: N` | run inspector on slice N before continuing |
| builder | `BUILD_COMPLETE` | proceed to final sign-off |
| builder | `STUCK: [where/why]` | **halt** — codebase left in a known state |
| builder | `FIXES_COMPLETE` | re-inspect (fix mode only) |
| inspector | `PASS` | mid-slice clear → continue |
| inspector | `PASS · needs-human: Z` | final clear; Z human-required items owed (not a halt) |
| inspector | `FAIL: N` | → builder fix mode |
| inspector | `BLOCKED: [reason]` | **halt** — a precondition is missing; **never** route to fix mode |

`FAIL` vs `BLOCKED` must never be confused: `FAIL` has findings to repair (→ fix mode); `BLOCKED` has nothing to fix (→ halt for a human).

---

## §5 — Inspection model
<!-- audience: foreman, builder, inspector, homeowner -->

| Term | Definition |
|---|---|
| **Inspection level** | Set by the caller; governs only where builder *stops for inspection* mid-build. Values: `full` (stop after every slice) · `flagged` (stop only at `[inspect]` slices — **the default**) · `none` (no mid-build stops). The **final sign-off always runs**, whatever the level. |
| **`[inspect]` trigger** | A slice is flagged `[inspect]` when it touches one of: **schema · auth/security · destructive operation · cross-module seam.** (Canonical wording — use this list verbatim.) |
| **Builder checkpoint** | End of an unflagged slice: tests green and no new lint failure (§10 `Lint`) → continue. |
| **Inspection due** | End of an `[inspect]` slice under `full`/`flagged`: inspector runs before code stacks on it. |
| **Deferred inspection** | An `[inspect]` slice a `none` run skipped mid-build; the final inspector sweep inspects it. **No `[inspect]` slice ships uninspected.** |
| **Final sign-off** | The terminal inspection of the whole feature against the spec's `**Done when:**` items, plus one Lint run (§10). Always independent, always runs. |
| **Fix mode / fix loop** | A `FAIL` routes to builder **fix mode** (the failure items become the step list; builder returns `FIXES_COMPLETE` or `STUCK`). The orchestrator re-inspects with a **fresh** inspector and bounds the retry (homeowner: **3 fix⇄inspect rounds per slice**, tunable); exceed → halt. |

---

## §6 — Shared decision tests
<!-- audience: architect, foreman, builder, inspector, surveyor, homeowner, walkthrough -->

Decision rules more than one skill applies. The **test** is the contract — keep it identical everywhere.

- **Assumption vs Open Question** — architect sorts; homeowner re-checks.
  Test: *if this default turns out wrong, is it a cheap edit or a partial rebuild / architecture fork?*
  Cheap & low-surprise → **Assumption** (`## Assumptions`, non-blocking). Rebuild or fork → **Open Question** (`## Open Questions`, blocks). **When unsure, treat it as an Open Question.**

- **Deviation vs Stuck** — builder applies; inspector/walkthrough read the trail.
  Test: did the change alter only *how* a step was written (name, location, tactic), or *what* it does (behavior, interface, signature, approach)?
  How → **Deviation** (log it, keep going). What → **Stuck** (stop and report). The step's Done-When is the arbiter: if it still passes the same way, it was a deviation.

- **Test fidelity** — inspector judges; surveyor's static counterpart; foreman plans for it.
  Test: *would this test fail if the criterion were violated?* No → the criterion is **unproven**, however green the run — a finding routed to builder, never a pass. Recorded `fidelity: ok` or `fidelity: weak — [reason]`. Evidence: the test's `**Red:**` mark (§3); `seen` supports ok, a missing mark or an unexplained `n/a` is a finding. A test without `seen` (`import only`, `n/a — negative test`, `n/a — sabotage step`, any other `n/a`) gets inspector's **break-the-code check**: break a scratch copy of the code, never the project, and the test must go red.

---

## §7 — System invariants
<!-- audience: homeowner, walkthrough -->

Cross-skill guarantees the framework depends on. Each worker skill asserts its own invariants
in its own body; this registry is the auditor's oracle and the **orchestrators'** map of the
boundaries they sequence across — only they load it at runtime.

- **Spec is truth.** architect writes it; builder checks its work against it; inspector verifies the running software against it. Where code and spec disagree, fix one deliberately — no skill silently builds the wrong thing.
- **No read-ahead.** builder reads only its assigned slice (and the part file holding it), never later slices/parts, and never writes code for a later slice. (Inside a slice it may batch code steps once their tests have had their red runs, logged as a Deviation.) This invariant is what makes forward constraints sound.
- **Forward constraint.** A cross-slice (or cross-part) dependency foreman writes into the *earlier* step's `**Build:**` text, precisely because builder never reads ahead.
- **Committed test.** A test, kept beside the code, that *encodes* an `[automated]` Done-when item. foreman plans one per `[automated]` item; builder writes it; inspector runs it; surveyor checks it exists. An improvised check is not a committed test.
- **Fresh eyes / structural independence.** inspector verifies only from artifacts (spec, blueprint, run/demo command, running software), never from the build conversation — ideally a separate subagent. Orchestrators spawn inspector fresh; builder never grades its own work.
- **Convention-coupled, not call-coupled.** Single-responsibility skills never call each other; they share file contracts and are sequenced by data dependency. Only the orchestrators (homeowner, walkthrough) invoke skills, and only to sequence — they reimplement nothing.
- **No stage does the next one's job.** inspector can't edit the spec or a criterion to pass; builder can't invent requirements; surveyor and inspector never fix code.
- **Size flag.** A spec trips the flag past **10 features**, **~500 lines**, or any single feature **~150 lines** (tunable defaults; the feature count was 6 until two testbed trials showed it firing on small single-tool specs of 7 and 8 short blocks). architect flags but **never splits**; restructure is a human decision. The flag never blocks a build.

---

## §8 — Paths & naming
<!-- audience: scaffold, adopt, architect, foreman, builder, inspector, surveyor, homeowner, walkthrough -->

Every skill must agree byte-for-byte. `[feature]` is the feature's lowercase slug, identical across its spec, blueprint, and output files. Dates are `YYYY-MM-DD`.

**The tree splits in two.** `Planning/` holds **human intent** — the specs and reference the build is judged against. `Plumbline/` holds **everything the workflow generates** — blueprints, decision logs, and every skill's reports. Code lives wherever the stack puts it, outside both.

| Path / pattern | Owner | Notes |
|---|---|---|
| `Planning/specs/[feature]_spec.md` | architect | source of truth |
| `Planning/reference/` | architect | shared definitions specs cite (data models, constants) |
| `Plumbline/blueprints/[feature]_BP.md` | foreman | single-file blueprint |
| `Plumbline/blueprints/[feature]_BP_p-1.md`, `_p-2.md`, … | foreman | part files past 10 slices; **slice numbering is continuous across parts** (p-2 opens at Slice 11) |
| `Plumbline/decisions/[feature]_YYYY-MM-DD.md` | architect | decision log (append-only) |
| `Plumbline/architecture.md` | manual | as-built map; written only once modules need one |
| `Plumbline/inspect/Inspect_[feature]_Final_[YYYY-MM-DD]_[HH-MM].md` | inspector | final report; **`HH-MM` uses a hyphen** (filenames forbid `:`); the time suffix stops a re-inspection overwriting the failed one |
| `Plumbline/deviations/Deviations_[feature]_[YYYY-MM-DD]_[HH-MM].md` | builder | deviation rollup; written even when none ("None.") |
| `Plumbline/surveys/Survey_[YYYY-MM-DD]_[HH-MM].md` (or `Survey_[feature]_[YYYY-MM-DD]_[HH-MM].md`) | surveyor | dated drift report |
| `Plumbline/walkthrough/WalkthroughLog_[YYYY-MM-DD]_[HH-MM].md`, `Recommendations_[YYYY-MM-DD]_[HH-MM].md` | walkthrough | |
| `Plumbline/homeowner/HomeownerLog_[YYYY-MM-DD]_[HH-MM].md` | homeowner | run log |
| the project contract (`AGENTS.md` by default) | scaffold / adopt (write) / architect (fills) | the per-project contract (§10). **Finding it:** (1) if `CLAUDE.md` holds nothing but one import line `@<file>` (e.g. `@AGENTS.md` or `@CONTEXT.md`), the contract is `<file>` (**pointer form**); (2) else `CLAUDE.md` itself, when it carries the `Plumbline:` stamp (projects born under v1.2 or older); (3) else `AGENTS.md`. Every read and write of the project contract goes to that file. A pointer file is never edited. |

**Every generated report under `Plumbline/` carries `_YYYY-MM-DD_HH-MM`** (hyphens) — so reruns sort by time and never overwrite a prior run. Blueprint **stamps** use `HH:MM` (colon — they are text, not filenames). The append-only decision log stays date-only (`[feature]_YYYY-MM-DD.md`).

**Times come from the clock.** Read the date and time when you write the file or stamp (e.g. `date +%Y-%m-%d_%H-%M` in a POSIX shell, `Get-Date -Format yyyy-MM-dd_HH-mm` in PowerShell); never estimate or invent one. A skill with no shell (surveyor) takes the time from its caller. Run directly with no time given, it writes `00-00` for the time and says so in the report; if that name is taken it raises the minutes (`00-01`, `00-02`, …) until the name is free.

---

## §9 — Document classes (surveyor)
<!-- audience: surveyor -->

| Class | Identified by | Has `**Done when:**`? |
|---|---|---|
| **Feature spec** | `**Done when:**` items | yes — checked for drift and test backing |
| **Reference doc** | lives in `Planning/reference/` | no — definitional; check only that its terms still match code/specs |
| **Architecture doc** | `Plumbline/architecture.md` | no — check only that the modules it names still exist |

---

## §10 — Contract & lifecycle terms
<!-- audience: scaffold, adopt, architect, inspector, homeowner, walkthrough -->

| Term | Definition |
|---|---|
| **the project contract** | The per-project file scaffold or adopt writes and every skill reads: identity, stack, commands (Test, Run/demo, Style, Lint), change rules, folder map, Plumbline version stamp. Which file it is: §8, **Finding it**. Skills call it "the project contract" and never assume a file name. |
| **Contract file** | The file scaffold and adopt write the project contract into. In order: (1) a root instruction file that already exists is kept: the file a `CLAUDE.md` pointer names, else a `CLAUDE.md` or `AGENTS.md` that already has content (append the missing sections, never overwrite); (2) else the file the caller, or instructions already loaded in the session (a workspace rule), name as the home for project instructions (e.g. `CONTEXT.md`); (3) else `AGENTS.md`, the name most agent hosts load on their own. Whenever the contract file is not `CLAUDE.md` and no `CLAUDE.md` exists, also write `CLAUDE.md` as the single line `@<file>` so Claude Code loads the same contract. Never guess a name nobody gave. |
| `[pending — architect]` | Placeholder scaffold leaves in the project contract for **Stack** and **Commands**. **architect** fills them when it writes the first spec — the one time architect writes to the contract. walkthrough must route an unfilled placeholder to Recommendations, **never fill it**. |
| `Style` / `Lint` | Two **Commands** lines in the project contract. `Style:` names the project's style (the stack's standard, e.g. PEP 8); Plumbline carries no style rules of its own. `Lint:` is the command that checks it (e.g. `ruff check .`), or `none` with a reason. **architect** fills both on a fresh scaffold; **adopt** detects them from the project's existing config. **builder** runs Lint at the start (failures already there, in files the feature did not add, are the *lint baseline*; a file the feature added has none) and at every slice checkpoint, where a new failure in a file the slice touched blocks like a red test. **inspector** runs it once at final sign-off; a failure in a file the feature touched is a finding. **walkthrough** runs it in its baseline. |
| `UI evidence tool` | A **Commands** line in the project contract — `- UI evidence tool: <tool>` (e.g. `playwright (python)`) — that **architect** adds when the spec calls for a browser UI and **inspector** reads to choose its capture engine. Match the key exactly: inspector greps the literal `UI evidence tool` (no hyphen). |
| `History` mode | A project contract field — `git` (**default**) or `none`. `git`: scaffold inits git, every change ends in a commit, history is the git log. `none`: no git; history is the dated artifact trail (`Plumbline/` — decisions, reports, and blueprint stamps) — a full audit trail, no per-file diffs, no manual changelog. scaffold sets it; the Change-rules terminal step and homeowner's closing file-list both branch on it. |
| **Quick Path / Full Path** | The change-rules in the project contract. Quick Path: no files added/removed/renamed (new *test* files excepted), no schema/core-logic change → edit, test, commit. Full Path: everything else → spec, code, test, inspect, decision doc, commit. |
| **Build mode / Maintain mode** | Build = idea → verified code (scaffold → architect → foreman → builder → inspector). Maintain = keep built code honest (surveyor, inspector, walkthrough). |
| **adopt (brownfield bootstrap)** | The existing-project counterpart to **scaffold**. Lays the single `Plumbline/` machinery folder + `Planning/` skeleton into a repo that already has code (non-destructively), **detects and fills** Stack/Commands from the real project rather than leaving `[pending]`, sets History from the repo (`git` if already a git repo), and asks where the project's existing spec docs live. It does not write specs itself: it records that source location and hands to **architect** in *adapt mode*, which ingests those docs + the code into Plumbline specs under `Planning/specs/` (the originals are left untouched as reference). Runs once, at first onboarding. |
| **Orchestrator** | A skill that sequences others without reimplementing them: **homeowner** (build), **walkthrough** (maintain). |
