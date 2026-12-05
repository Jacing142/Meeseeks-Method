"""Build report.pdf from report.md. Requires Pandoc, ReportLab and static Noto TTFs.

From the repository root, run python paper/build_pdf.py. An external font directory
may be supplied with --font-dir; see docs/reproduce.md for installation details.
Only the publication's Markdown features are accepted so unsupported markup cannot
silently disappear in the PDF. The source Markdown owns all titles and captions.
"""
import argparse
from urllib.parse import quote, unquote
import json
import os
from email.utils import parsedate_to_datetime
from functools import partial
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from xml.sax.saxutils import escape, quoteattr

from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import (
    BaseDocTemplate, Frame, HRFlowable, Image, LongTable,
    PageTemplate, Paragraph, TableStyle,
)

PAPER = Path(__file__).resolve().parent
WIDTH, HEIGHT = A4
LEFT, RIGHT, TOP, BOTTOM = 61, 61, 52, 52
TEXT_WIDTH = WIDTH - LEFT - RIGHT
INK, BLUE, GREY = (colors.HexColor(value) for value in ("#192a32", "#215771", "#44575e"))
PALE = colors.HexColor("#edf2f3")
FONTS = {
    "Serif": "NotoSerif-Regular.ttf", "SerifB": "NotoSerif-Bold.ttf",
    "SerifI": "NotoSerif-Italic.ttf", "SerifBI": "NotoSerif-BoldItalic.ttf",
    "Sans": "NotoSans-Regular.ttf", "SansB": "NotoSans-Bold.ttf",
    "Mono": "NotoSansMono-Regular.ttf", "Math": "NotoSansMath-Regular.ttf",
}


def register_fonts(directory):
    roots = [directory] if directory else [
        Path("/usr/share/fonts/truetype/noto"), Path("/usr/local/share/fonts"),
        Path.home() / ".local/share/fonts", Path.home() / "Library/Fonts",
        Path(os.getenv("WINDIR", "C:/Windows")) / "Fonts",
    ]
    for name, filename in FONTS.items():
        font_file = next((root / filename for root in roots if (root / filename).is_file()), None)
        if font_file is None:
            raise SystemExit(f"Missing {filename}. Supply its folder with --font-dir.")
        pdfmetrics.registerFont(TTFont(name, str(font_file)))
    pdfmetrics.registerFontFamily("Serif", normal="Serif", bold="SerifB", italic="SerifI", boldItalic="SerifBI")
    pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="SansB", italic="SerifI", boldItalic="SerifBI")
    pdfmetrics.registerFontFamily("SansB", normal="SansB", bold="SansB", italic="SerifBI", boldItalic="SerifBI")


def style(name, font, size, leading, before=0, after=0, **kw):
    return ParagraphStyle(name, fontName=font, fontSize=size, leading=leading,
                          textColor=INK, spaceBefore=before, spaceAfter=after,
                          allowWidows=0, allowOrphans=0, **kw)


STYLES = {
    "body": style("Body", "Serif", 10.3, 15.4, after=6),
    "title": style("Title", "SerifB", 24.5, 29.8, after=9, keepWithNext=True),
    "h2": style("Section", "SansB", 14.5, 19.3, 10, 5, keepWithNext=True),
    "h3": style("Subsection", "SansB", 11.3, 15.5, 6, 4, keepWithNext=True),
    "abstract": style("Abstract", "Serif", 10.3, 15.4, after=6),
    "author": style("Author", "Sans", 10, 15.2, after=9),
    "caption": style("Caption", "Sans", 8.8, 12.4, 6, 5),
    "ref": style("Reference", "Serif", 8.8, 12.5, after=4, leftIndent=20, firstLineIndent=-20),
    "cell": style("Cell", "Sans", 8.4, 11.7),
    "cellhead": style("CellHeader", "SansB", 8.1, 11.4),
    "list": style("List", "Serif", 10.3, 15.4, after=4, leftIndent=15, bulletIndent=0),
}


def protect_chars(value):
    """Use the separately embedded math font for symbols absent from base Noto Serif."""
    widths = pdfmetrics.getFont("Serif").face.charWidths
    maths = pdfmetrics.getFont("Math").face.charWidths
    bits = []
    for char in value:
        sym = ord(char)
        if sym in widths or char.isspace():
            bits.append(escape(char))
        elif sym in maths:
            bits.append(f'<font name="Math">{escape(char)}</font>')
        else:
            raise ValueError(f"No embedded glyph for {char!r} (U+{sym:04X})")
    return "".join(bits)


CITE_ID = re.compile(r"\b[BM]\d{2}\b")



REPOSITORY = "https://github.com/Jacing142/Meeseeks-Method"
LINK_REF = "main"


