# Testbed: builds Plumbline runs against

A testbed entry is a brief Plumbline builds from, plus a grader the build never sees. It answers one question about Plumbline itself: given the same brief, does a build come out right, and does it still come out right after Plumbline changes?

This is acceptance-test-driven development turned on the framework. The grader is written before the build, from a source the builder can't read, so a build that grades its own work can't pass by accident.

## Entries

| Entry | What gets built | Graded against |
|---|---|---|
| [clean-check](clean-check/) | `cleancheck`: lists unfinished text, dated claims, pinned model IDs and older tool names in a folder of AI instruction files | the "current and clean" check in Walkdown (`stages/02-coded/02.6-builder/clean.py`): its fixture, its answer rows, and its output on real folders |

## Layout of an entry

- `brief.md` and any data files it names: the only things a trial build gets.
- `grader/`: fixtures, answer rows and `grade.py`. **Never copied into the build folder.** Agents in a trial are pointed only at the trial folder.

## Running a trial

1. Make a fresh folder outside this repo, e.g. `H:/Projects/PlumblineTrials/<date>_clean-check/`, and copy in `brief.md` and `clean-patterns.json`. Nothing else.
2. Run Plumbline on it: `homeowner` with the brief, or the skills by hand. Spawn each stage as its **real plugin agent** (`plumbline:scaffold`, `plumbline:architect`, `plumbline:foreman`, `plumbline:builder`, `plumbline:inspector`), so it has exactly the tools it ships with; foreman, for one, has no shell. Trials 1-4 used general-purpose agents told to follow the skill files, which gave every stage every tool. Tell each agent the blind rule: no reading the testbed, the reference implementation, or other trial folders.
3. Grade the result:

```
python testbed/clean-check/grader/grade.py <trial folder> --oracle <walkdown repo> --corpus <walkdown repo>/Fixtures --corpus <walkdown repo>/pre-planning
```

Part 1 (Walkdown's fixture rows) needs nothing else. Parts 2 and 3 need a Walkdown checkout as the oracle; without one they are skipped and the grader says so. The grader also fails a build that writes into the folders it scans.

4. Record the trial in the trial folder's own reports, and its grade in [RESULTS.md](RESULTS.md).

## The grader is checked too

A grader that can't fail proves nothing. Before the first trial, the clean-check grader was run on two reference builds that wrap Walkdown's own code: unchanged, it passed (16/16 rows, 0 differences on every corpus); with the dated-claims check removed, it failed on all three parts.

## Credits

`clean-check/grader/walkdown-clean-repo/` and `answers.json` are copied from Walkdown 0.4.2 (Apache-2.0), and `clean-patterns.json` is generated from Walkdown's `Library/clean.yaml` and `Library/trigger.yaml`.
