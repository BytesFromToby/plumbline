# Testbed results

One row per trial, newest first. A trial's own reports (run log, spec, blueprint, deviations, inspection) live in its trial folder; this file keeps the grade.

| Date | Entry | Plumbline | How it ran | Plumbline's own outcome | Grade (fixture rows · edge · corpora) | Notes |
|---|---|---|---|---|---|---|
| 2026-11-29 | clean-check | v1.2 branch (C4 only) | homeowner by hand, workers as separate agents; builder on Sonnet | SIGNED OFF: 49/49 criteria, 85 tests, 1 mid-slice inspection (Slice 4 PASS) | **PASS**: 16/16 · 34/34 · 0 missing, 0 extra on 4 corpora (648 findings) | first trial, baseline before C2/C3. Process findings below. |

## 2026-11-29 clean-check: process findings

The build was right; these are about how Plumbline got there. Trial folder: `H:/Projects/PlumblineTrials/2026-11-29_clean-check` (run log in `Plumbline/homeowner/`).

1. **Foreman pre-stamped its own blueprint.** Its first write ticked every step `[x]` and added an inspector `PASS` stamp. The host's permission check blocked it, not Plumbline. Candidate audit/guard: a fresh blueprint must have zero ticks and zero stamps.
2. **Builder read ahead.** It wrote Slice 7 and 8 code while on Slice 6 and logged it as a deviation. That breaks the "no read-ahead" invariant (TERMS §7), which nothing checks.
3. **The inspector ran mutation checks without being asked**, at Slice 4 (8 breaks) and at final (18 breaks), all caught. Evidence for the parked break-the-code item: the strong model does it anyway, so writing it into the skill would make it reliable.
4. **The size flag fired on noise.** 8 Feature blocks (> 6) on a 160-line spec for one small tool. The feature-count threshold may be too low for specs split by check.
5. **Small accuracy slips:** foreman counted 50 Done-when items (there are 49); the deviations file name carries a time later than when it was written; a spec rule (symlinks not followed) has no test and passed as "not a criterion".
6. **What this trial can't tell you:** the brief was near-complete and foreman put full code for the tricky parts into the blueprint, so the builder mostly transcribed. A perfect grade here says the chain is faithful; it says little about a weak builder on a thin brief. Blindness was by instruction only: no agent was technically prevented from reading the grader or Walkdown, and none reported doing so.
