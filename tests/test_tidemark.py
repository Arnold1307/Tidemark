import json
import subprocess
from datetime import datetime, timedelta, timezone

import pytest

from tidemark import metrics, report, sources
from tidemark.cli import main

START = datetime(2026, 12, 1, tzinfo=timezone.utc)
END = START + timedelta(weeks=4)


class Log:
    def __init__(self, folder):
        self.path, self.count = folder / "events.jsonl", 0
        self.path.touch()

    def add(self, event_type, hours=0.0, source="slipway", spec=None, identifier=None, **payload):
        self.count += 1
        event = {"event_id": identifier or f"e{self.count}", "event_type": event_type,
                 "occurred_at": (START + timedelta(hours=hours)).isoformat(), "source": {"system": source},
                 "payload": payload}
        if spec:
            event["spec_ref"] = {"ref": spec}
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(event) + "\n")

    def deploy(self, number, hours=0.0, environment="production", service="shop", **payload):
        self.add("release.deployed", hours, deployment_id=f"d{number}", release_id=f"{service}@1.0.{number}",
                 environment=environment, **payload)

    def result(self, **options):
        return {m.id: m for m in metrics.calculate(sources.events([self.path]), START, END, **options)}


@pytest.fixture
def log(tmp_path):
    return Log(tmp_path)


def ten_deploys(log):
    for number in range(10):
        log.deploy(number, number)
    for number, minutes in ((1, 30), (2, 90)):
        log.add("release.rolled_back", number + minutes / 60, deployment_id=f"d{number}",
                release_id=f"shop@1.0.{number}", environment="production")
    log.add("incident.resolved", 5, incident_id="INC-1")
    log.add("incident.closed", 9, incident_id="INC-1", deployment_id="d3", caused_by_deployment=True)


def test_ak1_change_failure_rate_is_exactly_30_percent(log):
    ten_deploys(log)
    result = log.result()
    assert result["D-3"].value == 30.0
    assert result["D-1"].value == 2.5
    assert result["D-4"].value == 1.5  # Median aus 0,5 h, 1,5 h und 2 h


def test_unconfirmed_incidents_do_not_count(log):
    log.deploy(1)
    log.add("incident.closed", 2, incident_id="INC-1", deployment_id="d1", caused_by_deployment=False)
    assert log.result()["D-3"].value == 0.0


def test_a_rollout_that_never_became_healthy_counts_as_failed_deploy(log):
    log.deploy(1)
    log.add("release.rolled_back", 1, deployment_id="d2", release_id="shop@1.1.0", environment="production")
    result = log.result()
    assert (result["D-1"].count, result["D-3"].value) == (2, 50.0)


def test_ak3_simulations_and_probes_never_count(log):
    log.deploy(1)
    log.deploy(2, environment="simulated")
    log.deploy(3, environment="staging")
    log.add("release.deployed", source="golden-path", release_id="shop@1.0.4", environment="production")
    log.add("release.rolled_back", deployment_id="d1", release_id="shop@1.0.1", environment="production",
            trigger="probe")
    result = log.result()
    assert (result["D-1"].count, result["D-3"].value) == (1, 0.0)


def test_ak5_same_events_give_the_same_result_in_any_order(log, tmp_path):
    ten_deploys(log)
    lines = log.path.read_text(encoding="utf-8").splitlines()
    other = tmp_path / "other.jsonl"
    other.write_text("\n".join(reversed(lines + lines)), encoding="utf-8")
    assert metrics.calculate(sources.events([other]), START, END) == list(log.result().values())


def test_ak6_acceptance_rate_ignores_deferred_findings(log):
    for decision in ("accepted", "accepted", "dismissed", "deferred"):
        log.add("review.feedback", decision=decision, by="anna")
    assert log.result()["K-3"].value == 66.6667


def test_spec_lead_time_and_cost(log):
    log.add("spec.approved", 0, spec="shop/storno")
    log.deploy(1, 48, spec_refs=["shop/storno@3"])
    log.deploy(2, 72, spec_refs=["shop/storno@3"])
    log.add("llm.run", spec="shop/storno", cost_eur="1.25")
    log.add("llm.run", spec="shop/storno", cost_eur="0.75")
    log.add("llm.run", cost_eur="4.00")
    result = log.result()
    assert result["K-1"].value == 2.0
    assert result["K-7"].value == 2.0 and "4.00 € ohne Zuordnung" in result["K-7"].note


def test_spec_lead_time_only_counts_first_releases_in_the_period(log):
    log.add("spec.approved", -72, spec="shop/alt")
    log.deploy(1, -48, spec_refs=["shop/alt@1"])
    log.deploy(2, 5, spec_refs=["shop/alt@1"])
    assert log.result()["K-1"].value is None


