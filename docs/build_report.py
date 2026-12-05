import html
import os
import re
import shutil

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Preformatted,
    Spacer,
    Table,
    TableStyle,
)


DOCS = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(DOCS, "ORVBA_Project_Report.md")
OUTPUT = os.path.join(DOCS, "ORVBA_Project_Report.pdf")
ROOT_OUTPUT = os.path.abspath(os.path.join(DOCS, "..", "..", "ORVBA_Project_Report.pdf"))
PAGE_PORTRAIT = A4
PAGE_LANDSCAPE = landscape(A4)
NAVY = colors.HexColor("#19385D")
BLUE = colors.HexColor("#245B91")
TEAL = colors.HexColor("#168A8A")
AMBER = colors.HexColor("#E6A93A")
INK = colors.HexColor("#202B38")
MUTED = colors.HexColor("#536477")
PALE = colors.HexColor("#F2F5F8")
GRID = colors.HexColor("#D2DBE5")


def safe_text(value):
    replacements = {
        "\u2192": "->", "\u2190": "<-", "\u2194": "<->",
        "\u2265": ">=", "\u2264": "<=", "\u2260": "!=",
        "\u2013": "-", "\u2014": "-", "\u2019": "'",
        "\u2018": "'", "\u201c": '"', "\u201d": '"',
        "\u2022": "-", "\u00d7": "x", "\u00a0": " ",
        "\u2026": "...",
    }
    for old, new in replacements.items():
        value = value.replace(old, new)
    return value


def inline_markup(value):
    value = safe_text(value)
    value = html.escape(value, quote=False)
    value = re.sub(r"`([^`]+)`", r'<font name="Courier" size="8">\1</font>', value)
    value = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", value)
    value = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", value)
    value = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda match: '<link href="%s" color="#245B91"><u>%s</u></link>' %
        (html.escape(match.group(2), quote=True), match.group(1)),
        value,
    )
    return value


def make_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        "ReportBody", parent=styles["BodyText"], fontName="Helvetica",
        fontSize=9, leading=12.4, textColor=INK, spaceAfter=6,
        alignment=TA_LEFT, splitLongWords=True,
    ))
    styles.add(ParagraphStyle(
        "ReportH1", parent=styles["Heading1"], fontName="Helvetica-Bold",
        fontSize=19, leading=23, textColor=NAVY, spaceBefore=12, spaceAfter=8,
        keepWithNext=True,
    ))
    styles.add(ParagraphStyle(
        "ReportH2", parent=styles["Heading2"], fontName="Helvetica-Bold",
        fontSize=14, leading=17, textColor=BLUE, spaceBefore=10, spaceAfter=5,
        keepWithNext=True,
    ))
    styles.add(ParagraphStyle(
        "ReportH3", parent=styles["Heading3"], fontName="Helvetica-Bold",
        fontSize=11, leading=14, textColor=TEAL, spaceBefore=8, spaceAfter=4,
        keepWithNext=True,
    ))
    styles.add(ParagraphStyle(
        "TableCell", fontName="Helvetica", fontSize=7.1, leading=9.2,
        textColor=INK, splitLongWords=True,
    ))
    styles.add(ParagraphStyle(
        "TableHead", fontName="Helvetica-Bold", fontSize=7.2, leading=9.2,
        textColor=colors.white, splitLongWords=True,
    ))
    styles.add(ParagraphStyle(
        "Caption", fontName="Helvetica-Oblique", fontSize=8.2, leading=10.5,
        textColor=MUTED, alignment=TA_CENTER, spaceBefore=5,
    ))
    styles.add(ParagraphStyle(
        "Quote", parent=styles["BodyText"], fontName="Helvetica-Oblique",
        fontSize=8.6, leading=11.4, textColor=MUTED, leftIndent=12,
        borderColor=GRID, borderWidth=0, borderPadding=4, spaceAfter=7,
    ))
    styles.add(ParagraphStyle(
        "CoverTitle", fontName="Helvetica-Bold", fontSize=29, leading=34,
        textColor=colors.white, alignment=TA_LEFT,
    ))
    return styles


