---
name: tidemark-spec-change
description: Use when changing Tidemark metric definitions, measurement sources, events, analytics requirements, or architecture.
---

# Tidemark spec change

Read [the engineering guide](../../../docs/engineering-guide.md) and the four documents in [`specs/`](../../../specs/).

## Checklist

1. Identify the metric, event/source, population, and decision it is intended to support.
2. Preserve requirement IDs and update data contracts and architecture when collection or interpretation changes.
3. State provenance, time window, aggregation, and limitations using only approved facts; mark gaps as open.
4. Do not create real company performance data or imply causation/AI impact without evidence.
5. Compare each claim with `src/` and the README section "Grenzen": the specs describe more than the code does. Run `pytest`, `python demo/run_demo.py` and `git diff --check`, and check Markdown links.

