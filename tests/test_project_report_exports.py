from pathlib import Path

import pytest

from calc_suite.project_report_exports import export_project_pdf, export_project_xlsx
from calc_suite.project_store import ProjectStore


@pytest.fixture
def populated_store(tmp_path):
    store = ProjectStore(tmp_path / "projects.sqlite3")
    project_id = store.create_project("Motor drive study", "AC and transient analysis")
    store.add_calculation(
        project_id, "Three-phase power", "Three Phase Studio",
        {"voltage_v": 400, "power_factor": 0.92},
        {"active_power_w": 12000, "reactive_power_var": 5100},
    )
    store.add_calculation(
        project_id, "Control response", "Control Systems Studio",
        {"numerator": [1], "denominator": [1, 2, 1]},
        {"stable": True, "step_response": [0.0, 0.4, 0.8]},
    )
    return store, project_id


def test_project_pdf_report_contains_archived_calculations(tmp_path, populated_store):
    pytest.importorskip("reportlab")
    store, project_id = populated_store
    path = Path(export_project_pdf(store, project_id, tmp_path / "project.pdf"))
    assert path.is_file()
    assert path.read_bytes().startswith(b"%PDF")


def test_project_excel_report_has_summary_and_archive(tmp_path, populated_store):
    openpyxl = pytest.importorskip("openpyxl")
    store, project_id = populated_store
    path = Path(export_project_xlsx(store, project_id, tmp_path / "project.xlsx"))
    assert path.is_file()
    workbook = openpyxl.load_workbook(path, data_only=True)
    assert workbook.sheetnames == ["Project Summary", "Calculation Archive"]
    archive = workbook["Calculation Archive"]
    assert archive.max_row == 3
    # The project store returns the newest calculation first.
    assert archive["C2"].value == "Control response"
    assert archive["C3"].value == "Three-phase power"
    assert "step_response" in archive["F2"].value
    assert "active_power_w" in archive["F3"].value


def test_project_report_rejects_unknown_project(tmp_path):
    store = ProjectStore(tmp_path / "projects.sqlite3")
    with pytest.raises(KeyError):
        export_project_pdf(store, 1234, tmp_path / "missing.pdf")
    with pytest.raises(KeyError):
        export_project_xlsx(store, 1234, tmp_path / "missing.xlsx")
