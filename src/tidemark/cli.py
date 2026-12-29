"""Lieferleistung messen, ohne Menschen zu messen. Exit-Codes: 0 in Ordnung, 2 Fehler."""

import argparse
import json
import sys
from datetime import datetime, time, timedelta, timezone
from pathlib import Path

from tidemark import metrics, report, sources


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tidemark", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    shared = argparse.ArgumentParser(add_help=False)
    shared.add_argument("--from", dest="start", required=True, help="erster Tag, JJJJ-MM-TT")
    shared.add_argument("--to", dest="end", required=True, help="letzter Tag, JJJJ-MM-TT")
    shared.add_argument("--out", type=Path, default=Path("out/report"))
    shared.add_argument("--compare", type=Path, help="metrics.json eines früheren Berichts")

    full = commands.add_parser("report", parents=[shared], help="Bericht aus Ereignissen")
    full.add_argument("events", nargs="+", type=Path, help="JSON-Zeilen, sdlc-event/v1")
    full.add_argument("--service", help="nur dieser Dienst")
    full.add_argument("--repo", action="append", default=[], metavar="DIENST=PFAD",
                      help="Git-Repo eines Dienstes für die Durchlaufzeit")

    tags = commands.add_parser("git", parents=[shared], help="erster Überblick nur aus Versions-Tags")
    tags.add_argument("repo", type=Path)
    return parser


def _period(args) -> tuple[datetime, datetime]:
    start, last = (datetime.combine(datetime.fromisoformat(d).date(), time(), timezone.utc) for d in (args.start, args.end))
    if last < start:
        raise ValueError("--to liegt vor --from")
    return start, last + timedelta(days=1)


def _lead_times(log, repos: dict[str, Path], start, end) -> list[float] | None:
    if not repos:
        return None
    hours = []
    for event in log:
        payload = event.payload
        if (event.type != "release.deployed" or event.simulated or payload.get("environment") != "production"
                or not start <= event.at < end or metrics.service(payload) not in repos):
            continue
        span = payload["commit_range"]
        if span["from"] == span["to"]:
            continue  # erste Auslieferung, kein Bereich bekannt
        times = sources.commit_times(repos[metrics.service(payload)], span["from"], span["to"])
        hours += [(event.at - moment).total_seconds() / 3600 for moment in times]
    return hours


def _from_events(args, start, end) -> tuple[str, list[metrics.Metric]]:
    log = sources.events(args.events)
    repos = {name: Path(path) for name, path in (item.split("=", 1) for item in args.repo)}
    if args.service:
        def belongs(event) -> bool:
            keys = {"service", "release_id", "betroffener_dienst"} & set(event.payload)
            return event.type == "incident.resolved" or (bool(keys) and metrics.service(event.payload) == args.service)
        log = [event for event in log if belongs(event)]
    simulated = sum(event.simulated for event in log)
    print(f"{len(log)} Ereignisse, davon {simulated} aus Tests und nicht gezählt")
    title = f"Lieferbericht {args.service or 'Portfolio'}"
    return title, metrics.calculate(log, start, end, _lead_times(log, repos, start, end))


def _from_tags(args, start, end) -> tuple[str, list[metrics.Metric]]:
    log, hours = [], []
    for name, at, commits in sources.releases_from_tags(args.repo):
        payload = {"release_id": f"repo@{name.lstrip('v')}", "environment": "production"}
        log.append(sources.Event(name, "release.deployed", at, payload, None, False))
        if start <= at < end:
            hours += [(at - moment).total_seconds() / 3600 for moment in commits]
    result = metrics.calculate(log, start, end, hours)
    # Tags sagen nichts über Fehler. Eine 0 wäre hier eine falsche Aussage.
    known = [m if m.id in ("D-1", "D-2") else metrics.Metric(m.id, m.name, None, m.unit, 0, note="braucht Ereignisse")
             for m in result]
    return f"Lieferbericht {args.repo.resolve().name} (aus Versions-Tags)", known


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        start, end = _period(args)
        title, result = (_from_events if args.command == "report" else _from_tags)(args, start, end)
        before = {}
        if args.compare:
            old = json.loads(args.compare.read_text(encoding="utf-8"))
            if old["definitions"] != metrics.DEFINITIONS:
                raise ValueError("Der Vergleichsbericht nutzt andere Definitionen und ist nicht vergleichbar")
            before = {item["id"]: item["value"] for item in old["metrics"]}
        period = f"{args.start} bis {args.end}"
        args.out.mkdir(parents=True, exist_ok=True)
        data = {"definitions": metrics.DEFINITIONS, "from": args.start, "to": args.end,
                "metrics": [vars(metric) for metric in result]}
        (args.out / "metrics.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        (args.out / "report.html").write_text(report.html(title, period, result, before), encoding="utf-8")
        text = report.markdown(title, period, result, before)
        (args.out / "report.md").write_text(text, encoding="utf-8")
        print(text)
        return 0
    except (OSError, ValueError, KeyError) as error:
        print(f"Fehler: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
