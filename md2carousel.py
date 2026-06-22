#!/usr/bin/env python3
"""
md2carousel.py — turn a Markdown file into a styled square PDF carousel
(LinkedIn / Instagram friendly). One slide per page.

USAGE
    python3 md2carousel.py slides.md [output.pdf] [--theme NAME]

THEMES (--theme NAME, or <!-- theme: NAME --> inside the file)
    midnight (default) · ocean · grape · sunset · forest · light · mono

REQUIREMENTS
    pip install reportlab

MARKDOWN SYNTAX
    ---                     a line that is only "---" starts a NEW slide
    # Title                 slide title (one per slide; auto-sized to fit)
    kicker: SMALL LABEL     optional accent label shown above the title
    plain text              a paragraph (muted body text)
    - bullet                a bullet; use "- **Lead** — rest" to bold the lead
    ![alt](images/x.png)    an image (local path, relative to this .md file);
                            scales to fit the slide width, keeps aspect ratio
    <img src="x.png" width="500">   same, but with an explicit width in points
    ```                     fenced code block. Lines starting with # render as
    your command            muted comments; everything else as the "code" color.
    ```
    <!-- footer: text -->     optional, sets the footer shown on every slide
    <!-- theme: ocean -->     optional, picks a theme (CLI --theme wins)
    <!-- accent: #FF5577 -->  optional, overrides just the accent color

    Tip: put a short paragraph right above a code block and it reads as the
    description for that command.

------------------------------------------------------------------------------
 WHERE TO CUSTOMIZE
   • Page size / shape ....... see PAGE_W, PAGE_H, MARGIN below
   • Fonts ................... see FONT, FONT_BOLD, FONT_MONO
   • Text sizes ............. see the "FONT SIZES" block
   • Spacing / padding ...... see the "SPACING" block
   • Colors / new themes .... see the THEMES dict
------------------------------------------------------------------------------
"""
import sys, re, os
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader   # for drawing images

# ============================================================================
#  CONFIG  —  EDIT ANYTHING IN THIS SECTION TO CHANGE THE LOOK
# ============================================================================

# ---- PAGE SIZE & SHAPE (points; 1 pt = 1/72 in) --------------------------
# Square (1080 x 1080) is ideal for LinkedIn/Instagram carousels.
# For a portrait post that fills more of the mobile feed, try 1080 x 1350.
PAGE_W = 1080            # page width
PAGE_H = 1080            # page height  (e.g. set to 1350 for a 4:5 portrait)
MARGIN = 84             # outer margin on all sides (raise for more whitespace)

# ---- FONTS (built-in PDF fonts — render everywhere, no install needed) ----
# Options: Helvetica / Helvetica-Bold, Times-Roman, Courier (mono).
FONT      = "Helvetica"       # body + kicker
FONT_BOLD = "Helvetica-Bold"  # titles + bold leads
FONT_MONO = "Courier"         # code blocks + page numbers

# ---- FONT SIZES (points) --------------------------------------------------
TITLE_SIZES  = [76, 68, 60, 54, 48, 42]  # picks the LARGEST that fits in <=2 lines
MAX_TITLE_LINES = 2          # allow the title to wrap to at most this many lines
KICKER_SIZE  = 24            # small accent label above the title
BODY_SIZE    = 32            # paragraph text
BULLET_SIZE  = 30            # bullet text
CODE_SIZES   = [28, 26, 24, 22, 20, 18]  # picks the LARGEST code size that fits
FOOTER_SIZE  = 22            # footer line (bottom-left)
PAGENUM_SIZE = 22            # "03 / 11" page counter (bottom-right)

