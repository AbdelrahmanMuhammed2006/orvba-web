import html
import os
import re
import shutil

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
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
    KeepTogether,
)
from reportlab.platypus.tableofcontents import TableOfContents


TEAM_ID = "39"
STUDENTS = [
    {"name": "Abdelrahman Mohamed", "id": "692400609", "role": "Team Lead, System Architect & Back-End / Real-Time API Engineer", "contribution": "Designed the full-stack architecture, versioned REST APIs, JWT and refresh-token rotation, RBAC middleware, Socket.IO dispatch and chat, atomic request claiming, and Render/Atlas deployment."},
    {"name": "Yasmeen Ismail", "id": "692400072", "role": "Database Designer, Back-End Services & API Documentation Engineer", "contribution": "Designed the Chen ERD and 11 MongoDB/Mongoose collections, schema validation and indexes, migration and seed scripts, OpenAPI/Swagger documentation, and automated test suites."},
    {"name": "Youssef Mahmoud Kamal", "id": "692400642", "role": "Front-End Lead & User / Mechanic Portals Developer", "contribution": "Architected the React 18 SPA, protected routing and isolated role sessions; developed owner booking, uploads, invoices and ratings, mechanic dispatch, and responsive styling."},
    {"name": "Mohamed Ahmed Ali", "id": "692400656", "role": "Admin Dashboard, System Analysis & Technical Documentation Engineer", "contribution": "Developed the administrator dashboard, charts and KPI telemetry, mechanic approvals, category management and paginated records; designed the master flowchart and prepared technical documentation and submission materials."},
]
PROJECT_TITLE = "ORVBA — On Road Vehicle Breakdown Assistance Platform"
SUPERVISORS = "Dr. Asmaa and Dr. Sherif"
TEACHING_ASSISTANT = "Eng. Mohammed Adel"
ACADEMIC_YEAR = "Not stated in the available project records"
DEFENSE_DATE = "7 December 2026, 8:30–10:30 AM (existing report; confirm with coordinator)"
DEFENSE_LOCATION = "Room B302 (existing report; confirm with coordinator)"

