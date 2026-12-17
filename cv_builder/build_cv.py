"""Build the English and French CV PDFs with ReportLab.

Run from the project root:   python -m cv_builder.build_cv

Layout choices for applicant tracking systems (ATS): one column, real text
(selectable and searchable), standard section headings, no tables for layout,
no images, no skill bars. The built-in Helvetica font keeps files tiny and
covers every French accent.
"""
from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import HRFlowable, KeepTogether, ListFlowable, ListItem, Paragraph, SimpleDocTemplate, Spacer

from cv_builder.cv_content import CV, EMAIL, GITHUB, LINKEDIN, NAME

OUT_DIR = Path(__file__).resolve().parent.parent / "static" / "cv"
ACCENT = colors.HexColor("#0b5c56")
TEXT = colors.HexColor("#15191f")
MUTED = colors.HexColor("#4a5260")

BASE = dict(fontName="Helvetica", fontSize=9.2, leading=12.2, textColor=TEXT, alignment=TA_LEFT)
S = {
    "name": ParagraphStyle("name", **{**BASE, "fontName": "Helvetica-Bold", "fontSize": 21, "leading": 25}),
    "title": ParagraphStyle("title", **{**BASE, "fontName": "Helvetica-Bold", "fontSize": 11.5, "leading": 15, "textColor": ACCENT}),
    "contact": ParagraphStyle("contact", **{**BASE, "fontSize": 8.8, "leading": 11.5, "textColor": MUTED}),
    "h": ParagraphStyle("h", **{**BASE, "fontName": "Helvetica-Bold", "fontSize": 10, "leading": 13, "textColor": ACCENT, "spaceBefore": 8, "spaceAfter": 1}),
    "body": ParagraphStyle("body", **BASE),
    "role": ParagraphStyle("role", **{**BASE, "fontName": "Helvetica-Bold", "fontSize": 9.6}),
    "meta": ParagraphStyle("meta", **{**BASE, "textColor": MUTED, "fontSize": 8.8}),
    "bullet": ParagraphStyle("bullet", **{**BASE, "leading": 11.8}),
}


def p(text: str, style: str) -> Paragraph:
    return Paragraph(escape(text), S[style])


def heading(text: str):
    return [p(text, "h"), HRFlowable(width="100%", thickness=0.7, color=ACCENT, spaceAfter=3)]


def bullets(items: list[str]) -> ListFlowable:
    return ListFlowable(
        [ListItem(p(item, "bullet"), leftIndent=11, bulletColor=TEXT) for item in items],
        bulletType="bullet", start="•", leftIndent=11, bulletFontSize=8, bulletOffsetY=-0.5,
    )


def entry_head(left: str, right: str, sub: str = "") -> Paragraph:
    """Bold title on the left, period on the right (kept as real text, one line)."""
    text = f'<b>{escape(left)}</b>' + (f' <font color="#4a5260">| {escape(sub)}</font>' if sub else "")
    style = ParagraphStyle("eh", parent=S["body"], rightIndent=0)
    return Paragraph(f'{text}<font color="#4a5260">  ({escape(right)})</font>' if right else text, style)


def build(code: str) -> Path:
    data = CV[code]
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / data["file"]

    doc = SimpleDocTemplate(
        str(out), pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm, topMargin=13 * mm, bottomMargin=13 * mm,
        title=f"{NAME} - CV", author=NAME, subject=data["title_line"],
        keywords="AI, Machine Learning, Python, NLP, MLOps", lang=data["lang_tag"],
    )
    h = data["headings"]
    story = [
        p(NAME, "name"),
        p(data["title_line"], "title"),
        Spacer(1, 2),
        p(data["location"], "contact"),
        Paragraph(
            f'{escape(EMAIL)} | {escape(GITHUB)} | {escape(LINKEDIN)}', S["contact"]),
    ]

    story += heading(h["summary"]) + [p(data["summary"], "body")]

    story += heading(h["skills"])
    for label, value in data["skills"]:
        story.append(Paragraph(f"<b>{escape(label)}:</b> {escape(value)}", ParagraphStyle("sk", parent=S["body"], leading=12, spaceAfter=1.2)))

    story += heading(h["projects"])
    for project in data["projects"]:
        story.append(KeepTogether([
            entry_head(project["name"], ""),
            p(project["stack"], "meta"),
            bullets(project["bullets"]),
            Spacer(1, 3.5),
        ]))

    story += heading(h["experience"])
    for job in data["experience"]:
        story.append(KeepTogether([
            entry_head(job["role"], job["period"]),
            p(job["org"], "meta"),
            bullets(job["bullets"]),
            Spacer(1, 3.5),
        ]))

    story += heading(h["education"])
    for degree, school, period in data["education"]:
        story += [entry_head(degree, period), p(school, "meta"), Spacer(1, 2.5)]

    story += heading(h["certs"]) + [bullets(data["certs"])]
    story += heading(h["publication"]) + [bullets(data["publication"])]
    story += heading(h["languages"]) + [p(data["languages"], "body")]

    doc.build(story)
    return out


if __name__ == "__main__":
    for code in CV:
        path = build(code)
        print("built", path, f"{path.stat().st_size / 1024:.0f} KB")
