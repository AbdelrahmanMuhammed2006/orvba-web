import os
import re
import shutil
import zipfile
from pathlib import Path

from pypdf import PdfReader

from build_report import TEAM_ID, ROOT, STUDENTS


ROOT_PATH = Path(ROOT).resolve()
DELIVERY = ROOT_PATH.parent / "submission"
ARCHIVE = DELIVERY / ("%s_ORVBA.zip" % TEAM_ID)
REPORT_SOURCE = ROOT_PATH / "docs" / "ORVBA_Project_Report.md"
REPORT_PDF = ROOT_PATH / "docs" / "ORVBA_Project_Report.pdf"
COVER_PDF = ROOT_PATH / "docs" / "Folder_Cover_Sheet.pdf"
EXPECTED_SECTIONS = [
    "2 Table of Contents",
    "3 Table of Figures",
    "4 Introduction",
    "5 Objectives",
    "6 Motivation",
    "7 Contribution",
    "8 Methodology, including the Tools & Technologies Used",
    "9 Database Design",
    "10 Flowchart Showing How the Project Works",
    "11 Screenshots of the Website's Interfaces and Main Functions",
    "12 Conclusion & Future Work",
]
LOCAL_DOCS = [
    ROOT_PATH / "README.md",
    ROOT_PATH / "docs" / "TECHNICAL_REPORT.md",
    ROOT_PATH / "docs" / "ORVBA_Project_Report.md",
    ROOT_PATH / "docs" / "SRS.md",
    ROOT_PATH / "docs" / "WIREFRAMES.md",
]
EXCLUDED_DIRS = {".git", "node_modules", "dist", "coverage", "private", "__pycache__"}
def included_repository_files():
    files = []
    for current, dirs, names in os.walk(ROOT_PATH):
        dirs[:] = sorted(
            name for name in dirs
            if name not in EXCLUDED_DIRS and name != "submission"
        )
        for name in sorted(names):
            path = Path(current) / name
            relative = path.relative_to(ROOT_PATH)
            if name == ".env" or name.endswith(".log") or path.suffix in {".pyc", ".pyo"}:
                continue
            if relative.parts[:2] == ("database", "private"):
                continue
            if relative.parts[0] == "uploads" and name != ".gitkeep":
                continue
            files.append(path)
    return files


def validate_markdown_links():
    broken = []
    link_pattern = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
    for source in LOCAL_DOCS:
        if not source.is_file():
            continue
        text = source.read_text(encoding="utf-8")
        for target in link_pattern.findall(text):
            target = target.split("#", 1)[0].strip()
            if not target or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
                continue
            if not (source.parent / target).resolve().exists():
                broken.append("%s -> %s" % (source.relative_to(ROOT_PATH), target))
    if broken:
        raise RuntimeError("Broken local documentation links:\n" + "\n".join(broken))


def validate_report():
    if not REPORT_SOURCE.is_file() or not REPORT_PDF.is_file() or not COVER_PDF.is_file():
        raise FileNotFoundError("Build the report and folder cover before packaging.")
    source = REPORT_SOURCE.read_text(encoding="utf-8")
    sections = re.findall(r"^## (.+)$", source, flags=re.MULTILINE)
    if sections != EXPECTED_SECTIONS:
        raise RuntimeError("Report section order mismatch: %r" % sections)

    report_reader = PdfReader(str(REPORT_PDF))
    cover_reader = PdfReader(str(COVER_PDF))
    if len(cover_reader.pages) != 1:
        raise RuntimeError("Folder cover sheet must be exactly one page.")
    if len(report_reader.pages) < 12:
        raise RuntimeError("Report PDF is unexpectedly short.")

    first_page = report_reader.pages[0].extract_text() or ""
    if "ORVBA" not in first_page or TEAM_ID not in first_page:
        raise RuntimeError("Report cover is missing the project title or team ID.")
    page_two = report_reader.pages[1].extract_text() or ""
    page_three = report_reader.pages[2].extract_text() or ""
    if "2 Table of Contents" not in page_two:
        raise RuntimeError("Table of Contents is not on page 2.")
    if "3 Table of Figures" not in page_three:
        raise RuntimeError("Table of Figures is not on page 3.")

    all_text = "\n".join(page.extract_text() or "" for page in report_reader.pages)
    for heading in EXPECTED_SECTIONS:
        if heading not in all_text:
            raise RuntimeError("PDF is missing section heading: " + heading)
    figure_numbers = {
        int(number) for number in re.findall(r"Figure\s+(\d+)\.", all_text)
    }
    if figure_numbers != set(range(1, 14)):
        raise RuntimeError("Expected Figures 1 through 13; found %r" % sorted(figure_numbers))

    image_paths = re.findall(r"!\[[^\]]*\]\(([^)]+\.png)\)", source)
    for image in image_paths:
        path = (ROOT_PATH / "docs" / image).resolve()
        if not path.is_file() or path.stat().st_size < 1024:
            raise RuntimeError("Missing or empty report figure: " + str(path))
    return len(report_reader.pages), len(image_paths), len(figure_numbers)