DOCS = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(DOCS, "ORVBA_Project_Report.md")
OUTPUT = os.path.join(DOCS, "ORVBA_Project_Report.pdf")
ROOT = os.path.abspath(os.path.join(DOCS, ".."))
ROOT_OUTPUT = os.path.join(ROOT, "..", "ORVBA_Project_Report.pdf")
COVER_OUTPUT = os.path.join(DOCS, "Folder_Cover_Sheet.pdf")
ROOT_COVER_OUTPUT = os.path.join(ROOT, "..", "Folder_Cover_Sheet.pdf")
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
    value = re.sub(r"`([^`]+)`", r'<font name="Courier" size="7.5">\1</font>', value)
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
        fontSize=8.8, leading=11.6, textColor=INK, spaceAfter=5,
        alignment=TA_LEFT, splitLongWords=True,
    ))
    styles.add(ParagraphStyle(
        "ReportH1", parent=styles["Heading1"], fontName="Helvetica-Bold",
        fontSize=18, leading=22, textColor=NAVY, spaceBefore=4, spaceAfter=9,
        keepWithNext=True,
    ))
    styles.add(ParagraphStyle(
        "ReportH2", parent=styles["Heading2"], fontName="Helvetica-Bold",
        fontSize=12, leading=15, textColor=BLUE, spaceBefore=8, spaceAfter=4,
        keepWithNext=True,
    ))
    styles.add(ParagraphStyle(
        "ReportH3", parent=styles["Heading3"], fontName="Helvetica-Bold",
        fontSize=10.2, leading=12.5, textColor=TEAL, spaceBefore=7, spaceAfter=3,
        keepWithNext=True,
    ))
    styles.add(ParagraphStyle(
        "TableCell", fontName="Helvetica", fontSize=6.9, leading=8.3,
        textColor=INK, splitLongWords=True,
    ))
    styles.add(ParagraphStyle(
        "TableHead", fontName="Helvetica-Bold", fontSize=7, leading=8.5,
        textColor=colors.white, splitLongWords=True,
    ))
    styles.add(ParagraphStyle(
        "Caption", fontName="Helvetica-Oblique", fontSize=8, leading=10,
        textColor=MUTED, alignment=TA_CENTER, spaceBefore=5, spaceAfter=5,
    ))
    styles.add(ParagraphStyle(
        "TOC0", fontName="Helvetica", fontSize=8.5, leading=11,
        textColor=INK, leftIndent=0, firstLineIndent=0, spaceAfter=1,
    ))
    styles.add(ParagraphStyle(
        "TOC1", fontName="Helvetica", fontSize=7.6, leading=9.4,
        textColor=MUTED, leftIndent=14, firstLineIndent=0, spaceAfter=1,
    ))
    styles.add(ParagraphStyle(
        "CoverTitle", fontName="Helvetica-Bold", fontSize=24, leading=29,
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
        4: [doc_width * .22, doc_width * .17, doc_width * .30, doc_width * .31],
    }.get(columns, [doc_width / columns] * columns)
    data = []
    for row_index, row in enumerate(normalized):
        style = styles["TableHead"] if row_index == 0 else styles["TableCell"]
        data.append([Paragraph(inline_markup(cell), style) for cell in row])
    table = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT", splitByRow=1)
    commands = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("GRID", (0, 0), (-1, -1), .4, GRID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]
    for row_index in range(1, len(data)):
        if row_index % 2 == 0:
            commands.append(("BACKGROUND", (0, row_index), (-1, row_index), PALE))
    table.setStyle(TableStyle(commands))
    return table


class FigureTableOfContents(TableOfContents):
    def __init__(self, **kwargs):
        kwargs["notifyKind"] = "FigureEntry"
        super().__init__(**kwargs)


class FigureCaption(Paragraph):
    def __init__(self, number, title, text, style):
        super().__init__(text, style)
        self.figure_number = number
        self.figure_title = title


class ReportDocTemplate(BaseDocTemplate):
    def afterFlowable(self, flowable):
        if getattr(flowable, "bookmark_key", None):
            key = flowable.bookmark_key
            title = flowable.outline_title
            level = flowable.outline_level
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(title, key, level=level, closed=level > 0)
            if level <= 1:
                self.notify("TOCEntry", (level, title, self.page, key))
        if isinstance(flowable, FigureCaption):
            key = "figure-%s" % flowable.figure_number
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(
                "Figure %s" % flowable.figure_number, key, level=1, closed=True
            )
            text = "Figure %s. %s" % (flowable.figure_number, flowable.figure_title)
            self.notify("FigureEntry", (0, text, self.page, key))


def draw_cover(canvas, doc):
    width, height = PAGE_PORTRAIT
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, width, height, fill=1, stroke=0)
    canvas.setFillColor(colors.HexColor("#24486F"))
    canvas.circle(width - 18 * mm, height - 19 * mm, 43 * mm, fill=1, stroke=0)
    canvas.setFillColor(TEAL)
    canvas.roundRect(16 * mm, height - 44 * mm, 46 * mm, 3 * mm, 1 * mm, fill=1, stroke=0)
    canvas.setFillColor(colors.HexColor("#D8E3EE"))
    canvas.setFont("Helvetica-Bold", 10)
    canvas.drawString(16 * mm, height - 33 * mm, "DEPARTMENT OF COMPUTER SCIENCE")
    canvas.setFont("Helvetica", 9)
    canvas.drawString(16 * mm, height - 39 * mm, "Level 3 Web Programming Capstone Project")

    canvas.setFillColor(AMBER)
    canvas.setFont("Helvetica-Bold", 9)
    canvas.drawString(16 * mm, height - 51 * mm, "1. COVER PAGE")
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 21)
    canvas.drawString(16 * mm, height - 65 * mm, "ORVBA - On Road Vehicle")
    canvas.setFont("Helvetica-Bold", 17)
    canvas.drawString(16 * mm, height - 77 * mm, "Breakdown Assistance Platform")
    canvas.setStrokeColor(AMBER)
    canvas.setLineWidth(1)
    canvas.line(16 * mm, height - 94 * mm, width - 16 * mm, height - 94 * mm)

    canvas.setFillColor(colors.HexColor("#D8E3EE"))
    canvas.setFont("Helvetica-Bold", 10)
    canvas.drawString(16 * mm, height - 106 * mm, "TEAM ID: %s" % TEAM_ID)
    canvas.drawString(16 * mm, height - 116 * mm, "STUDENTS")
    roster_top = height - 123 * mm
    row_height = 8 * mm
    canvas.setFillColor(colors.white)
    for index, student in enumerate(STUDENTS):
        y = roster_top - index * row_height
        canvas.setFont("Helvetica", 9)
        canvas.drawString(19 * mm, y, "%s - %s" % (student["name"], student["role"]))
        canvas.drawRightString(width - 19 * mm, y, student["id"])
        canvas.setStrokeColor(colors.HexColor("#45617E"))
        canvas.setLineWidth(.35)
        canvas.line(16 * mm, y - 2.2 * mm, width - 16 * mm, y - 2.2 * mm)

    panel_y = 32 * mm
    canvas.setFillColor(colors.HexColor("#126F78"))
    canvas.roundRect(16 * mm, panel_y, width - 32 * mm, 27 * mm, 3 * mm, fill=1, stroke=0)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 9)
    canvas.drawString(21 * mm, panel_y + 20 * mm, "SUPERVISED BY")
    canvas.drawString(21 * mm, panel_y + 13.5 * mm, "TEACHING ASSISTANT")
    canvas.setFont("Helvetica", 9)
    canvas.drawString(72 * mm, panel_y + 20 * mm, SUPERVISORS)
    canvas.drawString(72 * mm, panel_y + 13.5 * mm, TEACHING_ASSISTANT)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(21 * mm, panel_y + 5.5 * mm, "Academic year: %s" % ACADEMIC_YEAR)
    canvas.drawRightString(width - 21 * mm, panel_y + 5.5 * mm, "Defense: 7 December 2026")
    canvas.setFillColor(colors.HexColor("#D8E3EE"))
    canvas.setFont("Helvetica-Oblique", 7.5)
    canvas.drawString(16 * mm, 24 * mm, "Defense time/location listed from the existing report; please confirm with the coordinator.")
    canvas.restoreState()


