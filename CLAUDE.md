@AGENTS.md

# CLAUDE.md

Claude Code loads this file. Shared maintainer facts live in `AGENTS.md` through the import above.

## Claude Code load differences

- Install Claude Code project skills under `~/.claude/skills/<skill>/`.
- Claude Code does not natively read `AGENTS.md`. Keep the `@AGENTS.md` import as the first line of this file.
- In a new Claude Code session, run `/context` to confirm that this file and the imported `AGENTS.md` loaded. A loaded file is not a five-tool runtime verification.
- Other harnesses discover `AGENTS.md` natively or through an explicit read path. Do not treat the Claude `@AGENTS.md` import syntax as universal.

Parser copies, tests, gates, eight skills, version 6.0.0, academic-use terms, and academic fact-protection rules are in `AGENTS.md`.

## Agent skills

### Issue tracker

Use GitHub Issues for specs and tickets. See [issue tracker](docs/agents/issue-tracker.md).

### Triage labels

Use the five default [triage labels](docs/agents/triage-labels.md).

### Domain docs

Use one project glossary and one set of decision records. See [domain docs](docs/agents/domain.md).
