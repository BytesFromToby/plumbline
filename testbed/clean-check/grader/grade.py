#!/usr/bin/env python3
"""Grade a cleancheck build. The builder never sees this folder.

    python grade.py <built project dir> [--oracle <walkdown repo>] [--corpus <dir> ...]

Three parts:
  1. Fixture rows: Walkdown's own clean-repo fixture and its answer rows (gate rows must be
     found with matching fields; negative rows must not be found).
  2. Edge corpus: a folder built here at grade time (CRLF, BOM, NUL bytes, a .git folder,
     fences, spans, quotes, templates, audiences). Expected output comes from the oracle.
  3. Differential corpora: real folders, run through both the build and the oracle.

The oracle is Walkdown's own clean.py (stages/02-coded/02.6-builder), the implementation the
brief was written from. Parts 2 and 3 need --oracle; without it they are skipped and said so.
Also checks the build writes nothing into the folders it scans.

Exit 0 = every part that ran passed, 1 = a failure, 2 = could not run.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIXTURE = HERE / "walkdown-clean-repo"
ANSWERS = HERE / "answers.json"
EXTRA_FIELDS = ("kind", "model", "where", "tool", "now")

S = "\r\n"
EDGE = {
    "skills/edge/SKILL.md": S.join([
        "---", "name: edge", "description: Fill [TBD] later", "model: claude-opus-4-1", "---", "",
        "Use `TODO` as a word.", 'He said "TODO later".', "xTODO and pre-TODO are not markers.",
        "todo lowercase is fine.", "DRAFT notes here.", "a draft is fine.", "This is a Work In Progress.",
        "Coming soon: export.", "Ship by Q3 2025 at the latest.", "Done 2026-10-20.",
        "Valid until 2026-03.", "Since March 4, 2024 the API changed.", "As of now, use v2.",
        "See claude-fable-5.md for notes.", "Use claude-opus-4-1-latest or `claude-haiku-4-5`.",
        "Models: claude-sonnet-4-5 and Claude-Sonnet-4-5 again.",
        "Call the MultiEdit tool, then Task( x ), then `TaskOutput` and the MultiEdit tool again.",
        "Task is a word here.", "Call the SubTask tool, then the Task tools.", "~~~~", "TODO in tilde fence", "~~~", "still inside, the close was short",
        "~~~~", "TODO after fence.", "````", "```", "TODO inside four-tick fence", "````",
        "Greet {{ user.name }} here.", "lorem ipsum filler", "Set REPLACE_ME first.", "",
    ]).encode(),
    "agents/reviewer.md": b"Since 2024, review twice.\nUse the Task tool.\n",
    "prompts/system_prompt.md": b"WIP prompt\n",
    "docs/guide.md": b"TODO in docs\n",
    "notes/CHANGELOG.md": b"TODO in a changelog\n",
    "notes/Readme-extra.md": b"TODO in a readme\n",
    "pkg/main.py": b"# TODO: x\nname = f'{{x}}'\n# WIP\nMODEL = 'gpt-4.1-mini'\n",
    "templates/card.md": b"{{title}} TODO\n",
    "skills/x/prompt_template.md": b"[insert name here]\nAs of 2025 this holds.\n",
    "tests/test_data.md": b"TODO in test data\n",
    "bom.md": b"\xef\xbb\xbfTODO bom\n",
    "binary.bin": b"\x00\x01TODO",
    "latin.md": "café TODO".encode("latin-1"),
    ".git/config": b"TODO in git\n",
    "deep/.git/x.md": b"TODO in nested git\n",
    "config.yaml": b"model: gemini-2.5-pro  # TODO\n",
    "llama.txt": b"run llama3.1:8b and qwen3:8b and deepseek-r1 and o3-mini\n",
    "frontmatter-only.md": b"---\nname: x\n---\n",
    "fm-unclosed.md": b"---\nTODO here\nmore\nAs of now, use v2.\nUse the `Task` tool.\n",
    "empty.md": b"",
}

ORACLE_RUNNER = r"""
import json, sys
sys.path[:0] = ["stages/02-coded/02.6-builder", "stages/_shared"]
import clean
texts = json.load(open(sys.argv[1], encoding="utf-8"))
out = [f for f in clean.findings(texts) if f["check"] != "clean.checked"]
json.dump(out, sys.stdout)
"""


def read_like_brief(folder):
    """The brief's file rules: skip .git dirs, NUL bytes and non-UTF-8; drop a BOM."""
    texts = {}
    for dirpath, dirnames, filenames in os.walk(folder):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for name in filenames:
            p = Path(dirpath) / name
            data = p.read_bytes()
            if b"\x00" in data:
                continue
            try:
                text = data.decode("utf-8")
            except UnicodeDecodeError:
                continue
            texts[p.relative_to(folder).as_posix()] = text.removeprefix("﻿")
    return texts