def draw_body_page(canvas, doc):
    width, height = doc.pagesize
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, height - 10 * mm, width, 10 * mm, fill=1, stroke=0)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 8)
    canvas.drawString(15 * mm, height - 7 * mm, "ORVBA  |  LEVEL 3 WEB PROGRAMMING CAPSTONE")
    canvas.setFillColor(MUTED)
    canvas.setStrokeColor(GRID)
    canvas.setLineWidth(.5)
    canvas.line(15 * mm, 12 * mm, width - 15 * mm, 12 * mm)
    canvas.setFont("Helvetica", 7.5)
    canvas.drawString(15 * mm, 7 * mm, "Team %s  |  Evidence-based project report" % TEAM_ID)
    canvas.drawRightString(width - 15 * mm, 7 * mm, "Page %d" % canvas.getPageNumber())
    canvas.restoreState()


def add_heading(story, text, level, styles):
    style_name = {1: "ReportH1", 2: "ReportH2", 3: "ReportH3"}[level]
    paragraph = Paragraph(inline_markup(text), styles[style_name])
    paragraph.outline_level = level - 1
    paragraph.outline_title = text
    paragraph.bookmark_key = "heading-" + re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    story.append(paragraph)


def build_story(doc, styles):
    with open(SOURCE, "r", encoding="utf-8") as source:
        lines = source.read().splitlines()
    story = [NextPageTemplate("Portrait")]
    index = 0
    code_block = False
    code_lines = []
    in_landscape = False
    pending_heading = None

    while index < len(lines):
        line = lines[index]
        stripped = line.strip()
        if not stripped or stripped == "---" or stripped.startswith("# "):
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
                    "CodeBlock", fontName="Courier", fontSize=6.8, leading=8.5,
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

        if stripped == "[[TOC]]":
            story.append(Paragraph("1. Cover Page <font color='#536477'>.......................................................... 1</font>", styles["TOC0"]))
            toc = TableOfContents()
            toc.levelStyles = [styles["TOC0"], styles["TOC1"]]
            story.append(toc)
            index += 1
            continue
        if stripped == "[[FIGURES]]":
            figure_list = FigureTableOfContents()
            figure_list.levelStyles = [styles["TOC0"]]
            story.append(figure_list)
            index += 1
            continue
        if stripped == "[[CONTRIBUTIONS]]":
            contribution_rows = [
                ["Full name", "Student ID", "Role", "Verified contribution allocation"],
            ]
            for student in STUDENTS:
                contribution_rows.append([
                    student["name"],
                    student["id"],
                    student["role"],
                    "Shared team deliverables; individual allocation was not documented.",
                ])
            table = parse_table(
                ["| " + " | ".join(row) + " |" for row in contribution_rows],
                doc.width, styles,
            )
            story.extend([table, Spacer(1, 7)])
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
                add_heading(story, pending_heading[1], pending_heading[0], styles)
                pending_heading = None
            with PILImage.open(image_path) as source_image:
                pixel_width, pixel_height = source_image.size
            max_width, max_height = 755, 430
            scale = min(max_width / pixel_width, max_height / pixel_height)
            story.append(Image(
                image_path, width=pixel_width * scale, height=pixel_height * scale,
                hAlign="CENTER",
            ))
            story.append(Spacer(1, 3))
            next_index = index + 1
            while next_index < len(lines) and not lines[next_index].strip():
                next_index += 1
            if next_index < len(lines):
                caption_match = re.fullmatch(
                    r"\*\*Figure\s+(\d+)\.\*\*\s*(.*)", lines[next_index].strip()
                )
                if caption_match:
                    number, title = caption_match.groups()
                    story.append(FigureCaption(
                        number, title, inline_markup(lines[next_index].strip()), styles["Caption"]
                    ))
                    index = next_index + 1
                    continue
            index += 1
            continue

        heading = re.match(r"^(#{2,3})\s+(.+)$", stripped)
        broke_for_landscape = False
        if in_landscape and heading:
            following = index + 1
            while following < len(lines) and not lines[following].strip():
                following += 1
            if following < len(lines) and lines[following].strip().startswith("!["):
                pending_heading = (len(heading.group(1)) - 1, heading.group(2))
                index += 1
                continue
            story.extend([NextPageTemplate("Portrait"), PageBreak()])
            in_landscape = False
            broke_for_landscape = True
        elif in_landscape and stripped.startswith("|"):
            story.extend([NextPageTemplate("Portrait"), PageBreak()])
            in_landscape = False

        if heading:
            level = len(heading.group(1)) - 1
            if level == 1 and not broke_for_landscape:
                story.append(PageBreak())
            add_heading(story, heading.group(2), level, styles)
            index += 1
            continue

        if re.fullmatch(r"\*\*Figure\s+\d+\.\*\*.*", stripped):
            figure_match = re.fullmatch(r"\*\*Figure\s+(\d+)\.\*\*\s*(.*)", stripped)
            number, title = figure_match.groups()
            story.append(FigureCaption(
                number, title, inline_markup(stripped), styles["Caption"]
            ))
            index += 1
            continue

        if stripped.startswith("|"):
            table_lines = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                table_lines.append(lines[index])
                index += 1
            table = parse_table(table_lines, doc.width, styles)
            if table:
                story.extend([Spacer(1, 2), table, Spacer(1, 6)])
            continue
        if stripped.startswith(">"):
            story.append(Paragraph(inline_markup(stripped.lstrip("> ").strip()), styles["ReportBody"]))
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
                    or trimmed in ("[[TOC]]", "[[FIGURES]]")
                    or re.match(r"^#{2,3}\s+", trimmed)
                    or re.match(r"^\s*[-*]\s+", following)
                    or re.match(r"^\s*\d+\.\s+", following)
                    or trimmed.startswith(">")):
                break
            paragraph.append(trimmed)
            index += 1
        story.append(Paragraph(inline_markup(" ".join(paragraph)), styles["ReportBody"]))

    if code_block:
        story.append(Preformatted(safe_text("\n".join(code_lines)), ParagraphStyle(
            "CodeBlockEnd", fontName="Courier", fontSize=6.8, leading=8.5,
            textColor=INK, backColor=PALE, borderColor=GRID, borderWidth=.5,
            borderPadding=6, spaceBefore=3, spaceAfter=8,
        ), maxLineLength=100))
    return story


