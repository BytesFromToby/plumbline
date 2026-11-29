# Testbed results

One row per trial, newest first. A trial's own reports (run log, spec, blueprint, deviations, inspection) live in its trial folder; this file keeps the grade.

| Date | Entry | Plumbline | How it ran | Plumbline's own outcome | Grade (fixture rows · edge · corpora) | Notes |
|---|---|---|---|---|---|---|
| 2026-11-29 | clean-check (trial 2) | v1.2 branch, finished (`bee802e`) | same as trial 1 | SIGNED OFF: 47/47 criteria, 56 tests, 2 mid-slice inspections (Slices 1 and 3 PASS); 14 `Red: seen`, 1 `n/a` | **PASS**: 16/16 · 34/34 · 0 missing, 0 extra on 4 corpora (648 findings) | C3 check; findings below |
| 2026-11-29 | clean-check | v1.2 branch (C4 only) | homeowner by hand, workers as separate agents; builder on Sonnet | SIGNED OFF: 49/49 criteria, 85 tests, 1 mid-slice inspection (Slice 4 PASS) | **PASS**: 16/16 · 34/34 · 0 missing, 0 extra on 4 corpora (648 findings) | first trial, baseline before C2/C3. Process findings below. |

## 2026-11-29 clean-check trial 2: process findings

Trial folder: `H:/Projects/PlumblineTrials/2026-11-29_clean-check-2`. Same brief, same models, finished v1.2.

**What the v1.2 changes did:**
- **C3 red before green works.** Every one of the 14 test-writing steps carries `**Red:** seen` with a failure line that matches the real red run, and both inspectors used the marks as evidence. Foreman put every test step before its code with the expected failure written in.
- **C2 handled the stdlib-only case.** Architect set `Style: PEP 8` and `Lint: none (stdlib only, no linter installed)`; builder and inspector skipped Lint and said so. A project with a real linter is still untested.
- **Trial 1's two failures did not recur.** The blueprint came back unmarked, and the builder built only the current step.
- **A leaner plan was enough.** The blueprint was 483 lines (trial 1: 1,009) with 56 tests (trial 1: 85), and the grade is still perfect.

**New findings** (all five fixed on `v1.2` the same day, commits `68dc757` to `8bc60c7`; not yet re-run in a trial):
1. **Negative tests can't go red first.** *Fixed: builder records `n/a — negative test: [names]`; inspector's break-the-code check now runs on every test without a `seen`.* A "gives no finding" test passes before any code exists (4 such tests here), and the per-step Red mark hides it. Both inspectors proved them by breaking code on a scratch copy. Options: an explicit `**Red:** n/a — negative test` per such test, or the break-the-code check written into the inspector skill.
2. **Guard tests need a sabotage step**, and the contract half-forbids it. Foreman planned a "break it, show the guard fails, revert" step for the static safety tests. The builder ran it openly and it worked, but the builder skill says "never fake a red run (e.g. by breaking the code on purpose and then restoring it)". The rule should say a planned, visible, reverted sabotage step that proves a guard is allowed; manufacturing a Red mark is not. *Fixed: builder runs planned sabotage steps as normal steps; foreman plans one after guard tests.*
3. **The builder's self-report is not exact.** It claimed 17 `Red: seen`; the blueprint holds 14. Its deviations file again carries a time later than when it was written (both trials). The marks in the blueprint were right; the summary was not. Filenames should take `HH-MM` from the clock. *Fixed: TERMS §8 "times come from the clock"; surveyor takes its time from the caller.*
4. **The size flag fired again** on feature count alone (7 > 6) for a 184-line spec. Two trials out of two. *Fixed: feature-count trigger raised from 6 to 10; line limits unchanged.*
5. **Scaffold has no status token** (both trials), so homeowner routes on prose. *Fixed: `SCAFFOLDED` / `SCAFFOLD_STOPPED` and `ADOPTED` / `ADOPT_STOPPED` in TERMS §4.*

The build was right; these are about how Plumbline got there. Trial folder: `H:/Projects/PlumblineTrials/2026-11-29_clean-check` (run log in `Plumbline/homeowner/`).

1. **Foreman pre-stamped its own blueprint.** Its first write ticked every step `[x]` and added an inspector `PASS` stamp. The host's permission check blocked it, not Plumbline. Candidate audit/guard: a fresh blueprint must have zero ticks and zero stamps.
2. **Builder read ahead.** It wrote Slice 7 and 8 code while on Slice 6 and logged it as a deviation. That breaks the "no read-ahead" invariant (TERMS §7), which nothing checks.
3. **The inspector ran mutation checks without being asked**, at Slice 4 (8 breaks) and at final (18 breaks), all caught. Evidence for the parked break-the-code item: the strong model does it anyway, so writing it into the skill would make it reliable.
4. **The size flag fired on noise.** 8 Feature blocks (> 6) on a 160-line spec for one small tool. The feature-count threshold may be too low for specs split by check.
5. **Small accuracy slips:** foreman counted 50 Done-when items (there are 49); the deviations file name carries a time later than when it was written; a spec rule (symlinks not followed) has no test and passed as "not a criterion".
6. **What this trial can't tell you:** the brief was near-complete and foreman put full code for the tricky parts into the blueprint, so the builder mostly transcribed. A perfect grade here says the chain is faithful; it says little about a weak builder on a thin brief. Blindness was by instruction only: no agent was technically prevented from reading the grader or Walkdown, and none reported doing so.
