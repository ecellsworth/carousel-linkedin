# carousel-tools

Turn a plain **Markdown file** into a finished **social-media carousel** — a
multi-page PDF (the swipeable "document" post) plus one PNG image per slide.
You write the words; the script does the design.

A **claude carousel.skills** archive file has also been included which you can use for any AI agent online or offline. 

![Carousel preview — slides cycling](examples/carousel-preview.gif)

*Animated preview of the example deck. Full quality:*
*[examples/guide/guide-midnight.pdf](examples/guide/guide-midnight.pdf)*

---

## Two Options to Generate Your Carousel

Both scripts do the *same job* (Markdown → carousel). They differ only in **how they draw the slides** and **how much setup is required**. 

**generate_carousel.py** (style it like a web page)
This script uses the Markdown (.md) + CSS (carousel.css). It turns your .md into an HTML page, applies the CSS, and a headless browser renders it to the PDF + PNGs. The CSS file is where the styling lives, so you get full web-style control but it needs the browser installed.

**md2carousel.py** (use preset themes)
This script uses the Markdown (.md) + Python only. ReportLab draws the slides directly from your .md file and there's no CSS involved. Styling comes from the built-in themes/config inside the script. 

| | **md2carousel.py** | **generate_carousel.py** |
|---|---|---|
| Best for | Most people — quick, reliable | Designers who want full control |
| How it draws | Pure Python (ReportLab) | Real web page rendered by a browser |
| Styling | 7 built-in color themes | Full **CSS** (`carousel.css`) — fonts, gradients, layout classes |
| Setup needed | Just `pip install reportlab` | `pip install …` **+ download a browser** |
| Works offline | ✅ Yes, always | ⚠️ Needs a one‑time browser download |
| Output | PDF (PNGs via one extra command) | PDF **and** PNGs automatically |



---

## Before you start (one‑time setup)

1. **Check you have Python 3:**
   ```bash
   python3 --version
   ```
   If that prints a version (3.9+), you're good. If not, install Python from
   https://www.python.org/downloads/ .

2. **Open a terminal in this folder:**
   ```bash
   cd path/to/carousel-tools
   ```

You'll install the rest below, depending on which script you use.

---

## Option A — md2carousel.py (preset themes)

### 1. Install the one dependency
```bash
pip install reportlab pillow
```
(`reportlab` makes the PDF; `pillow` is only needed if your slides include images.)

### 2. Write your slides
Create a file called `slides.md` (or edit the included `slides-sample.md`). See
**Writing your slides** below for the syntax.

### 3. Build the PDF
```bash
python3 md2carousel.py slides.md --theme midnight
```
This creates **`slides-carousel.pdf`**. Swap `--theme` for any of:
`midnight` (default), `ocean`, `grape`, `sunset`, `forest`, `light`, `mono`.

### 4. (Optional) Also export PNG images
LinkedIn can use the PDF directly, but if you want individual images:
```bash
pdftoppm -png -r 144 slides-carousel.pdf slide
```
This makes `slide-01.png`, `slide-02.png`, … (Needs **poppler**: install with
`brew install poppler` on macOS, or `sudo apt install poppler-utils` on Linux.)

That's it. Done.

---

## Option B — generate_carousel.py (full CSS control)

Use this only if you want to design the slides with CSS.

### 1. Install dependencies + the browser
```bash
pip install markdown playwright pillow reportlab
python3 -m playwright install chromium
```
The second line downloads a small headless Chrome that does the rendering
(one time, needs internet).

### 2. Write your slides
Same `slides.md` as above. You can additionally use CSS classes (see syntax).

### 3. Build
```bash
python3 generate_carousel.py slides.md --css carousel.css --theme ocean --out out/post
```
This produces three things next to your `--out` name:
- `out/post.pdf` — the carousel
- `out/post-01.png`, `out/post-02.png`, … — the slide images
- `out/post.html` — open this in a browser to preview before posting

### 4. Restyle it
Open **`carousel.css`** and edit the color variables, fonts, or theme blocks.
Anything CSS can do works here (gradients, web fonts, multi‑column, etc.).

---

## Writing your slides (same for both scripts)

Put everything in one `.md` file. Each line below is the full syntax:

```
---                      A line that is ONLY "---" starts a NEW slide.
# Title                  The big slide title.
kicker: SMALL LABEL      A small colored label above the title.
Just type a paragraph    Normal text becomes body copy.
- a bullet               A bullet point ("- **Lead** — rest" bolds the lead).
1. a step                A numbered list item.
![alt](image.png)        An image (scales to fit the slide width).
```code block```         Triple‑backticks = a code box (great for commands).
```

Optional settings you can drop anywhere in the file:
```
<!-- theme: ocean -->        Set the default theme (the --theme flag still wins).
<!-- footer: yourhandle -->  Footer text shown on every slide.
<!-- accent: #FF5577 -->     Override just the accent color (md2carousel.py).
```
`generate_carousel.py` also supports `<!-- class: cover -->` on a slide and
`# Title {: .myclass }` on an element, for CSS styling.

**Tip:** keep each slide to one idea and a few short lines — carousels are
skimmed, not read.

---

## Themes & colors

- **md2carousel.py:** choose with `--theme NAME`. Seven are built in
  (midnight, ocean, grape, sunset, forest, light, mono). To tweak colors, edit
  the `THEMES` dictionary near the top of `md2carousel.py`.
- **generate_carousel.py:** edit `carousel.css` — each `.theme-…` block is just
  CSS variables. Copy one, rename it, change the colors, then use `--theme yourname`.

A side‑by‑side of all themes is in `examples/guide/guide-all-themes-contact-sheet.png`.

![All themes](examples/guide-all-themes-contact-sheet.png)

---

## Posting to LinkedIn

1. Start a post → click the **document** icon (or "Add a document").
2. Upload the **PDF** → give it a title → post. It becomes a swipeable carousel.
3. Prefer images? Post the **PNG** slides as a normal multi‑image carousel instead.

---

## Troubleshooting

- **`command not found: python3`** → install Python (see setup).
- **`No module named reportlab`** → run `pip install reportlab` (or `pip3`).
- **`pdftoppm: command not found`** → install poppler (`brew install poppler`).
- **generate_carousel.py makes only an `.html`, no PDF/PNG** → Playwright/Chromium
  isn't installed; run `pip install playwright` then `python3 -m playwright install chromium`.
- **Text runs off a slide** → put less on that slide, or split it with `---`.

---

## What's in this folder

```
md2carousel.py        Option A — offline generator (recommended)
generate_carousel.py  Option B — CSS/browser generator
carousel.css          stylesheet used by Option B
slides-sample.md      example deck for Option A
slides-demo.md        example deck for Option B
guide.md              a longer worked example (the kit, explained)
examples/             ready-made sample PDFs, PNGs, and theme previews
carousel.skill	      a skill file for your AI Agent to use
```

## Credits
Icons and slide art are original (drawn in code / styled via the included CSS) —
no third‑party icon set. Engines: ReportLab, Playwright, Python‑Markdown,
Pillow. MIT licensed.
