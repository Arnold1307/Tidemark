# Agent instructions

Read [the engineering guide](docs/engineering-guide.md) and all four Tidemark specifications before editing.

- Code lives in `src/tidemark/`, tests in `tests/`. The specs describe a wider target; the README section "Grenzen" lists what is missing. Keep it truthful.
- Preserve traceability between definitions, source events, requirements, and architecture.
- Keep provenance, aggregation, time window, and interpretation explicit; do not infer causation from correlation.
- Never add real company metrics or personal performance data.
- Run `pytest`, `python demo/run_demo.py` and `git diff --check`; validate Markdown links.

Use the [Tidemark spec-change skill](.agents/skills/tidemark-spec-change/SKILL.md) and [read-only reviewer](.agents/agents/tidemark-spec-reviewer.md).