def parse_table(lines, doc_width, styles):
    rows = []
    for line in lines:
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells and all(re.fullmatch(r":?-{3,}:?", cell.replace(" ", "")) for cell in cells):
            continue
        rows.append(cells)
    if not rows:
        return None
    columns = max(len(row) for row in rows)
    normalized = [row + [""] * (columns - len(row)) for row in rows]
    widths = {
        2: [doc_width * .38, doc_width * .62],
        3: [doc_width * .25, doc_width * .38, doc_width * .37],
        4: [doc_width * .25, doc_width * .25, doc_width * .25, doc_width * .25],
    }.get(columns, [doc_width / columns] * columns)
    data = []
    for row_index, row in enumerate(normalized):
        style = styles["TableHead"] if row_index == 0 else styles["TableCell"]
        data.append([Paragraph(inline_markup(cell), style) for cell in row])
    table = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT", splitByRow=1)
    commands = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("GRID", (0, 0), (-1, -1), .45, GRID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    for row_index in range(1, len(data)):
        if row_index % 2 == 0:
            commands.append(("BACKGROUND", (0, row_index), (-1, row_index), PALE))
    table.setStyle(TableStyle(commands))
    return table


def draw_cover(canvas, doc):
    width, height = PAGE_PORTRAIT
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, width, height, fill=1, stroke=0)
    canvas.setFillColor(colors.HexColor("#24486F"))
    canvas.circle(width - 18 * mm, height - 20 * mm, 48 * mm, fill=1, stroke=0)
    canvas.setFillColor(TEAL)
    canvas.roundRect(16 * mm, height - 53 * mm, 46 * mm, 3 * mm, 1 * mm, fill=1, stroke=0)
    canvas.setFillColor(AMBER)
    canvas.rect(16 * mm, height - 90 * mm, width - 32 * mm, 1.1 * mm, fill=1, stroke=0)
    canvas.setFillColor(colors.HexColor("#D8E3EE"))
    canvas.setFont("Helvetica-Bold", 10)
    canvas.drawString(16 * mm, height - 40 * mm, "TEAM 39  |  SOFTWARE ENGINEERING I")
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 29)
    canvas.drawString(16 * mm, height - 70 * mm, "On Road Vehicle")
    canvas.drawString(16 * mm, height - 83 * mm, "Breakdown Assistance")
    canvas.setFont("Helvetica", 13)
    canvas.setFillColor(colors.HexColor("#D8E3EE"))
    canvas.drawString(16 * mm, height - 104 * mm, "Full-Stack Web Application Project Report")

    panel_y = height - 145 * mm
    canvas.setFillColor(colors.HexColor("#126F78"))
    canvas.roundRect(16 * mm, panel_y, width - 32 * mm, 26 * mm, 3 * mm, fill=1, stroke=0)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 10)
    canvas.drawString(22 * mm, panel_y + 17 * mm, "DEFENSE")
    canvas.setFont("Helvetica", 9.5)
    canvas.drawString(22 * mm, panel_y + 10 * mm, "Monday, 7 December 2026  |  8:30-10:30 AM")
    canvas.drawString(22 * mm, panel_y + 4 * mm, "Room B302  |  Assigned examiner: Dr. Sherif")

    roster_y = panel_y - 20 * mm
    canvas.setFillColor(AMBER)
    canvas.setFont("Helvetica-Bold", 11)
    canvas.drawString(16 * mm, roster_y, "PROJECT TEAM")
    roster = [
        ("Abdelrahman Mohamed", "692400609"),
        ("Yasmeen Ismail", "692400072"),
        ("Youssef Mahmoud Kamal", "692400642"),
        ("Mohamed Ahmed Ali", "692400656"),
    ]
    canvas.setFillColor(colors.white)
    for index, (name, student_id) in enumerate(roster):
        y = roster_y - (10 + index * 10) * mm
        canvas.setFont("Helvetica", 9.5)
        canvas.drawString(18 * mm, y, name)
        canvas.setFont("Helvetica", 9)
        canvas.drawRightString(width - 18 * mm, y, student_id)
        canvas.setStrokeColor(colors.HexColor("#45617E"))
        canvas.setLineWidth(.4)
        canvas.line(16 * mm, y - 3 * mm, width - 16 * mm, y - 3 * mm)

    canvas.setFillColor(colors.HexColor("#D8E3EE"))
    canvas.setFont("Helvetica-Oblique", 8.5)
    canvas.drawString(16 * mm, 25 * mm, "Individual contribution statements were not provided; none are assigned here.")
    canvas.setFillColor(colors.HexColor("#AEBFD0"))
    canvas.setFont("Helvetica", 8)
    canvas.drawString(16 * mm, 15 * mm, "Evidence-based report  |  Editable source and diagrams included in the web project folder")
    canvas.restoreState()