def validate_archive(path):
    with zipfile.ZipFile(path, "r") as archive:
        bad_file = archive.testzip()
        if bad_file:
            raise RuntimeError("Corrupt file in ZIP: " + bad_file)
        names = archive.namelist()
        for name in names:
            parts = Path(name).parts
            if any(part in EXCLUDED_DIRS for part in parts):
                raise RuntimeError("Excluded dependency/build data found in ZIP: " + name)
            if Path(name).name == ".env":
                raise RuntimeError("A private .env file is included in the ZIP.")
            if name.startswith("database/private/"):
                raise RuntimeError("Private database exports are included in the ZIP.")
            if name.startswith("uploads/") and name != "uploads/.gitkeep":
                raise RuntimeError("Uploaded files are included in the ZIP.")

            try:
                text = archive.read(name).decode("utf-8")
            except (UnicodeDecodeError, KeyError):
                continue
            if re.search(r"mongodb(?:\+srv)?://[^/\s:@]+:[^@\s/]+@", text, flags=re.I):
                raise RuntimeError("A credentialed MongoDB connection URI is included in " + name)
        required = {
            "README.md",
            "package.json",
            "package-lock.json",
            "server.js",
            "Dockerfile",
            "render.yaml",
            ".env.example",
            ".github/workflows/ci-cd.yml",
            "client/src/App.jsx",
            "database/orvba_web_database.json",
            "src/db/importSample.js",
            "src/models/RefreshToken.js",
            "tests/run-tests.js",
            "ORVBA_Project_Report.pdf",
            "Folder_Cover_Sheet.pdf",
        }
        missing = required.difference(names)
        if missing:
            raise RuntimeError("Required submission files are missing: " + ", ".join(sorted(missing)))
        return len(names)


def main():
    validate_markdown_links()
    report_pages, image_count, figure_count = validate_report()
    DELIVERY.mkdir(parents=True, exist_ok=True)
    shutil.copy2(REPORT_PDF, DELIVERY / "ORVBA_Project_Report.pdf")
    shutil.copy2(COVER_PDF, DELIVERY / "Folder_Cover_Sheet.pdf")

    with zipfile.ZipFile(ARCHIVE, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=8) as archive:
        for path in included_repository_files():
            archive.write(path, path.relative_to(ROOT_PATH).as_posix())
        archive.write(DELIVERY / "ORVBA_Project_Report.pdf", "ORVBA_Project_Report.pdf")
        archive.write(DELIVERY / "Folder_Cover_Sheet.pdf", "Folder_Cover_Sheet.pdf")

    file_count = validate_archive(ARCHIVE)
    print(
        "Validated report: %d pages, %d numbered figures, %d embedded image assets."
        % (report_pages, figure_count, image_count)
    )
    print("Validated folder cover: 1 page.")
    print("Validated roster: %d students, Team %s." % (len(STUDENTS), TEAM_ID))
    print("Created and verified:", ARCHIVE)
    print("ZIP entries:", file_count)


if __name__ == "__main__":
    main()
