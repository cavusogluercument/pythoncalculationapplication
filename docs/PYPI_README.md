# Python Calculation Suite

A modular MIT-licensed Python toolkit for mathematical, scientific and engineering calculations. It includes calculation engines and an interactive console application.

## Installation from a verified wheel

```sh
python -m pip install python_calculation_suite-4.0.0-py3-none-any.whl
calculation-suite
```

Python 3.10+ is supported. Dependencies are installed by pip. The additional reporting dependencies are optional (see the project repository).

## Library example

```python
from calc_suite.core import ohms_law_voltage, triangle_area, quadratic_roots

print(ohms_law_voltage(2, 5))
print(triangle_area(4, 3))
print(quadratic_roots(1, -3, 2))
```

Use the repository for the full desktop workflow, examples and tests. The wheel is **not** the standalone Windows installer. Results and units require independent verification before any critical engineering or production use; the toolkit is not a certified engineering product.

- [Source and full documentation](https://github.com/cavusogluercument/pythoncalculationapplication)
- [Contribution guide](https://github.com/cavusogluercument/pythoncalculationapplication/blob/main/CONTRIBUTING.md)
- [Report a bug](https://github.com/cavusogluercument/pythoncalculationapplication/issues)
- [MIT license](https://github.com/cavusogluercument/pythoncalculationapplication/blob/main/LICENSE)
