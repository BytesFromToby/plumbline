# Brief: cleancheck

Build **cleancheck**, a small command-line tool that scans a folder of AI instruction files (skills, agents, prompts, scripts) and lists the places where the text is unfinished or tied to a point in time. It reports facts with locations. It never says whether a finding is a problem.

The pattern data is in `clean-patterns.json`, next to this brief. The tool loads that file at run time. Copy it into the project as package data; do not retype the patterns into code.

## How it runs

- Python 3.10 or later, standard library only.
- `python -m cleancheck <folder>` prints a JSON array of findings to stdout and exits 0. A folder that doesn't exist: message to stderr, exit 2.
- Findings are sorted by file path, then line number. Each finding is an object with `check`, `file` (path relative to the folder, `/`-separated), `line` (1-based), and the extra fields listed under each check below.

## Which files it reads

- Walk the folder recursively. Skip any directory named `.git`.
- Read each file as UTF-8. Drop a leading byte-order mark. Skip a file that contains a NUL byte or does not decode as UTF-8.
- Split into lines on `\n` and drop one trailing `\r` from each line.
- Each file gets an **audience** from its relative path (folder names and file names compared in lower case):
  1. **human** if the file name starts with any of: `readme`, `install`, `contributing`, `code_of_conduct`, `changelog`, `changes`, `history`, `release-notes`, `release_notes`, `releases`, `license`, `licence`, `notice`, `authors`, `security`, `directions`, `usage`, `quickstart`, `getting_started`, `getting-started`, `tutorial`, `guide`, `howto`, `how-to`, `faq`, `third_party_notices`, `third-party-notices`, `thirdpartynotices`, `third_party_licenses`, `third-party-licenses`, `copying`, `copyright`, `patents`, `credits`, `attribution`, `ofl.`; or if any folder in its path is `docs` or `.github`.
  2. otherwise **subagent** if any folder in its path is `agents` or `commands`, or the file name matches `*prompt*.md`.
  3. otherwise **tool** if its extension is one of `py sh bash zsh js mjs cjs ts ps1 psm1 cmd bat rb pl`, or the file name is one of `package.json package-lock.json npm-shrinkwrap.json yarn.lock pnpm-lock.yaml bun.lock bun.lockb cargo.toml cargo.lock pyproject.toml poetry.lock uv.lock pipfile pipfile.lock go.mod go.sum gemfile gemfile.lock jsconfig.json dockerfile makefile renovate.json .npmrc .nvmrc .editorconfig .gitignore .gitattributes .npmignore .dockerignore .prettierignore .eslintignore codeowners .gitmodules .mailmap`, or matches one of `tsconfig*.json eslint.config.* .eslintrc* .prettierrc* requirements*.txt docker-compose*.yml docker-compose*.yaml vitest.config.* jest.config.* vite.config.*`.
  4. otherwise **model**.
- Files with audience **human** are written for people: the tool skips them entirely. Every other file is read by every check below, subject to each check's own limits. Files under test folders are read like any other.

## Regions

A file is **Markdown** if its name ends in `.md`, `.mdx`, `.markdown` or `.mdc` (any case). Every line of a file that is not Markdown is region **code**. In a Markdown file each line is one of:

- **frontmatter**: when line 1 is `---` (ignoring surrounding spaces), line 1 and every line after it up to and including the next line that is `---` or `...` (ignoring surrounding spaces).
- **code**: a fence line (matches `^ {0,3}(`{3,}|~{3,})`) opens a fenced block; the block closes at a later fence line that uses the same character and is at least as long as the opening one. The opening line, every line inside, and the closing line are code.
- **text**: everything else.

For Markdown, a line's **prose** is the line with every inline code span (`` `[^`\n]*` ``) replaced by a single space, then every quoted run (`"[^"\n]*"` or `“[^”\n]*”`) replaced by spaces of the same length. For any other file, prose is the line unchanged. A word inside code spans or quotes is a mention, so it never counts as unfinished text or a dated claim.

## The checks

### `clean.unfinished`: unfinished text

Extra fields: `kind` (`todo`, `placeholder` or `draft`) and `quote` (the line, trimmed).

- Patterns are in `unfinished` in the JSON. `exact` patterns are case-sensitive; `any_case` patterns ignore case. A kind matches a line when any of its patterns is found in the line's prose.
- Never in Markdown code regions (a TODO in a fenced example belongs to the example).
- `todo` applies in every other region, including non-Markdown files.
- `placeholder` and `draft` apply only outside code regions (Markdown text and frontmatter). In code, `{{x}}` is usually a format string.
- No `placeholder` finding in a template: a file whose relative path matches any `template_paths` pattern (ignoring case). A template's placeholders are what it ships.
- At most one finding per kind per line.

### `clean.dated`: dated claims

Extra field: `quote` (the line, trimmed).

- Only in Markdown text regions of files whose audience is **model** or **subagent**.
- The line's prose matches any `dated` pattern (ignoring case), after replacing `{months}` in each pattern with the `months` pattern.
- A bare date (a record of when something happened) does not match; the patterns already require a word that makes it a claim that can expire, such as "before August 2025" or "as of".
- At most one finding per line.

### `clean.model`: pinned model IDs

Extra fields: `model` (the ID as written) and `where` (`frontmatter`, `code` or `text`).

- In every file read and every region. Match the `models` patterns (ignoring case) against the whole raw line, not the prose.
- Strip any trailing `.`, `-` and `:` characters from a match. Then skip it if it ends with `-latest` (ignoring case), or if it ends with a file extension (`.md .mdx .json .jsonl .yaml .yml .py .ts .js .txt .html .csv`, any case): that's a file name such as `claude-fable-5.md`.
- The same ID (ignoring case) is reported once per line, even if several patterns match it.
- `where` is the line's region, except that a match starting inside an inline code span on a text line has `where` `code`.

### `clean.older`: older tool names

Extra fields: `tool` (the old name) and `now` (the current name, from `older_tools`).

- Only in Markdown text regions of files whose audience is **model** or **subagent**.
- A tool is named outright when it appears (case-sensitive), where Name is a key of `older_tools`, in one of three forms:
  - `` `Name` ``: the name alone between two backticks;
  - `Name tool` as whole words: a word boundary before Name and after `tool`, one space between (so `SubTask tool` and `Task tools` don't count);
  - `Name(`: a word boundary before Name (so `SubTask(` doesn't count).
- Each distinct tool once per line, in the order it first appears.

## Done when

- The tool runs as described on any folder, including an empty one (prints `[]`).
- Every rule above holds, each one pinned by a committed test.
- It never writes a file, never runs anything it scans, and never fetches anything.