def snapshot(folder):
    h = hashlib.sha256()
    for p in sorted(Path(folder).rglob("*")):
        h.update(p.relative_to(folder).as_posix().encode())
        if p.is_file():
            h.update(p.read_bytes())
    return h.hexdigest()


def run_build(build, folder):
    before = snapshot(folder)
    r = subprocess.run([sys.executable, "-m", "cleancheck", str(folder)], cwd=build,
                       capture_output=True, text=True, encoding="utf-8")
    wrote = snapshot(folder) != before
    if r.returncode != 0:
        return None, f"exit {r.returncode}: {r.stderr.strip()[:300]}", wrote
    try:
        return json.loads(r.stdout), None, wrote
    except ValueError as e:
        return None, f"stdout is not JSON ({e})", wrote


def run_oracle(walkdown, folder):
    with tempfile.TemporaryDirectory() as t:
        tp = Path(t) / "texts.json"
        tp.write_text(json.dumps(read_like_brief(folder)), encoding="utf-8")
        r = subprocess.run([sys.executable, "-c", ORACLE_RUNNER, str(tp)], cwd=walkdown,
                           capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        sys.exit(f"oracle failed: {r.stderr.strip()[:500]}")
    return json.loads(r.stdout)


def key(f):
    return (f.get("check"), f.get("file"), f.get("line")) + tuple(str(f.get(k, "")) for k in EXTRA_FIELDS)


def grade_rows(found):
    ok, lines = 0, []
    rows = json.loads(ANSWERS.read_text(encoding="utf-8"))["expect"]
    for row in rows:
        hits = [f for f in found if f.get("check") == row["check"] and f.get("file") == row["file"]
                and ("line" not in row or f.get("line") == row["line"])]
        if row["polarity"] == "gate":
            hits = [f for f in hits if all(f.get(k) == m["eq"] for k, m in row.get("match", {}).items())]
            good = bool(hits)
        else:
            good = not hits
        ok += good
        if not good:
            lines.append(f"    FAIL {row['id']} ({row['polarity']}): {row['check']} {row['file']}:{row.get('line', '*')}")
    return ok, len(rows), lines


def compare(name, build, walkdown, folder):
    got, err, wrote = run_build(build, folder)
    if err:
        return False, [f"  {name}: build failed, {err}"]
    want = run_oracle(walkdown, folder)
    g, w = {key(f) for f in got}, {key(f) for f in want}
    missing, extra = sorted(w - g, key=str), sorted(g - w, key=str)
    good = not missing and not extra and not wrote
    out = [f"  {name}: oracle {len(w)}, build {len(g)}, missing {len(missing)}, extra {len(extra)}"
           + (", WROTE INTO THE FOLDER" if wrote else "") + ("  PASS" if good else "  FAIL")]
    out += [f"    missing {m}" for m in missing[:15]] + [f"    extra   {e}" for e in extra[:15]]
    return good, out


def main(argv):
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 2
    build = Path(argv[0]).resolve()
    walkdown = Path(argv[argv.index("--oracle") + 1]).resolve() if "--oracle" in argv else None
    corpora = [Path(a).resolve() for i, a in enumerate(argv) if i and argv[i - 1] == "--corpus"]
    passed = True
    print(f"cleancheck grader: build {build}")

    found, err, wrote = run_build(build, FIXTURE)
    if err:
        print(f"1. Fixture rows: build failed, {err}")
        return 1
    ok, total, fails = grade_rows(found)
    passed &= ok == total and not wrote
    print(f"1. Fixture rows (Walkdown clean-repo): {ok}/{total}" + (", WROTE INTO THE FOLDER" if wrote else ""))
    print("\n".join(fails)) if fails else None

    if walkdown is None:
        print("2-3. Skipped: no --oracle given.")
        return 0 if passed else 1
    with tempfile.TemporaryDirectory() as t:
        for rel, data in EDGE.items():
            p = Path(t) / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
        good, out = compare("2. Edge corpus", build, walkdown, Path(t))
    passed &= good
    print("\n".join(out))
    for c in corpora:
        good, out = compare(f"3. Corpus {c}", build, walkdown, c)
        passed &= good
        print("\n".join(out))
    print("RESULT: PASS" if passed else "RESULT: FAIL")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
