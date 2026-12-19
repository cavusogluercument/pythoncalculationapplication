"""Mechanical engineering calculations in SI units."""

import math


def positive(*values):
    if any(not math.isfinite(v) or v <= 0 for v in values):
        raise ValueError("Inputs must be finite and positive.")


def stress(force, area):
    positive(area)
    return force / area


def strain(extension, length):
    positive(length)
    return extension / length


def beam_deflection(force, length, modulus, inertia):
    """Cantilever beam with a point load at its free end."""
    positive(length, modulus, inertia)
    return force * length**3 / (3 * modulus * inertia)


def reynolds(density, velocity, diameter, viscosity):
    positive(density, diameter, viscosity)
    return density * abs(velocity) * diameter / viscosity


def shaft_power(torque, rpm):
    return torque * rpm * 2 * math.pi / 60


def heat_energy(mass, specific_heat, temperature_change):
    positive(mass, specific_heat)
    return mass * specific_heat * temperature_change


def darcy_loss(friction_factor, length, diameter, density, velocity):
    positive(friction_factor, length, diameter, density)
    return friction_factor * length / diameter * density * velocity**2 / 2