# ---- SPACING & SHAPES (points) -------------------------------------------
LINE_GAP      = 12     # vertical gap between wrapped lines of body/bullets
TITLE_GAP     = 18     # gap below the whole title block
PARA_TO_CODE  = 14     # how much to TIGHTEN a paragraph that sits above a code block
CODE_PAD      = 24     # inner top/bottom padding inside a code block
CODE_LINE_GAP = 14     # extra space between lines inside a code block
CODE_RADIUS   = 14     # corner roundness of code blocks
IMAGE_GAP     = 30     # vertical gap below an image
ACCENT_BAR_W  = 70     # width of the little accent bar in the top-left
ACCENT_BAR_H  = 8      # height of that accent bar
CONTENT_TOP          = 170  # distance from top to first content when there is NO kicker
CONTENT_TOP_KICKER   = 230  # distance from top to first content when there IS a kicker
BULLET_CHAR   = "›"   # the bullet marker (try "•", "—", "▸", etc.)

# ---- COLOR THEMES  (add your own by copying a block) ----------------------
# Keys: bg = background, card = code-block fill, text = titles,
#       muted = body text, accent = bars/kicker, code = command text.
THEMES = {
    "midnight": {"bg": "#0D1117", "card": "#161B22", "text": "#E6EDF3", "muted": "#8B949E", "accent": "#2DD4BF", "code": "#7EE787"},  # dark + teal (default)
    "ocean":    {"bg": "#0B1220", "card": "#13203A", "text": "#E8EEF7", "muted": "#8DA0BC", "accent": "#58A6FF", "code": "#7EE787"},  # dark + blue
    "grape":    {"bg": "#140F1F", "card": "#211833", "text": "#EEE8F5", "muted": "#9C8FB3", "accent": "#B388FF", "code": "#7EE787"},  # dark + purple
    "sunset":   {"bg": "#1A1110", "card": "#2A1C18", "text": "#F6ECE6", "muted": "#B89C90", "accent": "#FF8A5B", "code": "#FFD479"},  # dark + amber
    "forest":   {"bg": "#0C1512", "card": "#142420", "text": "#E6F1EC", "muted": "#8AA89C", "accent": "#3DD68C", "code": "#9EE6C2"},  # dark + green
    "light":    {"bg": "#FFFFFF", "card": "#F1F4F8", "text": "#10151C", "muted": "#5A6677", "accent": "#0E9F8E", "code": "#1A7F37"},  # light + teal
    "mono":     {"bg": "#0A0A0A", "card": "#171717", "text": "#FAFAFA", "muted": "#9A9A9A", "accent": "#FFFFFF", "code": "#C9D1D9"},  # minimal black & white
}
DEFAULT_THEME = "midnight"   # used when none is specified

# ============================================================================
#  END CONFIG  —  you normally don't need to edit below this line
# ============================================================================

W, H = PAGE_W, PAGE_H  # internal aliases

# ---- parse command-line args: positional src/out + optional --theme NAME ----
theme_name, pos, args, i = None, [], sys.argv[1:], 0
while i < len(args):
    a = args[i]
    if a in ("--theme", "-t") and i + 1 < len(args):
        theme_name = args[i + 1].lower(); i += 2; continue
    if a.startswith("--theme="):
        theme_name = a.split("=", 1)[1].lower(); i += 1; continue
    pos.append(a); i += 1
src = pos[0] if pos else "slides.md"
out = pos[1] if len(pos) > 1 else src.rsplit(".", 1)[0] + "-carousel.pdf"
text = open(src, encoding="utf-8").read()
BASE_DIR = os.path.dirname(os.path.abspath(src))   # image paths resolve relative to the .md

# ---- read optional config comments from the markdown (theme / accent / footer)
m = re.search(r"<!--\s*theme:\s*([a-zA-Z]+)\s*-->", text)
if m and not theme_name:               # CLI --theme always wins over the file
    theme_name = m.group(1).lower()
th = THEMES.get(theme_name or DEFAULT_THEME, THEMES[DEFAULT_THEME])
BG    = HexColor(th["bg"]);   CARD  = HexColor(th["card"]); TEXT = HexColor(th["text"])
MUTED = HexColor(th["muted"]); ACCENT = HexColor(th["accent"]); CODE = HexColor(th["code"])

