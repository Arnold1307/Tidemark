---
name: tidemark-kennzahl
description: "Kennzahl in Tidemark ergänzen oder ihre Berechnung ändern – D-1 bis D-5, K-Werte, Definition, Intervall, Richtung, Bericht."
---

# Kennzahl

1. Definition festhalten: Was zählt, welcher Zeitraum, welche Ereignisse, welche Entscheidung hängt daran?
2. Tests von Hand nachrechenbar anlegen, dazu ein Fall ohne Daten. Fehlende Daten ergeben „nicht messbar“, nie 0.
3. In `src/tidemark/metrics.py` umsetzen. Das Ergebnis hängt nicht von der Reihenfolge der Ereignisse ab.
4. Ändert sich die Bedeutung einer bestehenden Kennzahl, `DEFINITIONS` erhöhen und den Grund daneben schreiben. Sonst vergleicht `--compare` Ungleiches.
5. Bei wenigen Fällen ein Intervall zeigen: `wilson()` für Anteile, `interval()` mit festem Startwert für Mediane.
6. In `src/tidemark/report.py` Richtung (`MORE_IS_BETTER`) und Paar (`PAIRS`) setzen: Durchsatz erscheint nie ohne Stabilität.

Fertig, wenn Markdown, HTML und JSON denselben Wert zeigen und README sowie `CHANGELOG.md` die Definition nennen.
