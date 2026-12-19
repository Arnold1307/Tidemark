# Tidemark: Engineering- und Spezifikationsleitfaden

## Zweck und aktueller Stand

Tidemark beschreibt Wirkungsmessung, DORA-/SDLC-Kennzahlen und KI-Wirkung. Das Repository enthält Entwurfsdokumente, keine ausführbare Analytics-Anwendung. Kennzahlen und Dashboards in den Specs sind nicht als gemessene Unternehmensresultate oder produktive Datenquellen zu lesen.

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
5. Links prüfen und `git diff --check` ausführen; dieses Repo hat keine Analytics-Runtime zum Testen.

## Abgrenzung

Der [lokale Testumfang](local-demo.md) beschreibt den tatsächlichen Inhalt. Metrikdefinitionen müssen mit den erzeugenden SDLC-Komponenten abgestimmt werden; eine Kennzahl ist kein Beleg für Ursache oder Produktivitätswirkung.