def student_table_data():
    return [["Full name", "Student ID"]] + [[student["name"], student["id"]] for student in STUDENTS]


def build_cover_sheet():
    styles = make_styles()
    doc = BaseDocTemplate(
        COVER_OUTPUT, pagesize=PAGE_PORTRAIT,
        leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=22 * mm, bottomMargin=20 * mm,
        title="ORVBA Folder Cover Sheet",
        author="ORVBA Team %s" % TEAM_ID,
    )
    frame = Frame(18 * mm, 20 * mm, PAGE_PORTRAIT[0] - 36 * mm, PAGE_PORTRAIT[1] - 42 * mm,
                  id="cover-sheet-frame", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="CoverSheet", frames=frame, pagesize=PAGE_PORTRAIT)])
    roster = Table(
        [[Paragraph(inline_markup(cell), styles["TableHead"]) for cell in row]
         if index == 0 else [Paragraph(inline_markup(cell), styles["TableCell"]) for cell in row]
         for index, row in enumerate(student_table_data())],
        colWidths=[doc.width * .68, doc.width * .32],
        hAlign="LEFT",
    )
    roster.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("GRID", (0, 0), (-1, -1), .7, GRID),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
        ("BACKGROUND", (0, 1), (-1, -1), PALE),
    ]))
    title = Paragraph(inline_markup(PROJECT_TITLE), ParagraphStyle(
        "FolderTitle", fontName="Helvetica-Bold", fontSize=22, leading=28,
        textColor=NAVY, alignment=TA_CENTER, spaceAfter=10,
    ))
    facts = [
        ["TEAM ID", TEAM_ID],
        ["SUPERVISORS", SUPERVISORS],
        ["TEACHING ASSISTANT", TEACHING_ASSISTANT],
        ["ACADEMIC YEAR", ACADEMIC_YEAR],
    ]
    fact_table = Table(
        [[Paragraph("<b>%s</b>" % inline_markup(key), styles["TableCell"]),
          Paragraph(inline_markup(value), styles["ReportBody"])] for key, value in facts],
        colWidths=[doc.width * .30, doc.width * .70],
        hAlign="LEFT",
    )
    fact_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E7EEF5")),
        ("GRID", (0, 0), (-1, -1), .6, GRID),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story = [
        Spacer(1, 15 * mm),
        Paragraph("DEPARTMENT OF COMPUTER SCIENCE", ParagraphStyle(
            "Institution", fontName="Helvetica-Bold", fontSize=12, leading=16,
            textColor=TEAL, alignment=TA_CENTER, spaceAfter=12,
        )),
        title,
        Paragraph("Level 3 Web Programming Capstone Project", ParagraphStyle(
            "CourseLine", fontName="Helvetica", fontSize=12, leading=16,
            textColor=MUTED, alignment=TA_CENTER, spaceAfter=14,
        )),
        Paragraph("TEAM %s  |  STUDENT ROSTER" % TEAM_ID, ParagraphStyle(
            "TeamHeader", fontName="Helvetica-Bold", fontSize=11, leading=14,
            textColor=NAVY, alignment=TA_CENTER, spaceBefore=8, spaceAfter=6,
        )),
        roster,
        Spacer(1, 12 * mm),
        fact_table,
    ]
    doc.build(story)
    shutil.copyfile(COVER_OUTPUT, ROOT_COVER_OUTPUT)


