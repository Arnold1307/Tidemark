# Tidemark – Wirkung messen

> **DORA- und KI-Kennzahlen, die Unsicherheit zeigen und Personen schon beim Einlesen wegwerfen.**

Drei Deployments ergeben keine Fehlerrate von „33 %“, sondern einen sehr breiten Bereich. Tidemark sagt das dazu. Fehlende Daten bleiben ein Strich und werden nie zu einer Null. Durchsatz steht immer neben Stabilität.

Status: **erste Version (0.1.0)**, Kommandozeile und GitHub Action, noch ohne Einsatz in einem fremden Team · Phase 12 der SDLC-Kette · MIT

## So sieht es aus

![Tidemark-Lieferbericht mit Durchsatz, Stabilität und KI-Kennzahlen](docs/screenshots/bericht.png)

**Was du siehst:** Den HTML-Bericht der Demo. Jede Kennzahl nennt die Zahl der Fälle und, wo möglich, den 95-%-Bereich. Fehlende Daten bleiben ein Strich. Alle Daten sind erfunden.

## In zwei Minuten ausprobieren

Braucht Python 3.12 oder neuer. Kein Server, kein Konto.

```bash
git clone https://github.com/Arnold1307/Tidemark.git && cd Tidemark
pip install -e ".[test]"
python demo/run_demo.py     # erfundene Daten, Ergebnis in out/demo
```

Im eigenen Repo:

```bash
tidemark git . --from 2026-10-01 --to 2026-12-31
```

## Befehle

| Befehl | Zweck |
|---|---|
| `tidemark report <events…> --from … --to …` | Bericht aus Ereignissen als Markdown, HTML und JSON |
| `tidemark report … --compare metrics.json` | mit einem früheren Zeitraum vergleichen |
| `tidemark report … --service … --repo dienst=pfad` | ein Dienst, mit Durchlaufzeit aus Git |
| `tidemark git <repo> --from … --to …` | erster Überblick nur aus Versions-Tags |

Exit-Codes: `0` in Ordnung, `1` Befund, `2` Fehler im Aufruf oder in einer Datei.

## In GitHub Actions

```yaml
permissions: { contents: read }
steps:
  - uses: actions/checkout@v7
  - uses: Arnold1307/Tidemark@main     # für den Betrieb auf einen Commit festlegen
    with:
      args: report events.jsonl --from 2026-12-01 --to 2026-12-31
```

## Grenzen

- Umgesetzt sind D-1 bis D-5, K-1, K-3, K-5 und K-7. Die übrigen Kennzahlen aus den Specs fehlen.
- Kein Dashboard und keine Datenbank. Jeder Bericht wird neu aus den Ereignissen berechnet.
- Der Modus `git` setzt Tag gleich Deploy. Über Fehler sagt er nichts und schreibt das auch.
- Ein Zusammenhang zwischen zwei Kennzahlen belegt keine Ursache.

## Mitwirken und Sicherheit

- **`main` ist geschützt.** Nur der Inhaber `Arnold1307` kann dort pushen oder Pull Requests mergen. Force-Push und Löschen von `main` sind für alle gesperrt.
- **Änderungen von anderen** laufen über einen eigenen Branch oder Fork und einen Pull Request. Zuständig für das Review ist laut [CODEOWNERS](.github/CODEOWNERS) der Inhaber.
- **Keine Geheimnisse ins Repo.** `.env`-Dateien und private Schlüssel sind per `.gitignore` ausgeschlossen; Secret Scanning mit Push Protection ist eingeschaltet.
- **Sicherheitslücken** bitte vertraulich melden: [SECURITY.md](SECURITY.md).

## Mehr

- [Einführung](INTRODUCTION.md) und [Demo im Detail](docs/local-demo.md)
- [Engineering-Leitfaden](docs/engineering-guide.md) und [Agent-Anweisungen](AGENTS.md)
- [Zielbild als Grafik](docs/overview.svg). Es zeigt mehr, als heute umgesetzt ist.
- Specs: [01](specs/01-vision-und-abgrenzung.md), [02](specs/02-anforderungen.md), [03](specs/03-schnittstellen-und-ereignisse.md), [04](specs/04-architektur-und-plan.md). Sie beschreiben das Ziel; bei Abweichungen gilt der Code und der Abschnitt „Grenzen“.
- Alle Werkzeuge zusammen: `python chain-demo/run.py` in [sdlc-plattform](https://github.com/Arnold1307/sdlc-plattform)
