import pytest

from calc_suite.project_store import ProjectStore


def test_project_lifecycle_and_calculation_archive(tmp_path):
    store = ProjectStore(tmp_path / "projects.sqlite3")
    project_id = store.create_project("Power system study", "Load-flow and transient work")
    assert store.get_project(project_id)["name"] == "Power system study"
    calculation_id = store.add_calculation(
        project_id, "RC step response", "transient",
        {"resistance_ohm": 100, "capacitance_f": 0.0001},
        {"peak_current_a": 0.05, "samples": [0.0, 0.1, 0.2]},
    )
    assert calculation_id > 0
    projects = store.list_projects()
    assert projects[0]["calculation_count"] == 1
    record = store.list_calculations(project_id)[0]
    assert record["title"] == "RC step response"
    assert record["results"]["samples"] == [0.0, 0.1, 0.2]
    store.update_project(project_id, name="Updated study", description="Updated")
    assert store.get_project(project_id)["name"] == "Updated study"
    store.archive_project(project_id)
    assert store.list_projects() == []
    assert store.list_projects(include_archived=True)[0]["archived"] == 1
    store.archive_project(project_id, archived=False)
    store.delete_project(project_id)
    assert store.get_project(project_id) is None


def test_project_validation_and_missing_records(tmp_path):
    store = ProjectStore(tmp_path / "projects.sqlite3")
    with pytest.raises(ValueError):
        store.create_project("  ")
    with pytest.raises(ValueError):
        store.create_project("x" * 121)
    with pytest.raises(KeyError):
        store.update_project(999, name="Missing")
    with pytest.raises(KeyError):
        store.archive_project(999)
    with pytest.raises(KeyError):
        store.delete_project(999)


def test_calculation_rejects_non_json_and_empty_title(tmp_path):
    store = ProjectStore(tmp_path / "projects.sqlite3")
    project_id = store.create_project("Validation")
    with pytest.raises(ValueError):
        store.add_calculation(project_id, "", "test", {}, {})
    with pytest.raises((TypeError, ValueError)):
        store.add_calculation(project_id, "Bad", "test", {}, {"bad": object()})


def test_project_json_round_trip(tmp_path):
    store = ProjectStore(tmp_path / "projects.sqlite3")
    original_id = store.create_project("Motor drive", "Transient and AC analysis")
    store.add_calculation(original_id, "RL response", "transient",
                          {"R": 12, "L": 0.04}, {"peak_current": 2.5})
    export_path = tmp_path / "motor_drive.json"
    store.export_project(original_id, export_path)
    imported_id = store.import_project(export_path)
    imported = store.get_project(imported_id)
    assert imported["name"] == "Motor drive"
    assert imported["description"] == "Transient and AC analysis"
    calculations = store.list_calculations(imported_id)
    assert len(calculations) == 1
    assert calculations[0]["parameters"] == {"R": 12, "L": 0.04}
    assert calculations[0]["results"] == {"peak_current": 2.5}


def test_import_rejects_unrecognized_file(tmp_path):
    source = tmp_path / "invalid.json"
    source.write_text('{"format":"unknown"}', encoding="utf-8")
    store = ProjectStore(tmp_path / "projects.sqlite3")
    with pytest.raises(ValueError, match="not a supported"):
        store.import_project(source)
    assert store.list_projects() == []


def test_project_store_handles_nested_numeric_values(tmp_path):
    store = ProjectStore(tmp_path / "projects.sqlite3")
    project_id = store.create_project("Numeric analysis")
    store.add_calculation(project_id, "Nested result", "test",
                          {"vector": [1.0, 2.0]},
                          {"spectrum": [[1.0, 2.0], [3.0, 4.0]]})
    record = store.list_calculations(project_id)[0]
    assert record["results"]["spectrum"][1] == [3.0, 4.0]
