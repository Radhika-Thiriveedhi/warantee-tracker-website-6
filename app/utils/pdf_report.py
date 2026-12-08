"""Shared ReportLab canvas, palette, and styled table helpers for ClaimMate PDF exports."""

from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

CM_INK = colors.HexColor("#1F1D1A")
CM_MUTED = colors.HexColor("#615B52")
CM_SAGE = colors.HexColor("#245943")
CM_IVORY = colors.HexColor("#FAF7F2")
CM_BORDER = colors.HexColor("#DDD6C8")


def render_tabular_pdf(output_path: str, title: str, subtitle: str, headers: list[str], rows: list[list]) -> str:
    """Build a landscape ClaimMate PDF report table and write it to output_path."""
    doc = SimpleDocTemplate(
        output_path,
        pagesize=landscape(letter),
        leftMargin=0.45 * inch,
        rightMargin=0.45 * inch,
        topMargin=0.5 * inch,
        bottomMargin=0.5 * inch,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("CMTitle", parent=styles["Heading1"], fontSize=17, textColor=CM_INK, spaceAfter=4)
    sub_style = ParagraphStyle("CMSub", parent=styles["Normal"], fontSize=9.5, textColor=CM_MUTED, spaceAfter=14)
    cell_style = ParagraphStyle("CMCell", parent=styles["Normal"], fontSize=8.5, textColor=CM_INK, leading=11)
    head_style = ParagraphStyle("CMHead", parent=styles["Normal"], fontSize=8.5, textColor=colors.white, leading=11)

    elements = [
        Paragraph(f"ClaimMate — {title}", title_style),
        Paragraph(f"{subtitle} · Generated {datetime.now().strftime('%d %b %Y %H:%M')}", sub_style),
    ]
    table_data = [[Paragraph(f"<b>{h}</b>", head_style) for h in headers]]
    for row in rows:
        table_data.append([Paragraph(str(col), cell_style) for col in row])
    if len(table_data) == 1:
        table_data.append([Paragraph("No records found for this filter.", cell_style)] + [""] * (len(headers) - 1))

    table = Table(table_data, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), CM_SAGE),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, CM_IVORY]),
                ("GRID", (0, 0), (-1, -1), 0.5, CM_BORDER),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    elements.extend([table, Spacer(1, 0.15 * inch)])
    doc.build(elements)
    return output_path
