# Tidemark: Engineering- und Spezifikationsleitfaden

## Zweck und aktueller Stand

Tidemark ist ein Kommandozeilen-Werkzeug in Python (`src/tidemark/`) mit Tests und Demo. Die Specs beschreiben ein weiter gefasstes Zielbild. Was davon fehlt oder bewusst anders gelöst ist, steht im [README unter Grenzen](../README.md#grenzen).

## Regeln für den Code

- Python 3.12, so wenig Abhängigkeiten wie möglich. Fertige Werkzeuge aufrufen, nicht nachbauen.
- Neues Verhalten zuerst als Test. `pytest` und `python demo/run_demo.py` müssen grün sein.
- Fehlt ein Beleg, ist das Ergebnis „nicht belegt“, nie „in Ordnung“.
- Fremde Eingaben nie durch eine Shell geben, Geheimnisse und Personendaten nie ausgeben.
- Neue oder geänderte Ereignisse brauchen Schema und Fixture in `sdlc-contracts`.

## Verbindliche Dokumente

Die Spezifikationen unter [`specs/`](../specs/) sind gemeinsam maßgeblich:

1. [Vision und Abgrenzung](../specs/01-vision-und-abgrenzung.md) legt Zweck und Nicht-Ziele fest.
2. [Anforderungen](../specs/02-anforderungen.md) beschreibt erwartete Mess- und Auswertungsfunktionen.
3. [Schnittstellen und Ereignisse](../specs/03-schnittstellen-und-ereignisse.md) definiert Datenverträge und Integrationen.
4. [Architektur und Plan](../specs/04-architektur-und-plan.md) dokumentiert den Entwurf und offene Punkte.

Die [Projektübersicht](overview.svg) hilft bei der Orientierung, ersetzt jedoch keine Datendefinition.

## Änderungsablauf

1. Alle vier Specs lesen und die betroffenen Kennzahlen, Ereignisse und Datenquellen lokalisieren.
2. Für jede Kennzahl Bedeutung, Herkunft, Zeitbezug und Aggregation aus den vorhandenen Entscheidungen ableiten; Unbekanntes als offen markieren.
3. Anforderungen, Events/Schnittstellen und Architektur zusammenführen, wenn sich Datenerfassung oder Interpretation ändert.
4. Keine realen Unternehmenswerte, personenbezogenen Leistungsprofile, produktiven Dashboards oder KI-Wirkungsversprechen erfinden.
5. Links prüfen, `pytest`, `python demo/run_demo.py` und `git diff --check` ausführen.

## Abgrenzung

Die [Demo](local-demo.md) zeigt, was lokal läuft. Metrikdefinitionen müssen mit den erzeugenden SDLC-Komponenten abgestimmt werden; eine Kennzahl ist kein Beleg für Ursache oder Produktivitätswirkung.

## Git-Historie und Pull Requests

Für freigegebene Historienbereinigungen gilt die lokale
[Checkliste](../.agents/skills/git-historienbereinigung/SKILL.md): Zugangsdaten zuerst
sperren oder rotieren, Referenzen und Sicherungen prüfen und GitHub-PR-Refs gesondert behandeln.
