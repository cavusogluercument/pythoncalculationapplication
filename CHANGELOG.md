# Changelog

## 4.0.0 — Release candidate

### Release readiness
- Added a single registry for all 22 desktop workspaces, parent-aware navigation, and a shared dark theme.
- Repaired Calculus Studio startup and line break rendering; fixed algebra's default example, complex polynomial roots, and AC/DC calculation snapshot persistence.
- Rejected incomplete/nonfinite waveform CSV samples rather than silently shifting voltage and current alignment.
- Included report dependencies in test and Windows package builds; corrected invalid complex-division expectations and transient fixture sample counts.
- Extended GUI smoke coverage to every workspace, and required nonblank actual screenshots for the release.
- Added a release pipeline that publishes only after quality checks, screenshot capture, Windows packaging and startup smoke verification.

### Earlier development changes

### Added
- ABC and ACB balanced phase-sequence phasors and line-to-line voltage conversion.
- Unbalanced three-phase phase-by-phase complex power and neutral-current calculation.
- Expanded Three-Phase Power Studio interface with editable phase-current phasors and project snapshot support.
- Regression tests for phase sequence, line voltage magnitude and neutral-current behaviour.

### Added
- AC complex-power calculations with active, reactive, apparent power and power factor.
- Series RLC impedance utility and logarithmic frequency-sweep analysis.
- AC Phasor & Power Analysis GUI with node-voltage phasors, source power, frequency response plots and project snapshots.
- Main Engineering navigation entry and regression tests for power, resonance and sweep behaviour.

### Added
- Complex Numbers Studio with arithmetic, polar conversion, De Moivre powers, nth roots and RMS phasor utilities.
- Complex-number analysis snapshots saved through Engineering Project Manager.
- Complex arithmetic, polar round-trip, roots and phasor regression tests.

### Fixed
- Corrected linear-system parsing so x, y and z remain distinct symbols instead of being collapsed onto the first selected variable.

### Added
- Algebra Studio variable selector for one-, two- and three-variable systems.
- Regression tests for three-variable systems, variable ordering, unselected variables and nonlinear rejection.

### Added
- Polynomial solution traces with degree, factorization, quadratic discriminant and root substitution verification.
- Linear-system explanations with coefficient matrix, augmented matrix, RREF, pivots and solution classification.
- Algebra Studio project archive actions for equations, systems and symbolic transformations.
- Regression coverage for quadratic, unique, underdetermined and constant-polynomial cases.

### Added
- Integral Visualizer desktop workspace with signed-area plotting and exact symbolic definite integration.
- Left, right and midpoint Riemann sums with configurable rectangle count and absolute error.
- PNG/PDF graph export and engineering project snapshot support.
- Automated numerical, validation and signed-area tests for the integral profile engine.

### Added
- Interactive Matrix Studio step viewer for Gauss-Jordan elimination.
- Exact augmented-matrix snapshots after row swaps, pivot normalization and elimination.
- Regression tests for trace completeness, final RREF consistency and independent snapshots.

### Added
- Rule-labelled step-by-step explanations in Calculus Studio for derivatives, integrals, limits and Taylor polynomials.
- Taylor coefficient breakdown and definite-integral evaluation using the Fundamental Theorem of Calculus.
- Regression tests for calculus explanation output.

### Added
- Project-wide PDF reports with project metadata, calculation index, inputs and archived results.
- Project-wide Excel workbooks with project summary, module counts and structured calculation archive.
- PDF and Excel export controls in Engineering Project Manager.
- Tests for report generation, workbook contents and missing-project handling.

### Added
- Control Systems Studio project snapshots with poles, frequency response and step-response samples.
- Graphing Studio project snapshots with function expressions and sampled x/y curve data.
- Circuit Designer project snapshots containing schematic topology and solved DC/AC results.

### Added
- Project archive actions for three-phase power, transformer and power-quality analysis.
- NumPy-aware JSON normalization for calculation snapshots, including harmonic spectrum arrays.

### Fixed
- Project snapshot serialization now converts array/scalar-like numeric values before strict JSON persistence.

### Added
- Portable project JSON export/import with validated format marker and rollback if calculation import fails.
- Project Manager import/export controls and calculation snapshot inspection.
- Reusable project destination dialog and direct Transient Studio snapshot archiving.
- Automated project round-trip and invalid-import tests.

### Added
- SQLite-backed Engineering Project Manager with project lifecycle operations and per-project JSON calculation snapshots.
- Project Manager desktop workspace integrated into the main Engineering navigation.
- Project-store validation, cascade deletion and archive lifecycle tests.

