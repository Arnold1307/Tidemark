"""Vorführung mit erfundenen Ereignissen: zwei Monate, der zweite mit Vergleich."""

import json
import random
import shutil
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from tidemark.cli import main  # noqa: E402

DEMO = ROOT / "out/demo"
rng = random.Random(7)
lines = []


def add(event_type: str, at: datetime, spec: str | None = None, **payload) -> None:
    event = {"event_id": str(uuid.UUID(int=rng.getrandbits(128))), "event_type": event_type,
             "occurred_at": at.isoformat(), "trace_id": "0" * 32, "source": {"system": "demo", "instance": "demo"},
             "payload": payload}
    if spec:
        event["spec_ref"] = {"ref": spec, "version": 1, "checksum": "sha256:" + "0" * 64}
    lines.append(json.dumps(event))


def month(first: datetime, deploys: int, failures: int) -> None:
    for number in range(deploys):
        at, spec = first + timedelta(days=28 * number / deploys, hours=10), f"shop/spec-{first.month}-{number}"
        identifier = f"{first.month}-{number}"
        add("spec.approved", at - timedelta(days=rng.uniform(2, 9)), spec, approved_by="demo")
        add("llm.run", at - timedelta(days=1), spec, cost_eur=f"{rng.uniform(0.4, 3):.2f}")
        add("review.feedback", at - timedelta(hours=5), decision=rng.choice(["accepted", "accepted", "dismissed"]))
        add("release.deployed", at, release_id=f"shop@1.{first.month}.{number}", environment="production",
            deployment_id=identifier, spec_refs=[f"{spec}@1"])
        if number < failures:
            add("release.rolled_back", at + timedelta(minutes=rng.randint(5, 50)), environment="production",
                release_id=f"shop@1.{first.month}.{number}", deployment_id=identifier)


shutil.rmtree(DEMO, ignore_errors=True)
DEMO.mkdir(parents=True)
month(datetime(2026, 10, 1, tzinfo=timezone.utc), 6, 2)
month(datetime(2026, 11, 1, tzinfo=timezone.utc), 11, 1)
(DEMO / "events.jsonl").write_text("\n".join(lines), encoding="utf-8")
base = ["report", str(DEMO / "events.jsonl")]
code = main([*base, "--from", "2026-10-01", "--to", "2026-10-31", "--out", str(DEMO / "2026-10")])
code |= main([*base, "--from", "2026-11-01", "--to", "2026-11-30", "--out", str(DEMO / "2026-11"),
              "--compare", str(DEMO / "2026-10/metrics.json")])
print("Demo in Ordnung" if code == 0 else "Demo fehlgeschlagen")
sys.exit(code)
