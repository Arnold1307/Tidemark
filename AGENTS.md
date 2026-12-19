# Agent instructions

Read [the engineering guide](docs/engineering-guide.md) and all four Tidemark specifications before editing.

- Treat metrics, dashboards, and impact statements as proposed unless backed by implementation and data evidence.
- Preserve traceability between definitions, source events, requirements, and architecture.
- Keep provenance, aggregation, time window, and interpretation explicit; do not infer causation from correlation.
- Never add real company metrics or personal performance data.
- Validate Markdown links and run `git diff --check`; do not claim runtime tests.

Use the [Tidemark spec-change skill](.agents/skills/tidemark-spec-change/SKILL.md) and [read-only reviewer](.agents/agents/tidemark-spec-reviewer.md).

