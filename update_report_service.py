from pathlib import Path
from datetime import datetime
from xml.sax.saxutils import escape
import ast

path = Path("services/report_service.py")
source = path.read_text(encoding="utf-8")

replacement = r'''
from pathlib import Path
from datetime import datetime
from xml.sax.saxutils import escape
import json

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Preformatted,
    Table, TableStyle, PageBreak
)


PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = PROJECT_ROOT / "reports"

NAVY = colors.HexColor("#153A5B")
BLUE = colors.HexColor("#0284C7")
LIGHT = colors.HexColor("#F1F5F9")
BORDER = colors.HexColor("#CBD5E1")


def _format_value(value):
    if isinstance(value, float):
        return f"{value:.10g}"
    return json.dumps(value, ensure_ascii=False, default=str)


def _make_table(rows, widths=None, header=True):
    table = Table(
        rows,
        colWidths=widths,
        repeatRows=1 if header else 0,
        hAlign="LEFT",
        splitByRow=1
    )

    commands = [
        ("GRID", (0, 0), (-1, -1), 0.45, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]

    if header:
        commands.extend([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ])

    if len(rows) > 1:
        commands.append(
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, LIGHT])
        )

    table.setStyle(TableStyle(commands))
    return table


def _matrix_section(story, name, matrix, styles):
    if not isinstance(matrix, list) or not matrix:
        return

    story.append(Paragraph(escape(name), styles["Heading2"]))

    rows = [
        [Paragraph(escape(str(value)), styles["Small"])
         for value in row]
        for row in matrix
    ]

    story.append(_make_table(rows, header=False))
    story.append(Spacer(1, 8))


def _draw_page_number(canvas, document):
    canvas.saveState()
    canvas.setStrokeColor(BORDER)
    canvas.line(1.7 * cm, 1.35 * cm, 19.3 * cm, 1.35 * cm)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#64748B"))
    canvas.drawString(1.7 * cm, 0.95 * cm,
                      "Numerical Methods Studio")
    canvas.drawRightString(
        19.3 * cm, 0.95 * cm,
        f"Page {document.page}"
    )
    canvas.restoreState()


def export_pdf(method, inputs, result, output_path=None):
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    if output_path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = REPORTS_DIR / f"{method}_{timestamp}.pdf"

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        textColor=NAVY,
        fontSize=21,
        spaceAfter=12
    ))

    styles.add(ParagraphStyle(
        name="SectionHeading",
        parent=styles["Heading2"],
        textColor=BLUE,
        spaceBefore=12,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="Small",
        parent=styles["BodyText"],
        fontSize=8,
        leading=11,
        wordWrap="CJK"
    ))

    styles.add(ParagraphStyle(
        name="Cell",
        parent=styles["BodyText"],
        fontSize=8,
        leading=11,
        wordWrap="CJK"
    ))

    story = []

    story.append(Paragraph(
        "NUMERICAL METHODS STUDIO", styles["ReportTitle"]
    ))
    story.append(Paragraph(
        f"{escape(str(method))} - Calculation Report",
        styles["SectionHeading"]
    ))
    story.append(Paragraph(
        f"Generated: {datetime.now():%Y-%m-%d %H:%M:%S}",
        styles["Normal"]
    ))
    story.append(Spacer(1, 15))

    # Input data
    story.append(Paragraph("Input Data", styles["SectionHeading"]))

    input_rows = [[
        Paragraph("<b>Parameter</b>", styles["Cell"]),
        Paragraph("<b>Value</b>", styles["Cell"])
    ]]

    for key, value in inputs.items():
        input_rows.append([
            Paragraph(escape(str(key)), styles["Cell"]),
            Paragraph(escape(_format_value(value)), styles["Cell"])
        ])

    story.append(_make_table(input_rows, [4.5 * cm, 11.5 * cm]))
    story.append(Spacer(1, 12))

    # Main results
    story.append(Paragraph(
        "Calculation Results", styles["SectionHeading"]
    ))

    if isinstance(result, dict):
        summary = [
            ("Solution", result.get("solution")),
            ("Converged", result.get("converged")),
            ("Message", result.get("message")),
            ("Iteration Count", result.get("iteration_count")),
        ]

        summary_rows = [[
            Paragraph("<b>Result</b>", styles["Cell"]),
            Paragraph("<b>Value</b>", styles["Cell"])
        ]]

        for key, value in summary:
            if value is not None:
                summary_rows.append([
                    Paragraph(escape(key), styles["Cell"]),
                    Paragraph(escape(_format_value(value)), styles["Cell"])
                ])

        story.append(_make_table(summary_rows, [4.5 * cm, 11.5 * cm]))

        # Doolittle details
        details = result.get("details", {})

        if isinstance(details, dict) and details:
            story.append(Paragraph(
                "Numerical Details", styles["SectionHeading"]
            ))

            for matrix_name in ("L", "U"):
                _matrix_section(
                    story, f"{matrix_name} Matrix",
                    details.get(matrix_name), styles
                )

            if "y" in details:
                story.append(Paragraph(
                    "Forward Substitution (y)",
                    styles["Heading2"]
                ))
                story.append(Preformatted(
                    _format_value(details["y"]),
                    styles["Code"]
                ))

            if "residual" in details:
                story.append(Paragraph(
                    f"Residual: {escape(str(details['residual']))}",
                    styles["Normal"]
                ))

        # Iteration history
        iterations = result.get("iterations", [])

        if isinstance(iterations, list) and iterations:
            story.append(Paragraph(
                "Iteration History", styles["SectionHeading"]
            ))

            columns = []
            for item in iterations:
                if isinstance(item, dict):
                    for key in item:
                        if key not in columns:
                            columns.append(key)

            if columns:
                iteration_rows = [[
                    Paragraph(
                        f"<b>{escape(str(key).replace('_', ' ').title())}</b>",
                        styles["Cell"]
                    )
                    for key in columns
                ]]

                for item in iterations:
                    iteration_rows.append([
                        Paragraph(
                            escape(_format_value(
                                item.get(key, "")
                                if isinstance(item, dict) else ""
                            )),
                            styles["Cell"]
                        )
                        for key in columns
                    ])

                available_width = 16 * cm
                col_width = available_width / len(columns)

                story.append(_make_table(
                    iteration_rows,
                    [col_width] * len(columns)
                ))

    else:
        story.append(Preformatted(str(result), styles["Code"]))

    story.append(Spacer(1, 18))
    story.append(Paragraph(
        "Generated by Numerical Methods Studio - 2026",
        styles["Normal"]
    ))

    document = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=1.7 * cm,
        leftMargin=1.7 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.8 * cm
    )

    document.build(
        story,
        onFirstPage=_draw_page_number,
        onLaterPages=_draw_page_number
    )

    if not output_path.exists() or output_path.stat().st_size == 0:
        raise RuntimeError("PDF report was not generated correctly.")

    return str(output_path)
'''

compile(replacement, str(path), "exec")
ast.parse(replacement)

backup = path.with_name(
    f"report_service_backup_{datetime.now():%Y%m%d_%H%M%S}.py"
)

backup.write_text(source, encoding="utf-8")
path.write_text(replacement.lstrip(), encoding="utf-8")

print("[PASS] Backup created:", backup)
print("[PASS] PDF service updated.")
print("[PASS] Python syntax validated.")