def test_missing_data_is_not_zero(log):
    result = log.result()
    assert all(metric.value is None for metric in result.values())
    assert report.number(None, "%") == "–"


def test_few_cases_show_an_interval_many_do_not():
    assert metrics.interval([1.0], metrics.mean) == (None, None)
    low, high = metrics.interval([0.0, 1.0] * 5, metrics.mean)
    assert low < 0.5 < high
    assert metrics.interval([1.0] * 30, metrics.mean) == (None, None)


@pytest.mark.parametrize("values, low, high", [([0.0, 0.0], 0, 65.76), ([1.0, 1.0], 34.24, 100), ([1.0, 0.0], 9.45, 90.55)])
def test_two_cases_never_look_certain(values, low, high):
    assert metrics.wilson(values) == (low, high)


def test_tiny_values_are_not_shown_as_zero():
    assert report.number(0.0035, "€") == "unter 0,01 €"


def test_people_are_dropped_on_reading(log):
    log.add("merge.approved", approved_by="anna", task_ref="T-1", nested=[{"login": "ben", "group": "x"}])
    [event] = sources.events([log.path])
    assert event.payload == {"task_ref": "T-1", "nested": [{"group": "x"}]}


@pytest.mark.parametrize("identifier, old, new, style", [
    ("D-1", 2, 3, "good"), ("D-3", 10, 20, "bad"), ("D-2", 10, 5, "good"), ("K-7", 1, 2, "")])
def test_change_is_rated_by_direction(identifier, old, new, style):
    metric = metrics.Metric(identifier, "", new, "", 1)
    assert report.change(metric, {identifier: old})[1] == style


def git(repo, *args, at=None):
    import os
    env = {**os.environ, **({"GIT_COMMITTER_DATE": at, "GIT_AUTHOR_DATE": at} if at else {})}
    subprocess.run(["git", "-C", str(repo), "-c", "user.name=T", "-c", "user.email=t@example.org", *args],
                   check=True, env=env, capture_output=True)


@pytest.fixture
def repo(tmp_path):
    folder = tmp_path / "repo"
    folder.mkdir()
    git(folder, "init", "-q")
    for number, day in enumerate((1, 2, 4)):
        git(folder, "commit", "--allow-empty", "-m", "x", at=f"2026-12-0{day}T00:00:00+00:00")
        if number != 1:
            git(folder, "tag", "-a", f"v1.0.{number}", "-m", "x", at=f"2026-12-0{day}T12:00:00+00:00")
    return folder


def test_lead_time_from_the_commit_range(log, repo):
    first, last = (subprocess.run(["git", "-C", str(repo), "rev-parse", f"v1.0.{n}^{{}}"], capture_output=True,
                                  text=True).stdout.strip() for n in (0, 2))
    log.deploy(1, 96, commit_range={"from": first, "to": last})  # 5.12., Commits vom 2. und 4.12.
    out = log.path.parent / "out"
    call = ["report", str(log.path), "--from", "2026-12-01", "--to", "2026-12-28", "--out", str(out),
            "--repo", f"shop={repo}"]
    assert main(call) == 0
    data = {m["id"]: m for m in json.loads((out / "metrics.json").read_text(encoding="utf-8"))["metrics"]}
    assert (data["D-2"]["value"], data["D-2"]["count"]) == (48.0, 2)
    assert main([*call, "--compare", str(out / "metrics.json")]) == 0


def test_tags_alone_do_not_claim_a_failure_rate(repo, tmp_path):
    out = tmp_path / "out"
    assert main(["git", str(repo), "--from", "2026-12-01", "--to", "2026-12-07", "--out", str(out)]) == 0
    data = {m["id"]: m for m in json.loads((out / "metrics.json").read_text(encoding="utf-8"))["metrics"]}
    assert data["D-1"]["value"] == 2.0
    assert data["D-2"]["value"] == 36.0  # 60 h und 12 h
    assert data["D-3"]["value"] is None and data["D-3"]["note"] == "braucht Ereignisse"


def test_broken_input_is_an_error_with_line(tmp_path, capsys):
    path = tmp_path / "x.jsonl"
    path.write_text('\n{"event_id": 1}\n', encoding="utf-8")
    assert main(["report", str(path), "--from", "2026-12-01", "--to", "2026-12-02"]) == 2
    assert "x.jsonl:2" in capsys.readouterr().err
    assert main(["report", str(path), "--from", "2026-12-03", "--to", "2026-12-02"]) == 2


def test_service_filter(log, tmp_path):
    log.deploy(1)
    log.deploy(2, service="lager")
    out = tmp_path / "out"
    assert main(["report", str(log.path), "--service", "lager", "--from", "2026-12-01", "--to", "2026-12-07",
                 "--out", str(out)]) == 0
    assert json.loads((out / "metrics.json").read_text(encoding="utf-8"))["metrics"][0]["count"] == 1
