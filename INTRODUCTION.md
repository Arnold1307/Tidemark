# Einstieg in Tidemark

DORA- und KI-Kennzahlen, die Unsicherheit zeigen und Personen schon beim Einlesen wegwerfen.

1. Die Demo starten: `python demo/run_demo.py`. Sie zeigt den guten und den schlechten Fall.
2. Das Werkzeug auf ein eigenes Repo loslassen: `tidemark git . --from 2026-10-01 --to 2026-12-31`.
3. Bei Interesse in die CI nehmen, siehe [README](README.md#in-github-actions).

Was Tidemark nicht kann, steht im [README unter Grenzen](README.md#grenzen).

## Aufbau

Code in `src/tidemark/`, Tests in `tests/`:

- `cli.py`: Lieferleistung messen, ohne Menschen zu messen. Exit-Codes: 0 in Ordnung, 2 Fehler.
- `metrics.py`: Kennzahlen nach specs/01. Fehlen Daten, steht None im Ergebnis, nie eine Null.
- `report.py`: Bericht als Markdown, HTML und JSON. Durchsatz steht immer neben Stabilität.
- `sources.py`: Ereignisse und Commit-Zeiten einlesen. Personen werden gar nicht erst übernommen.

Die [Specs](specs/) beschreiben das Zielbild und sind weiter gefasst als der Code. Regeln für Änderungen stehen im
[Engineering-Leitfaden](docs/engineering-guide.md).
