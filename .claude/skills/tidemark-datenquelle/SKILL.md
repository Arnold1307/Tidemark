---
name: tidemark-datenquelle
description: "Datenquelle in Tidemark anbinden oder ändern – neuer Ereignistyp, Git-Tags, simulierte Ereignisse, Personenfelder."
---

# Datenquelle

1. Einlesen gehört in `src/tidemark/sources.py`, Rechnen in `metrics.py`.
2. Personenfelder fallen beim Lesen weg. Enthält die Quelle ein neues Personenfeld, zuerst `PERSONAL` ergänzen und testen.
3. Simulationen und Proben zählen nie mit: `SIMULATED_SOURCES` und `SIMULATED_ENVIRONMENTS` prüfen.
4. Kaputte Zeilen sind ein Fehler mit Datei und Zeilennummer.
5. Sage, was die Quelle nicht hergibt. Tags allein belegen zum Beispiel keine Fehlerrate.

Fertig, wenn ein Test zeigt, dass kein Personenfeld im Ergebnis landet und doppelte Ereignisse das Ergebnis nicht ändern.
