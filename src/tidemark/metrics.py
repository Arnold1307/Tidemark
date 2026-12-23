"""Kennzahlen nach specs/01. Fehlen Daten, steht None im Ergebnis, nie eine Null."""

import random
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from math import sqrt
from statistics import mean, median

from tidemark.sources import Event

DEFINITIONS = "2"  # 2: zurückgerollte Auslieferungen zählen als Deploy-Versuch
FEW = 30
HOUR = 3600


@dataclass(frozen=True)
class Metric:
    id: str
    name: str
    value: float | None
    unit: str
    count: int
    low: float | None = None
    high: float | None = None
    note: str = ""


@dataclass
class Deployment:
    service: str
    at: datetime
    failed: bool = False
    restored_after: float | None = None
    fix: bool = False


def service(payload: dict) -> str:
    return payload.get("service") or payload.get("betroffener_dienst") or payload["release_id"].partition("@")[0]


def interval(values: list[float], statistic: Callable[[list[float]], float]) -> tuple[float | None, float | None]:
    """95-%-Bereich per Bootstrap, nur bei wenigen Fällen. Fester Startwert, damit Berichte gleich bleiben."""
    if not 2 <= len(values) < FEW:
        return None, None
    rng = random.Random(42)
    results = sorted(statistic(rng.choices(values, k=len(values))) for _ in range(2000))
    return round(results[49], 2), round(results[1949], 2)


def wilson(values: list[float]) -> tuple[float | None, float | None]:
    """95-%-Bereich eines Anteils in Prozent. Bootstrap ergäbe bei 0 von 2 fälschlich „0 bis 0“."""
    count = len(values)
    if not 1 <= count < FEW:
        return None, None
    z, share = 1.96, mean(values)
    middle = (share + z * z / (2 * count)) / (1 + z * z / count)
    half = z * sqrt(share * (1 - share) / count + z * z / (4 * count * count)) / (1 + z * z / count)
    return round(max(0, middle - half) * 100, 2), round(min(1, middle + half) * 100, 2)


def _metric(identifier: str, name: str, values: list[float], statistic, unit: str, note: str = "") -> Metric:
    if not values:
        return Metric(identifier, name, None, unit, 0, note=note or "keine Daten")
    low, high = wilson(values) if statistic is _percent else interval(values, statistic)
    hint = "; ".join(filter(None, ["wenige Fälle" if len(values) < FEW else "", note]))
    return Metric(identifier, name, round(statistic(values), 4), unit, len(values), low, high, hint)


def _percent(values: list[float]) -> float:
    return mean(values) * 100


def deployments(log: list[Event]) -> dict[str, Deployment]:
    """Deploy-Versuche in Produktion. Ein Rollback ohne eigenes release.deployed ist auch einer."""
    found: dict[str, Deployment] = {}
    production = [e for e in log if e.payload.get("environment") == "production"]
    for event in production:
        if event.type == "release.deployed":
            key = event.payload.get("deployment_id") or event.id
            found[key] = Deployment(service(event.payload), event.at, fix=bool(event.payload.get("incident_id")))
    for event in production:
        if event.type == "release.rolled_back":
            key = event.payload.get("deployment_id") or event.id
            item = found.setdefault(key, Deployment(service(event.payload), event.at))
            item.failed = True
            item.restored_after = (event.at - item.at).total_seconds() / HOUR
    resolved = {e.payload["incident_id"]: e.at for e in log if e.type == "incident.resolved"}
    for event in log:
        item = found.get(event.payload.get("deployment_id", ""))
        if event.type == "incident.closed" and event.payload.get("caused_by_deployment") is True and item:
            item.failed = True
            if end := resolved.get(event.payload["incident_id"]):
                hours = (end - item.at).total_seconds() / HOUR
                item.restored_after = hours if item.restored_after is None else min(item.restored_after, hours)
    return found


def _spec_name(reference: str) -> str:
    return reference.partition("@")[0]


def spec_lead_times(log: list[Event], start: datetime, end: datetime) -> list[float]:
    """Freigabe bis erste Auslieferung. Es zählen Specs, die im Zeitraum erstmals ausgeliefert wurden."""
    approved, first = {}, {}
    for event in log:
        if event.type == "spec.approved" and event.spec:
            approved.setdefault(_spec_name(event.spec), event.at)
        if event.type == "release.deployed" and event.payload.get("environment") == "production":
            for reference in event.payload.get("spec_refs") or []:
                first.setdefault(_spec_name(reference), event.at)
    return [(first[spec] - at).total_seconds() / 86400 for spec, at in approved.items()
            if spec in first and start <= first[spec] < end and first[spec] >= at]


def ai_costs(log: list[Event]) -> tuple[dict[str, float], float]:
    """Kosten je Spec und Kosten ohne Zuordnung."""
    by_spec: dict[str, float] = defaultdict(float)
    for event in log:
        if event.type == "llm.run" and event.payload.get("cost_eur"):
            by_spec[_spec_name(event.spec) if event.spec else ""] += float(event.payload["cost_eur"])
    unassigned = by_spec.pop("", 0.0)
    return {name: round(cost, 2) for name, cost in sorted(by_spec.items())}, round(unassigned, 2)


def _weeks(start: datetime, end: datetime) -> float:
    return max((end - start) / timedelta(weeks=1), 1 / 7)


def calculate(log: list[Event], start: datetime, end: datetime, lead_times: list[float] | None = None) -> list[Metric]:
    """Alle Kennzahlen für [start, end). Vorgeschichte in log dient nur zum Zuordnen."""
    real = [e for e in log if not e.simulated]
    window = [e for e in real if start <= e.at < end]
    items = [d for d in deployments(real).values() if start <= d.at < end]
    failures = [d for d in items if d.failed]
    feedback = [e.payload["decision"] for e in window if e.type == "review.feedback"]
    decided = [d for d in feedback if d in ("accepted", "dismissed")]
    evidence = [c["status"] for e in window if e.type == "test.completed" for c in e.payload.get("criteria_evidence", [])]
    costs, unassigned = ai_costs(window)
    recovery = [d.restored_after for d in failures if d.restored_after is not None]
    per_week = round(len(items) / _weeks(start, end), 2) if items else None
    return [
        Metric("D-1", "Deployments je Woche", per_week, "", len(items), note="" if items else "keine Daten"),
        _metric("D-2", "Durchlaufzeit Commit bis Produktion", lead_times or [], median, "h",
                "" if lead_times is not None else "braucht --repo"),
        _metric("D-3", "Änderungsfehlerrate", [float(d.failed) for d in items], _percent, "%"),
        _metric("D-4", "Wiederherstellungszeit", recovery, median, "h", "" if failures else "kein Fehlschlag"),
        _metric("D-5", "Nacharbeitsquote", [float(d.fix) for d in items], _percent, "%"),
        _metric("K-1", "Durchlaufzeit Spec bis Produktion", spec_lead_times(real, start, end), median,
                "Tage"),
        _metric("K-3", "Annahmequote Review-Befunde", [float(d == "accepted") for d in decided], _percent, "%"),
        _metric("K-5", "Kriterien mit grünem Test", [float(s == "passed") for s in evidence], _percent, "%"),
        _metric("K-7", "KI-Kosten je Spec", list(costs.values()), median, "€",
                f"{unassigned:.2f} € ohne Zuordnung" if unassigned else ""),
    ]