### Added
- Optional ReportLab PDF and openpyxl Excel exports for transient simulation results.
- Excel workbook includes summary, parameter list, sample-by-sample waveform data and a voltage chart.
- Transient Studio exposes HTML, PDF and Excel report actions.

### Fixed
- Corrected the series voltage-source circuit solver regression test argument order.
- Added sampled curve-intersection estimation used by Graphing Studio.

### Added
- HTML engineering report generator for transient simulations, including model summary, supplied input parameters, waveform plot and engineering-use disclaimer.
- Transient Studio report export action and automated report-generation tests.

### Added
- Transient Studio supports step, sinusoidal and square-wave source excitation, configurable frequency/amplitude/offset and square-wave duty cycle.
- Interactive Matplotlib navigation toolbar, nearest-sample cursor readout, CSV waveform export and PNG plot export.
- Regression tests for sinusoidal and square-wave excitation and invalid source configuration.

### Added
- Transient Simulation Studio for series RC, RL and RLC DC-step responses, including configurable initial conditions and time-domain voltage/current plots.
- SciPy solve_ivp-based transient solver with RC/RL analytical-response regression tests.

### Added
- Circuit Designer now supports capacitor and inductor components, AC phasor analysis through the existing MNA engine, and RLC schematic persistence/netlist export.
- Explicit validation prevents unsupported DC operating-point analysis when reactive components are present.

### Added
- Interactive Circuit Designer with grid-snapped two-terminal components, named electrical nodes, ground selection, schematic save/load, DC MNA solve and netlist export.

### Added
- Power Quality Analyzer for sampled voltage/current CSV waveforms, FFT spectra, harmonic RMS estimates, voltage/current THD, RMS values and real power.
- Tkinter/Matplotlib interface for CSV import and harmonic spectrum visualization.\n\n### Added\n- Transformer Analysis Studio with ideal turns ratio, equivalent impedance referral, approximate voltage regulation, copper loss and efficiency calculations.\n\n### Added\n- Three-Phase Power Studio: balanced active/reactive/apparent power, star/delta phase values, and ideal capacitor-bank sizing for power-factor correction.\n\n### Added\n- RLC Resonance Analyzer with series/parallel resonance, Q factor, approximate bandwidth, and impedance magnitude/phase frequency sweeps.\n- Tkinter/Matplotlib workspace for visualizing series-RLC frequency response.\n\n### Added\n- AC Circuit Solver for single-frequency sinusoidal steady-state RLC analysis using RMS phasors and complex MNA.\n\n### Added\n- DC Circuit Solver workspace based on modified nodal analysis (MNA), supporting resistors, independent current sources and independent voltage sources.\n- Circuit solver validation and tests for voltage dividers, source polarity, and floating networks.

### Added
- Matrix Studio: exact-rational LU and QR decompositions, eigenvalue/eigenvector analysis, matrix rank and trace.

### Added
- Algebra Studio supports polynomial root solving and small linear systems with matrix-form output.
- Safe expression parsing supports x, y and z symbols.

### Added
- Calculus Studio can copy supported expressions as LaTeX and display common-rule derivative explanations.
- Formula helper functions include unit tests.

### Added
- Persistent local calculation history with a 5,000-record cap and resilient JSON loading.
- Graphing Studio support for estimated curve intersections and CSV data export.

### Changed
- Improved dark-theme combobox styling and calculation search placement.
- Updated desktop screenshots and clarified their scope in the README.
- Added a tag-triggered release workflow that reruns tests and builds the Windows package.

### Validation
- Python quality checks pass on the current main branch across Python 3.10–3.13.
- Windows packaging is being rechecked after improving dependency caching and retry handling.

## 3.0.0 — Published

### Added
- Symbolic calculus, algebra and exact matrix workspaces.
- Multi-function plotting, electrical and mechanical engineering calculators.
- Control-system frequency and time responses, ideal PID and sampled root locus.
- Statistics, regression and binary classification evaluation.
- Physics, chemistry and offline unit conversion.
- Categorized desktop navigation, calculation search and CSV history export.
- Partial Turkish localization, automated screenshots and Tk workspace startup tests.
- Windows portable build workflow.

### Compatibility
- Python 3.10–3.13 tested through CI.
- Original numbered educational scripts retained.

### Known limitations
- Desktop localization is incomplete.
- Engineering formulas are educational models, not certified design tools.
- Symbolic integration explanations cover selected rules only.
- Windows distribution is unsigned. A portable ZIP is attached to the published v3.0.0 release.
- No hosted web edition or persistent calculation history yet.

## 2.0.0
- Modular calculation engine, CLI, initial unit tests and CI.
