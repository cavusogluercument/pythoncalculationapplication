"""Interactive command-line interface."""

from __future__ import annotations

from . import __version__
from . import core


def _number(prompt: str) -> float:
    while True:
        try:
            return float(input(prompt).strip().replace(",", "."))
        except ValueError:
            print("Please enter a valid number (e.g. 12.5).")


def run() -> None:
    actions = {
        "1": ("Addition", lambda: core.add(_number("First number: "), _number("Second number: "))),
        "2": ("Subtraction", lambda: core.subtract(_number("First number: "), _number("Second number: "))),
        "3": ("Multiplication", lambda: core.multiply(_number("First number: "), _number("Second number: "))),
        "4": ("Division", lambda: core.divide(_number("Dividend: "), _number("Divisor: "))),
        "5": ("Triangle area", lambda: core.triangle_area(_number("Base: "), _number("Height: "))),
        "6": ("Hypotenuse", lambda: core.hypotenuse(_number("Side A: "), _number("Side B: "))),
        "7": ("BMI", lambda: core.bmi(_number("Weight (kg): "), _number("Height (m): "))),
        "8": ("Ohm's law — voltage", lambda: core.ohms_law_voltage(_number("Current (A): "), _number("Resistance (Ω): "))),
        "9": ("Quadratic equation roots", lambda: core.quadratic_roots(_number("a: "), _number("b: "), _number("c: "))),
    }
    print(f"\\nPython Calculation Suite v{__version__}")
    while True:
        print("\\n" + "=" * 38)
        for key, (label, _) in actions.items():
            print(f"{key}. {label}")
        print("0. Exit")
        choice = input("Select an operation: ").strip()
        if choice == "0":
            print("Goodbye!")
            return
        action = actions.get(choice)
        if action is None:
            print("Unknown option. Please choose from the menu.")
            continue
        try:
            print(f"Result — {action[0]}: {action[1]()}")
        except (ValueError, OverflowError) as error:
            print(f"Calculation error: {error}")