def main():
    styles = make_styles()
    doc = ReportDocTemplate(
        OUTPUT, pagesize=PAGE_PORTRAIT,
        leftMargin=16 * mm, rightMargin=16 * mm,
        topMargin=16 * mm, bottomMargin=18 * mm,
        title=PROJECT_TITLE + " — Project Report",
        author="ORVBA Team %s" % TEAM_ID,
    )
    portrait_frame = Frame(
        16 * mm, 18 * mm, PAGE_PORTRAIT[0] - 32 * mm, PAGE_PORTRAIT[1] - 34 * mm,
        id="portrait-frame", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0,
    )
    landscape_frame = Frame(
        18 * mm, 17 * mm, PAGE_LANDSCAPE[0] - 36 * mm, PAGE_LANDSCAPE[1] - 32 * mm,
        id="landscape-frame", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0,
    )
    cover_frame = Frame(
        16 * mm, 18 * mm, PAGE_PORTRAIT[0] - 32 * mm, PAGE_PORTRAIT[1] - 38 * mm,
        id="cover-frame", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0,
    )
    doc.addPageTemplates([
        PageTemplate(id="Cover", frames=cover_frame, pagesize=PAGE_PORTRAIT, onPage=draw_cover),
        PageTemplate(id="Portrait", frames=portrait_frame, pagesize=PAGE_PORTRAIT, onPage=draw_body_page),
        PageTemplate(id="Landscape", frames=landscape_frame, pagesize=PAGE_LANDSCAPE, onPage=draw_body_page),
    ])
    doc.multiBuild(build_story(doc, styles))
    shutil.copyfile(OUTPUT, ROOT_OUTPUT)
    build_cover_sheet()
    print("Built:", OUTPUT)
    print("Copied:", ROOT_OUTPUT)
    print("Built:", COVER_OUTPUT)
    print("Copied:", ROOT_COVER_OUTPUT)


if __name__ == "__main__":
    main()
