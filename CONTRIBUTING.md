# Contributing

The Python Calculation Suite welcomes documented mathematics, engineering and software improvements. It is an educational calculation toolkit, not certified design software.

## Local checks

With Python 3.10+:
```sh
python -m pip install -e ".[dev,reports]"
python -m pytest -q
ruff check calc_suite tests main.py scripts
```
Use a virtual display for GUI tests on headless Linux, as in the test workflow.

For a new or corrected formula, document units, valid domains, assumptions, a reproducible input, an independently derived expected value and a reasonable tolerance. Include edge cases (division by zero, invalid dimensions, nonfinite values where applicable). Never include confidential input files or unlicensed material.

For library improvements, keep the CLI and importing `calc_suite` working outside the repository. See the installed-wheel check in `scripts/check_installed_package.py`. Contributions should be your own or appropriately licensed under the repository's [MIT license](LICENSE).