m = re.search(r"<!--\s*accent:\s*(#[0-9a-fA-F]{6})\s*-->", text)
if m: ACCENT = HexColor(m.group(1))    # per-file accent override
m = re.search(r"<!--\s*footer:\s*(.+?)\s*-->", text)
FOOTER = m.group(1) if m else ""
# strip ONLY the config comments (theme/accent/footer) — leave any other
# <!-- ... --> intact so examples shown inside code blocks still display
text = re.sub(r"<!--\s*(?:theme|accent|footer)\s*:.*?-->", "", text, flags=re.S)

c = canvas.Canvas(out, pagesize=(W, H))

def sw(t, f, s):
    """Width of string t in font f at size s (points)."""
    return c.stringWidth(t, f, s)

def wrap(t, f, s, mw):
    """Word-wrap t to width mw; hard-breaks tokens that are themselves too wide."""
    out_, cur = [], ""
    for w in t.split():
        cand = (cur + " " + w).strip()
        if sw(cand, f, s) <= mw:
            cur = cand
        else:
            if cur: out_.append(cur)
            while sw(w, f, s) > mw and len(w) > 1:      # break a very long single token
                k = len(w)
                while k > 1 and sw(w[:k], f, s) > mw: k -= 1
                out_.append(w[:k]); w = w[k:]
            cur = w
    if cur: out_.append(cur)
    return out_

# ---- split the markdown into slides on lines that are exactly "---" ----------
slides, cur = [], []
for line in text.splitlines():
    if line.strip() == "---":
        slides.append(cur); cur = []
    else:
        cur.append(line)
slides.append(cur)
slides = [s for s in slides if any(x.strip() for x in s)]
TOTAL = len(slides)

def parse_image(s):
    """Recognize a Markdown image  ![alt](path)  or an <img src=... width=.. height=..>
    on its own line. Returns {path,w,h} or None."""
    m = re.match(r'!\[[^\]]*\]\(\s*([^)\s]+)[^)]*\)\s*$', s)
    if m:
        return {"path": m.group(1), "w": None, "h": None}
    if re.match(r'<img\b', s, re.I):
        sm = re.search(r'src=["\']([^"\']+)["\']', s, re.I)
        if sm:
            wm = re.search(r'width=["\']?(\d+)', s, re.I)
            hm = re.search(r'height=["\']?(\d+)', s, re.I)
            return {"path": sm.group(1),
                    "w": int(wm.group(1)) if wm else None,
                    "h": int(hm.group(1)) if hm else None}
    return None

def parse(lines):
    """Turn one slide's lines into (title, kicker, blocks). Blocks are
    ('p', text) paragraphs, ('b', text) bullets, ('img', spec), or ('code', [lines])."""
    title, kicker, blocks, para = None, None, [], []
    def flush():
        nonlocal para
        if para:
            blocks.append(("p", " ".join(para).strip())); para = []
    i, n = 0, len(lines)
    while i < n:
        s = lines[i].strip()
        if s.startswith("```"):                         # fenced code block
            flush(); code = []; i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code.append(lines[i]); i += 1
            blocks.append(("code", code)); i += 1; continue
        if s.startswith("# "):                          # title
            flush(); title = s[2:].strip(); i += 1; continue
        if s.lower().startswith("kicker:"):             # accent label
            flush(); kicker = s.split(":", 1)[1].strip(); i += 1; continue
        pim = parse_image(s)                            # image on its own line
        if pim:
            flush(); blocks.append(("img", pim)); i += 1; continue
        if s.startswith("- ") or s.startswith("* "):    # bullet
            flush(); blocks.append(("b", s[2:].strip())); i += 1; continue
        mo = re.match(r"(\d+)\.\s+(.*)", s)              # numbered list "1. ..."
        if mo:
            flush(); blocks.append(("ol", (mo.group(1) + ".", mo.group(2)))); i += 1; continue
        if s == "":
            flush(); i += 1; continue
        para.append(s); i += 1
    flush()
    return title, kicker, blocks

