import json

from calc_suite.history_store import load_history, save_history


def test_save_and_load_history(tmp_path):
    path = tmp_path / "nested" / "history.json"
    records = [("2026-12-19T12:00:00+00:00", "Addition", "[2, 3]", "5")]
    save_history(records, path)
    assert load_history(path) == records


def test_missing_or_invalid_history_is_empty(tmp_path):
    path = tmp_path / "history.json"
    assert load_history(path) == []
    path.write_text("{broken", encoding="utf-8")
    assert load_history(path) == []


def test_invalid_records_are_ignored(tmp_path):
    path = tmp_path / "history.json"
    path.write_text(json.dumps([["a", "b", "c", "d"], ["bad"], 42]), encoding="utf-8")
    assert load_history(path) == [("a", "b", "c", "d")]


def test_history_is_capped(tmp_path):
    path = tmp_path / "history.json"
    records = [(str(i), "op", "[]", "0") for i in range(5100)]
    save_history(records, path)
    loaded = load_history(path)
    assert len(loaded) == 5000
    assert loaded[0][0] == "100"
