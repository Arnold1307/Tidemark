# Tidemark – Wirkung messen (DORA, SDLC-Kennzahlen, KI-Wirkung)

![Geplanter Mess- und Berichtsfluss](docs/overview.svg)

> **Lokale Testkonten:** Nicht anwendbar. Dieses Repository enthaelt derzeit
> Spezifikationen, keine laufende App oder Login-Seite; Messdaten werden erst
> mit der geplanten Implementierung erzeugt.
> [Lokaler Testdaten- und Funktionsumfang](docs/local-demo.md).

**Einstieg:** [Einführung](INTRODUCTION.md) · [Architekturbild](docs/overview.svg) · [Kennzahlen](specs/01-vision-und-abgrenzung.md) · [Umsetzungsplan](specs/04-architektur-und-plan.md)

> **Name:** Flutmarke am Pegel: zeigt, wie hoch die Wirkung wirklich steht. (Arbeitstitel bis 12.12.2026: Pegel)

> Status: **Entwurf** (Specs zur Freigabe, kein Code) · Phase 12 der SDLC-Kette · Angelegt 12.12.2026 · Herkunft: WS-07, WS-22 A-7 · Entscheidung: `sdlc-plattform/adr/ADR-005-phasenprojekte.md`

## In einfachen Worten

Tidemark beantwortet die Frage, ob sich die ganze Kette lohnt. Werden Änderungen schneller und sicherer ausgeliefert? Kommen weniger Fehler in Produktion an? Was kostet die KI je umgesetzter Spec, und wie viele ihrer Review-Befunde werden angenommen? Tidemark berechnet einen festen Satz Kennzahlen aus den Ereignissen, die ohnehin entstehen. Grundlage sind die fünf DORA-Kennzahlen und die SDLC-Kennzahlen aus WS-07. Gemessen wird nur auf Teamebene, nie für einzelne Personen.

**Beispiel:** Im Monatsbericht für das Team „Shop“ steht: Durchlaufzeit Commit → Produktion im Median 1,8 Tage (Ausgangswert 6 Tage), Änderungsfehlerrate 9 %, Wiederherstellungszeit nach fehlgeschlagenem Deploy 38 Minuten, KI-Kosten je Spec 4,20 €, Annahmequote der Prüfstand-Befunde 71 %. Für `IDEA-42` (Storno) zeigt Tidemark den erwarteten und den gemessenen Nutzen nebeneinander.

## Was Tidemark macht und was nicht

| Macht | Macht nicht |
|---|---|
| DORA: Deployment-Häufigkeit, Durchlaufzeit, Änderungsfehlerrate, Wiederherstellungszeit, Nacharbeitsquote | Eigener Ereignisspeicher (liest company-mcp) |
| SDLC-Kennzahlen K-1…K-9 aus WS-07 (Spec-Durchlauf, Review-Wartezeit, Befund-Annahme, KI-Kosten …) | Leistungsbewertung einzelner Personen |
| Soll/Ist je Idee (erwarteter Nutzen aus Lodestar) | Betriebsüberwachung, SLOs (Sentinel) |
| Ausgangswerte, Verlauf, Konfidenzhinweise, Monatsbericht | Produktanalytik der Endnutzer (Klickpfade o. ä.) |
| Kurzumfrage Entwicklererfahrung (freiwillig, anonym, ab Teamgröße 5) | |

## Stellung in der Kette

```
company-mcp Ereignis-Feed ──► Tidemark (Auswertung) ──► Grafana-Dashboard „Wirkung“, Monatsbericht
Sentinel SLO-Bericht, Lodestar erwarteter Nutzen ──► Tidemark
```

## Specs

| Datei | Inhalt |
|---|---|
| [specs/01-vision-und-abgrenzung.md](specs/01-vision-und-abgrenzung.md) | Problem, Ziel, Kennzahlen, Abgrenzung, Recherche |
| [specs/02-anforderungen.md](specs/02-anforderungen.md) | Anforderungen und Akzeptanzkriterien |
| [specs/03-schnittstellen-und-ereignisse.md](specs/03-schnittstellen-und-ereignisse.md) | Datenquellen, Berechnungsregeln, Ausgaben |
| [specs/04-architektur-und-plan.md](specs/04-architektur-und-plan.md) | Aufbau, Werkzeuge, Meilensteine, Risiken |

## Geplanter Stack

Python 3.12 (Abruf und Berechnung), PostgreSQL 17 (eigene Auswertungstabellen, abgeleitet und jederzeit neu berechenbar), Grafana (Dashboard über Sentinel), Bericht als Markdown/PDF.

## Stand

Nur Specs. company-mcp hat bereits `GET /api/v1/metrics/dora` (drei DORA-Kennzahlen); Tidemark übernimmt die Definitionen und löst den Endpunkt nach einem Gleichstand ab. Tidemark startet erst, wenn `release.deployed` und `incident.*` echt sind (siehe `sdlc-plattform/docs/sdlc-kette.md` Abschnitt 8). Vorher misst er Simulationen.

## Engineering-Leitfaden und Agenten

- [Engineering- und Spezifikationsleitfaden](docs/engineering-guide.md)
- [Agent-Anweisungen](AGENTS.md)
- [Skills](.agents/skills/) und [Agents](.agents/agents/)
