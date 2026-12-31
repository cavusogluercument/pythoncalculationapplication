# Python Calculation Suite

<p align="center">
  <img src="docs/logo.svg" width="104" alt="Python Calculation Suite logo">
</p>

<p align="center">
  <strong>Scientific · Mathematical · Engineering Desktop Toolkit</strong><br>
  A modular Python application for calculations, learning and engineering exploration.
</p>

<p align="center">
  <a href="https://github.com/cavusogluercument/pythoncalculationapplication/actions/workflows/tests.yml"><img src="https://github.com/cavusogluercument/pythoncalculationapplication/actions/workflows/tests.yml/badge.svg?branch=main" alt="Python quality checks"></a>
  <img src="https://img.shields.io/badge/Python-3.10--3.13-blue" alt="Python 3.10 to 3.13">
  <img src="https://img.shields.io/badge/version-4.0.0-informational" alt="Source version 4.0.0">
  <img src="https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey" alt="Platforms">
</p>

**Türkçe:** Matematik, fizik, kimya ve mühendislik hesaplamalarını tek bir masaüstü uygulamasında bir araya getiren modüler Python projesi. Arayüzde Türkçe için `CALC_SUITE_LANG=tr` kullanılabilir.

## Highlights

- Modular calculation engines with input validation.
- DC circuit analysis using modified nodal analysis (MNA), with node voltages and branch currents.
- Interactive grid-based DC schematic design with resistor/source placement, node labels, ground selection, JSON persistence and netlist export.
- Single-frequency AC steady-state analysis using complex RMS phasors for RLC networks.
- Balanced three-phase power, star/delta phase relationships and ideal power-factor correction sizing.
- Transformer turns ratio, equivalent-circuit referral, approximate voltage regulation, copper/core losses and efficiency.
- RLC resonance frequency, quality factor, approximate bandwidth and impedance magnitude/phase sweeps.
- Sampled waveform FFT, harmonic spectrum, voltage/current THD, RMS and real-power analysis.
- HTML, PDF and Excel engineering report exports with simulation summaries, input parameters and waveform plots.
- Tkinter desktop application with dark navy / teal styling.
- Separate workspaces for mathematics, engineering, science and data.
- Unit conversion for length, mass, pressure, energy, speed, volume and temperature.
- Persistent local calculation history (up to 5,000 records) with CSV export.
- SQLite engineering project manager with create, rename, archive, delete, calculation inspection and portable JSON import/export.
- Transient, Matrix, Calculus, Three Phase, Transformer, Power Quality, Control Systems, Graphing and Circuit Designer workspaces can save calculation snapshots directly into a selected project.
- Project archives support portable JSON import/export, calculation detail inspection, and project-wide PDF/Excel reports. Circuit Designer snapshots include the editable schematic structure and DC/AC analysis results.
- Multi-curve graphing with estimated intersections and sampled-data CSV export.
- LaTeX expression export and common-rule derivative explanations.
- Session calculation history, clipboard copying and CSV export in the main calculator.
- Automated tests and Ruff checks on Python 3.10, 3.11, 3.12 and 3.13.
- GitHub Actions workflow for a portable Windows x64 build.

## Desktop screenshots

Screenshots are captured from the actual running Tkinter application windows under Xvfb by `scripts/capture_gui.py`. The workflow captures the main calculator and each discoverable `*_gui` workspace. The generated `docs/screenshots/manifest.txt` records successful captures and any modules that could not be launched in the headless environment.

| Main calculator | Mathematics example | Engineering example |
|---|---|---|
| ![Home](docs/screenshots/home.png) | ![Mathematics](docs/screenshots/mathematics.png) | ![Engineering](docs/screenshots/engineering.png) |

All workspace captures: [screenshot directory](docs/screenshots/) · [capture manifest](docs/screenshots/manifest.txt)

