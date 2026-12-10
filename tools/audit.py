#!/usr/bin/env python3
"""Plumbline contract audit (deterministic pass).

Checks the framework's own skills and agents against the conventions TERMS.md
encodes -- the mechanical half of the hybrid auditor. It never judges semantics
(that is the optional LLM pass); it only checks things that have a single right
answer, so it can run in CI and cannot itself hallucinate.

Checks:
  1. Frontmatter  -- every SKILL.md / agent .md has parseable frontmatter with
                     `name` + `description`, and no unquoted colon-space in a
                     value (the YAML break that silently drops all frontmatter).
  2. Contract load -- every skill loads its own slice, references/terms.md.
  3. Resolvable    -- every ${CLAUDE_PLUGIN_ROOT}/<path> reference in an agent, and
                     every references/ or assets/ path in a skill, points at a
                     file that actually exists.
  4. Skill names   -- every `run/spawn/call **name**` invocation names a real skill.
  5. Terms slices  -- every skills/<skill>/references/terms.md matches what
                     TERMS.md's audience lines generate (stale or missing slices
                     are findings), and adopt's copy of the contract template
                     matches scaffold's.
  6. Skill standard -- every SKILL.md header uses only the six Agent Skills fields
                     (agentskills.io/specification), with a valid `name` matching its
                     folder and the spec's length limits; Plumbline also requires
                     `license`, `compatibility` and `metadata.version`.
  7. Version       -- plugin.json, TERMS.md, the contract template stamp and every
                     skill's metadata.version name the same suite version.
  8. Self-contained -- no skill file depends on ${CLAUDE_PLUGIN_ROOT}, so a skill
                     folder works in any host that reads Agent Skills.

`python tools/audit.py --write-terms` regenerates each skill's references/terms.md
from TERMS.md (and adopt's template copy), then runs the full audit. Run it after any TERMS.md edit and commit
the slices; plain `audit.py` (as in CI) only verifies, never writes.

Exit code 0 = clean, 1 = findings (CI-friendly). Stdlib only.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # tools/ -> repo root
TERMS_MD = ROOT / "TERMS.md"
OLD_TERMS_DIR = ROOT / "terms"  # pre-v1.3 home of the slices; must not come back
SKILLS_DIR = ROOT / "skills"

PLUGIN_ROOT_REF = re.compile(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\s`)\"'\]]+)")
SECTION_HEAD = re.compile(r"^## §(\d+)[^\n]*$", re.MULTILINE)
AUDIENCE = re.compile(r"<!--\s*audience:\s*([a-z, -]+?)\s*-->")
INVOCATION = re.compile(r"(?:run|spawn|invoke|calls?)\s+\*\*([a-z][a-z-]+)\*\*", re.IGNORECASE)
FM_LINE = re.compile(r"^([A-Za-z_][\w-]*):(?:\s+(.*))?$")  # value may be empty (`metadata:`)
FM_NESTED = re.compile(r"^\s+([A-Za-z_][\w-]*):\s+(.*)$")

# Agent Skills standard (https://agentskills.io/specification): the six fields a
# SKILL.md header may carry, and the limits it sets. Agents (agents/*.md) use the
# Claude Code subagent format instead and are not checked against this.
SKILL_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
SKILL_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
# Plumbline's own rule on top of the standard: every skill declares these.
PLUMBLINE_REQUIRED = ("license", "compatibility")
PLUGIN_JSON = ROOT / ".claude-plugin" / "plugin.json"
CONTRACT_TEMPLATE = ROOT / "skills" / "scaffold" / "assets" / "contract-template.md"
TEMPLATE_COPIES = (ROOT / "skills" / "adopt" / "assets" / "contract-template.md",)
SLICE_REL = "references/terms.md"
LOCAL_REF = re.compile(r"`((?:references|assets)/[^\s`]+)`")

findings = []  # (check, path, line, message)


def add(check, path, line, message):
    findings.append((check, path.relative_to(ROOT).as_posix(), line, message))


def line_of(text, idx):
    return text.count("\n", 0, idx) + 1


def frontmatter_block(text):
    """Return (lines, start_line) for the YAML frontmatter, or (None, 0)."""
    if not text.startswith("---"):
        return None, 0
    end = text.find("\n---", 3)
    if end == -1:
        return None, 0
    block = text[text.index("\n") + 1 : end]
    return block.splitlines(), 2


def check_frontmatter(path, text):
    lines, start = frontmatter_block(text)
    if lines is None:
        add("frontmatter", path, 1, "no parseable YAML frontmatter block")
        return
    keys = set()
    for i, raw in enumerate(lines):
        m = FM_LINE.match(raw)
        if not m:
            continue
        key, value = m.group(1), (m.group(2) or "").strip()
        keys.add(key)
        quoted = len(value) >= 2 and value[0] in "\"'" and value[-1] == value[0]
        if not quoted and re.search(r":\s", value):
            add(
                "frontmatter",
                path,
                start + i,
                f"`{key}:` value has an unquoted colon-space -- YAML drops all "
                f"frontmatter at runtime (quote it or use an em-dash)",
            )
    for required in ("name", "description"):
        if required not in keys:
            add("frontmatter", path, start, f"frontmatter missing `{required}`")


def unquote(value):
    if len(value) >= 2 and value[0] in "\"'" and value[-1] == value[0]:
        return value[1:-1]
    return value


def skill_header(text):
    """Return (top-level {key: (value, line)}, metadata {key: value}, start) for a SKILL.md."""
    lines, start = frontmatter_block(text)
    top, meta = {}, {}
    if lines is None:
        return None, None, 0
    in_meta = False
    for i, raw in enumerate(lines):
        m = FM_LINE.match(raw)
        if m:
            key = m.group(1)
            top[key] = (unquote((m.group(2) or "").strip()), start + i)
            in_meta = key == "metadata" and not (m.group(2) or "").strip()
            continue
        n = FM_NESTED.match(raw)
        if n and in_meta:
            meta[n.group(1)] = unquote(n.group(2).strip())
    return top, meta, start


def check_skill_standard(path, text):
    """SKILL.md headers follow the Agent Skills standard (plus Plumbline's required fields)."""
    top, meta, start = skill_header(text)
    if top is None:
        return  # check_frontmatter already reported it
    for key, (_value, line) in top.items():
        if key not in SKILL_FIELDS:
            add("skill-standard", path, line,
                f"`{key}:` is not an Agent Skills header field "
                f"(allowed: {', '.join(sorted(SKILL_FIELDS))}); put extra data under `metadata:`")
    name = top.get("name", ("", start))[0]
    if name and (not SKILL_NAME.match(name) or len(name) > 64):
        add("skill-standard", path, top["name"][1],
            "`name` must be 1-64 lowercase letters, digits and single hyphens")
    if name and name != path.parent.name:
        add("skill-standard", path, top["name"][1],
            f"`name: {name}` does not match its folder `{path.parent.name}`")
    desc, line = top.get("description", ("", start))
    if len(desc) > 1024:
        add("skill-standard", path, line, f"`description` is {len(desc)} characters (max 1,024)")
    comp, line = top.get("compatibility", ("", start))
    if len(comp) > 500:
        add("skill-standard", path, line, f"`compatibility` is {len(comp)} characters (max 500)")
    for required in PLUMBLINE_REQUIRED:
        if not top.get(required, ("", 0))[0]:
            add("skill-standard", path, start, f"Plumbline skills declare `{required}:` -- missing or empty")
    if not meta.get("version"):
        add("skill-standard", path, start, "Plumbline skills declare `metadata:` / `version:` -- missing")
    return meta.get("version")


def check_versions(skill_versions):
    """One suite version everywhere: plugin.json, TERMS.md, the contract stamp, every skill."""
    try:
        import json
        full = json.loads(PLUGIN_JSON.read_text(encoding="utf-8"))["version"]
    except (OSError, ValueError, KeyError):
        add("version", PLUGIN_JSON, 1, "plugin.json has no readable `version`")
        return
    suite = ".".join(full.split(".")[:2])  # 1.2.0 -> 1.2
    for path, pattern, label in (
        (TERMS_MD, r"^\*\*Version:\*\* v(\d+\.\d+)", "TERMS.md **Version:**"),
        (CONTRACT_TEMPLATE, r"^Plumbline: v(\d+\.\d+)", "contract template `Plumbline:` stamp"),
    ):
        text = path.read_text(encoding="utf-8") if path.exists() else ""
        m = re.search(pattern, text, re.MULTILINE)
        if not m:
            add("version", path, 1, f"{label} not found")
        elif m.group(1) != suite:
            add("version", path, line_of(text, m.start()),
                f"{label} is v{m.group(1)}; plugin.json says {full} (suite v{suite})")
    for path, version in skill_versions:
        if version and version != suite:
            add("version", path, 1, f"metadata.version is {version}; suite is {suite} (plugin.json {full})")


def check_load_line(path, text):
    if SLICE_REL not in text:
        add("contract-load", path, 1,
            f"skill never loads {SLICE_REL} -- runs blind to its contract slice")


def check_self_contained(path, text):
    """A skill file names nothing outside its own folder: no plugin-root variable,
    and every references/ or assets/ path it names exists beside it."""
    for m in re.finditer(r"\$\{CLAUDE_PLUGIN_ROOT\}", text):
        add("self-contained", path, line_of(text, m.start()),
            "skill file uses ${CLAUDE_PLUGIN_ROOT} -- name a path inside the skill's own folder")
    for m in LOCAL_REF.finditer(text):
        rel = m.group(1).rstrip(".,;:)*")
        if not (path.parent / rel).exists():
            add("resolvable", path, line_of(text, m.start()),
                f"reference {rel} does not resolve inside {path.parent.name}/")


def check_resolvable(path, text):
    for m in PLUGIN_ROOT_REF.finditer(text):
        rel = m.group(1).rstrip(".,;:)`*")
        if not (ROOT / rel).exists():
            add("resolvable", path, line_of(text, m.start()),
                f"reference ${{CLAUDE_PLUGIN_ROOT}}/{rel} does not resolve to a file")


def check_invocations(path, text, skill_names):
    for m in INVOCATION.finditer(text):
        name = m.group(1).lower()
        if name not in skill_names:
            add("skill-name", path, line_of(text, m.start()),
                f"invokes **{name}**, which is not a known skill")


GENERATED_HEADER = (
    "<!-- GENERATED from TERMS.md by `python tools/audit.py --write-terms` -- do not edit.\n"
    "     This is {skill}'s slice of the Plumbline contract: the preamble plus every\n"
    "     section whose audience line names it. TERMS.md is the source of truth. -->\n\n"
)


def parse_terms(skill_names):
    """Split TERMS.md into (preamble, [(section_no, audience, body)]).

    Every `## §N` section must carry an `<!-- audience: skill, skill -->` line
    in its first three lines, naming only real skills. Violations are findings;
    a section without a valid audience is skipped (so the staleness check will
    also flag every slice until the audience line is fixed).
    """
    if not TERMS_MD.exists():
        add("terms-gen", TERMS_MD, 1, "TERMS.md not found -- nothing to generate slices from")
        return None, []
    text = TERMS_MD.read_text(encoding="utf-8")
    heads = list(SECTION_HEAD.finditer(text))
    if not heads:
        add("terms-gen", TERMS_MD, 1, "no `## §N` sections found -- cannot generate slices")
        return None, []

    def strip_separator(chunk):
        return re.sub(r"\n-{3,}\s*$", "", chunk.rstrip()).rstrip()

    preamble = strip_separator(text[: heads[0].start()])
    sections = []
    for i, head in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        body = strip_separator(text[head.start():end])
        first_lines = "\n".join(body.splitlines()[:3])
        m = AUDIENCE.search(first_lines)
        if not m:
            add("terms-gen", TERMS_MD, line_of(text, head.start()),
                f"section §{head.group(1)} has no `<!-- audience: ... -->` line -- "
                f"the generator cannot route it into any slice")
            continue
        audience = {s.strip() for s in m.group(1).split(",") if s.strip()}
        unknown = sorted(audience - skill_names)
        if unknown:
            add("terms-gen", TERMS_MD, line_of(text, head.start()),
                f"section §{head.group(1)} audience names unknown skill(s): {', '.join(unknown)}")
            audience -= set(unknown)
        sections.append((int(head.group(1)), audience, body))
    return preamble, sections


def render_slice(skill, preamble, sections):
    parts = [GENERATED_HEADER.format(skill=skill) + preamble]
    parts += [body for _no, audience, body in sections if skill in audience]
    return "\n\n---\n\n".join(parts) + "\n"


def check_terms_slices(skill_names, write=False):
    """Generate (--write-terms) or verify the per-skill terms/ slices."""
    preamble, sections = parse_terms(skill_names)
    if preamble is None:
        return
    for skill in sorted(skill_names):
        expected = render_slice(skill, preamble, sections)
        out = SKILLS_DIR / skill / SLICE_REL
        if write:
            out.parent.mkdir(exist_ok=True)
            out.write_text(expected, encoding="utf-8", newline="\n")
        elif not out.exists():
            add("terms-stale", out, 1,
                "slice missing -- run `python tools/audit.py --write-terms` and commit")
        elif out.read_text(encoding="utf-8") != expected:
            add("terms-stale", out, 1,
                "slice does not match TERMS.md -- run `python tools/audit.py --write-terms` "
                "and commit (never edit slices by hand)")
    if OLD_TERMS_DIR.exists():
        for stray in sorted(OLD_TERMS_DIR.glob("*.md")):
            add("terms-stale", stray, 1,
                "slice in the old root terms/ folder -- slices live in "
                "skills/<skill>/references/terms.md now; delete it")
    # adopt carries a generated copy of scaffold's contract template
    if CONTRACT_TEMPLATE.exists():
        source = CONTRACT_TEMPLATE.read_bytes()
        for copy in TEMPLATE_COPIES:
            if write:
                copy.parent.mkdir(exist_ok=True)
                copy.write_bytes(source)
            elif not copy.exists() or copy.read_bytes() != source:
                add("terms-stale", copy, 1,
                    "copy of the contract template is missing or differs from "
                    "skills/scaffold/assets/contract-template.md -- run "
                    "`python tools/audit.py --write-terms` and commit")


def main():
    write_terms = "--write-terms" in sys.argv[1:]
    skills = sorted((ROOT / "skills").glob("*/SKILL.md"))
    agents = sorted((ROOT / "agents").glob("*.md"))
    if not skills:
        print(f"No skills found under {ROOT/'skills'} -- run from the plugin repo.")
        return 2
    skill_names = {p.parent.name for p in skills}

    check_terms_slices(skill_names, write=write_terms)

    skill_versions = []
    for path in skills:
        text = path.read_text(encoding="utf-8")
        check_frontmatter(path, text)
        skill_versions.append((path, check_skill_standard(path, text)))
        check_load_line(path, text)
        check_invocations(path, text, skill_names)
    for path in sorted(SKILLS_DIR.glob("*/*.md")):  # SKILL.md plus mode files
        check_self_contained(path, path.read_text(encoding="utf-8"))

    for path in agents:
        text = path.read_text(encoding="utf-8")
        check_frontmatter(path, text)
        check_resolvable(path, text)
        check_invocations(path, text, skill_names)

    check_versions(skill_versions)

    print(f"Plumbline contract audit -- {ROOT}")
    print(f"Skills: {len(skills)} | Agents: {len(agents)}"
          + (" | slices regenerated" if write_terms else "") + "\n")

    if not findings:
        print("OK - clean: skills and agents conform to the contract.")
        return 0

    by_check = {}
    for check, path, line, msg in findings:
        by_check.setdefault(check, []).append((path, line, msg))
    for check in sorted(by_check):
        print(f"[{check}]")
        for path, line, msg in by_check[check]:
            print(f"  x {path}:{line} -- {msg}")
        print()
    print(f"{len(findings)} finding(s) across {len(by_check)} check(s).")
    return 1


if __name__ == "__main__":
    sys.exit(main())
