# Agent instructions

Read [the engineering guide](docs/engineering-guide.md) and all four Tidemark specifications before editing.

- Code lives in `src/tidemark/`, tests in `tests/`. The specs describe a wider target; the README section "Grenzen" lists what is missing. Keep it truthful.
- Preserve traceability between definitions, source events, requirements, and architecture.
- Keep provenance, aggregation, time window, and interpretation explicit; do not infer causation from correlation.
- Never add real company metrics or personal performance data.
- Run `pytest`, `python demo/run_demo.py` and `git diff --check`; validate Markdown links.

Use the [Tidemark spec-change skill](.agents/skills/tidemark-spec-change/SKILL.md) and [read-only reviewer](.agents/agents/tidemark-spec-reviewer.md).

## Agents and skills for this code

Read the matching file before you start; Claude Code loads them by itself.

| File | Use for |
|---|---|
| [`tidemark-kennzahl`](.claude/skills/tidemark-kennzahl/SKILL.md) | Skill: Kennzahl in Tidemark ergänzen oder ihre Berechnung ändern |
| [`tidemark-datenquelle`](.claude/skills/tidemark-datenquelle/SKILL.md) | Skill: Datenquelle in Tidemark anbinden oder ändern |
| [`tidemark-aussage-reviewer`](.claude/agents/tidemark-aussage-reviewer.md) | Agent: Prüft Kennzahlen und Berichte aus Tidemark auf falsche Aussagen, Statistikfehler und personenbezogene Daten |
