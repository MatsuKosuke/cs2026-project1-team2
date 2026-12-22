"""build_slides.py - build slides.pptx (and slides.pdf if LibreOffice exists) from slides/*.md

Team 2, CS Fundamentals. Designed by Huang Yi; pptx plumbing written with AI help (AI_USAGE.md).

WHY THIS EXISTS
    Three people, three languages, one deck. Nobody should e-mail PNGs to the person
    "doing the slides". Each member edits ONLY their own file in slides/, puts PNGs in
    figures/, runs `python build_slides.py`, and the whole deck is rebuilt.
    The cleaning table, the contributions table and the AI table are generated from
    clean_data.py / CONTRIBUTIONS.md / AI_USAGE.md, so they can never be out of date.

HOW TO USE (details in slides/HOWTO.md)
    python build_slides.py            -> slides.pptx (+ slides.pdf when soffice is installed)
    python build_slides.py --check    -> only validate the .md files, build nothing

SLIDE FILE FORMAT  (slides/*.md, files are read in file-name order)
    # Title of the slide = the message          (starts a new slide)
    layout: title | section | chart | text | table      (optional, default: chart if a chart: line exists, else text)
    chart: q2_counts_by_season.png              (a file in figures/)
    image: god.png                              (a file in assets/, optional decoration)
    table: cleaning | contributions | ai        (auto-generated tables)
    - a bullet                                  (max ~6 per slide)
    notes: what to say (speaker notes; many notes: lines allowed)
    Blank lines and lines starting with // are ignored.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).parent
SLIDES_DIR = ROOT / "slides"
FIG_DIR = ROOT / "figures"
ASSET_DIR = ROOT / "assets"
OUT_PPTX = ROOT / "slides.pptx"
OUT_PDF = ROOT / "slides.pdf"

# ---------------------------------------------------------------------------
# THEME - the only place to change the look. Colours match visualize_data.py.
# ---------------------------------------------------------------------------
THEME = {
    "font": "Arial",
    "bg": RGBColor(0xFF, 0xFF, 0xFF),
    "ink": RGBColor(0x22, 0x22, 0x22),
    "muted": RGBColor(0x66, 0x66, 0x66),
    "accent": RGBColor(0xD1, 0x49, 0x5B),      # = viz.HIGHLIGHT
    "accent2": RGBColor(0x2E, 0x5E, 0x8C),     # = viz.LINE
    "band": RGBColor(0xF4, 0xF4, 0xF4),
    "title_size": 28, "body_size": 18, "small_size": 13,
    "section_title_size": 48, "section_sub_size": 28,
    "line_spacing": 1.25,        # within a bullet
    "para_space_pt": 14,         # between bullets
    "decor": True,               # small geometric shapes on the edges
}
SLIDE_W, SLIDE_H = Inches(13.333), Inches(7.5)      # 16:9
MARGIN = Inches(0.6)
MAX_TITLE_CHARS = 95
MAX_BULLETS = 7
# "Label: text" bullets get a coloured bold label ONLY for these words (consistent look)
LABELS = {"finding", "evidence", "limit", "why", "source", "size", "query box", "q1 year", "q2 season",
          "q3 day/night & weekday", "practical message", "about earthquakes", "about data", "about teamwork",
          "full record", "todo", "todo jiajun", "todo matsuzaki", "todo huang"}


# ---------------------------------------------------------------------------
# 1. Parse
# ---------------------------------------------------------------------------
@dataclass
class Slide:
    title: str
    src: str                      # "file.md:line" for error messages
    layout: str | None = None
    chart: str | None = None
    image: str | None = None
    table: str | None = None
    bullets: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


def parse_file(path: Path) -> list[Slide]:
    slides: list[Slide] = []
    cur: Slide | None = None
    for i, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.rstrip()
        where = f"{path.name}:{i}"
        if not line.strip() or line.lstrip().startswith("//"):
            continue
        if line.startswith("# "):
            cur = Slide(title=line[2:].strip(), src=where)
            slides.append(cur)
            continue
        if cur is None:
            raise SystemExit(f"[{where}] text before the first '# Title' line. Every slide starts with '# '.")
        key, _, val = line.partition(":")
        key, val = key.strip().lower(), val.strip()
        if line.lstrip().startswith("- "):
            cur.bullets.append(line.lstrip()[2:].strip())
        elif key == "layout":
            cur.layout = val
        elif key == "chart":
            cur.chart = val
        elif key == "image":
            cur.image = val
        elif key == "table":
            cur.table = val
        elif key == "notes":
            cur.notes.append(val)
        else:
            raise SystemExit(f"[{where}] I do not understand this line:\n    {line}\n"
                             "Allowed: '# Title', 'layout:', 'chart:', 'image:', 'table:', '- bullet', 'notes:'")
    return slides


def load_all() -> list[Slide]:
    files = sorted(p for p in SLIDES_DIR.glob("*.md") if p.name.lower() != "howto.md")
    if not files:
        raise SystemExit(f"No .md files in {SLIDES_DIR}")
    out = []
    for f in files:
        out.extend(parse_file(f))
    return out


# ---------------------------------------------------------------------------
# 2. Validate - say what is wrong in one sentence, with file:line
# ---------------------------------------------------------------------------
def validate(slides: list[Slide]) -> list[str]:
    problems, warnings = [], []
    for s in slides:
        if s.layout not in (None, "title", "section", "chart", "text", "table"):
            problems.append(f"[{s.src}] unknown layout '{s.layout}'")
        if s.chart and not (FIG_DIR / s.chart).exists():
            problems.append(f"[{s.src}] chart '{s.chart}' not found in figures/. "
                            "Run `python visualize_data.py` or check the file name.")
        if s.image and not (ASSET_DIR / s.image).exists():
            problems.append(f"[{s.src}] image '{s.image}' not found in assets/")
        if s.table and s.table not in ("cleaning", "contributions", "ai"):
            problems.append(f"[{s.src}] table must be cleaning, contributions or ai (got '{s.table}')")
        if len(s.title) > MAX_TITLE_CHARS:
            warnings.append(f"[{s.src}] title is {len(s.title)} chars; keep it under {MAX_TITLE_CHARS} so it fits on one or two lines")
        if len(s.bullets) > MAX_BULLETS:
            warnings.append(f"[{s.src}] {len(s.bullets)} bullets; more than {MAX_BULLETS} will not fit")
        if s.layout in (None, "chart", "text") and not s.bullets and not s.chart and not s.table:
            warnings.append(f"[{s.src}] empty slide - it will show as TODO")
        if s.layout == "chart" and not s.chart:
            problems.append(f"[{s.src}] layout: chart needs a 'chart:' line")
        if re.search(r"\bcauses?\b|\bcaused\b", s.title, re.I):
            warnings.append(f"[{s.src}] the title says 'causes' - the lecture says write 'goes together' unless you can prove it")
    # the two markdown files that become slides must still parse as tables
    for fn, name in ((table_contributions, "CONTRIBUTIONS.md"), (table_ai, "AI_USAGE.md")):
        try:
            fn()
        except SystemExit as e:
            problems.append(f"[{name}] {e} - did a '|' get deleted?")
    for sec in ("## Huang Yi", "## Kosuke Matsuzaki", "## Jiajun Li"):
        txt = (ROOT / "AI_USAGE.md").read_text(encoding="utf-8")
        block = txt.split(sec, 1)[1].split("\n## ", 1)[0] if sec in txt else ""
        if any(line.rstrip().endswith(":**") for line in block.splitlines()):
            warnings.append(f"[AI_USAGE.md] section '{sec[3:]}' still has empty lines - fill all five before the deadline")
    for w in warnings:
        print("WARNING", w)
    return problems


# ---------------------------------------------------------------------------
# 3. Auto tables (single source of truth)
# ---------------------------------------------------------------------------
def table_cleaning() -> list[list[str]]:
    sys.path.insert(0, str(ROOT))
    from clean_data import load_clean
    _, log = load_clean()
    rows = [["Step", "Why", "Rows before -> after"]]
    for _, r in log.iterrows():
        rows.append([r["step"], r["why"], f"{r['rows_before']:,} -> {r['rows_after']:,}"])
    return rows


def _markdown_table(path: Path, must_have: str) -> list[list[str]]:
    """Return the first markdown table in `path` whose header contains `must_have`."""
    lines = path.read_text(encoding="utf-8").splitlines()
    rows, grabbing = [], False
    for ln in lines:
        if ln.strip().startswith("|"):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if not grabbing:
                if must_have.lower() in ln.lower():
                    grabbing = True
                    rows.append(cells)
                continue
            if set("".join(cells)) <= set("-: "):
                continue                          # the |---|---| line
            rows.append(cells)
        elif grabbing:
            break
    if not rows:
        raise SystemExit(f"Could not find a table with '{must_have}' in {path.name}")
    return rows


def table_contributions() -> list[list[str]]:
    rows = _markdown_table(ROOT / "CONTRIBUTIONS.md", "Member")
    rows = [[re.sub(r"\*\*(.*?)\*\*", r"\1", c) for c in r] for r in rows]
    nums = [int(re.sub(r"\D", "", r[-1]) or 0) for r in rows[1:] if "total" not in r[0].lower()]
    if sum(nums) != 100:
        print(f"WARNING CONTRIBUTIONS.md percentages add up to {sum(nums)}, not 100")
    return rows


def table_ai() -> list[list[str]]:
    rows = _markdown_table(ROOT / "AI_USAGE.md", "Tools")
    rows = [[re.sub(r"\*\*(.*?)\*\*", r"\1", c) for c in r] for r in rows]
    return [["", "How we used AI"]] + [r for r in rows if any(r)]


# ---------------------------------------------------------------------------
# 4. Render
# ---------------------------------------------------------------------------
def _text(frame, text, size, color=None, bold=False, align=None):
    p = frame.paragraphs[0] if not frame.paragraphs[0].text and len(frame.paragraphs) == 1 else frame.add_paragraph()
    p.text = text
    p.font.size = Pt(size)
    p.font.name = THEME["font"]
    p.font.bold = bold
    p.font.color.rgb = color or THEME["ink"]
    if align:
        p.alignment = align
    return p


def add_title(slide, title, top=MARGIN, size=None, color=None):
    box = slide.shapes.add_textbox(MARGIN, top, SLIDE_W - 2 * MARGIN - Inches(1.0), Inches(1.2))
    tf = box.text_frame
    tf.word_wrap = True
    _text(tf, title, size or THEME["title_size"], color or THEME["ink"], bold=True)
    return box


def add_bullets(slide, bullets, left, top, width, height, size=None):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    for b in bullets:
        label, _, rest = b.partition(":")
        p = _text(tf, "", size or THEME["body_size"])
        if rest and label.strip().lower() in LABELS:   # "Finding: ..." -> bold label
            r1 = p.add_run(); r1.text = label + ":"; r1.font.bold = True
            r1.font.color.rgb = THEME["accent"]; r1.font.size = Pt(size or THEME["body_size"]); r1.font.name = THEME["font"]
            r2 = p.add_run(); r2.text = rest; r2.font.size = Pt(size or THEME["body_size"]); r2.font.name = THEME["font"]
        else:
            p.text = "• " + b
        p.space_after = Pt(THEME["para_space_pt"])
        p.line_spacing = THEME["line_spacing"]
    return box


def add_picture_fit(slide, path: Path, left, top, max_w, max_h):
    pic = slide.shapes.add_picture(str(path), left, top)
    ratio = min(max_w / pic.width, max_h / pic.height)
    pic.width, pic.height = int(pic.width * ratio), int(pic.height * ratio)
    pic.left = int(left + (max_w - pic.width) / 2)
    return pic


def add_table(slide, rows, left, top, width, height, size=None):
    size = size or THEME["small_size"]
    shape = slide.shapes.add_table(len(rows), len(rows[0]), left, top, width, height)
    tbl = shape.table
    # column widths: last col narrow if it looks numeric
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            cell = tbl.cell(r, c)
            cell.text = re.sub(r"[`*]", "", str(val))
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(size); p.font.name = THEME["font"]
                p.font.bold = (r == 0)
                p.font.color.rgb = THEME["ink"]
            cell.fill.solid()
            cell.fill.fore_color.rgb = THEME["band"] if r == 0 else THEME["bg"]
    return shape


def _shape(slide, kind, left, top, w, h, color, rot=0):
    """kind: 1 = rectangle, 9 = oval, 5 = rounded rectangle, 7 = triangle (MSO_SHAPE ids)."""
    sh = slide.shapes.add_shape(kind, left, top, w, h)
    sh.fill.solid(); sh.fill.fore_color.rgb = color; sh.line.fill.background()
    sh.rotation = rot
    sh.shadow.inherit = False
    return sh


def add_decor(slide, variant=0):
    """Two small accents on the edges; the middle of the slide stays white."""
    if not THEME["decor"]:
        return
    A, B, G = THEME["accent"], THEME["accent2"], THEME["band"]
    # top-left: three stacked bars (like the chart's bars)
    _shape(slide, 1, 0, 0, Inches(0.12), Inches(1.6), A)
    _shape(slide, 1, Inches(0.2), 0, Inches(0.12), Inches(1.0), B)
    _shape(slide, 1, Inches(0.4), 0, Inches(0.12), Inches(0.55), G)
    # bottom-right: two circles
    _shape(slide, 9, SLIDE_W - Inches(1.05), SLIDE_H - Inches(1.05), Inches(0.55), Inches(0.55), G)
    _shape(slide, 9, SLIDE_W - Inches(0.7), SLIDE_H - Inches(0.7), Inches(0.3), Inches(0.3), A)


def add_footer(slide, n, total, color=None):
    box = slide.shapes.add_textbox(MARGIN, SLIDE_H - Inches(0.45), SLIDE_W - 2 * MARGIN - Inches(1.2), Inches(0.3))
    _text(box.text_frame, f"Team 2 · The Earthquake God's Daily Routine · {n}/{total}",
          THEME["small_size"] - 2, color or THEME["muted"], align=PP_ALIGN.RIGHT)


def set_notes(slide, notes):
    if notes:
        slide.notes_slide.notes_text_frame.text = "\n".join(notes)


def render(slides: list[Slide]) -> Presentation:
    prs = Presentation()
    prs.slide_width, prs.slide_height = SLIDE_W, SLIDE_H
    blank = prs.slide_layouts[6]
    total = len(slides)

    for n, s in enumerate(slides, 1):
        sl = prs.slides.add_slide(blank)
        layout = s.layout or ("table" if s.table else "chart" if s.chart else "text")

        if layout == "title":
            add_decor(sl)
            band = sl.shapes.add_shape(1, 0, 0, SLIDE_W, Inches(0.35))
            band.fill.solid(); band.fill.fore_color.rgb = THEME["accent"]; band.line.fill.background()
            add_title(sl, s.title, top=Inches(2.4), size=40, color=THEME["ink"])
            if s.bullets:
                add_bullets(sl, s.bullets, MARGIN, Inches(3.9), SLIDE_W - 2 * MARGIN, Inches(2.5), size=20)
            if s.image:
                add_picture_fit(sl, ASSET_DIR / s.image, SLIDE_W - Inches(3.6), Inches(1.2), Inches(3), Inches(3))

        elif layout == "section":
            bg = sl.shapes.add_shape(1, 0, 0, SLIDE_W, SLIDE_H)
            bg.fill.solid(); bg.fill.fore_color.rgb = THEME["accent2"]; bg.line.fill.background()
            add_title(sl, s.title, top=Inches(2.6), size=THEME["section_title_size"], color=THEME["bg"])
            if s.bullets:
                add_bullets(sl, s.bullets, MARGIN, Inches(4.1), SLIDE_W - 2 * MARGIN, Inches(2.2),
                            size=THEME["section_sub_size"])
                for p in sl.shapes[-1].text_frame.paragraphs:
                    for r in p.runs: r.font.color.rgb = THEME["bg"]
            if s.image:
                add_picture_fit(sl, ASSET_DIR / s.image, SLIDE_W - Inches(3.4), Inches(0.8), Inches(2.6), Inches(2.6))

        elif layout == "chart":
            add_decor(sl)
            add_title(sl, s.title)
            img_w = Inches(7.6) if s.bullets else SLIDE_W - 2 * MARGIN
            add_picture_fit(sl, FIG_DIR / s.chart, MARGIN, Inches(1.7), img_w, Inches(5.0))
            if s.bullets:
                add_bullets(sl, s.bullets, MARGIN + img_w + Inches(0.3), Inches(1.9),
                            SLIDE_W - 2 * MARGIN - img_w - Inches(0.3), Inches(5.0), size=17)

        elif layout == "table":
            add_decor(sl)
            add_title(sl, s.title)
            rows = {"cleaning": table_cleaning, "contributions": table_contributions, "ai": table_ai}[s.table]()
            row_h = Inches(0.62) if s.table == "cleaning" else Inches(0.75)
            add_table(sl, rows, MARGIN, Inches(1.5), SLIDE_W - 2 * MARGIN, row_h * len(rows))
            if s.bullets:
                add_bullets(sl, s.bullets, MARGIN, Inches(1.7) + row_h * len(rows),
                            SLIDE_W - 2 * MARGIN, Inches(1.2), size=14)

        else:  # text
            add_decor(sl)
            add_title(sl, s.title)
            bullets = s.bullets or ["TODO - this slide has no content yet (" + s.src + ")"]
            width = SLIDE_W - 2 * MARGIN - (Inches(3.4) if s.image else 0)
            add_bullets(sl, bullets, MARGIN, Inches(1.9), width, Inches(5), size=20)
            if s.image:
                add_picture_fit(sl, ASSET_DIR / s.image, SLIDE_W - MARGIN - Inches(3), Inches(2), Inches(3), Inches(3))

        add_footer(sl, n, total, color=THEME["bg"] if layout == "section" else None)
        set_notes(sl, s.notes)
    return prs


# ---------------------------------------------------------------------------
# 5. Main
# ---------------------------------------------------------------------------
def main(argv):
    slides = load_all()
    problems = validate(slides)
    if problems:
        print("\n".join("ERROR " + p for p in problems))
        raise SystemExit(f"\n{len(problems)} problem(s). Fix them and run again.")
    print(f"OK  {len(slides)} slides")
    if "--check" in argv:
        return
    prs = render(slides)
    prs.save(OUT_PPTX)
    print("wrote", OUT_PPTX.name)
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if soffice:
        subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(ROOT), str(OUT_PPTX)],
                       check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
        if OUT_PDF.exists():
            print("wrote", OUT_PDF.name)
    else:
        print("LibreOffice not found: open slides.pptx in PowerPoint and 'Save as PDF' -> slides.pdf")


if __name__ == "__main__":
    main(sys.argv[1:])