def absolute(target):
    """Turn a repository-relative Markdown link into a GitHub URL so the PDF works on its own."""
    if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("#"):
        return target
    path, _, anchor = target.partition("#")
    resolved = (PAPER / unquote(path)).resolve()
    relative = resolved.relative_to(PAPER.parent).as_posix()
    kind = "tree" if resolved.is_dir() else "blob"
    url = f"{REPOSITORY}/{kind}/{LINK_REF}/{quote(relative)}"
    return url + (f"#{anchor}" if anchor else "")

def inline(nodes, link_cites=False):
    result = []
    tags = {"Strong": "b", "Emph": "i", "Superscript": "super", "Subscript": "sub", "Strikeout": "strike"}
    for n in nodes:
        kind, value = n["t"], n.get("c")
        if kind == "Str":
            text = protect_chars(value)
            if link_cites:
                text = CITE_ID.sub(lambda m: f'<a href="#ref-{m[0]}" color="#215771">{m[0]}</a>', text)
            result.append(text)
        elif kind in ("Space", "SoftBreak"):
            result.append(" ")
        elif kind == "LineBreak":
            result.append("<br/>")
        elif kind in tags:
            tag = tags[kind]
            result.append(f"<{tag}>{inline(value, link_cites)}</{tag}>")
        elif kind == "Code":
            result.append(f'<font name="Mono" size="8.5">{escape(value[1])}</font>')
        elif kind == "Link":
            target = quoteattr(absolute(value[2][0]))
            result.append(f'<a href={target} color="#215771">{inline(value[1])}</a>')
        elif kind == "Span":
            result.append(inline(value[1], link_cites))
        elif kind == "Quoted":
            quotes = ("‘", "’") if value[0]["t"] == "SingleQuote" else ("“", "”")
            result.append(quotes[0] + inline(value[1], link_cites) + quotes[1])
        else:
            raise ValueError(f"Unsupported inline markup: {kind}")
    return "".join(result)


