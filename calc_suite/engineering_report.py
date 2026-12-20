"""HTML engineering report generation for transient simulation results."""

from datetime import datetime, timezone
from html import escape
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def generate_transient_report(result, output_path, *, title="Transient Simulation Report",
                              project_name="Python Calculation Suite", parameters=None):
    """Create a self-contained HTML report and companion waveform plot PNG."""
    required = {"time_s", "source_voltage_v", "resistor_voltage_v",
                "capacitor_voltage_v", "inductor_voltage_v", "current_a",
                "topology", "source_type"}
    missing = required.difference(result)
    if missing:
        raise ValueError(f"Simulation result is missing fields: {', '.join(sorted(missing))}")
    time = result["time_s"]
    if len(time) < 2:
        raise ValueError("At least two simulation samples are required.")
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    plot_path = output.with_name(output.stem + "_waveforms.png")

    figure, (voltage_axis, current_axis) = plt.subplots(2, 1, figsize=(10, 7), sharex=True)
    voltage_axis.plot(time, result["source_voltage_v"], label="Source")
    voltage_axis.plot(time, result["resistor_voltage_v"], label="Resistor")
    if result["topology"] in {"RC", "RLC"}:
        voltage_axis.plot(time, result["capacitor_voltage_v"], label="Capacitor")
    if result["topology"] in {"RL", "RLC"}:
        voltage_axis.plot(time, result["inductor_voltage_v"], label="Inductor")
    voltage_axis.set_ylabel("Voltage (V)")
    voltage_axis.grid(True, alpha=0.25)
    voltage_axis.legend()
    current_axis.plot(time, result["current_a"], label="Series current")
    current_axis.set_ylabel("Current (A)")
    current_axis.set_xlabel("Time (s)")
    current_axis.grid(True, alpha=0.25)
    current_axis.legend()
    figure.suptitle(title)
    figure.tight_layout()
    figure.savefig(plot_path, dpi=160, bbox_inches="tight")
    plt.close(figure)

    current = result["current_a"]
    source = result["source_voltage_v"]
    resistor = result["resistor_voltage_v"]
    capacitor = result["capacitor_voltage_v"]
    inductor = result["inductor_voltage_v"]
    rows = [
        ("Topology", result["topology"]),
        ("Source waveform", result["source_type"]),
        ("Samples", str(len(time))),
        ("Simulation duration", f"{float(time[-1] - time[0]):.8g} s"),
        ("Source voltage peak", f"{max(abs(float(v)) for v in source):.8g} V"),
        ("Current peak", f"{max(abs(float(v)) for v in current):.8g} A"),
        ("Final current", f"{float(current[-1]):.8g} A"),
        ("Final capacitor voltage", f"{float(capacitor[-1]):.8g} V"),
        ("Final inductor voltage", f"{float(inductor[-1]):.8g} V"),
        ("Final resistor voltage", f"{float(resistor[-1]):.8g} V"),
    ]
    parameter_rows = "".join(
        f"<tr><th>{escape(str(key))}</th><td>{escape(str(value))}</td></tr>"
        for key, value in (parameters or {}).items()
    )
    metric_rows = "".join(
        f"<tr><th>{escape(label)}</th><td>{escape(value)}</td></tr>"
        for label, value in rows
    )
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<style>
body{{font:15px/1.55 Arial,sans-serif;max-width:1000px;margin:36px auto;padding:0 22px;color:#172334}}
h1,h2{{color:#12304a}}.meta{{color:#526579}}table{{border-collapse:collapse;width:100%;margin:12px 0 28px}}
th,td{{border:1px solid #d8e0e8;padding:9px;text-align:left}}th{{background:#f1f5f9;width:38%}}
img{{max-width:100%;border:1px solid #d8e0e8;border-radius:8px}}
footer{{margin-top:34px;color:#607080;font-size:12px}}
</style></head><body>
<h1>{escape(title)}</h1>
<p class="meta">{escape(project_name)} · Generated {datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}</p>
<h2>Simulation summary</h2><table>{metric_rows}</table>
<h2>Input parameters</h2><table>{parameter_rows or "<tr><td>No input parameters supplied.</td></tr>"}</table>
<h2>Waveform plots</h2><img src="{escape(plot_path.name)}" alt="Transient voltage and current waveforms">
<footer>Numerical simulation output. Review model assumptions, component ratings and solver settings before using results in a physical design.</footer>
</body></html>"""
    output.write_text(html, encoding="utf-8")
    return {"html_path": str(output), "plot_path": str(plot_path)}