def draw_bg(page, kicker):
    """Background, accent bar, footer, page number, and optional kicker."""
    c.setFillColor(BG); c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(ACCENT); c.rect(MARGIN, H - 70, ACCENT_BAR_W, ACCENT_BAR_H, fill=1, stroke=0)
    c.setFillColor(MUTED); c.setFont(FONT_MONO, PAGENUM_SIZE)
    c.drawRightString(W - MARGIN, 52, f"{page:02d} / {TOTAL:02d}")
    if FOOTER:
        c.setFillColor(MUTED); c.setFont(FONT, FOOTER_SIZE); c.drawString(MARGIN, 52, FOOTER)
    if kicker:
        c.setFillColor(ACCENT); c.setFont(FONT_BOLD, KICKER_SIZE)
        c.drawString(MARGIN, H - 150, kicker.upper())

def draw_title(t, y):
    size = TITLE_SIZES[-1]
    for s in TITLE_SIZES:                               # largest size that fits in MAX_TITLE_LINES
        if len(wrap(t, FONT_BOLD, s, W - 2 * MARGIN)) <= MAX_TITLE_LINES:
            size = s; break
    c.setFillColor(TEXT); c.setFont(FONT_BOLD, size)
    for ln in wrap(t, FONT_BOLD, size, W - 2 * MARGIN):
        c.drawString(MARGIN, y, ln); y -= size + 10
    return y - TITLE_GAP

def draw_para(t, y):
    c.setFillColor(MUTED); c.setFont(FONT, BODY_SIZE)
    for ln in wrap(t, FONT, BODY_SIZE, W - 2 * MARGIN):
        c.drawString(MARGIN, y, ln); y -= BODY_SIZE + LINE_GAP
    return y

def draw_bullet(t, y, marker=None):
    size = BULLET_SIZE
    marker = marker if marker is not None else BULLET_CHAR
    c.setFillColor(ACCENT); c.setFont(FONT_BOLD, size); c.drawString(MARGIN, y, marker)
    indent = max(38, sw(marker, FONT_BOLD, size) + 16)
    x = MARGIN + indent; maxw = W - 2 * MARGIN - indent
    parts = re.split(r"\*\*(.+?)\*\*", t)               # split out a leading **bold** lead
    plain = "".join(parts)
    lead = parts[1] if len(parts) > 1 else ""           # bold lead text (if any)
    if lead and t.strip().startswith("**"):
        c.setFillColor(TEXT); c.setFont(FONT_BOLD, size); c.drawString(x, y, lead)
        lw = sw(lead, FONT_BOLD, size)
        rest = plain[len(lead):]
        c.setFillColor(MUTED); c.setFont(FONT, size)
        lines = wrap(rest, FONT, size, maxw - lw)
        if lines:
            c.drawString(x + lw, y, lines[0]); y -= size + LINE_GAP
            for ln in lines[1:]:
                c.drawString(x, y, ln); y -= size + LINE_GAP
        else:
            y -= size + LINE_GAP
    else:
        c.setFillColor(MUTED); c.setFont(FONT, size)
        for ln in wrap(plain, FONT, size, maxw):
            c.drawString(x, y, ln); y -= size + LINE_GAP
    return y - 6