| Category | Workspace screenshots |
|---|---|
| Mathematics | [Matrix Studio](docs/screenshots/matrix.png) · [Calculus Studio](docs/screenshots/calculus.png) · [Integral Visualizer](docs/screenshots/integral-visualizer.png) · [Graphing Studio](docs/screenshots/graph.png) · [Algebra Studio](docs/screenshots/algebra.png) · [Complex Numbers](docs/screenshots/complex.png) |
| Electrical | [DC Circuit Solver](docs/screenshots/circuit.png) · [AC Phasor & Power](docs/screenshots/ac-circuit.png) · [Circuit Designer](docs/screenshots/circuit-designer.png) · [Transient Simulation](docs/screenshots/transient.png) · [RLC Resonance](docs/screenshots/resonance.png) · [Three-Phase Power](docs/screenshots/three-phase.png) |
| Engineering | [Control Systems](docs/screenshots/control.png) · [Transformer Analysis](docs/screenshots/transformer.png) · [Power Quality](docs/screenshots/power-quality.png) · [Mechanical Engineering](docs/screenshots/mechanical.png) · [Project Manager](docs/screenshots/project-manager.png) |
| Science & Data | [Statistics](docs/screenshots/statistics.png) · [Machine Learning](docs/screenshots/ml.png) · [Physics](docs/screenshots/physics.png) · [Chemistry](docs/screenshots/chemistry.png) · [Unit Converter](docs/screenshots/units.png) |

## Workspaces

| Workspace | Launch command | Main capabilities |
|---|---|---|
| Main Calculator | `python -m calc_suite.gui` | Scientific functions, electrical basics, session history and CSV export |
| Engineering Project Manager | `python -m calc_suite.project_manager_gui` | SQLite projects, descriptions, archive, delete, calculation history and JSON portability |
| DC Circuit Solver | `python -m calc_suite.circuit_gui` | DC modified nodal analysis with resistors, current sources and voltage sources |
| Engineering Report Generator | `calc_suite.engineering_report.generate_transient_report(...)` | HTML simulation report and companion waveform PNG |
| Transient Simulation Studio | `python -m calc_suite.transient_gui` | RC/RL/RLC step, sine and square excitation, initial conditions, zoomable plots, cursor measurements, CSV/PNG/HTML/PDF/Excel export |
| Circuit Designer | `python -m calc_suite.circuit_designer_gui` | Grid-based R/L/C/source schematic editor, save/load, netlist export, DC and AC phasor solve |
| AC Circuit Solver | `python -m calc_suite.ac_circuit_gui` | Single-frequency AC phasor analysis with R, L, C and complex sources |
| RLC Resonance Analyzer | `python -m calc_suite.resonance_gui` | Series/parallel resonance, Q factor, bandwidth and impedance frequency response |
| Three-Phase Power Studio | `python -m calc_suite.three_phase_gui` | Three-phase P/Q/S, star/delta phase values and ideal capacitor-bank sizing |
| Transformer Analysis | `python -m calc_suite.transformer_gui` | Turns ratio, equivalent impedance referral, approximate regulation, losses and efficiency |
| Power Quality Analyzer | `python -m calc_suite.power_quality_gui` | CSV waveform import, FFT harmonic spectrum, voltage/current THD, RMS and real power |
| Complex Numbers | `python -m calc_suite.complex_gui` | Complex arithmetic, polar form, roots, RMS phasors |
| Integral Visualizer | `python -m calc_suite.integral_visualizer_gui` | Signed areas, exact integrals, Riemann sums, plot export |
| Matrix | `python -m calc_suite.matrix_gui` | Exact Gauss-Jordan, Cramer, inverse, LU/QR decompositions, eigenvalues/eigenvectors, rank and trace |
| Calculus | `python -m calc_suite.calculus_gui` | Symbolic derivatives, integrals, limits, Taylor polynomials, LaTeX copy and derivative explanations |
| Graphing | `python -m calc_suite.graph_gui` | Up to eight functions, sampled intersections, signed-area shading, zoom/pan and CSV export |
| Algebra | `python -m calc_suite.algebra_gui` | Polynomial roots, linear systems, factorization, expansion and simplification |
| Control Systems | `python -m calc_suite.control_gui` | Time/frequency response and control analysis |
| Statistics | `python -m calc_suite.statistics_gui` | Descriptive statistics and statistical analysis |
| Machine Learning | `python -m calc_suite.ml_gui` | Introductory regression/classification workflows |
| Mechanical Engineering | `python -m calc_suite.mechanical_gui` | Stress, strain, beam deflection, Reynolds number, power, heat and pressure loss |
| Physics | `python -m calc_suite.physics_gui` | Gravity, projectile range and photon energy |
| Chemistry | `python -m calc_suite.chemistry_gui` | Molarity, dilution, pH and mole calculations |
| Unit Converter | `python -m calc_suite.units_gui` | SI and common engineering unit conversion |