def draw_body_page(canvas, doc):
    width, height = doc.pagesize
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, height - 12 * mm, width, 12 * mm, fill=1, stroke=0)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 8)
    canvas.drawString(15 * mm, height - 8 * mm, "ORVBA  |  PROJECT REPORT")
    canvas.setFillColor(MUTED)
    canvas.setStrokeColor(GRID)
    canvas.setLineWidth(.5)
    canvas.line(15 * mm, 12 * mm, width - 15 * mm, 12 * mm)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(15 * mm, 7 * mm, "Team 39  |  Evidence-based implementation status")
    canvas.drawRightString(width - 15 * mm, 7 * mm, "Page %d" % (canvas.getPageNumber() - 1))
    canvas.restoreState()


def build_story(doc, styles):
    with open(SOURCE, "r", encoding="utf-8") as source:
        lines = source.read().splitlines()
    start_index = next((i for i, line in enumerate(lines) if line.strip() == "## Executive summary"), 0)
    lines = lines[start_index:]
    story = [NextPageTemplate("Portrait"), PageBreak()]
    index = 0
    code_block = False
    code_lines = []
    in_landscape = False
    pending_heading = None
    while index < len(lines):
        line = lines[index]
        stripped = line.strip()
        if not stripped or stripped == "---":
            index += 1
            continue
        if stripped.startswith("```"):
            if in_landscape:
                story.extend([NextPageTemplate("Portrait"), PageBreak()])
                in_landscape = False
            if not code_block:
                code_block = True
                code_lines = []
            else:
                story.append(Preformatted(safe_text("\n".join(code_lines)), ParagraphStyle(
                    "CodeBlock", fontName="Courier", fontSize=7, leading=9,
                    textColor=INK, backColor=PALE, borderColor=GRID, borderWidth=.5,
                    borderPadding=6, spaceBefore=3, spaceAfter=8,
                ), maxLineLength=100))
                code_block = False
            index += 1
            continue
        if code_block:
            code_lines.append(line)
            index += 1
            continue
        image_match = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if image_match:
            image_path = os.path.abspath(os.path.join(DOCS, image_match.group(2)))
            if not os.path.isfile(image_path):
                raise FileNotFoundError("Report image missing: " + image_path)
            if in_landscape:
                story.append(PageBreak())
            else:
                story.extend([NextPageTemplate("Landscape"), PageBreak()])
                in_landscape = True
            if pending_heading:
                story.append(Paragraph(inline_markup(pending_heading[1]), styles[pending_heading[0]]))
                pending_heading = None
            with PILImage.open(image_path) as source_image:
                pixel_width, pixel_height = source_image.size
            max_width, max_height = 755, 440
            scale = min(max_width / pixel_width, max_height / pixel_height)
            story.append(Image(image_path, width=pixel_width * scale, height=pixel_height * scale, hAlign="CENTER"))
            story.append(Spacer(1, 4))
            next_index = index + 1
            while next_index < len(lines) and not lines[next_index].strip():
                next_index += 1
            if next_index < len(lines) and lines[next_index].strip().startswith("**Figure"):
                caption = lines[next_index].strip()
                story.append(Paragraph(inline_markup(caption), styles["Caption"]))
                index = next_index + 1
            else:
                index += 1
            continue
        heading = re.match(r"^(#{1,3})\s+(.+)$", stripped)
        if in_landscape and heading:
            following = index + 1
            while following < len(lines) and not lines[following].strip():
                following += 1
            if following < len(lines) and lines[following].strip().startswith("!["):
                name = {1: "ReportH1", 2: "ReportH2", 3: "ReportH3"}[len(heading.group(1))]
                pending_heading = (name, heading.group(2))
                index += 1
                continue
        if in_landscape:
            story.extend([NextPageTemplate("Portrait"), PageBreak()])
            in_landscape = False
        if stripped.startswith("|"):
            table_lines = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                table_lines.append(lines[index])
                index += 1
            table = parse_table(table_lines, doc.width, styles)
            if table:
                story.extend([Spacer(1, 3), table, Spacer(1, 7)])
            continue
        if heading:
            level = len(heading.group(1))
            name = {1: "ReportH1", 2: "ReportH2", 3: "ReportH3"}[level]
            following = index + 1
            while following < len(lines) and not lines[following].strip():
                following += 1
            if following < len(lines) and lines[following].strip().startswith("!["):
                pending_heading = (name, heading.group(2))
            else:
                story.append(Paragraph(inline_markup(heading.group(2)), styles[name]))
            index += 1
            continue
        if stripped.startswith(">"):
            story.append(Paragraph(inline_markup(stripped.lstrip("> ").strip()), styles["Quote"]))
            index += 1
            continue
        bullet = re.match(r"^\s*[-*]\s+(.+)$", line)
        if bullet:
            story.append(Paragraph("- " + inline_markup(bullet.group(1)), styles["ReportBody"]))
            index += 1
            continue
        number = re.match(r"^\s*(\d+)\.\s+(.+)$", line)
        if number:
            story.append(Paragraph(number.group(1) + ". " + inline_markup(number.group(2)), styles["ReportBody"]))
            index += 1
            continue
        paragraph = [stripped]
        index += 1
        while index < len(lines):
            following = lines[index]
            trimmed = following.strip()
            if (not trimmed or trimmed == "---" or trimmed.startswith("|")
                    or trimmed.startswith("```") or trimmed.startswith("![")
                    or re.match(r"^#{1,3}\s+", trimmed)
                    or re.match(r"^\s*[-*]\s+", following)
                    or re.match(r"^\s*\d+\.\s+", following)
                    or trimmed.startswith(">")):
                break
            paragraph.append(trimmed)
            index += 1
        story.append(Paragraph(inline_markup(" ".join(paragraph)), styles["ReportBody"]))
    if code_block:
        story.append(Preformatted(safe_text("\n".join(code_lines)), ParagraphStyle(
            "CodeBlockEnd", fontName="Courier", fontSize=7, leading=9,
            textColor=INK, backColor=PALE, borderColor=GRID, borderWidth=.5,
            borderPadding=6, spaceBefore=3, spaceAfter=8,
        ), maxLineLength=100))
    return story


