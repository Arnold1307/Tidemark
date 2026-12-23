"""Ereignisse und Commit-Zeiten einlesen. Personen werden gar nicht erst übernommen."""

import json
import re
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

PERSONAL = {"by", "approved_by", "author", "login", "ic", "owner", "oncall_notified", "reviewer", "accepted_by",
            "approvals"}
SIMULATED_SOURCES = {"golden-path"}
SIMULATED_ENVIRONMENTS = {"simulated", "staging-local"}
RELEASE_TAG = re.compile(r"v?\d+\.\d+\.\d+")


@dataclass(frozen=True)
class Event:
    id: str
    type: str
    at: datetime
    payload: dict
    spec: str | None
    simulated: bool


def time(text: str) -> datetime:
    value = datetime.fromisoformat(text)
    if value.tzinfo is None:
        raise ValueError(f"{text} hat keine Zeitzone")
    return value.astimezone(timezone.utc)


def _clean(value):
    if isinstance(value, dict):
        return {key: _clean(item) for key, item in value.items() if key not in PERSONAL}
    return [_clean(item) for item in value] if isinstance(value, list) else value


def events(paths: list[Path]) -> list[Event]:
    found: dict[str, Event] = {}
    for path in paths:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                raw = json.loads(line)
                payload = _clean(raw["payload"])
                spec = (raw.get("spec_ref") or {}).get("ref") or payload.get("spec_ref")
                found.setdefault(raw["event_id"], Event(
                    raw["event_id"], raw["event_type"], time(raw["occurred_at"]), payload,
                    spec.get("ref") if isinstance(spec, dict) else spec,
                    raw["source"]["system"] in SIMULATED_SOURCES or payload.get("trigger") == "probe"
                    or payload.get("environment") in SIMULATED_ENVIRONMENTS))
            except (KeyError, TypeError, AttributeError, json.JSONDecodeError) as error:
                raise ValueError(f"{path}:{number}: kein sdlc-event/v1 ({error!r})") from error
    return sorted(found.values(), key=lambda e: (e.at, e.id))


def _git(repo: Path, *args: str) -> str:
    result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8")
    if result.returncode != 0:
        raise ValueError(f"git {args[0]} in {repo}: {result.stderr.strip()}")
    return result.stdout


def commit_times(repo: Path, start: str | None, end: str) -> list[datetime]:
    """Nur Zeitstempel, keine Autoren und keine Texte."""
    span = f"{start}..{end}" if start and start != end else f"{end}^!" if start else end
    return [datetime.fromtimestamp(int(line), timezone.utc)
            for line in _git(repo, "log", "--no-merges", "--format=%ct", span).split()]


def releases_from_tags(repo: Path) -> list[tuple[str, datetime, list[datetime]]]:
    """Ersatz ohne Ereignisse: jeder Versions-Tag gilt als Deploy."""
    lines = _git(repo, "for-each-ref", "--sort=creatordate", "--format=%(refname:short) %(creatordate:unix)",
                 "refs/tags").splitlines()
    result, previous = [], None
    for name, stamp in (line.rsplit(" ", 1) for line in lines):
        if RELEASE_TAG.fullmatch(name):
            # Beim ersten Tag wäre der Bereich die ganze Historie. Das ist keine Durchlaufzeit.
            commits = commit_times(repo, previous, name) if previous else []
            result.append((name, datetime.fromtimestamp(int(stamp), timezone.utc), commits))
            previous = name
    return result
