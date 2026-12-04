#!/usr/bin/env python3
"""
Build public/cv-short.pdf (one page) and public/cv-long.pdf from src/data/*.json.

    pip install reportlab
    python scripts/generate_cv.py

Layout rules that keep the PDFs ATS-readable: one column, real text only (no
icons, images or tables), conventional section headings, embedded TrueType fonts,
and links written out as visible text.
"""

import json
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import CondPageBreak, Flowable, KeepTogether, Paragraph, SimpleDocTemplate

ROOT = Path(__file__).resolve().parent.parent
FONTS = Path(__file__).resolve().parent / "fonts"

for name, file in [("Lato", "Regular"), ("Lato-Bold", "Bold"), ("Lato-Italic", "Italic"), ("Lato-Black", "Black")]:
    pdfmetrics.registerFont(TTFont(name, str(FONTS / f"Lato-{file}.ttf")))
pdfmetrics.registerFontFamily("Lato", normal="Lato", bold="Lato-Bold", italic="Lato-Italic", boldItalic="Lato-Bold")

ACCENT = HexColor("#4338ca")
INK = HexColor("#111827")
MUTED = HexColor("#4b5563")
MARGIN = 15 * mm
WIDTH = A4[0] - 2 * MARGIN


def load(name):
    return json.loads((ROOT / "src" / "data" / f"{name}.json").read_text(encoding="utf-8"))


PROFILE = load("profile")
PUBS = load("publications")
EXPERIENCE = load("experience")
RESEARCH = load("research")


def styles(size):
    base = dict(fontName="Lato", fontSize=size, leading=size * 1.32, textColor=INK)
    return {
        "body": ParagraphStyle("body", **base),
        "muted": ParagraphStyle("muted", **{**base, "textColor": MUTED}),
        "bullet": ParagraphStyle("bullet", **{**base, "leftIndent": 10, "bulletIndent": 1, "bulletFontName": "Lato", "spaceAfter": 2.6}),
        "name": ParagraphStyle("name", fontName="Lato-Black", fontSize=25, leading=29, textColor=INK),
        "role": ParagraphStyle("role", **{**base, "fontName": "Lato-Bold", "fontSize": size + 1.8, "leading": (size + 1.8) * 1.4, "textColor": ACCENT}),
    }


class Section(Flowable):
    """Upper-case heading in the accent colour with a rule running to the margin."""

    def __init__(self, title, size):
        super().__init__()
        self.title, self.size = title.upper(), size + 1
        self.spaceBefore, self.spaceAfter = size * 0.9, size * 0.45

    def wrap(self, *_):
        return WIDTH, self.size * 1.2

    def draw(self):
        c = self.canv
        c.setFillColor(ACCENT)
        c.setFont("Lato-Black", self.size)
        c.drawString(0, 2, self.title)
        x = pdfmetrics.stringWidth(self.title, "Lato-Black", self.size) + 7
        c.setStrokeColor(HexColor("#c7d2fe"))
        c.setLineWidth(0.9)
        c.line(x, 2 + self.size * 0.34, WIDTH, 2 + self.size * 0.34)


def heading(s, title, place, start, end):
    """Dates stay on the same line of text as their entry, so parsers keep them together."""
    return Paragraph(f'<b>{escape(title)}</b>, {escape(place)}  <font color="#4338ca">|</font>  '
                     f'<font color="#4b5563">{start} – {end}</font>', s["body"])


def link(url, text=None):
    text = text or url.replace("https://", "").replace("mailto:", "")
    return f'<a href="{escape(url)}" color="#4338ca">{escape(text)}</a>'


def header(s):
    p = PROFILE
    contact = [escape(p["location"])] + [link("mailto:" + e) for e in p["emails"]]
    web = [link(p["website"]), link(p["links"]["github"]), link(p["links"]["scholar"], "Google Scholar")]
    if p["links"].get("linkedin"):
        web.append(link(p["links"]["linkedin"], "LinkedIn"))
    return [
        Paragraph(escape(p["name"]), s["name"]),
        Paragraph(escape(p["role"]), s["role"]),
        Paragraph("  |  ".join(contact), s["muted"]),
        Paragraph("  |  ".join(web), s["muted"]),
    ]


def section(story, title, size, items):
    story.append(CondPageBreak(60))
    story.append(Section(title, size))
    story.extend(items)


def education(s, detail):
    out = []
    for e in PROFILE["education"]:
        block = [
            heading(s, e["degree"], e["institution"], e["start"], e["end"])
        ]
        if detail:
            thesis = next((p for p in PUBS if p["type"] == "thesis" and str(p["year"]) == e["end"]), None)
            text = f"Thesis: <i>{escape(thesis['title'])}</i>" if thesis else escape(e["detail"].replace(" — ", ": "))
            block.append(Paragraph(text, s["muted"]))
        out.append(KeepTogether(block))
    return out


