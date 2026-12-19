"""Offline dimensional unit conversion."""

import math

GROUPS = {
    "Length": {"m": 1, "cm": .01, "mm": .001, "km": 1000, "in": .0254, "ft": .3048, "mi": 1609.344},
    "Mass": {"kg": 1, "g": .001, "mg": 1e-6, "lb": .45359237, "oz": .028349523125},
    "Pressure": {"Pa": 1, "kPa": 1000, "MPa": 1e6, "bar": 1e5, "atm": 101325, "psi": 6894.757293168},
    "Energy": {"J": 1, "kJ": 1000, "Wh": 3600, "kWh": 3.6e6, "kcal": 4184},
    "Speed": {"m/s": 1, "km/h": 1/3.6, "mph": .44704},
    "Volume": {"L": 1, "mL": .001, "m³": 1000, "US gal": 3.785411784},
    "Temperature": {"°C": 1, "°F": 1, "K": 1},
}


def convert(value, group, source, target):
    if not math.isfinite(value):
        raise ValueError("Value must be finite.")
    if group not in GROUPS or source not in GROUPS[group] or target not in GROUPS[group]:
        raise ValueError("Choose compatible units.")
    if group == "Temperature":
        kelvin = {"°C": lambda x: x+273.15, "°F": lambda x: (x-32)*5/9+273.15, "K": lambda x: x}[source](value)
        if kelvin < 0:
            raise ValueError("Temperature below absolute zero.")
        return {"°C": lambda x: x-273.15, "°F": lambda x: (x-273.15)*9/5+32, "K": lambda x: x}[target](kelvin)
    return value*GROUPS[group][source]/GROUPS[group][target]
