"""CSV input must preserve sample alignment."""

import pytest

from calc_suite.power_quality_gui import _load_column


def test_csv_column_rejects_missing_sample(tmp_path):
    path = tmp_path / "waveform.csv"
    path.write_text("voltage,current\n1,2\n,3\n4,5\n")
    with pytest.raises(ValueError, match="Missing.*row 3"):
        _load_column(path, "voltage")


def test_csv_column_reads_samples_in_order(tmp_path):
    path = tmp_path / "waveform.csv"
    path.write_text("voltage,current\n1,2\n3,4\n")
    assert _load_column(path, "voltage").tolist() == [1.0, 3.0]
