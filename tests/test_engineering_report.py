from pathlib import Path

import pytest

from calc_suite.engineering_report import generate_transient_report
from calc_suite.transient_solver import simulate_series_transient


def test_transient_report_creates_html_and_plot(tmp_path):
    result = simulate_series_transient(100, 5, 0.2, capacitance=100e-6, samples=200)
    report = generate_transient_report(result, tmp_path / "report.html",
        parameters={"Resistance": "100 ohm", "Capacitance": "100 uF"})
    html = Path(report["html_path"]).read_text(encoding="utf-8")
    assert "Simulation summary" in html
    assert "100 ohm" in html
    assert Path(report["plot_path"]).is_file()
    assert Path(report["plot_path"]).stat().st_size > 0


def test_report_rejects_incomplete_result(tmp_path):
    with pytest.raises(ValueError, match="missing fields"):
        generate_transient_report({}, tmp_path / "invalid.html")
