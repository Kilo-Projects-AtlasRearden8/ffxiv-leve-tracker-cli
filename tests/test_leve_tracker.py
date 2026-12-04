"""Tests for the levequest allowance tracker math."""

from datetime import datetime, timedelta, timezone
import os
import tempfile

from leve_tracker import (
    ALLOWANCES_PER_WINDOW,
    LeveTracker,
    parse_timestamp,
)

BASE = datetime(2026, 12, 4, 12, 0, 0, tzinfo=timezone.utc)


def make_tracker(completions, at=BASE):
    tracker = LeveTracker(data_file=os.path.join(tempfile.gettempdir(), f"leve-test-{os.getpid()}.json"))
    tracker.data = {"completions": completions}
    tracker.save()
    return tracker


def test_empty_tracker_has_full_allowances():
    tracker = make_tracker([])
    assert tracker.allowances_used(BASE) == 0
    assert tracker.allowances_remaining(BASE) == ALLOWANCES_PER_WINDOW
    assert tracker.next_refresh(BASE) is None


def test_each_completion_consumes_one_allowance():
    completions = [
        {"id": "a", "class": "Carpenter", "quest": "A", "gil": 1000,
         "completed_at": (BASE - timedelta(hours=1)).isoformat()},
        {"id": "b", "class": "Botanist", "quest": "B", "gil": 2000,
         "completed_at": (BASE - timedelta(hours=2)).isoformat()},
    ]
    tracker = make_tracker(completions)
    assert tracker.allowances_used(BASE) == 2
    assert tracker.allowances_remaining(BASE) == 2


def test_allowances_floor_at_zero():
    completions = [
        {"id": str(i), "class": "Carpenter", "quest": f"Q{i}", "gil": 100,
         "completed_at": (BASE - timedelta(minutes=30)).isoformat()}
        for i in range(6)
    ]
    tracker = make_tracker(completions)
    assert tracker.allowances_used(BASE) == 6
    assert tracker.allowances_remaining(BASE) == 0


def test_completions_older_than_twelve_hours_do_not_count():
    completions = [
        {"id": "a", "class": "Carpenter", "quest": "A", "gil": 100,
         "completed_at": (BASE - timedelta(hours=13)).isoformat()},
        {"id": "b", "class": "Botanist", "quest": "B", "gil": 200,
         "completed_at": (BASE - timedelta(hours=1)).isoformat()},
    ]
    tracker = make_tracker(completions)
    assert tracker.allowances_used(BASE) == 1
    assert tracker.allowances_remaining(BASE) == 3


def test_boundary_exactly_twelve_hours_counts():
    completions = [
        {"id": "a", "class": "Carpenter", "quest": "A", "gil": 100,
         "completed_at": (BASE - timedelta(hours=12)).isoformat()},
    ]
    tracker = make_tracker(completions)
    assert tracker.allowances_used(BASE) == 1
    assert tracker.allowances_remaining(BASE) == 3


def test_next_refresh_is_earliest_completion_plus_twelve_hours():
    completions = [
        {"id": "a", "class": "Carpenter", "quest": "A", "gil": 100,
         "completed_at": (BASE - timedelta(hours=5)).isoformat()},
        {"id": "b", "class": "Botanist", "quest": "B", "gil": 200,
         "completed_at": (BASE - timedelta(hours=2)).isoformat()},
    ]
    tracker = make_tracker(completions)
    assert tracker.next_refresh(BASE) == BASE - timedelta(hours=5) + timedelta(hours=12)


def test_total_gil_sums_rewards():
    completions = [
        {"id": "a", "class": "Carpenter", "quest": "A", "gil": 12500,
         "completed_at": BASE.isoformat()},
        {"id": "b", "class": "Botanist", "quest": "B", "gil": 7500,
         "completed_at": BASE.isoformat()},
    ]
    tracker = make_tracker(completions)
    assert tracker.total_gil() == 20000


def test_completions_sorted_newest_first():
    completions = [
        {"id": "a", "class": "Carpenter", "quest": "A", "gil": 100,
         "completed_at": (BASE - timedelta(hours=1)).isoformat()},
        {"id": "b", "class": "Botanist", "quest": "B", "gil": 200,
         "completed_at": BASE.isoformat()},
    ]
    tracker = make_tracker(completions)
    ordered = tracker.completions()
    assert [e["id"] for e in ordered] == ["b", "a"]


def test_add_completion_persists_and_increments_use():
    fd, path = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    try:
        tracker = LeveTracker(data_file=path)
        tracker.add_completion("Carpenter", "Leather Strap", 12500, BASE)
        assert tracker.allowances_used(BASE) == 1
        assert tracker.allowances_remaining(BASE) == 3

        second = LeveTracker(data_file=path)
        assert second.allowances_used(BASE) == 1
        assert len(second.completions()) == 1
    finally:
        os.unlink(path)


def test_export_csv_writes_header_and_rows():
    fd, path = tempfile.mkstemp(suffix=".json")
    csv_path = path + ".csv"
    os.close(fd)
    try:
        tracker = LeveTracker(data_file=path)
        tracker.add_completion("Carpenter", "Leather Strap", 12500, BASE)
        tracker.export_csv(csv_path)
        with open(csv_path, "r", encoding="utf-8") as handle:
            lines = handle.readlines()
        assert lines[0].strip() == "id,class,quest,gil,completed_at"
        assert "Carpenter" in lines[1]
        assert "12500" in lines[1]
    finally:
        os.unlink(path)
        if os.path.exists(csv_path):
            os.unlink(csv_path)


def test_parse_timestamp_assumes_utc_for_naive_input():
    dt = parse_timestamp("2026-12-04T12:00:00")
    assert dt.tzinfo is not None
    assert dt.hour == 12
