# Einstieg in Tidemark

Tidemark soll Wirkung auf Basis von Ereignissen und Git-Zeiten messen: DORA-,
SDLC- und KI-Kennzahlen werden für Dienste, Teams oder Portfolio aggregiert.
Es ist weder Ereignisspeicher noch Werkzeug zur Personenbewertung.

![Geplanter Tidemark-Fluss](docs/overview.svg)

## Stand und erster Schritt

Dieses Repository enthält **Entwürfe, keinen Tidemark-Code**. CLI, Datenbank,
Dashboard und Bericht sind geplant und hier noch nicht ausführbar. Echte
Release- und Incident-Daten sind Voraussetzung für belastbare Aussagen;
Simulationen dürfen Produktionszahlen nicht verfälschen.

1. [Vision und Kennzahlen](specs/01-vision-und-abgrenzung.md) für Ziele und Grenzen lesen.
2. [Anforderungen](specs/02-anforderungen.md) zu Mindestgröße, Simulationen und Mitbestimmung beachten.
3. [Berechnungsregeln](specs/03-schnittstellen-und-ereignisse.md) und [Meilensteine](specs/04-architektur-und-plan.md) lesen; Definitionen und Datenverfügbarkeit vor jeder Auswertung prüfen.

Teamsichten benötigen eine dokumentierte Freigabe; kleine Gruppen werden nicht
ausgewertet. Ein bestehender DORA-Endpunkt in company-mcp ist Referenz, nicht
die bereits realisierte Tidemark-Auswertung.

## Dokumentation

[README](README.md) · [Architekturbild](docs/overview.svg) ·
[Vision und Kennzahlen](specs/01-vision-und-abgrenzung.md) ·
[Anforderungen](specs/02-anforderungen.md) ·
[Schnittstellen](specs/03-schnittstellen-und-ereignisse.md) ·
[Plan](specs/04-architektur-und-plan.md)

## Lokale Testdaten

Dieses Spezifikations-Repository enthält keine laufende Anwendung, Nutzerkonten
oder erzeugte Metrik-Datensätze. Geplante Kennzahlen sind keine lokalen
Messwerte; siehe [docs/local-demo.md](docs/local-demo.md).

## Engineering-Leitfaden und Agenten

- [Engineering- und Spezifikationsleitfaden](docs/engineering-guide.md)
- [Agent-Anweisungen](AGENTS.md)
- [Skills](.agents/skills/) und [Agents](.agents/agents/)