def table(block):
    _, _, alignments, head, bodies, foot = block["c"]
    rows = head[1] + [row for _, _, extra, data in bodies for row in extra + data] + foot[1]
    cells = []
    for index, (_, row) in enumerate(rows):
        style_key = "cellhead" if index < len(head[1]) else "cell"
        formatted = []
        for col, cell in enumerate(row):
            if tuple(cell[2:4]) != (1, 1):
                raise ValueError("Unsupported spanning table cell")
            contents = "<br/>".join(inline(b["c"]) for b in cell[-1] if b["t"] in {"Plain", "Para"})
            cell_style = STYLES[style_key]
            if alignments[col][0]["t"] == "AlignRight":
                cell_style = ParagraphStyle("Numeric", parent=cell_style, alignment=TA_RIGHT)
            formatted.append(Paragraph(contents, cell_style))
        cells.append(formatted)
    columns = len(alignments)
    # Keep concise numeric columns narrow and give the remaining width to prose.
    weights = []
    for col in range(columns):
        column_text = [row[col].getPlainText() for row in cells]
        longest = max(pdfmetrics.stringWidth(v, "Sans", 8.4) for v in column_text)
        weights.append(max(46, min(longest + 12, 245)))
    widths = [TEXT_WIDTH * w / sum(weights) for w in weights]
    body = LongTable(cells, colWidths=widths, repeatRows=len(head[1]), hAlign="LEFT", spaceBefore=1, spaceAfter=8)
    body.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, len(head[1])-1), PALE),
        ("LINEABOVE", (0, 0), (-1, 0), 1.05, BLUE),
        ("LINEBELOW", (0, len(head[1])-1), (-1, len(head[1])-1), .5, BLUE),
        ("LINEBELOW", (0, -1), (-1, -1), .65, BLUE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return body


class PaperDocument(BaseDocTemplate):
    def afterFlowable(self, flow):
        if hasattr(flow, "outline"):
            level, anchor, title = flow.outline
            self.canv.bookmarkHorizontalAbsolute(anchor, self.frame._y + flow.height)
            self.canv.addOutlineEntry(title, anchor, level, closed=False)


def frame_text(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#cbd5d8"))
    canvas.setFillColor(GREY)
    canvas.setFont("Sans", 8.2)
    if doc.page > 1:
        canvas.drawString(LEFT, HEIGHT-31, "Meeseeks Method")
        canvas.drawRightString(WIDTH-RIGHT, HEIGHT-31, "Research report")
        canvas.line(LEFT, HEIGHT-38, WIDTH-RIGHT, HEIGHT-38)
    canvas.line(LEFT, 39, WIDTH-RIGHT, 39)
    canvas.drawString(LEFT, 25, getattr(doc, "author", "") or "")
    canvas.drawRightString(WIDTH-RIGHT, 25, str(doc.page))
    canvas.restoreState()


def build(source, output):
    ast = subprocess.run(["pandoc", "--from=gfm", "--to=json", str(source)], check=True, capture_output=True)
    blocks = json.loads(ast.stdout)["blocks"]
    story, section, paper_title, paper_author = [], "author", "", ""
    for index, block in enumerate(blocks):
        kind, value = block["t"], block.get("c")
        if kind == "Header":
            depth, attr, content = value
            heading = Paragraph(inline(content), STYLES["title" if depth == 1 else "h2" if depth == 2 else "h3"])
            label = heading.getPlainText()
            if depth == 1:
                paper_title = label
            else:
                section = "ref" if label.lower() == "references" else "abstract" if label.lower() == "abstract" else "body"
            heading.outline = (depth-1, attr[0], label)
            story.append(heading)
        elif kind in {"Para", "Plain"}:
            if len(value) == 1 and value[0]["t"] == "Image":
                img = value[0]["c"]
                source_img = source.parent / img[2][0]
                w, h = ImageReader(str(source_img)).getSize()
                scale = min(TEXT_WIDTH/w, 305/h)
                figure = Image(str(source_img), width=w*scale, height=h*scale, hAlign="CENTER")
                # A following caption stays with the graphic. Alt text remains accessible in Markdown.
                figure.keepWithNext = True
                story.append(figure)
                continue
            markup = inline(value, link_cites=(section == "body"))
            para = Paragraph(markup, STYLES[section])
            if section == "author":
                plain = para.getPlainText()
                if not paper_author and value and value[0]["t"] == "Strong":
                    paper_author = Paragraph(inline(value[0]["c"]), STYLES["author"]).getPlainText()
                match = re.search(r"\b(?:(\d{1,2}) )?(January|February|March|April|May|June|July|August|"
                                  r"September|October|November|December) (\d{4})(?!\d)", plain)
                if match:
                    issue_date = parsedate_to_datetime(f"{match[1] or 1} {match[2][:3]} {match[3]} 00:00:00 GMT")
                    os.environ.setdefault("SOURCE_DATE_EPOCH", str(int(issue_date.timestamp())))
            if section == "ref":
                ref = CITE_ID.match(para.getPlainText())
                if ref:
                    para = Paragraph(f'<a name="ref-{ref[0]}"/>' + markup, STYLES["ref"])
            if re.match(r"^(Figure|Table)\s+\d+[.\s:]", para.getPlainText(), re.I):
                para = Paragraph(markup, STYLES["caption"])
                if index+1 < len(blocks) and blocks[index+1]["t"] == "Table":
                    para.keepWithNext = True
            story.append(para)
        elif kind == "Table":
            story.append(table(block))
        elif kind in {"BulletList", "OrderedList"}:
            items = value if kind == "BulletList" else value[1]
            for pos, item in enumerate(items):
                for j, b in enumerate(item):
                    if b["t"] not in {"Plain", "Para"}:
                        raise ValueError("Unsupported nested list")
                    marker = ("•" if kind == "BulletList" else f"{value[0][0]+pos}.") if j == 0 else None
                    story.append(Paragraph(inline(b["c"]), STYLES["list"], bulletText=marker))
        elif kind == "HorizontalRule":
            story.append(HRFlowable(width="100%", thickness=.6, color=BLUE, spaceBefore=6, spaceAfter=6))
        elif kind == "CodeBlock":
            paragraph = '<br/>'.join(escape(line).replace(" ", "&#160;") for line in value[1].splitlines())
            story.append(Paragraph(f'<font name="Mono" size="8">{paragraph}</font>', STYLES["body"]))
        else:
            raise ValueError(f"Unsupported Markdown block: {kind}")
    doc = PaperDocument(str(output), pagesize=A4, leftMargin=LEFT, rightMargin=RIGHT, topMargin=TOP,
                        bottomMargin=BOTTOM, title=paper_title, author=paper_author, creator="Meeseeks Method",
                        subject="Two exploratory experiments with LLM agents", invariant=True, lang="en-GB")
    body = Frame(LEFT, BOTTOM, TEXT_WIDTH, HEIGHT-TOP-BOTTOM,
                 leftPadding=0, rightPadding=0, bottomPadding=0, topPadding=0)
    doc.addPageTemplates(PageTemplate(id="paper", frames=[body], onPage=frame_text))
    doc.build(story, canvasmaker=partial(Canvas, initialFontName="Sans", lang="en-GB"))


def main():
    global LINK_REF
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font-dir", type=Path, help="Folder containing the Noto TTF files listed in FONTS")
    parser.add_argument("--output", type=Path, default=PAPER / "report.pdf",
                        help="Where to write the PDF. Default: paper/report.pdf (the released file)")
    parser.add_argument("--link-ref", default=LINK_REF,
                        help="Branch, tag or commit used for absolute repository links. Default: main")
    args = parser.parse_args()
    LINK_REF = args.link_ref
    register_fonts(args.font_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.output.parent) as temp:
        out = Path(temp) / "report.pdf"
        build(PAPER / "report.md", out)
        out.replace(args.output)


if __name__ == "__main__":
    main()