def experience(s, max_bullets, entries):
    out = []
    for e in entries:
        block = [
            heading(s, e["role"], e["org"].split(" / ")[0], e["start"], e["end"])
        ]
        block += [Paragraph(escape(b), s["bullet"], bulletText="•") for b in e["bullets"][:max_bullets]]
        out.append(KeepTogether(block))
    return out


def publication(s, p, short):
    authors = p["authors"]
    me = authors.index(PROFILE["name"])
    cut = max(me + 1, 3 if short else 6)
    if p.get("truncateAuthors") and len(authors) > cut:
        authors = authors[:cut] + ["et al."]
    names = ", ".join(f"<b>{escape(a)}</b>" if a == PROFILE["name"] else escape(a) for a in authors)
    if not names.endswith("."):
        names += "."
    links = p["links"]
    url = next((links[k] for k in ("acl", "arxiv", "doi", "koreascience", "openreview", "pdf") if k in links), None)
    if p["type"] == "preprint":
        arxiv = links.get("arxiv", "").rsplit("/", 1)[-1]
        venue = f"arXiv:{arxiv} ({p['year']})"
    else:
        venue = f"{p['venue']}" if str(p["year"]) in p["venue"] else f"{p['venue']}, {p['year']}"
    ref = f"  {link(url, 'link')}" if url else ""
    return Paragraph(
        f"<b>{escape(p['title'])}</b><br/>{names} <i>{escape(venue)}</i>.{ref}",
        s["bullet"], bulletText="•")


def publications(s, entries, short):
    return [publication(s, p, short) for p in entries]


def skills(s):
    out = [Paragraph(f"<b>{escape(k)}:</b> {escape(', '.join(v))}", s["body"]) for k, v in PROFILE["skills"].items()]
    langs = ", ".join(f"{n} ({lvl.lower()})" for n, lvl in PROFILE["languages"])
    out.append(Paragraph(f"<b>Languages:</b> {escape(langs)}", s["body"]))
    return out


def build(path, story, title):
    def footer(canvas, doc):
        if doc.page > 1:
            canvas.setFont("Lato", 8)
            canvas.setFillColor(MUTED)
            canvas.drawRightString(A4[0] - MARGIN, 8 * mm, f"{PROFILE['name']}, page {doc.page}")

    doc = SimpleDocTemplate(
        str(path), pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN, topMargin=12 * mm, bottomMargin=12 * mm,
        title=title, author=PROFILE["name"], subject=PROFILE["role"],
        keywords=", ".join(PROFILE["interests"]), invariant=1)
    # invariant=1: identical input gives an identical file, so git only sees real changes
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return doc.page


def short_cv():
    size = 9.6
    s = styles(size)
    story = header(s)
    section(story, "Summary", size, [Paragraph(escape(PROFILE["summary"]), s["body"])])
    section(story, "Education", size, education(s, detail=False))
    section(story, "Selected Publications", size,
            publications(s, [p for p in PUBS if p.get("selected")], short=True))
    # the internship is left to the long CV
    section(story, "Experience", size, experience(s, 2, [e for e in EXPERIENCE if "Intern" not in e["role"]]))
    section(story, "Skills", size, skills(s))
    return build(ROOT / "public" / "cv-short.pdf", story, f"{PROFILE['name']} - CV")


def long_cv():
    size = 10
    s = styles(size)
    story = header(s)
    section(story, "Summary", size, [Paragraph(escape(PROFILE["summary"]), s["body"])])
    section(story, "Research Interests", size, [Paragraph(escape(", ".join(PROFILE["interests"])), s["body"])])
    section(story, "Education", size, education(s, detail=True))
    section(story, "Publications", size,
            publications(s, [p for p in PUBS if p["type"] not in ("preprint", "thesis")], short=False))
    section(story, "Preprints", size, publications(s, [p for p in PUBS if p["type"] == "preprint"], short=False))
    section(story, "Experience", size, experience(s, 5, EXPERIENCE))
    section(story, "Ongoing Research", size, [
        Paragraph(f"<b>{escape(r['title'])}.</b> {escape(r['summary'])}  {link(r['repo'], 'repository')}",
                  s["bullet"], bulletText="•") for r in RESEARCH])
    section(story, "Skills", size, skills(s))
    return build(ROOT / "public" / "cv-long.pdf", story, f"{PROFILE['name']} - Full CV")


if __name__ == "__main__":
    short_pages, long_pages = short_cv(), long_cv()
    print(f"cv-short.pdf: {short_pages} page(s); cv-long.pdf: {long_pages} page(s)")
    if short_pages != 1:
        raise SystemExit("The short CV must fit one page: trim 'selected' publications or experience bullets.")
