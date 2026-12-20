"""Single registry for desktop navigation, screenshots and GUI tests."""

from importlib import import_module

WORKSPACE_GROUPS = {
    "Mathematics": (
        ("Matrix Studio", "matrix_gui", "open_studio"),
        ("Calculus Studio", "calculus_gui", "open_calculus"),
        ("Integral Visualizer", "integral_visualizer_gui", "open_integral_visualizer"),
        ("Graphing Studio", "graph_gui", "open_graph"),
        ("Algebra Studio", "algebra_gui", "open_algebra"),
        ("Complex Numbers", "complex_gui", "open_complex_numbers"),
    ),
    "Electrical": (
        ("DC Circuit Solver", "circuit_gui", "open_studio"),
        ("AC Phasor & Power", "ac_circuit_gui", "open_studio"),
        ("Circuit Designer", "circuit_designer_gui", "open_studio"),
        ("Transient Simulation", "transient_gui", "open_studio"),
        ("RLC Resonance", "resonance_gui", "open_studio"),
        ("Three-Phase Power", "three_phase_gui", "open_studio"),
    ),
    "Engineering": (
        ("Control Systems", "control_gui", "open_control"),
        ("Transformer Analysis", "transformer_gui", "open_studio"),
        ("Power Quality", "power_quality_gui", "open_studio"),
        ("Mechanical Engineering", "mechanical_gui", "open_mechanical"),
        ("Project Manager", "project_manager_gui", "open_project_manager"),
    ),
    "Science & Data": (
        ("Statistics", "statistics_gui", "open_statistics"),
        ("Machine Learning", "ml_gui", "open_ml"),
        ("Physics", "physics_gui", "open_physics"),
        ("Chemistry", "chemistry_gui", "open_chemistry"),
        ("Unit Converter", "units_gui", "open_units"),
    ),
}

WORKSPACES = tuple(item for group in WORKSPACE_GROUPS.values() for item in group)


def launch_workspace(module, launcher, parent=None):
    """Resolve a registered launcher and open it."""
    return getattr(import_module(f"calc_suite.{module}"), launcher)(parent)
