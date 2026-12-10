# Testbed results

One row per trial, newest first. A trial's own reports (run log, spec, blueprint, deviations, inspection) live in its trial folder; this file keeps the grade.

| Date | Entry | Plumbline | How it ran | Plumbline's own outcome | Grade (fixture rows · edge · corpora) | Notes |
|---|---|---|---|---|---|---|
| 2026-12-10 | clean-check (trial 7) | v1.3 with the trial-6 fixes (`efd53fb`) | real plugin agents, homeowner by hand; builder on Sonnet; ruff as Lint from the first slice | SIGNED OFF with **no fix cycle**: 96/96 automated criteria, 2 human-required (1 evidenced, 1 owed), 116 tests; Slices 3, 4 and 7 PASS first time; final PASS first time; 5 probes, 0 failed; lint clean | **PASS on the stricter grader**: 16/16 · 34/34 · 0 missing, 0 extra on the corpora | checks the trial-6 fixes; findings below |
| 2026-12-10 | clean-check (trial 6) | v1.3 branch (`b915e47`): contract in `AGENTS.md`, self-contained skill folders, inspector probes | real plugin agents (`plumbline:*`), homeowner by hand; builder on Sonnet; a linter added mid-build | SIGNED OFF after 3 fix cycles: 86/86 criteria, 99 tests; Slice 2 FAIL then PASS, Slice 4 FAIL then PASS, final FAIL (8 lint) then PASS; 5 probes per final inspection, 0 failed; 22 `seen`, 0 `import only`, 10 `n/a` | **PASS on the stricter grader**: 16/16 · 34/34 · 0 missing, 0 extra on the corpora | first trial of v1.3 and first with a real linter; findings below |
| 2026-11-29 | clean-check (trial 5) | v1.2 code-free blueprint + assumption tags (`a1bd401`) | **real plugin agents** (`plumbline:*`); builder on Sonnet; precise brief | SIGNED OFF: 69/69 criteria, 80 tests, Slice 4 PASS mid-build, Slice 10 swept at final; 14 `seen`, 1 `import only`, 9 `n/a` | **PASS on the stricter grader**: 16/16 · 34/34 · 0 missing, 0 extra on 4 corpora | first code-free blueprint; findings below |
| 2026-11-29 | clean-check (trial 4) | v1.2 with trial-3 fixes (`7a8cc6b`) | same as trials 1-3 | Phase 3 DRIFTED once (spec contradicted the brief's frontmatter rule); owner chose re-run architect; then SIGNED OFF: 60/60 criteria, 93 tests, 2 mid-slice inspections PASS; 10 `seen`, 10 `n/a`, 0 `import only` | PASS on the grader as first run; **FAIL (1 extra) on the stricter grader** | brief ambiguity, see below |
| 2026-11-29 | clean-check (trial 3) | v1.2 branch with trial-2 fixes (`8c97409`) | same as trials 1-2 | SIGNED OFF: 51/51 criteria, 60 tests; Slice 2 FAILED once, fixed in 1 cycle, then PASS; 12 `seen`, 5 `n/a — negative test`, 2 `n/a — sabotage step` | **PASS**: 16/16 · 34/34 · 0 missing, 0 extra on 4 corpora (648 findings) | checks the trial-2 fixes; findings below |
| 2026-11-29 | clean-check (trial 2) | v1.2 branch, finished (`bee802e`) | same as trial 1 | SIGNED OFF: 47/47 criteria, 56 tests, 2 mid-slice inspections (Slices 1 and 3 PASS); 14 `Red: seen`, 1 `n/a` | **PASS**: 16/16 · 34/34 · 0 missing, 0 extra on 4 corpora (648 findings) | C3 check; findings below |
| 2026-11-29 | clean-check | v1.2 branch (C4 only) | homeowner by hand, workers as separate agents; builder on Sonnet | SIGNED OFF: 49/49 criteria, 85 tests, 1 mid-slice inspection (Slice 4 PASS) | **PASS**: 16/16 · 34/34 · 0 missing, 0 extra on 4 corpora (648 findings) | first trial, baseline before C2/C3. Process findings below. |

## 2026-12-10 clean-check trial 7: the trial-6 fixes

Trial folder: `H:/Projects/PlumblineTrials/2026-12-10_fix-check` (it began as the fix check below and was then built to the end). Same brief. The spec and blueprint came from the fixed architect and foreman; ruff was the Lint command from the start. The same caveat as trial 6 applies: the agent definitions in the session predate the v1.3 restructure.

**Against trial 6:**

| | Trial 6 | Trial 7 |
|---|---|---|
| Spec review | DRIFTED once, architect re-run | faithful as written |
| Criteria | 86, all automated | 98: 96 automated, 2 human-required |
| Blueprint | 546 lines, 8 slices, 2 flagged | 647 lines, 9 slices, 3 flagged |
| Tests | 99 | 116 |
| Mid-build inspections | 2, both FAIL first | 3, all PASS first |
| Final inspection | FAIL (8 lint), then PASS | PASS |
| Fix cycles | 3 | 0 |
| Grade | PASS | PASS |

**All seven trial-6 fixes showed up working:**
1. **Literal reading:** unclosed frontmatter was applied literally in the spec; no spec re-run.
2. **No rule without a check:** junctions had an automated test planned from the start (including the loop), and the slice that failed in trial 6 passed first time against real junctions, symlinks and locked files. Symbolic links were a `[human-required]` item, and the final inspector captured its evidence.
3. **Compound rules:** breaking "same character" alone and "at least as long" alone each turned its own test red.
4. **Lint baseline:** with no baseline for the feature's own files, ruff blocked the builder at six checkpoints (15 errors in all) and it fixed each in place. Lint was clean at final, so the extra cycle trial 6 needed did not happen.
5. **Count words:** "drop one" was pinned for the carriage return and the byte-order mark; breaking either turned a test red.
6. **Inspector cleanup:** four inspectors each listed what they created and removed it by exact path. Two sentinel files planted in the shared scratch folder, matching the patterns deleted in trial 6, were still there at the end.
7. **Uncommitted build and reverts:** no inspector reported the uncommitted tree. The sabotage step's revert was checked by hash comparison against an outside copy.

**New findings** (none fixed):
1. **A rule that applies to both ends of a pair was only tested on the opening end.** The Slice 7 inspector found two breaks that left the suite green: a tab beside the *closing* frontmatter dashes, and an over-indented *closing* fence. The code is right. It passed the slice and noted them, where the trial-6 inspector failed a slice for the same kind of gap. Two things to settle: foreman's "each condition has its own failing case" should also say "at each place the rule applies", and inspector should treat an unguarded Build condition the same way every time.
2. **A `[human-required]` item can be impossible on the machine.** S5 asks for a run on a real Python 3.10; none is installed, so it stays owed and the build is signed off with it open. That is the designed behaviour, but an orchestrator has no way to tell "awaiting a person" from "cannot be done here".
3. **Inspectors still see past their read-set.** Two mid-slice inspectors reported that one blueprint read returned later slices, or that the demo run echoed spec lines because the tool scans its own project. Both said so and did not act on it.
4. **The order of same-line findings follows the data file's key order,** which the spec fixes separately. Right with the shipped data; a note for architect.

**Cost.** Roughly 1.2M tokens by the harness's count for scaffold, two architect runs, foreman, four builder runs and four inspections. Foreman was the slowest stage at about 16 minutes.

## 2026-12-10 clean-check trial 6: v1.3

Trial folder: `H:/Projects/PlumblineTrials/2026-12-10_clean-check-6`. Same brief as trial 5. What changed: Plumbline v1.3 (the project contract in `AGENTS.md` with a one-line `CLAUDE.md`, each skill reading `references/terms.md` in its own folder, inspector probes, foreman's read-only plan check), and a linter.

**One caveat about how it ran.** The session that ran the trial had loaded the agent definitions before the v1.3 restructure, so each agent was told in its prompt that its skill file was the authority and where its files now were. The skill files and term slices it read were the v1.3 ones. A run from a fresh session has not been done.

**What the v1.3 changes did:**
- **The contract in `AGENTS.md` worked through every stage.** Scaffold wrote `AGENTS.md` and the pointer with no workspace rule in play. Architect filled Stack and Commands in `AGENTS.md` and left the pointer alone. Foreman, builder and both inspectors found the contract by the TERMS §8 rule and said so.
- **Self-contained folders worked.** Every agent loaded its slice and mode files from its own skill folder.
- **Foreman checked its plan by reading.** 546 lines, 0 code blocks, nothing built or run. It listed three hazards as notes on steps.
- **Probes ran and found nothing wrong.** Each final inspection wrote five probes from the spec with inputs in no committed test (ordering with non-ASCII names, relative folder arguments, interleaved quote styles, repeated model IDs, 19 and then 41 audience paths, doubled byte-order marks). All passed. The second inspector's probes also showed one spec rule is unpinned (finding 5).
- **Lint, first time with a real linter.** Architect wrote `Lint: none` because no linter was installed. The owner had ruff installed during Slice 4 and the contract line was changed to `python -m ruff check .`. From then on: the builder took a baseline of 8 errors, was blocked at checkpoints by 4 new ones in its own files (Slices 5 and 6) and fixed them, and the final inspector counted all 8 baseline errors as findings because every file was the feature's own. The builder cleared them in one fix cycle with code changes only.

**New findings** (all seven fixed on `v1.3` the same day, `9c91d51` and `efd53fb`; 1, 2, 3, 5 and 7 checked by a fresh architect and foreman run, see "Fix check" below; all seven confirmed in trial 7):
1. **Architect again called a literal brief rule "unspecified".** The spec said unclosed frontmatter means no frontmatter; the brief's wording makes it run to the end of the file. The spec review caught it and architect was re-run on that one rule, as in trial 4. Two trials out of six. Candidate: architect reads a rule literally before recording an Assumption against it. (Same caveat as trial 4: the reviewer knows the grader.)
2. **A rule written in a step's Build text, with no test, was broken.** "Linked directories are not followed" held for symlinks and failed for Windows junctions, including an endless loop on a junction that points back at the scanned folder. The spec had said the rule "has no test". The mid-slice inspector found it by driving the tool. Candidate: a rule the spec marks untestable is a `[human-required]` item or an inspector drive, never silence.
3. **A planned fixture left half a rule unproven.** The fence-close test's only other-character line was also too short, so the "same character" condition could be deleted with the suite green. The inspector's extra break found it. The cause was foreman's fixture, which the builder copied faithfully.
4. **A lint baseline can hide a feature's own failures until final.** When Lint changes mid-build, errors in files the feature itself added count as baseline at checkpoints and as findings at final. Both readings follow the skills as written. It cost one extra cycle. Candidate: at the first checkpoint after a Lint change, files the feature added have no baseline.
5. **"Drop one" is unpinned.** Stripping every leading byte-order mark, or every trailing carriage return, leaves all 99 tests green. The built code does the right thing (probes). This is a missing Done-when item for architect.
6. **An inspector cleaned up a shared scratch folder by pattern** (`*.py`, `*_out.txt`) and deleted a file that was not its own. It said so. Candidate: inspector deletes only what it created, by name.
7. **Nothing was committed during the build**, and three inspectors remarked on it. In a by-hand run the commit comes at sign-off. Harmless, but it means a `git diff` check inside a step shows nothing (the one logged Deviation).

**Fix check (2026-12-10).** Folder: `H:/Projects/PlumblineTrials/2026-12-10_fix-check`. The same brief, scaffold then architect then foreman on the fixed skills, no build.
- **Architect, first run:** read unclosed frontmatter literally and pinned "drop one" for the carriage return, but still left its symbolic-link assumption with "no criterion pins this". The rule only spoke of brief rules. It was tightened: an `[output]` Assumption is a rule and gets a criterion (`efd53fb`). That first spec is kept in `H:/Projects/PlumblineTrials/_fixcheck-run1`.
- **Architect, second run (from a fresh scaffold):** 98 criteria, 96 automated and 2 human-required. Unclosed frontmatter applied literally. "Drop one" pinned for the carriage return and for the byte-order mark, each with a two-of-them example. Junctions tested automatically, including one that points back at the scanned folder. Symbolic links are a `[human-required]` item that names the evidence. All 14 `[output]` Assumptions name the item that pins them.
- **Foreman:** 647 lines, 0 code blocks, nothing run. The fence-close rule has one fixture line that breaks "same character" alone and one that breaks "at least as long" alone. It listed every Build rule not tested in its own slice and what covers each, and named two it could not cover (other `OSError` kinds; nine tool-name patterns with no prefix-only miss). The one sabotage step checks its revert by hash comparison against a copy outside the project.
- **Not checked by this run:** the lint-baseline rule (4) and the inspector cleanup rule (6). Trial 7 exercised both.

**Cost.** By the harness's count the sixteen agent runs used about 1.3M tokens. That figure is not measured the same way as trial 5's 0.64M and includes one spec re-run and three fix cycles, so the two are not comparable.

## 2026-11-29 clean-check trial 5: the code-free blueprint

Trial folder: `H:/Projects/PlumblineTrials/2026-11-29_clean-check-5`. Three things changed at once, so read the comparison with that in mind: the code-free blueprint, the real plugin agents (each stage has only its shipped tools; foreman has no shell), and the corrected brief.

| | Trials 1-4 | Trial 5 |
|---|---|---|
| Blueprint | 483-1,607 lines, near-verbatim code | 537 lines, 0 code blocks (one-line signatures only) |
| Foreman | ~180-215k tokens, ~12-16 min, twice dry-built the tool | ~138k tokens, ~13 min, could not run code |
| Builder | copied code; 1-3 min per run | wrote all the code (Sonnet); ~2.5 and ~3.5 min |
| Whole run (all agents) | ~1.0-1.4M tokens | ~0.64M tokens |
| Stricter grade | trial 3 PASS; 1, 2, 4 FAIL by 1 | **PASS** |

**What it shows:** an economy builder given exact tests, inputs, expected results and addresses, but no code, wrote a tool that matches the reference on every case, first time. The premise that precise targets (not dictated code) are what make a cheap builder reliable held here. Part of the token saving comes from the real agents' smaller tool sets (scaffold alone went from ~83k to ~30k), so the blueprint change can't take all the credit.

**Assumption tags:** architect tagged 12 of 16 assumptions `[output]` and 4 `[form]`. None of the 12 turned out wrong against the reference this time; the precise brief left less room.

**New findings** (all four fixed on `v1.2` 2026-11-30, one commit; not yet re-run in a trial):
1. **The builder reported "no decisions of my own" while making one**: it couldn't see a separator character in the blueprint and assumed U+2028 without logging it. With code-free steps the builder makes more choices, and "how" choices aren't deviations; but a guess about *what* a step asked for is, and it went unlogged. (It also listed three genuine how-choices in its final report, which is the right shape.)
2. **The final `[inspect]` slice ended with `BUILD_COMPLETE`**, not a mid-slice stop, so its inspection happened at final sign-off as a deferred sweep. That's within the rules (the final slice is always inspected), but it means flagging the final slice `[inspect]` adds nothing.
3. **A blueprint rule contradicted itself** ("any letter case" in the builder instructions, "case-sensitive" in the guard-test step). Harmless here; foreman's sanity check doesn't look for contradictions between its own lines.
4. **`n/a` reasons drifted from the TERMS wording** (e.g. "stub already returns model", "guard test proven in Step 2"). The inspector accepted them; the token set may need a `stub` and a `guard` reason.

## The grader got stricter after trial 4

Trial 4's spec read the brief's `Name tool` form as a plain substring, while Walkdown requires whole words. No case in the grader's corpora told the two apart, so every trial graded PASS. Two edge cases were added to the generated corpus (`Call the SubTask tool, then the Task tools.`, and a dated line plus `` `Task` `` inside unclosed frontmatter), and all four trials were re-graded. Walkdown's own code still passes.

| Trial | Stricter grade | Why |
|---|---|---|
| 1 | FAIL, 1 extra | spec: "nothing is required after `tool` (`Task tools` matches)" |
| 2 | FAIL, 1 extra | spec: "a word boundary, the name, one space, `tool`" (no boundary after) |
| 3 | PASS | spec: "`tool` must end at a word boundary" |
| 4 | FAIL, 1 extra | spec: "`Name tool` is a literal substring with no word boundary" |

The cause is the brief: "as `Name tool`, or as `Name(` with a word boundary before it" doesn't say where the boundary applies. Each architect recorded its reading as an Assumption ("Confirm if wrong") and homeowner accepted it as a cheap edit, which is the process working as designed: a person reading the assumptions would have caught it. The brief is now explicit (whole words for `Name tool`). The unclosed-frontmatter case passes in all four; in trial 4 that is because Phase 3 sent the spec back.

## 2026-11-29 clean-check trial 4: process findings

Trial folder: `H:/Projects/PlumblineTrials/2026-11-29_clean-check-4`. Same brief (before the fix above), same models, v1.2 with the trial-3 fixes.

**What the trial-3 fixes did:**
- **Every brief rule pinned:** architect reported all brief rules covered; quote trimming and fences now have criteria.
- **Import-only red:** foreman planned stubs in Slices 1-3 and ordered the build so tests observe through checks already built. Every red run failed on an assertion; 0 `import only` marks were needed.
- **Building ahead:** none reported, within or across slices.

**New findings:**
1. **Homeowner's spec review caught a real misread before any code.** The spec said a file whose line 1 is `---` with no closing line has no frontmatter, contradicting the brief. Verdict DRIFTED, owner chose re-run architect, which fixed only that rule. The stricter grader shows the original reading would have produced wrong output. (Caveat: the homeowner in these trials also wrote the brief and knows the grader.)
2. **Recorded assumptions carry real risk when nobody reads them.** The `Name tool` reading was recorded and accepted, and it was wrong against the reference. In an unattended run, "Confirm if wrong" only helps if a person confirms. Candidate: homeowner's closing report lists the assumptions that change observable output separately from cosmetic ones.
3. **Foreman built the whole tool in a scratch copy to test its plan** (as in trial 1). It caught a real hazard, but it's the builder's job done early and doubles the build cost.
4. **A criterion example can be too lucky.** The model-order criterion's sample listed IDs in the same order as the patterns, so a pattern-order bug would pass. The final inspector caught it with a break.

## 2026-11-29 clean-check trial 3: process findings

Trial folder: `H:/Projects/PlumblineTrials/2026-11-29_clean-check-3`. Same brief, same models, v1.2 with the five trial-2 fixes.

**All five trial-2 fixes showed up working:**
- Scaffold ended `SCAFFOLDED`, and homeowner routed on it.
- No size flag on a 9-feature, 163-line spec (the old threshold of 6 would have fired).
- Foreman named every negative test up front; builder recorded 5 `n/a — negative test` marks, and paired "no finding" tests with a positive control where it could.
- Both planned sabotage steps ran as normal steps and were reverted; recorded as `n/a — sabotage step`.
- The deviations file was named with the clock time (11-49, matching the clock), and the builder's Red counts matched the blueprint exactly.
- The final inspector ran its break-the-code check on every test without a `seen`, plus a spot check of `seen` tests. Every break turned its test red.

**New findings** (2-4 fixed on `v1.2` the same day, `ed15144` and `5c1bfcc`; not yet re-run in a trial):
1. **The first FAIL in three trials, and the mid-slice inspection paid for itself.** The builder logged Deviations saying it had written non-ASCII characters as `\u` escapes (a blueprint rule), but a byte scan found literal characters in four `.py` files. Behavior was correct; the written record was false. Fixed in one fix-mode cycle and re-passed by a fresh inspector. This is the kind of claim-vs-code gap the independent inspector exists for.
2. **The builder built ahead inside a slice again** (wrote Step 8's file during Step 7, then moved it aside to recreate Step 7's state, and logged it as a deviation). Two trials out of three, despite the rule added after trial 1. A rule alone doesn't hold an economy builder; a check would (e.g. inspector comparing each step's files against what that step's Build names). *Fixed by narrowing the rule instead: code for a later slice, or code written before its test's red run, stays banned; batching code steps inside a slice after their tests are red is allowed and logged. The red evidence is what the rule protects, and the blanket version was broken 2 times in 3.*
3. **A `seen` from `ModuleNotFoundError` proves little.** Most red runs failed on a missing module, which shows the test calls the code, not that its assertions catch wrong behavior. Both inspectors said so and read the tests anyway. Candidate rule: a Red mark should come from an assertion failure against a stub, or be treated like `n/a` (break-the-code applies). *Fixed: such runs are marked `**Red:** import only`, inspector break-checks them, and foreman prefers a stub first.*
4. **Small coverage gaps passed final**: `~~~` fences and quote trimming have no committed test (the Slice 2 re-inspector noted both; the spec's Done-when items don't demand them directly). *Fixed upstream: architect pins every brief rule with a criterion, and homeowner's spec review treats an unpinned rule as drift.*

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
