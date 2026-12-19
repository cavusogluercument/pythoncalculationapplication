# Python Calculation Suite

<img src="docs/logo.svg" width="96" alt="Calculation Suite logo">

[![Python quality checks](https://github.com/cavusogluercument/pythoncalculationapplication/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/cavusogluercument/pythoncalculationapplication/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Version](https://img.shields.io/badge/version-2.0.0-blue)

**Mathematics · Physics · Engineering · Education**

> Türkçe: Matematiksel ve bilimsel hesaplamalar için modüler Python kütüphanesi ve interaktif terminal uygulaması.

A modular collection of mathematical, engineering, physics, and scientific calculation tools. The repository preserves the original beginner-friendly Python exercises while introducing a calculation library with automated tests and an interactive command-line application.

## Highlights

- **54 original exercises** retained at the repository root for learning and reference.
- **Reusable calculation engine** in `calc_suite/core.py` with input validation.
- **Interactive CLI** for common calculations.
- **Automated tests** with pytest.
- **Continuous integration** across Python 3.10–3.13.
- **Code quality checks** with Ruff.

## Quick start

Requires Python 3.10 or newer.

```bash
git clone https://github.com/cavusogluercument/pythoncalculationapplication.git
cd pythoncalculationapplication
python main.py
```

## Desktop application

Launch the dark-themed Tkinter interface:

```bash
python -m calc_suite.gui
```

Includes twenty-two calculation options, input validation, in-memory session history, clipboard result copying, history clearing and Enter-key calculation. The desktop interface uses a dark navy and teal visual identity. Linux users may need to install the system Python Tkinter package.

## Turkish interface / Türkçe arayüz

Windows PowerShell:

```powershell
$env:CALC_SUITE_LANG = "tr"
python -m calc_suite.gui
```

Linux/macOS: `CALC_SUITE_LANG=tr python -m calc_suite.gui`. English is the default. Calculation engine error details remain in English.

## Desktop screenshots

[![Desktop screenshots](https://github.com/cavusogluercument/pythoncalculationapplication/actions/workflows/screenshots.yml/badge.svg)](https://github.com/cavusogluercument/pythoncalculationapplication/actions/workflows/screenshots.yml)

Screenshots are captured from the actual Tkinter application on Linux using Xvfb. Once the capture workflow succeeds, the images below are available in the repository.

| Home | Mathematics | Engineering |
|---|---|---|
| ![Home screen](docs/screenshots/home.png) | ![Triangle area calculation](docs/screenshots/mathematics.png) | ![DC power calculation](docs/screenshots/engineering.png) |

[Capture workflow and downloadable artifacts](https://github.com/cavusogluercument/pythoncalculationapplication/actions/workflows/screenshots.yml)

## Export calculation history

Use **Export CSV** in the desktop application to save UTC timestamps, operation names, inputs and results in an Excel-compatible UTF-8 CSV file. History remains in memory until exported or cleared.

## Matrix & Linear Algebra Studio

Open **Matrix Studio** from the desktop application or run `python -m calc_suite.matrix_gui`. Enter 1–10 equations and unknowns, including exact fractions such as `1/3`. Gauss-Jordan elimination reports system classification, rank, reduced row echelon form and row operations.

## Linear algebra

- 2×2 matrix determinant: `ad - bc`.
- Solve `ax + by = e`, `cx + dy = f` for `(x, y)`; singular systems are rejected.

## Scientific tools

- Kinetic energy (J)
- Ideal gas pressure (Pa)
- Logarithms with arbitrary valid bases
- Sine and cosine of angles in degrees
- Square root and exponential functions
- Basic arithmetic and Ohm's law voltage

## Engineering tools

| Tool | Formula | Output |
|---|---|---|
| DC power | P = V × I | W |
| Parallel resistance | R = 1/(1/R1 + 1/R2) | Ω |
| RC cutoff | f = 1/(2πRC) | Hz |
| LC resonance | f = 1/(2π√LC) | Hz |

Use SI units for all engineering inputs.

## Development setup

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest -q
ruff check calc_suite tests main.py
```

## Available CLI calculations

| Menu | Calculation |
|---:|---|
| 1–4 | Addition, subtraction, multiplication, division |
| 5 | Triangle area |
| 6 | Right-triangle hypotenuse |
| 7 | Body mass index (BMI) |
| 8 | Ohm's law voltage |
| 9 | Quadratic equation roots (including complex roots) |

## Python API examples

```python
from calc_suite.core import bmi, half_life_remaining, quadratic_roots

print(bmi(80, 1.80))
print(half_life_remaining(100, 10, 20))
print(quadratic_roots(1, -3, 2))
```

Invalid physical inputs, non-finite values, and division by zero raise `ValueError` with an explanatory message.

## Project structure

```text
.
├── calc_suite/
│   ├── __init__.py
│   ├── core.py
│   ├── cli.py
│   ├── engineering.py
│   └── gui.py
├── tests/
│   ├── test_core.py
│   └── test_engineering.py
├── .github/workflows/tests.yml
├── main.py
├── pyproject.toml
└── [54 original exercise scripts]
```

## Roadmap

- [x] Introduce a reusable calculation core
- [x] Add an interactive CLI
- [x] Add unit tests and CI
- [ ] Expand scientific and engineering modules
- [x] Add an initial graphical desktop interface
- [x] Add in-memory desktop calculation history
- [ ] Add persistent history and export
- [ ] Publish a versioned release

## Language

Documentation and original exercises include Turkish content. The code API and primary documentation use English identifiers for consistency and portability.

## Author

[Ercüment Çavuşoğlu](https://github.com/cavusogluercument)

## License

See repository licensing information.

## Calculus Studio

Install with `python -m pip install -e .` and launch `python -m calc_suite.calculus_gui`. Supports symbolic derivatives, definite and indefinite integrals, limits, exact results and antiderivative verification. Use explicit multiplication, e.g. `2*x`, and `^` for powers. Matrix Studio also supports Cramer, determinant and inverse.

## Graphing Studio

Launch `python -m calc_suite.graph_gui` after installing the project. Plot up to eight functions separated by semicolons, for example `sin(x); cos(x); x^2`. Choose the x interval, optionally shade signed areas, and use the toolbar to zoom, pan and save figures. Sampled plots are approximate; discontinuities may require narrower intervals.

## Algebra Studio

Run `python -m calc_suite.algebra_gui` for real equation solving, factorization, expansion, simplification and partial fraction decomposition. Use explicit multiplication, for example `x^2-5*x+6=0`.

## Electrical engineering calculators

The desktop calculator includes series RLC complex impedance, balanced three-phase active power (line voltage and current), ideal transformer voltage, unloaded voltage divider and capacitor stored energy. Inputs use SI units.

## Control Systems Studio

Run `python -m calc_suite.control_gui`. Enter numerator and denominator coefficients in descending powers of s. View Bode magnitude and phase in Hz, denominator poles and strict left-half-plane stability. This is a continuous-time transfer-function tool; it does not cancel common factors or compute closed-loop margins.

Control Systems Studio also provides step and strictly proper impulse responses, sampled Nyquist plots, and approximate rise time, 2% settling time and overshoot for stable systems with nonzero DC gain. Metrics depend on simulation duration and sampling; Nyquist plots are not an automated stability criterion.

The PID / Root Locus workspace simulates ideal PID unity negative feedback and samples plant roots for nonnegative proportional gains. It does not implement derivative filtering, actuator saturation, automatic tuning or branch tracking.

## Statistics Studio

Run `python -m calc_suite.statistics_gui`. Enter comma-separated observations for descriptive statistics and histograms, or paired X and Y observations for simple linear regression, R² and slope p-value. Variance and standard deviation use sample (n-1) normalization.

Statistics Studio supports Pearson and Spearman correlations, two-sided Welch independent-sample and paired t-tests, scatter plots and box plots. Users must assess sampling assumptions and interpret p-values in context.

Additional statistics tools: Shapiro-Wilk normality test, Student-t 95% confidence interval for the mean, and classical one-way ANOVA (two groups in the desktop UI, multiple groups in the Python API). Classical ANOVA assumes independent observations and equal group variances.

## Machine Learning Evaluation Studio

Run `python -m calc_suite.ml_gui` to calculate MAE, MSE, RMSE, R², binary confusion matrix, accuracy, precision, recall, F1 and ROC AUC from supplied predictions. Undefined metrics are shown as NaN. ROC AUC accepts continuous scores; the current plot displays scores by class, not a ROC curve.

## Mechanical Engineering Studio

Run `python -m calc_suite.mechanical_gui`. SI calculators include normal stress, engineering strain, linear-elastic cantilever tip deflection under a point load, Reynolds number, shaft power, sensible heat and Darcy-Weisbach pressure loss. These simplified formulas are educational tools, not validated engineering design software.

## Physics and Chemistry Studios

Launch `python -m calc_suite.physics_gui` or `python -m calc_suite.chemistry_gui`. Physics includes Newtonian gravity, ideal projectile range (level ground, no drag) and photon energy. Chemistry includes molarity, dilution, pH from hydrogen ion activity and mass-to-mole conversion.

The main desktop window now provides a compact workspace selector and live calculation-name filtering instead of a vertical stack of studio buttons.

## Unit Converter

Run `python -m calc_suite.units_gui` or select Unit Converter from Workspaces. Supports length, mass, pressure, energy, speed, volume and temperature, including absolute-zero validation.

## Windows portable build

The Windows desktop build workflow packages the application with PyInstaller. After a successful run, download the `CalculationSuite-Windows-x64` artifact from GitHub Actions, extract the entire folder, and launch `CalculationSuite.exe`. This is a portable unsigned folder distribution, not an installer. The build checks startup but does not verify every packaged workspace.

## Release status

Version 3.0.0 is in preparation. See [CHANGELOG.md](CHANGELOG.md) for changes and known limitations. Download a Windows artifact only after the corresponding build succeeds; a tagged release is not yet published.
