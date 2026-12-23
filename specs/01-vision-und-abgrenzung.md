# Tidemark 01: Vision, Kennzahlen und Abgrenzung

> Umsetzungsstand 22.12.2026: Diese Spec beschreibt das Zielbild. Version 0.1.0 setzt einen Teil davon als Kommandozeile um, siehe [README](../README.md#grenzen).

## Dokumentation

[README](../README.md) · [Einführung](../INTRODUCTION.md) · [Architekturbild](../docs/overview.svg)

Status: Entwurf · 12.12.2026 · Löst WS-07 ab (K-1…K-9, A-1…A-6) und ergänzt DORA (WS-22 A-7)

## Problem

1. Die Projekte beschreiben Funktionen, aber keinen gemessenen Nutzen (WS-07). Ohne Ausgangswert lässt sich keine Verbesserung belegen.
2. WS-07 schloss DORA aus, „solange es keinen einheitlichen Deploy-Prozess gibt“. Mit Slipway entsteht dieser Prozess; die Kennzahlen brauchen einen Besitzer.
3. KI verändert die Lieferleistung nicht nur positiv: Der DORA-Bericht 2025 zeigt, dass KI-Nutzung den Durchsatz verbessert, aber weiterhin mit höherer Instabilität einhergeht (mehr Änderungsfehler, mehr Nacharbeit). Eine KI-lastige Kette muss beides messen.

## Ziel

Ein fester, kleiner Satz Kennzahlen wird automatisch aus den Kettenereignissen berechnet, gegen einen Ausgangswert verglichen, auf Teamebene gezeigt und monatlich berichtet, mit ehrlichen Hinweisen zu kleinen Fallzahlen.

## Kennzahlen

### DORA (Stand 2024/2025: fünf Kennzahlen)

| Nr. | Kennzahl | Definition in der Kette | Quelle |
|---|---|---|---|
| D-1 | Deployment-Häufigkeit | Anzahl `release.deployed` (Umgebung `production`) je Dienst und Woche | Slipway |
| D-2 | Durchlaufzeit für Änderungen | Median: erster Commit eines Release-Bereichs → `release.deployed` `production` (Commit-Zeiten aus Git, Bereich aus Ereignis) | Slipway, Git |
| D-3 | Änderungsfehlerrate | Anteil `production`-Deploys, die zu `release.rolled_back` (nicht Probe) oder einem bestätigten Incident (`caused_by_deployment = ja`) führen | Slipway, Phoenix |
| D-4 | Wiederherstellungszeit nach fehlgeschlagenem Deploy | Median: fehlgeschlagener Deploy → Rollback bzw. `incident.resolved` | Slipway, Phoenix |
| D-5 | Nacharbeitsquote (Rework Rate) | Anteil ungeplanter `production`-Deploys wegen Produktionsproblemen (Label `fix` mit `incident_id`) an allen `production`-Deploys | Slipway |

### SDLC- und KI-Kennzahlen (aus WS-07, präzisiert)

| Nr. | Kennzahl | Definition | Quelle |
|---|---|---|---|
| K-1 | Durchlaufzeit Spec | `spec.approved` → erster `release.deployed` `production` mit dieser Spec (WS-07: bis `merge.approved`; beide werden gezeigt) | SpecLab, ACTOR, Slipway |
| K-2 | Review-Wartezeit | `review.completed` → `merge.approved` bzw. erste menschliche Review-Aktion | Prüfstand, ACTOR |
| K-3 | Annahmequote Befunde | akzeptierte / (akzeptierte + verworfene) Prüfstand-Befunde | `review.feedback` |
| K-4 | Falschalarmquote | verworfene mit Grund „falsch“ / alle Befunde | `review.feedback` |
| K-5 | Kriterien-Abdeckung | Anteil Akzeptanzkriterien mit Status `belegt` beim Release | Crucible |
| K-6 | Nachgelagerte Fehler | Incidents mit bestätigtem `spec_ref` binnen 30 Tagen nach Release | Phoenix |
| K-7 | KI-Kosten je Spec | Summe `llm.run`-Kosten je `spec_ref` | company-mcp Gateway |
| K-8 | Nachweis-Vollständigkeit | Anteil Releases ohne Lücken | company-mcp |
| K-9 | Entwicklererfahrung | freiwillige Kurzumfrage (1–5), höchstens einmal je Tag und Person (WS-07 A-6) | ACTOR |
| K-10 | Flaky-Rate | Anteil Läufe mit flaky Tests | Crucible |
| K-11 | Sicherheitslage | offene Schwachstellen `critical/high` in `production` und mittlere Zeit bis Behebung | Aegis |
| K-12 | Nutzen je Idee | gemessener vs. erwarteter Wert der Kennzahl aus `idea.accepted` | Lodestar + Kennzahlquelle |

## Abgrenzung

| Nachbar | Grenze |
|---|---|
| company-mcp | einziger Ereignisspeicher; Tidemark liest über den Feed und speichert nur abgeleitete, neu berechenbare Tabellen. **Vorhanden in company-mcp:** `GET /api/v1/metrics/dora` (`DoraMetrics`, `DoraMetricsService`, `DoraMetricsIntegrationTest`) mit Deployment-Häufigkeit, Fehlerrate und Durchlaufzeit Spec → Deploy. Tidemark übernimmt diese Definitionen als Referenz; nach Gleichstand (Tidemark 02 A-12) wird der company-mcp-Endpunkt abgekündigt, damit Auswertung an einer Stelle liegt. Betriebsmetriken für Prometheus (`ReviewEventMetricsExporter`, `GatewayBudgetMetricsExporter`) bleiben in company-mcp. |
| Sentinel | SLO-Erreichung je Monat kommt fertig vom Sentinel; Tidemark zeigt sie neben DORA, berechnet sie aber nicht |
| Phoenix | liefert bestätigte Deploy-Zuordnung; Tidemark rät nicht selbst |
| Lodestar | liefert erwarteten Nutzen; Tidemark misst nach Release |
| Grafana | Darstellung; Tidemark stellt Daten bereit |

## Recherche: Stand der Praxis

| Quelle / Werkzeug | Erkenntnis | Übernahme |
|---|---|---|
| DORA 2024/2025 | fünf Kennzahlen; Wiederherstellungszeit wandert zu Durchsatz, Nacharbeitsquote neu bei Stabilität; Leistungsklassen entfallen 2025 zugunsten von Teamprofilen | Fünf Kennzahlen, keine „Elite“-Etiketten |
| DORA 2025 zu KI | KI erhöht Durchsatz, korreliert weiter mit Instabilität | KI-Kennzahlen immer neben D-3/D-5 zeigen |
| Apache DevLake | Deploys und Incidents per Webhook; Incident wird dem letzten Deploy davor zugeordnet; DORA-Dashboard fertig | Zuordnungsregel übernehmen (bei Phoenix); DevLake als Vergleich in M3, nicht als Basis (zweite Datenhaltung, Go/MySQL-Stack) |
| SPACE / DevEx | Produktivität mehrdimensional; Umfragen gehören dazu | K-9 als freiwillige Kurzumfrage |
| Betriebsverfassung | Leistungs- und Verhaltenskontrolle ist mitbestimmungspflichtig (§ 87 Abs. 1 Nr. 6 BetrVG) | Teamebene, Mindestgröße 5, Freigabe vor Einführung (WS-07 A-4) |

Quellen: [DORA 2025 Report (PDF)](https://services.google.com/fh/files/misc/2025_state_of_ai_assisted_software_development.pdf), [RedMonk zu DORA 2025](https://redmonk.com/rstephens/2025/12/18/dora2025/), [Thoughtworks zu DORA 2025](https://www.thoughtworks.com/en-ca/insights/articles/the-dora-report-2025--a-thoughtworks-perspective), [Apache DevLake – DORA](https://devlake.apache.org/docs/DORA), [DevLake Webhook](https://devlake.apache.org/docs/Plugins/webhook).

## Nicht-Ziele

- Keine Produktivitätsmessung pro Person, keine Ranglisten.
- Kein Ziel- oder Bonussystem auf Basis der Kennzahlen.
- Keine Endnutzer-Produktanalytik.
