# Tidemark 02: Anforderungen und Akzeptanzkriterien

> Umsetzungsstand 22.12.2026: Diese Spec beschreibt das Zielbild. Version 0.1.0 setzt einen Teil davon als Kommandozeile um, siehe [README](../README.md#grenzen).

## Dokumentation

[README](../README.md) · [Einführung](../INTRODUCTION.md) · [Architekturbild](../docs/overview.svg)

Status: Entwurf · 12.12.2026

## Anforderungen

- **A-1 Datenbezug.** Tidemark holt Ereignisse ausschließlich über den Ereignis-Feed von company-mcp (`GET /api/v1/events?after=<cursor>`, App-Rolle `events.read`) und ergänzend Commit-Zeiten aus Git (nur Zeitstempel und SHA, keine Autoren). Die eigenen Tabellen sind abgeleitet und lassen sich aus dem Feed vollständig neu aufbauen (`tidemark rebuild`).
- **A-2 Berechnung.** D-1…D-5 und K-1…K-12 nach den Definitionen in 01, als SQL-Sichten mit Tests auf festen Testdaten. Jede Kennzahl hat eine Definitionsversion; Änderungen an einer Definition erzeugen eine neue Version und werden im Dashboard markiert.
- **A-3 Aggregationsregel.** Kennzahlen gibt es nur je Dienst, Team oder Portfolio. Ein Aggregat mit weniger als 5 beteiligten Personen (gezählt über Portcullis-Identitäten in den Ereignissen) zeigt „zu wenige Personen für Auswertung“ (WS-07 A-4). Personenbezogene Felder werden beim Einlesen verworfen bzw. gehasht.
- **A-4 Simulationen ausschließen.** Ereignisse mit `environment` `simulated` oder `staging-local`, Rollback-Proben (`probe: true`) und Golden-Path-Läufe (Quelle `golden-path`) zählen nicht in Produktionskennzahlen. Sie erscheinen in einer getrennten Sicht „Kette (Test)“.
- **A-5 Ausgangswert.** Für D-2, K-1, K-2, K-6 wird vor Einführung ein Zeitraum von mindestens 8 Wochen erhoben (Skript über Git-Historie und vorhandene Ereignisse). Ist kein belastbarer Ausgangswert möglich, steht „kein Ausgangswert“ statt einer Zahl.
- **A-6 Unsicherheit.** Bei weniger als 30 Fällen im Zeitraum zeigt jede Kennzahl ein Konfidenzintervall (Bootstrap) und den Hinweis „wenige Fälle“ (WS-07 Risiken).
- **A-7 Dashboard „Wirkung“.** Grafana-Dashboard: Verlauf je Kennzahl, Ausgangswert als Linie, Filter Dienst/Team/Zeitraum; DORA und KI-Kennzahlen nebeneinander (D-3/D-5 immer neben K-7/K-3). Provisionierung über Sentinel.
- **A-8 Monatsbericht.** Automatisch am 1. Werktag: Markdown und PDF mit D-1…D-5, K-1…K-12, Veränderung zum Vormonat und zum Ausgangswert, Hinweisen (wenige Fälle, Definitionsänderungen). Ablage im Repo `reports/` und als Link in company-brain.
- **A-9 Soll/Ist je Idee.** Für jede Idee mit `expected_outcome` (Lodestar) und mindestens einem `production`-Release mit zugehöriger Spec zeigt Tidemark nach 30/90 Tagen den gemessenen Wert der genannten Kennzahl, sofern diese Kennzahl in Tidemark oder Sentinel verfügbar ist; sonst „nicht messbar mit vorhandenen Daten“.
- **A-10 Umfrage K-9.** ACTOR fragt freiwillig nach einem Review (höchstens einmal je Tag und Person); Tidemark speichert nur Team, Datum, Wert. Auswertung ab 5 Antworten je Team und Monat.
- **A-11 Mitbestimmung.** Kein Rollout von Team-Kennzahlen ohne dokumentierte Freigabe (Betriebsrat bzw. Vertretung). Bis dahin ist nur die Portfolio-Sicht sichtbar. Schalter `TIDEMARK_TEAM_VIEW_ENABLED`, Standard `false`.

- **A-12 Gleichstand mit company-mcp.** Solange `GET /api/v1/metrics/dora` in company-mcp existiert, vergleicht ein nächtlicher Test D-1, D-3 und K-1 (Durchlaufzeit Spec → Deploy) mit dessen Ergebnis für denselben Zeitraum. Abweichungen über 1 % werden gemeldet. Nach 4 Wochen Gleichstand wird der company-mcp-Endpunkt abgekündigt (Deprecation-Header, Entfernung nach einem Release-Zyklus).

## Akzeptanzkriterien

### AK-1
- **Gegeben** zehn synthetische `production`-Deploys, davon zwei mit folgendem Rollback und einer mit bestätigtem Incident
- **Wenn** Tidemark D-3 berechnet
- **Dann** ist der Wert genau 30 %
- **Kritisch** ja

### AK-2
- **Gegeben** ein Team mit drei Personen (WS-07 AK-2)
- **Wenn** nach diesem Team gefiltert wird
- **Dann** zeigt das Dashboard „zu wenige Personen für Auswertung“ statt Werten
- **Kritisch** ja

### AK-3
- **Gegeben** Golden-Path-Läufe mit simulierten Deploys
- **Wenn** D-1 für `production` berechnet wird
- **Dann** zählen sie nicht, und die Sicht „Kette (Test)“ zeigt sie

### AK-4
- **Gegeben** der Ausgangswert ist erhoben (WS-07 AK-3)
- **Wenn** der Monatsbericht erstellt wird
- **Dann** enthält er für D-2, K-1, K-2 und K-6 Ausgangswert, aktuellen Wert und Veränderung in Prozent

### AK-5
- **Gegeben** die Tidemark-Datenbank wird gelöscht
- **Wenn** `tidemark rebuild` läuft
- **Dann** sind alle Kennzahlen identisch mit dem Stand davor

### AK-6
- **Gegeben** zehn Golden-Path-Läufe mit unterschiedlichem Review-Feedback in der Sicht „Kette (Test)“ (WS-07 AK-1)
- **Wenn** das Dashboard geöffnet wird
- **Dann** zeigt K-3 den exakt aus den Testdaten berechneten Wert
