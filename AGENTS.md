<!-- TRELLIS:START -->
# mini-trellis

This project uses mini-trellis as a memory layer. Working knowledge lives under `.trellis/`:

- `.trellis/spec/` — durable contracts (short markdown; read `index.md` first)
- `.trellis/research/` — cross-task research by recurring question (`<topic>.md`; `README.md` is not a topic)
- `.trellis/workspace/` — per-developer journals

Save project knowledge with `/mini-trellis:remember` (Claude/OpenCode), `/mini-trellis-remember` (Pi/OMP/Kiro/Antigravity/Droid/Trae), `$mini-trellis-remember` (Codex/ZCode), or the `mini-trellis-remember` skill (Cursor and DeepSeek Harness). Before proposing a design, changing existing behavior, or answering how this project does something, use the relevant project knowledge. If the current context is insufficient, check `.trellis/index.md` and open the entries that apply. Use `mini-trellis mem recall` when project documents may fill the remaining gap, or `--source history` for original dialogue. If evidence is still insufficient, try one query rewrite grounded in a project term. Stop when the evidence suffices, and skip lookup for unrelated work. Promote lasting boundaries into spec with `mini-trellis-update-spec`.

When the user confirms or corrects a project rule, save it through remember even without an explicit “remember” request, unless they ask not to save. An agreed future policy is recorded as agreed, not implemented. Save findings with evidence that another task can use for a specific decision. Questions, reviews, ordinary edits and unconfirmed proposals need no new record. New installs write notes without an automatic git commit; use `mini-trellis doctor` to check host wiring and `mini-trellis refresh --dry-run` before refreshing assets.

Keep one current rule in the document that already owns it. Preserve conditions with their rules: “when X, do not Y” must not become “never Y.” Unconfirmed scope, exceptions, and implementation choices stay open or are labeled as inference, not added to the contract.

For a confirmed update, use remember to edit the existing topic, verify the saved section once and finish. A journal entry is optional, including in older installations whose stock mini-memory guide required one. For the same event and outcome, link to the original entry as written. For a separate entry requested by the user or a new milestone worth dating, record it and check the entry/index row. Keep status, tests and next steps in the existing plan or report. Complete these authorized steps in the same turn without asking again between writes. Reuse returned file contents while unchanged instead of repeating reads. Journal-only success is not topic success; report partial writes accurately. New notes follow the requested or discussion language; updates preserve the document language.

For a memory-only update, reply with one short sentence linking the actual files updated; expand for conflicts or partial writes. In a development task, include the links briefly with the requested result. Update affected README/docs/spec/research descriptions, including stale implementation status, in the same turn as the code. This maintenance needs no separate remember request or new journal entry.

When recall excerpts already answer the question with source and qualifiers, cite them and stop. Expand only missing context; do not repeat a lookup or fall back to dialogue-only `search` merely to reconfirm sufficient evidence.

Use project knowledge or supply Markdown/text exports when working with earlier ZCode, Kiro, or OMP conversations. To organize selected past sessions or supplied exports into project knowledge, use `mini-trellis-session-insight`, update existing documents, and preserve sources.

mini-trellis does not create or drive tasks.

Managed by mini-trellis. Edits outside this block are preserved.
<!-- TRELLIS:END -->

# Repository Guidelines

Shared maintainer facts for this repository live in this file.

Claude Code loads this file through the `@AGENTS.md` import in `CLAUDE.md`. Codex, Grok Build, Kimi Code, and OMP (Oh My Pi) discover `AGENTS.md` natively or through an explicit read path. Do not treat the Claude `@AGENTS.md` import syntax as universal.

Project version: **6.0.0** (`pyproject.toml`). License: PolyForm Noncommercial 1.0.0 (`LICENSE`). Noncommercial use only, including academic research and teaching — not for commercial use.

Applicable tools: Claude Code, Codex, Grok Build, Kimi Code, and OMP (Oh My Pi). Naming a tool here is not a runtime verification. Unrun five-tool runtime stays UNVERIFIED.

## Project Structure & Module Organization

Core skill packages live under `academic-writing-skills/`. There are eight skill root directories:

- `latex-paper-en/`
- `latex-thesis-zh/`
- `typst-paper/`
- `bib-search-citation/`
- `paper-audit/`
- `cover-letter/`
- `paper-writing-studio/`
- `academic-defense-beamer/`

Each skill typically contains `SKILL.md`, `scripts/`, `references/`, `examples/`, and optional `agents/`, `templates/`, or `evals/`. `SKILL.md` is the capability and routing source. Public `references/`, `templates/`, `examples/`, and Markdown `agents/` are the detailed rule sources. Automated tests live in `tests/` and in skill-local `academic-writing-skills/*/tests/`. User-facing documentation is in `docs/` with localized content under `docs/zh/`. The docs site is a bilingual mirror; do not infer skill behavior from old docs pages. Maintainer coding guidelines live under `.trellis/spec/`. Use `ref/` for supporting reference material, not product code.

Project-level rules must not use private absolute paths on a maintainer machine.

Maintaining this development repository and installing skills into a paper project are different paths. Skill packages must stay usable after copy into a manuscript repo. Do not depend on this repository’s private absolute paths or a local global tool config.

## Build, Test, and Development Commands

Use `uv` for Python workflows and `just` as the main task runner.