def main():
    styles = make_styles()
    doc = BaseDocTemplate(
        OUTPUT, pagesize=PAGE_PORTRAIT,
        leftMargin=16 * mm, rightMargin=16 * mm,
        topMargin=19 * mm, bottomMargin=18 * mm,
        title="On Road Vehicle Breakdown Assistance - Project Report",
        author="ORVBA Team 39",
    )
    portrait_frame = Frame(
        16 * mm, 18 * mm, PAGE_PORTRAIT[0] - 32 * mm, PAGE_PORTRAIT[1] - 38 * mm,
        id="portrait-frame", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0,
    )
    landscape_frame = Frame(
        18 * mm, 17 * mm, PAGE_LANDSCAPE[0] - 36 * mm, PAGE_LANDSCAPE[1] - 36 * mm,
        id="landscape-frame", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0,
    )
    doc.addPageTemplates([
        PageTemplate(
            id="Cover",
            frames=Frame(16 * mm, 18 * mm, PAGE_PORTRAIT[0] - 32 * mm, PAGE_PORTRAIT[1] - 38 * mm,
                         id="cover-frame", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
            pagesize=PAGE_PORTRAIT, onPage=draw_cover,
        ),
        PageTemplate(id="Portrait", frames=portrait_frame, pagesize=PAGE_PORTRAIT, onPage=draw_body_page),
        PageTemplate(id="Landscape", frames=landscape_frame, pagesize=PAGE_LANDSCAPE, onPage=draw_body_page),
    ])
    doc.build(build_story(doc, styles))
    shutil.copyfile(OUTPUT, ROOT_OUTPUT)
    print("Built:", OUTPUT)
    print("Copied:", ROOT_OUTPUT)


if __name__ == "__main__":
    main()
