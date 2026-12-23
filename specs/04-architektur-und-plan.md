# Tidemark 04: Architektur und Umsetzungsplan

> Umsetzungsstand 22.12.2026: Diese Spec beschreibt das Zielbild. Version 0.1.0 setzt einen Teil davon als Kommandozeile um, siehe [README](../README.md#grenzen).

## Dokumentation

[README](../README.md) · [Einführung](../INTRODUCTION.md) · [Architekturbild](../docs/overview.svg)

Status: Entwurf · 12.12.2026

## Bauen oder einbinden

| Option | Bewertung | Entscheidung |
|---|---|---|
| Apache DevLake | DORA-Dashboard fertig, Webhooks für Deploys/Incidents; aber zweite Datenhaltung (MySQL), eigenes Datenmodell, keine SDLC-Kennzahlen K-1…K-12, keine Teamgrößen-Regel | Vergleichslauf in M3 (Plausibilisierung von D-1…D-4), nicht Basis |
| Four Keys (Google) | nicht mehr aktiv gepflegt, an BigQuery gebunden | nein |
| Kommerziell (LinearB, DX, Swarmia, Jellyfish) | gute DevEx-Sichten, aber Personenbezug, Daten außer Haus | nein |
| DORA in company-mcp weiter ausbauen (`/api/v1/metrics/dora` vorhanden) | schon getestet, aber vermischt Speichern und Auswerten; K-1…K-12, Teamregel und Bericht würden company-mcp weiter vergrößern | Referenz für den Gleichstand (A-12), danach abkündigen |
| **Eigene SQL-Sichten auf abgeleiteten Tabellen + Grafana** | klein, prüfbar, gleiche Definitionen wie in den Specs | **ja** |

## Aufbau

```
tidemark/
  src/tidemark/
    cli.py           # sync | rebuild | baseline | report
    feed.py          # company-mcp-Feed mit Cursor
    git_times.py     # Commit-Zeiten
    ingest.py        # Normalisierung, Personenfelder verwerfen/hashen, Simulationen markieren
    report.py        # Markdown/PDF
    api.py           # FastAPI, lesend
  sql/               # Tabellen, Sichten v_dora_*, v_k*, Tests mit festen Daten
  dashboards/        # Grafana „Wirkung“
  reports/
  tests/
```

## Datenmodell (abgeleitet)

```
event_raw(event_id PK, event_type, occurred_at, source_system, spec_ref, payload JSONB, is_simulated)
deployment(deployment_id, service, environment, version, prev_version, deployed_at, is_fix, incident_id)
deployment_outcome(deployment_id, rolled_back_at, incident_confirmed, failed BOOL)
commit_time(repo, sha, committed_at)
incident(incident_id, service, opened_at, resolved_at, caused_by_deployment, deployment_id)
review_feedback(review_id, accepted, rejected, rejected_false)
llm_cost(spec_ref, cost_eur, occurred_at)
team_member_count(team, month, distinct_people)   -- nur Anzahl, keine Namen
survey(team, day, value)
baseline(metric, scope, value, period_from, period_to)
```

## Meilensteine

| M | Inhalt | Fertig, wenn |
|---|---|---|
| M0 | Specs frei, Mitbestimmungsfrage geklärt (A-11), Repo, Pipeline | Freigabe der Portfolio-Sicht dokumentiert |
| M1 | Feed-Abruf, `rebuild`, D-1…D-5, Simulationsfilter, Portfolio-Dashboard | AK-1, AK-3, AK-5 grün (setzt echte `release.*` aus Slipway M1/M2 voraus) |
| M2 | K-1…K-8, Ausgangswerte, Unsicherheit, Monatsbericht | AK-4, AK-6 grün |
| M3 | Teamsicht mit Mindestgröße (nach Freigabe), K-9…K-12, DevLake-Vergleich | AK-2 grün; erster Monatsbericht mit Teamsicht |

## Abhängigkeiten

- company-mcp-Feed; Slipway (echte `release.*` mit Commit-Bereich); Phoenix (`caused_by_deployment`).
- Crucible, Aegis, Lodestar für K-5, K-10…K-12.
- Portcullis: Gruppenzuordnung für Teamgröße.

## Risiken

| Risiko | Gegenmaßnahme |
|---|---|
| Kennzahlen werden zur Personenbewertung missbraucht | Teamebene, Mindestgröße, keine Personenfelder, Mitbestimmung vor Teamsicht |
| Goodhart: Teams optimieren Zahlen statt Ergebnisse | Kennzahlen immer paarweise (Durchsatz neben Stabilität, KI-Kosten neben Annahmequote); keine Zielvorgaben in Tidemark |
| Kleine Fallzahlen im Pilot | Konfidenzintervalle, Aussagen erst ab 30 Fällen |
| Simulationen verfälschen Zahlen | strikte Trennung (A-4), Prüfung in AK-3 |