- `just install`: install runtime and dev dependencies with `uv sync --extra dev`.
- `just skills-install`: copy or symlink catalog skills into the current project's agent skill directories. Interactive by default, or pass skill names. GNU-style flags need `just -- skills-install ...`.
- `just check-versions`: run `tests/contracts/test_skill_versions.py`.
- `just lint`: run `ruff format --check` and `ruff check`.
- `just typecheck`: run `pyright`.
- `just test`: run pytest on `tests/` and each `academic-writing-skills/*/tests` directory.
- `just ci`: four steps in this order: `just check-versions`, `just lint`, `just typecheck`, `just test`.
- `just fix`: `ruff format` and `ruff check --fix`.
- `just docs`: start the VitePress docs site locally from `docs/`.
- `just doc-build`: build the static documentation site.

`just ci` has four steps, including `just check-versions`. `just ci` is not only lint, typecheck, and test.

Docs resource gate (not part of `just ci`): `uv run python docs/scripts/check_resource_sync.py`.

## Planning vs implementation

Task-creation or plan approval is not implementation approval. Implementation starts only after reviewed artifacts and `task.py start` (or the platform equivalent). Cheaper models must not self-expand scope. Stay inside the approved file and test boundary. Escalate when a new interface appears, the change crosses unapproved directories, an academic conclusion changes, or a failure falls outside the plan.

## Academic fact protection

These constraints apply across all skills:

1. Never modify content inside `\cite{}`, `\ref{}`, `\label{}`, math environments (LaTeX), or `@cite`, `<label>`, `$...$` (Typst).
2. Never fabricate bibliography entries, author names, venue names, or experimental results.
3. Never change protected terminology without explicit permission (see each skill's `references/FORBIDDEN_TERMS.md`).
4. Output changes as diff/suggestion blocks with severity and priority fields. Tag source as `[Script]` (automated) or `[LLM]` (agent judgment).

## Coding Style & Naming Conventions

Target Python 3.10+ and keep code compatible with the repository’s `pyright` and `ruff` settings. Follow Ruff’s 100-character line length and default formatter output; run `just fix` before opening a PR when needed. Use `snake_case` for Python modules, functions, and test files, and keep skill directories kebab-cased to match existing package names such as `latex-paper-en`. Prefer small script utilities in `scripts/` over embedding logic in `SKILL.md`.

Pyright uses `typeCheckingMode = "basic"`. Errors fail `just ci`. Existing warnings are a baseline; do not batch-clean them unless a change newly requires a fix.

## Parser copies

Five skills ship `scripts/parsers.py`: `latex-paper-en`, `latex-thesis-zh`, `typst-paper`, `paper-audit`, and `cover-letter`. `bib-search-citation`, `paper-writing-studio`, and `academic-defense-beamer` do not; `academic-defense-beamer` ships a `tex_loader.py` copy from `latex-thesis-zh` instead. `DocumentParser` (ABC) → `LatexParser`, `TypstParser`. Key methods: `split_sections()`, `extract_visible_text()`, `clean_text()`, `get_comment_prefix()`. Keep copies aligned when changing shared behavior. The contract is `tests/contracts/test_parsers_alignment.py` (hash-locked `ALIGNMENTS`; canonical copy = `latex-paper-en`). Per-skill divergences are intentional and documented there — e.g. `latex-thesis-zh` omits `clean_text`, `typst-paper` omits `LatexParser`. Update `ALIGNMENTS` when a divergence is deliberate.

PDF audit uses lazy `pymupdf` (PyMuPDF). The enhanced path also uses optional `pymupdf4llm`.

## Testing Guidelines

Pytest is the test framework. Name files `test_*.py`, test functions `test_*`, and place shared fixtures in `tests/conftest.py`. Add or update tests whenever changing parsing, validation, or report-generation scripts. Run `just test` locally before submitting; use `just ci` for broader verification when touching multiple skills or docs tooling.

`tests/conftest.py` inserts `SCRIPT_DIR_EN` and `SCRIPT_DIR_AUDIT` on `sys.path`. The same file appends `SCRIPT_DIR_ZH` and `SCRIPT_DIR_COVER_LETTER` so those copies do not shadow the canonical EN/AUDIT parsers. Bare imports such as `from parsers import LatexParser` load the EN/AUDIT copies. Cover-letter and academic-defense-beamer tests load scripts with `importlib.util.spec_from_file_location`. academic-defense-beamer compile tests run only with `DEFENSE_COMPILE=1` and XeLaTeX installed. Its Typst Touying compile tests run only with `DEFENSE_TYPST_COMPILE=1`, Typst 0.15.1+, and the simply-ysu-touying, touying, and mitex packages installed locally; they also need PyMuPDF (`uv run --with pymupdf pytest ...`). Preview tests skip without PyMuPDF. Path constants live in `tests.support.paths`.

## Commit & Pull Request Guidelines

Recent history follows scoped Conventional Commit style, often with a Chinese summary, for example `docs: ...` or `refactor(latex-thesis-zh): ...`. Keep commits focused by skill or subsystem. PRs should include a short summary, affected paths, test evidence (`just test` or `just ci`), and screenshots for `docs/` UI changes. Link the relevant issue when one exists.

## Documentation & Contributor Notes

When adding a new skill, mirror the existing layout: `SKILL.md`, executable helpers in `scripts/`, concrete examples, and concise references. Keep docs synchronized across `README.md`, `README_CN.md`, and the VitePress pages when behavior changes.