The main window exposes all 22 registered workspaces in four categories: Mathematics, Electrical, Engineering, and Science & Data. Workspaces open in separate child windows and share a consistent dark theme.

## Installable calculation library

[Package build artifacts](https://github.com/cavusogluercument/pythoncalculationapplication/actions/workflows/pypi-publish.yml) · [PyPI publishing guide](docs/PYPI_PUBLISHING.md). Automatic builds do not publish to PyPI.

From a source checkout build a local wheel (not published to PyPI as part of this change):

```sh
python -m pip wheel . --no-deps -w dist
python -m pip install dist/python_calculation_suite-4.0.0-py3-none-any.whl
calculation-suite
```

The installed calculation package can also be used from another Python project:

```python
from calc_suite.core import ohms_law_voltage, triangle_area
print(ohms_law_voltage(2, 5))
print(triangle_area(4, 3))
```

The wheel provides the calculation modules and CLI, not the standalone Windows desktop installer. For contributions and validating formulas see [CONTRIBUTING.md](CONTRIBUTING.md).

## Quick start

Requires Python 3.10 or newer.

```bash
git clone https://github.com/cavusogluercument/pythoncalculationapplication.git
cd pythoncalculationapplication
python -m venv .venv
```

Activate the environment:

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# Linux / macOS
source .venv/bin/activate
```

Install and launch:

```bash
python -m pip install -e ".[dev,reports]"
python -m calc_suite.gui
```

Linux users may need their distribution's Tkinter package (for example, `python3-tk`).

## Language

English is the default interface language. To enable the available Turkish translations:

```powershell
# Windows PowerShell
$env:CALC_SUITE_LANG = "tr"
python -m calc_suite.gui
```

```bash
# Linux / macOS
CALC_SUITE_LANG=tr python -m calc_suite.gui
```

Translation coverage is partial; some workspace labels and technical messages remain in English.

## Windows portable build

The **Windows desktop build** workflow creates a `CalculationSuite.exe` folder distribution using PyInstaller.

1. Open [GitHub Actions](https://github.com/cavusogluercument/pythoncalculationapplication/actions/workflows/windows-build.yml).
2. Select the latest successful **Windows desktop build** run.
3. Download the `CalculationSuite-Windows-x64` artifact.
4. Extract the complete ZIP archive.
5. Run `CalculationSuite.exe` from the extracted folder.

Keep the accompanying `_internal` directory beside the executable. This is a portable folder build, not an installer. The executable is currently unsigned. GitHub Actions artifacts are temporary downloads and expire according to GitHub's retention policy; Permanent published builds are listed on the [Releases page](https://github.com/cavusogluercument/pythoncalculationapplication/releases).

## Tests and code quality

```bash
python -m pytest -q
ruff check calc_suite tests main.py
```

Continuous integration runs the test suite and Ruff across Python 3.10–3.13. GUI startup smoke tests use a virtual X display in CI. The Windows workflow separately builds the executable and checks that it remains running during its startup smoke test.

## Engineering assumptions and limitations

- Engineering calculators use simplified textbook equations and SI-oriented inputs. They are educational aids, not certified design, safety or compliance software.
- Projectile motion assumes level launch/landing height and neglects air resistance.
- Beam deflection uses the ideal linear-elastic cantilever model with an end point load.
- Chemistry pH calculation uses hydrogen-ion activity; pH is computed from supplied activity, not from a full chemical-equilibrium model.
- Numerical graphing is sampled and can miss discontinuities or sharp features.
- The Turkish interface is not yet fully translated.
- Calculation history is stored locally; exporting to CSV creates a portable copy.
- The Windows package is unsigned; Windows SmartScreen may display a warning.

Always independently verify calculations before using results in safety-critical, clinical, financial or production engineering decisions.

## Project structure

```text
.
├── calc_suite/             # Calculation engines and desktop workspaces
├── tests/                  # Unit and GUI smoke tests
├── docs/
│   ├── screenshots/        # Captured desktop screenshots
│   └── logo.svg
├── scripts/                # Screenshot capture utilities
├── .github/workflows/      # CI, screenshots and Windows packaging
├── desktop.py              # Standalone packaging entry point
├── main.py                 # CLI entry point
├── pyproject.toml
└── CHANGELOG.md
```

## Version

Source version: **4.0.0**. Check [CHANGELOG.md](CHANGELOG.md) for changes and known limitations, and [GitHub Releases](https://github.com/cavusogluercument/pythoncalculationapplication/releases) for the most recent successfully published distribution. A version bump alone does not imply a published release.

## License

MIT — see [LICENSE](LICENSE).

## Author

[Ercüment Çavuşoğlu](https://github.com/cavusogluercument)

## Publishing a release

The release workflow runs after a version change on main, a matching version tag, or a manual dispatch. It verifies the version, tests all supported Python versions, captures all real workspace screenshots, runs Windows tests and checks the packaged executable. Only then does it publish the versioned Windows ZIP, SHA-256 checksum, and screenshots archive to GitHub Releases. An already published version is not overwritten.


### Step-by-step calculus explanations
Calculus Studio includes rule-labelled solution outlines for derivatives, indefinite and definite integrals, limits, and Taylor polynomials. The explanations identify common rules (such as the power rule and Fundamental Theorem of Calculus), show intermediate symbolic expressions, and provide a final symbolic result. For expressions that do not match a simple displayed pattern, the interface labels the step as a symbolic rule application rather than inventing a manual derivation.


### Matrix Studio — interactive Gauss-Jordan trace
The Gauss-Jordan solver records the augmented matrix before elimination and after each row operation. Use **Step viewer** to move backward and forward through row swaps, pivot normalization and elimination, inspecting the exact rational matrix at each stage.


### Integral Visualizer
Launch **Mathematics → Integral Visualizer** from the main desktop application, or run:

```bash
python -m calc_suite.integral_visualizer_gui
```

Enter a function and finite integration bounds to view the curve, signed area, exact symbolic integral, and left/right/midpoint Riemann approximation. Change the rectangle count to explore approximation error. Export the plot to PNG or PDF, or save the numeric curve and summary to an engineering project.


### Algebra Studio — step-by-step equations
Algebra Studio solves polynomial equations and small linear systems. Polynomial explanations show standard form, degree, factorization, and (for quadratics) coefficients, discriminant and quadratic formula, followed by substitution checks. Linear-system explanations show the coefficient and augmented matrices, RREF, pivot columns and whether the system is inconsistent, unique or underdetermined. Results can be archived in Engineering Project Manager.


#### Linear systems with up to three variables
Algebra Studio supports systems in the selected variables `x`, `y` and `z`. Enter one equation per line and specify the variable order as a comma-separated list (for example, `x,y,z`). The solver validates that each equation is linear and uses the selected variable order consistently when building the coefficient matrix.


### Complex Numbers Studio
Launch **Mathematics → Complex Numbers** from the main desktop app, or run:

```bash
python -m calc_suite.complex_gui
```

Features include complex addition/subtraction/multiplication/division, rectangular-to-polar conversion, De Moivre powers, nth roots and RMS phasor construction. Calculation inputs and outputs can be archived in Engineering Project Manager.


### AC Phasor & Power Analysis
Launch **Electrical → AC Phasor & Power** from the main desktop application, or run:

```bash
python -m calc_suite.ac_circuit_gui
```

The AC workspace solves sinusoidal steady-state circuits with RMS phasors, reports node-voltage magnitude/phase, calculates source complex power (active W, reactive var, apparent VA and power factor), and plots logarithmic frequency sweeps for a selected output node. AC solutions and sweep data can be saved to an Engineering Project Manager project. The solver uses the passive sign convention for complex power.


### Three-Phase Power Studio
Launch **Electrical → Three-Phase Power** or run the dedicated desktop workspace:

```bash
python -m calc_suite.three_phase_gui
```

The workspace calculates balanced three-phase P/Q/S and ideal power-factor correction, displays ABC/ACB phase-sequence phasors and line-to-line voltages, and evaluates phase-by-phase complex power and neutral current for three supplied RMS phase-current phasors. Use the Save to project action to archive inputs and results in Engineering Project Manager.

Current scope: the unbalanced calculation assumes supplied phase-to-neutral voltages and phase currents referenced from source to load. It is a steady-state phasor calculation, not a protection or installation design tool.


### Voltage event screening
Power Quality Analyzer now screens complete nonoverlapping cycle RMS blocks for sag, swell and interruption relative to nominal voltage. Event durations and RMS extrema are archived with harmonic results. This educational method is not IEC 61000-4-30 or IEEE 519 compliance certification; synchronized samples and suitable record length are required.
