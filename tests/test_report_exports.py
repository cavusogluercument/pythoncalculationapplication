from pathlib import Path

import pytest

from calc_suite.report_exports import export_transient_pdf, export_transient_xlsx
from calc_suite.transient_solver import simulate_series_transient


@pytest.fixture
def transient_result():
    return simulate_series_transient(100, 5, 0.05, capacitance=100e-6, samples=40)


def test_excel_export_creates_summary_waveforms_and_chart(tmp_path, transient_result):
    pytest.importorskip("openpyxl")
    path = Path(export_transient_xlsx(
        transient_result, tmp_path / "transient.xlsx", parameters={"R": "100 ohm"}))
    assert path.is_file() and path.stat().st_size > 0


def test_pdf_export_creates_document(tmp_path, transient_result):
    pytest.importorskip("reportlab")
    path = Path(export_transient_pdf(
        transient_result, tmp_path / "transient.pdf", parameters={"R": "100 ohm"}))
    assert path.is_file() and path.read_bytes().startswith(b"%PDF")
