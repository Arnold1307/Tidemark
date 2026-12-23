# Tidemark 03: Datenquellen, Berechnungsregeln und Ausgaben

> Umsetzungsstand 22.12.2026: Diese Spec beschreibt das Zielbild. Version 0.1.0 setzt einen Teil davon als Kommandozeile um, siehe [README](../README.md#grenzen).

## Dokumentation

[README](../README.md) · [Einführung](../INTRODUCTION.md) · [Architekturbild](../docs/overview.svg)

Status: Entwurf · 12.12.2026

## Eingänge

| Quelle | Weg | Verwendet für |
|---|---|---|
| company-mcp Ereignis-Feed | `GET /api/v1/events?after=<cursor>&limit=500` | alle Ereignisse (siehe unten) |
| Git (Repos aus dem Katalog) | `git log --format=%H %ct` über Commit-Bereiche aus `release.deployed` | D-2 (erster Commit) |
| Sentinel | `GET /api/v1/slo-report?month=` | SLO-Erreichung im Bericht |
| Crucible | Ereignis `test.completed`, `test.flaky_detected` | K-5, K-10 |
| Lodestar | Ereignis `idea.accepted` (`expected_outcome`) | K-12 |

Genutzte Ereignistypen: `idea.accepted`, `spec.approved`, `design.approved`, `task.created`, `task.done`, `review.completed`, `review.feedback`, `merge.approved`, `build.completed`, `test.completed`, `test.flaky_detected`, `security.gate_evaluated`, `vulnerability.detected`, `release.deployed`, `release.rolled_back`, `release.blocked`, `incident.opened`, `incident.resolved`, `incident.closed`, `llm.run`.

## Berechnungsregeln (Auszug, verbindlich für Tests)

| Kennzahl | Regel |
|---|---|
| D-2 | Je `release.deployed` (`production`): Commit-Bereich `previous_version..version`; Durchlaufzeit je Commit = Deploy-Zeit − Commit-Zeit; Kennzahl = Median über alle Commits im Zeitraum |
| D-3 | Nenner: `release.deployed` `production` im Zeitraum. Zähler: davon mit `release.rolled_back` (`trigger ≠ probe`) für dieselbe `deployment_id` oder `incident.closed` mit `caused_by_deployment = ja` und gleicher `deployment_id` |
| D-4 | Je fehlgeschlagenem Deploy aus D-3: Zeit bis `release.rolled_back` oder `incident.resolved`, je nachdem, was früher ist |
| D-5 | Anteil `release.deployed` `production` mit Label `fix` und `incident_id` |
| K-1 | je `spec_ref`: `spec.approved.occurred_at` → frühestes `release.deployed` `production`, dessen `spec_refs[]` die Spec enthält |
| K-7 | Summe `llm.run.cost_eur` gruppiert nach `spec_ref.ref`; Läufe ohne `spec_ref` als „ohne Zuordnung“ ausweisen |

## Ausgaben

| Ausgabe | Form | Empfänger |
|---|---|---|
| Sichten `tidemark.v_dora_*`, `tidemark.v_k*` | PostgreSQL (lesend für Grafana) | Grafana (Sentinel) |
| Dashboard „Wirkung“ | Grafana-JSON in diesem Repo, Provisionierung über Sentinel | alle |
| Monatsbericht | `reports/<jahr>-<monat>.md` + PDF | Portfolioverantwortung, company-brain |
| `GET /api/v1/metrics/{kennzahl}?scope=&from=&to=` | REST (lesend) | Lodestar (Soll/Ist), Übersichtsseite |

Tidemark erzeugt keine Ereignisse, die andere Projekte steuern. Optional `metrics.report_published` (nur Ablage), nicht in M1.

## Änderungen bei Nachbarn

- **company-mcp:** Ereignis-Feed (Voraussetzung, gemeinsam mit allen Phasenprojekten).
- **Slipway:** `release.deployed` mit Commit-Bereich, `spec_refs[]`, Label `fix`/`incident_id` (in Slipway-Specs enthalten).
- **Phoenix:** `caused_by_deployment` (in Phoenix-Specs enthalten).
- **ACTOR:** K-9-Kurzumfrage (WS-07 A-6).
- **Portcullis:** App-Rolle `events.read`; Team-Zuordnung von Identitäten (Gruppen) für A-3.
