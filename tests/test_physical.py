import pytest

from calc_suite import physical as p


def test_projectile():
    assert p.projectile_range(10, 45, 10) == pytest.approx(10)


def test_molarity():
    assert p.molarity(2, 4) == 0.5


def test_ph():
    assert p.ph(1e-7) == 7


def test_dilution():
    assert p.dilution_volume(2, 1, 100) == 50
