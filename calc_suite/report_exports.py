"""Optional PDF and Excel exports for transient engineering results."""

from pathlib import Path


def export_transient_pdf(result, output_path, *, title="Transient Simulation Report",
                         project_name="Python Calculation Suite", parameters=None):
    """Export a transient result to a formatted PDF using ReportLab."""
    try:
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_CENTER
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import mm
        from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    except ImportError as error:
        raise RuntimeError("PDF export requires the optional 'reports' dependencies.") from error

    from .engineering_report import generate_transient_report

    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    preview = target.with_name(target.stem + "_preview.html")
    generated = generate_transient_report(result, preview, title=title,
                                          project_name=project_name, parameters=parameters)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="ReportTitle", parent=styles["Title"], alignment=TA_CENTER,
                              textColor=colors.HexColor("#12304a"), spaceAfter=8))
    story = [Paragraph(title, styles["ReportTitle"]),
             Paragraph(project_name, styles["Normal"]),
             Spacer(1, 8 * mm),
             Paragraph("Simulation summary", styles["Heading2"])]
    summary = [
        ["Metric", "Value"],
        ["Topology", result["topology"]],
        ["Source waveform", result["source_type"]],
        ["Samples", str(len(result["time_s"]))],
        ["Duration (s)", f"{float(result['time_s'][-1] - result['time_s'][0]):.8g}"],
        ["Peak source voltage (V)", f"{max(abs(float(v)) for v in result['source_voltage_v']):.8g}"],
        ["Peak current (A)", f"{max(abs(float(v)) for v in result['current_a']):.8g}"],
        ["Final current (A)", f"{float(result['current_a'][-1]):.8g}"],
    ]
    if parameters:
        story.extend([Paragraph("Input parameters", styles["Heading2"]),
                      Table([["Parameter", "Value"], *[[str(k), str(v)] for k, v in parameters.items()]])])
    story.extend([Table(summary, colWidths=[75 * mm, 85 * mm]),
                  Spacer(1, 6 * mm), Paragraph("Waveform plots", styles["Heading2"]),
                  Image(generated["plot_path"], width=170 * mm, height=119 * mm),
                  Spacer(1, 5 * mm),
                  Paragraph("Engineering note: numerical results depend on model assumptions and solver settings. Verify component ratings and physical design constraints before implementation.",
                            styles["Italic"])])
    doc = SimpleDocTemplate(str(target), pagesize=A4, rightMargin=18 * mm,
                            leftMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm)
    doc.build(story)
    return str(target)


def export_transient_xlsx(result, output_path, *, parameters=None):
    """Export sample-by-sample waveforms and summary metrics to an Excel workbook."""
    try:
        from openpyxl import Workbook
        from openpyxl.chart import LineChart, Reference
        from openpyxl.styles import Font, PatternFill
        from openpyxl.utils import get_column_letter
    except ImportError as error:
        raise RuntimeError("Excel export requires the optional 'reports' dependencies.") from error

    required = ("time_s", "source_voltage_v", "resistor_voltage_v",
                "capacitor_voltage_v", "inductor_voltage_v", "current_a")
    missing = [key for key in required if key not in result]
    if missing:
        raise ValueError("Simulation result is missing fields: " + ", ".join(missing))
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    workbook = Workbook()
    summary = workbook.active
    summary.title = "Summary"
    summary.append(["Python Calculation Suite — Transient Report"])
    summary.append(["Topology", result.get("topology", "Unknown")])
    summary.append(["Source waveform", result.get("source_type", "Unknown")])
    summary.append(["Samples", len(result["time_s"])])
    summary.append(["Duration (s)", float(result["time_s"][-1] - result["time_s"][0])])
    summary.append([])
    summary.append(["Input parameter", "Value"])
    for key, value in (parameters or {}).items():
        summary.append([str(key), str(value)])
    summary["A1"].font = Font(bold=True, size=15, color="12304A")
    for cell in summary[7]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="12304A")
    waveforms = workbook.create_sheet("Waveforms")
    headers = ["Time (s)", "Source voltage (V)", "Resistor voltage (V)",
               "Capacitor voltage (V)", "Inductor voltage (V)", "Current (A)"]
    waveforms.append(headers)
    for cell in waveforms[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="12304A")
    for row in zip(*(result[key] for key in required)):
        waveforms.append([float(value) for value in row])
    chart = LineChart()
    chart.title = "Transient response"
    chart.style = 13
    chart.y_axis.title = "Voltage (V)"
    chart.x_axis.title = "Time (s)"
    chart.height = 9
    chart.width = 18
    chart.add_data(Reference(waveforms, min_col=2, max_col=5,
                             min_row=1, max_row=waveforms.max_row), titles_from_data=True)
    chart.set_categories(Reference(waveforms, min_col=1, min_row=2, max_row=waveforms.max_row))
    summary.add_chart(chart, "D2")
    for sheet in workbook.worksheets:
        sheet.freeze_panes = "A2"
        for column in sheet.columns:
            letter = get_column_letter(column[0].column)
            sheet.column_dimensions[letter].width = min(
                max(14, max(len(str(cell.value or "")) for cell in column) + 2), 34)
    workbook.save(target)
    return str(target)
