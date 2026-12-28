"""The simulated calendar (bundle/src/tick.py, ADR-0007)."""

import importlib.util
import json
from datetime import date, datetime
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("tick", ROOT / "bundle" / "src" / "tick.py")
tick = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tick)

LATE = datetime(2030, 1, 1, 12, 0, tzinfo=tick.TZ)  # far after the simulated dates


def _run(state: dict, runs: int, now: datetime = LATE) -> list[tuple[str, str]]:
    seen = []
    for _ in range(runs):
        state, done = tick.advance(state, now)
        seen += [(d.isoformat(), s) for d, s in done]
        state = dict(state)
    return seen


def _sequence(count: int) -> list[tuple[str, str]]:
    state, out = tick.initial_state(), []
    while len(out) < count:
        state, done = tick.advance(state, LATE)
        out += [(d.isoformat(), s) for d, s in done]
    return out[:count]


def test_opening_is_saturday_lunch() -> None:
    assert date(2019, 1, 12).weekday() == 5
    state = tick.initial_state()
    assert state["next"] == {"date": "2019-01-12", "service": "lunch"}
    assert state["speed"] == 2


def test_order_is_lunch_dinner_and_monday_is_skipped() -> None:
    assert _sequence(7) == [
        ("2019-01-12", "lunch"),
        ("2019-01-12", "dinner"),
        ("2019-01-13", "lunch"),  # Sunday
        ("2019-01-13", "dinner"),
        ("2019-01-15", "lunch"),  # Tuesday: Monday 14 January is skipped
        ("2019-01-15", "dinner"),
        ("2019-01-16", "lunch"),
    ]


def test_no_monday_is_ever_simulated() -> None:
    assert all(date.fromisoformat(d).weekday() != 0 for d, _ in _sequence(200))


def test_speed_two_is_one_service_per_run_and_four_runs_are_two_open_days() -> None:
    state = tick.initial_state()
    new, done = tick.advance(state, LATE)
    assert len(done) == 1
    assert len(_run(state, 4)) == 4  # lunch + dinner, lunch + dinner = two simulated days


def test_speed_four_is_two_services_and_speed_three_alternates() -> None:
    fast = {**tick.initial_state(), "speed": 4}
    assert len(tick.advance(fast, LATE)[1]) == 2
    three = {**tick.initial_state(), "speed": 3}
    counts = []
    for _ in range(4):
        three, done = tick.advance(three, LATE)
        counts.append(len(done))
    assert counts == [1, 2, 1, 2]  # 6 services per real day over 4 runs


def test_a_retry_after_a_failed_generator_does_not_advance_the_calendar(tmp_path: Path) -> None:
    path = tmp_path / "state.json"

    def failing(day: date, service: str) -> None:
        raise RuntimeError("generator crashed")

    with pytest.raises(RuntimeError):
        tick.tick(path, LATE, [failing])
    assert not path.exists(), "state is written last, so nothing was saved"
    state, done = tick.tick(path, LATE, [])
    assert [(d.isoformat(), s) for d, s in done] == [("2019-01-12", "lunch")]
    assert state["services_done"] == 1


def test_generators_get_the_simulated_date_and_service(tmp_path: Path) -> None:
    calls: list[tuple[date, str]] = []
    tick.tick(tmp_path / "state.json", LATE, [lambda d, s: calls.append((d, s))])
    assert calls == [(date(2019, 1, 12), "lunch")]


def test_the_simulation_never_runs_into_the_future() -> None:
    saturday_noon = datetime(2019, 1, 12, 12, 0, tzinfo=tick.TZ)  # lunch is not over yet
    state, done = tick.advance(tick.initial_state(), saturday_noon)
    assert done == [] and state["next"] == {"date": "2019-01-12", "service": "lunch"}
    after_lunch = datetime(2019, 1, 12, 15, 0, tzinfo=tick.TZ)
    state, done = tick.advance(tick.initial_state(), after_lunch)
    assert done == [(date(2019, 1, 12), "lunch")]
    state, done = tick.advance(state, after_lunch)  # dinner ends at 23:00
    assert done == [] and state["next"]["service"] == "dinner"


def test_state_file_roundtrip_and_atomic_write(tmp_path: Path) -> None:
    path = tmp_path / "sub" / "state.json"
    state, _ = tick.tick(path, LATE, [])
    assert json.loads(path.read_text()) == state
    assert not list(path.parent.glob("*.tmp")), "temporary file is renamed away"
    again, _ = tick.tick(path, LATE, [])
    assert again["services_done"] == 2


def test_tick_job_runs_the_tick_file() -> None:
    job = (ROOT / "bundle" / "resources" / "jobs" / "sim_service_tick.yml").read_text()
    assert "../../src/tick.py" in job and "PAUSED" in job


def test_a_marker_file_is_written_per_service_and_rewritten_on_retry(tmp_path: Path) -> None:
    path = tmp_path / "state.json"
    tick.tick(path, LATE, [])
    marker = tmp_path / "service_markers" / "2019-01-12_lunch.json"
    first = json.loads(marker.read_text())
    assert first["sim_date"] == "2019-01-12" and first["weekday"] == "Saturday"
    assert first["written_at_utc"].endswith("+00:00"), "load time is the real clock in UTC"
    marker.unlink()
    path.unlink()  # simulate a retry of the same service
    tick.tick(path, LATE, [])
    assert sorted(p.name for p in marker.parent.iterdir()) == ["2019-01-12_lunch.json"]


def test_a_failing_generator_leaves_no_marker_and_no_state(tmp_path: Path) -> None:
    def failing(day: date, service: str) -> None:
        raise RuntimeError("generator crashed")

    with pytest.raises(RuntimeError):
        tick.tick(tmp_path / "state.json", LATE, [failing])
    assert not (tmp_path / "service_markers").exists()
