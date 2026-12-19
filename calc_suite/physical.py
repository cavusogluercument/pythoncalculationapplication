"""Physics and chemistry educational formulas in SI units unless noted."""

import math


def positive(*values):
    if any(not math.isfinite(v) or v <= 0 for v in values):
        raise ValueError("Inputs must be finite and positive.")


def gravitational_force(m1, m2, distance):
    positive(m1, m2, distance)
    return 6.67430e-11*m1*m2/distance**2


def projectile_range(speed, angle, gravity=9.80665):
    positive(gravity)
    if not 0 <= angle <= 90 or speed < 0:
        raise ValueError("Use nonnegative speed and angle between 0 and 90 degrees.")
    return speed**2*math.sin(math.radians(2*angle))/gravity


def photon_energy(wavelength):
    positive(wavelength)
    return 6.62607015e-34*299792458/wavelength


def molarity(moles, liters):
    positive(liters)
    if moles < 0:
        raise ValueError("Moles must be nonnegative.")
    return moles/liters


def dilution_volume(c1, c2, v2):
    positive(c1, c2, v2)
    if c2 > c1:
        raise ValueError("Dilution cannot increase concentration.")
    return c2*v2/c1


def ph(activity):
    positive(activity)
    return -math.log10(activity)


def mass_to_moles(mass, molar_mass):
    positive(molar_mass)
    if mass < 0:
        raise ValueError("Mass must be nonnegative.")
    return mass/molar_mass