def draw_code(lines, y):
    while lines and not lines[0].strip(): lines = lines[1:]    # trim blank edges
    while lines and not lines[-1].strip(): lines = lines[:-1]
    inner = W - 2 * MARGIN - 70
    size = CODE_SIZES[-1]
    for s in CODE_SIZES:                                # largest code size that fits
        if all(sw(t, FONT_MONO, s) <= inner for t in lines if t.strip()):
            size = s; break
    rows = []                                           # wrap any still-too-long lines
    for t in lines:
        if not t.strip(): rows.append(""); continue
        rows += [t] if sw(t, FONT_MONO, size) <= inner else wrap(t, FONT_MONO, size, inner)
    lh = size + CODE_LINE_GAP
    bh = CODE_PAD * 2 + lh * len(rows) - CODE_LINE_GAP
    by = y - bh
    c.setFillColor(CARD); c.roundRect(MARGIN, by, W - 2 * MARGIN, bh, CODE_RADIUS, fill=1, stroke=0)
    c.setFillColor(ACCENT); c.rect(MARGIN, by, 6, bh, fill=1, stroke=0)  # accent left edge
    ty = y - CODE_PAD - size; c.setFont(FONT_MONO, size)
    for t in rows:
        c.setFillColor(MUTED if t.strip().startswith("#") else CODE)    # # = comment color
        c.drawString(MARGIN + 34, ty, t); ty -= lh
    return by - 40                                      # gap before the next block

def draw_image(spec, y):
    """Draw a local image, scaled to fit the content width (keeps aspect ratio).
    Honors optional width/height (points). Missing files draw a placeholder."""
    path = spec["path"]
    if not os.path.isabs(path):
        path = os.path.join(BASE_DIR, path)
    content_w = W - 2 * MARGIN
    try:
        ir = ImageReader(path); iw, ih = ir.getSize()
    except Exception as e:                              # don't crash the whole build
        bh = 120; by = y - bh
        c.setFillColor(CARD); c.roundRect(MARGIN, by, content_w, bh, CODE_RADIUS, fill=1, stroke=0)
        c.setFillColor(MUTED); c.setFont(FONT, 24)
        c.drawString(MARGIN + 28, by + bh / 2 - 8, f"[missing image: {spec['path']}]")
        sys.stderr.write(f"WARN: could not load image {path}: {e}\n")
        return by - IMAGE_GAP
    # decide target size (default = fill content width; explicit w/h override)
    if spec["w"]:
        tw = min(spec["w"], content_w); th = spec["h"] or tw * ih / iw
    elif spec["h"]:
        th = spec["h"]; tw = min(th * iw / ih, content_w); th = tw * ih / iw
    else:
        tw = content_w; th = tw * ih / iw
    avail = y - 110                                     # don't run into the footer
    if th > avail and avail > 0:
        th = avail; tw = th * iw / ih
    x = MARGIN + (content_w - tw) / 2                   # center horizontally
    by = y - th
    c.drawImage(ir, x, by, tw, th, preserveAspectRatio=True, mask='auto')
    return by - IMAGE_GAP

# ---- render every slide -----------------------------------------------------
for idx, lines in enumerate(slides):
    title, kicker, blocks = parse(lines)
    draw_bg(idx + 1, kicker)
    y = (H - CONTENT_TOP_KICKER) if kicker else (H - CONTENT_TOP)
    if title: y = draw_title(title, y)
    else: y -= 10
    for bi, (kind, val) in enumerate(blocks):
        nxt = blocks[bi + 1][0] if bi + 1 < len(blocks) else None
        prev = blocks[bi - 1][0] if bi > 0 else None
        if kind == "p":
            y = draw_para(val, y)
            if nxt == "code": y += PARA_TO_CODE         # pull a code block up under its description
        elif kind == "b":
            y = draw_bullet(val, y)
        elif kind == "ol":
            if prev == "b": y -= 18                      # space between a bullet list and a numbered list
            y = draw_bullet(val[1], y, marker=val[0])
        elif kind == "img":
            y = draw_image(val, y)
        elif kind == "code":
            y = draw_code(val, y)
    c.showPage()

c.save()
print(f"wrote {out}  ({TOTAL} slides, theme: {theme_name or DEFAULT_THEME})")
