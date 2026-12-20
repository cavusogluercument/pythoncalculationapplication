"""Project-level PDF and Excel reports for archived engineering calculations."""

import json
from pathlib import Path


def _load_project(store, project_id):
    project = store.get_project(project_id)
    if project is None:
        raise KeyError(f"Project {project_id} does not exist.")
    return project, store.list_calculations(project_id)


def export_project_pdf(store, project_id, output_path):
    """Create a readable project report containing metadata and every archived snapshot."""
    project, calculations = _load_project(store, project_id)
    try:
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_CENTER
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
        from reportlab.lib.units import mm
        from reportlab.platypus import (
            PageBreak,
            Paragraph,
            Preformatted,
            SimpleDocTemplate,
            Spacer,
            Table,
            TableStyle,
        )
    except ImportError as error:
        raise RuntimeError("PDF export requires: pip install '.[reports]'") from error

    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="ProjectTitle", parent=styles["Title"],
                              alignment=TA_CENTER, textColor=colors.HexColor("#12304A")))
    styles.add(ParagraphStyle(name="SnapshotCode", parent=styles["Code"],
                              fontName="Courier", fontSize=7, leading=9,
                              leftIndent=5, rightIndent=5, wordWrap="CJK"))
    story = [
        Paragraph("ENGINEERING PROJECT REPORT", styles["ProjectTitle"]),
        Paragraph(project["name"], styles["Heading1"]),
        Paragraph(project["description"] or "No project description provided.", styles["BodyText"]),
        Spacer(1, 6 * mm),
        Table([
            ["Project ID", str(project["id"])],
            ["Created (UTC)", project["created_at"]],
            ["Last updated (UTC)", project["updated_at"]],
            ["Archived calculations", str(len(calculations))],
        ], colWidths=[45 * mm, 125 * mm]),
        Spacer(1, 8 * mm),
        Paragraph("Calculation index", styles["Heading2"]),
    ]
    index_rows = [["#", "Module", "Calculation", "Created (UTC)"]]
    index_rows.extend([[str(i), item["module"], item["title"], item["created_at"]]
                       for i, item in enumerate(calculations, 1)])
    index = Table(index_rows, repeatRows=1, colWidths=[10 * mm, 38 * mm, 62 * mm, 60 * mm])
    index.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#12304A")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5E1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F1F5F9")]),
    ]))
    story.extend([index, PageBreak()])
    for number, item in enumerate(calculations, 1):
        story.extend([
            Paragraph(f"{number}. {item['title']}", styles["Heading1"]),
            Paragraph(f"Module: {item['module']} | Created: {item['created_at']}",
                      styles["BodyText"]),
            Spacer(1, 3 * mm),
            Paragraph("Input parameters", styles["Heading2"]),
            Preformatted(json.dumps(item["parameters"], ensure_ascii=False, indent=2,
                                    allow_nan=False), styles["SnapshotCode"]),
            Spacer(1, 3 * mm),
            Paragraph("Results", styles["Heading2"]),
            Preformatted(json.dumps(item["results"], ensure_ascii=False, indent=2,
                                    allow_nan=False), styles["SnapshotCode"]),
            Spacer(1, 8 * mm),
        ])
    doc = SimpleDocTemplate(str(target), pagesize=A4, rightMargin=17 * mm,
                            leftMargin=17 * mm, topMargin=16 * mm, bottomMargin=16 * mm)
    doc.build(story)
    return str(target)


def export_project_xlsx(store, project_id, output_path):
    """Create a workbook with a project summary and one row per calculation snapshot."""
    project, calculations = _load_project(store, project_id)
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Font, PatternFill
        from openpyxl.utils import get_column_letter
    except ImportError as error:
        raise RuntimeError("Excel export requires: pip install '.[reports]'") from error

    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    workbook = Workbook()
    summary = workbook.active
    summary.title = "Project Summary"
    rows = [
        ["Python Calculation Suite — Project Report"],
        ["Project", project["name"]],
        ["Description", project["description"]],
        ["Project ID", project["id"]],
        ["Created (UTC)", project["created_at"]],
        ["Updated (UTC)", project["updated_at"]],
        ["Calculation count", len(calculations)],
        [],
        ["Module", "Calculation count"],
    ]
    counts = {}
    for item in calculations:
        counts[item["module"]] = counts.get(item["module"], 0) + 1
    rows.extend([[module, count] for module, count in sorted(counts.items())])
    for row in rows:
        summary.append(row)

    archive = workbook.create_sheet("Calculation Archive")
    archive.append(["ID", "Module", "Title", "Created (UTC)", "Parameters (JSON)", "Results (JSON)"])
    for item in calculations:
        archive.append([
            item["id"], item["module"], item["title"], item["created_at"],
            json.dumps(item["parameters"], ensure_ascii=False, indent=2, allow_nan=False),
            json.dumps(item["results"], ensure_ascii=False, indent=2, allow_nan=False),
        ])
    for sheet in workbook.worksheets:
        sheet.freeze_panes = "A2"
        sheet.sheet_view.showGridLines = False
        for cell in sheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="12304A")
        for row in sheet.iter_rows():
            for cell in row:
                cell.alignment = Alignment(vertical="top", wrap_text=True)
                if isinstance(cell.value, str) and cell.value.startswith(("=", "+", "-", "@")):
                    cell.value = "'" + cell.value
        for column in sheet.columns:
            letter = get_column_letter(column[0].column)
            sheet.column_dimensions[letter].width = min(
                max(15, max(len(str(cell.value or "")) for cell in column) + 2), 48)
    archive.column_dimensions["E"].width = 55
    archive.column_dimensions["F"].width = 65
    workbook.save(target)
    return str(target)
