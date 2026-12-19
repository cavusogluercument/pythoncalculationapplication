from fractions import Fraction

from calc_suite.matrix import solve


def test_unique():
    result = solve([[2, 1], [1, -1]], [5, 1])
    assert result["solution"] == [2, 1]
    assert result["status"] == "unique"


def test_fraction():
    assert solve([[3]], [1])["solution"] == [Fraction(1, 3)]


def test_infinite():
    assert solve([[1, 2], [2, 4]], [3, 6])["status"] == "infinite"


def test_inconsistent():
    assert solve([[1, 2], [2, 4]], [3, 7])["status"] == "inconsistent"



def test_trace_contains_initial_and_final_augmented_matrices():
    result = solve([[2, 1], [1, -1]], [5, 1])
    assert result["trace"][0]["operation"] == "Initial augmented matrix"
    assert result["trace"][-1]["matrix"] == result["rref"]
    assert len(result["trace"]) == len(result["steps"]) + 1


def test_trace_records_each_row_operation():
    result = solve([[0, 1], [2, 3]], [4, 5])
    operations = [item["operation"] for item in result["trace"]]
    assert any("swap pivot row" in operation for operation in operations)
    assert any("Normalize pivot row" in operation for operation in operations)
    assert any("Eliminate column" in operation for operation in operations)


def test_trace_is_independent_snapshot_per_step():
    result = solve([[1, 1], [1, -1]], [4, 2])
    assert result["trace"][0]["matrix"] != result["trace"][-1]["matrix"]
    assert result["trace"][0]["matrix"][0][0] == Fraction(1)
