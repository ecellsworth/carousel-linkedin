# Carousel generators

Two ways to turn a Markdown file into a LinkedIn/Instagram carousel. Pick based
on how much styling control you want.

| | `generate_carousel.py` (CSS) | `md2carousel.py` (pure Python) |
|---|---|---|
| Styling | **Full CSS** — classes, flexbox/grid, gradients, web fonts | Config block + 7 built-in themes |
| Output | **PDF + PNG images** | PDF only |
| Dependencies | `markdown`, `playwright` (+ Chromium), `pillow`, `reportlab` | `reportlab` only |
| Internet to generate | Once, to install Chromium | None — fully offline |
| Best for | Custom-designed, branded posts | Fast, no-fuss decks |

---

## 1) generate_carousel.py — style with CSS, export PDF + PNGs

Real browser rendering, so any CSS works. You edit **carousel.css** and apply
classes from your Markdown.

### Install (one time)

```
pip install markdown playwright pillow reportlab
python3 -m playwright install chromium
```

### Run

```
python3 generate_carousel.py slides.md
python3 generate_carousel.py slides.md --css carousel.css --theme light --out out/post --scale 2
```

Outputs (prefix from `--out`, default `carousel`):

- `carousel.html` — preview it in any browser
- `carousel.pdf` — multi-page carousel (upload as a LinkedIn “document” post)
- `carousel-01.png`, `carousel-02.png`, … — one image per slide (image carousel)

Flags: `--css <file>`, `--theme <name>`, `--out <prefix>`, `--scale <1|2>`
(2 = crisp 2160 px PNGs).

### Markdown → slides

- `---` on its own line starts a new slide.
- `# Heading`, paragraphs, `- bullets`, **bold**, `code`, tables, and
  ` ```code fences``` ` all work.
- `kicker: LABEL` → a styled accent label.
- `![alt](img.png)` → image (CSS controls size; local or remote).
- `<!-- class: cover center -->` at the top of a slide adds CSS classes to that
  slide. `<!-- theme: ocean -->` sets the default theme; `<!-- footer: text -->`
  sets a footer.
- Add a class to any element with attr_list: `# Title {: .big }`.

### Styling

Open **carousel.css**. Change slide size (`--w`, `--h`), padding, fonts, and the
theme color variables. Add a theme by copying a `.theme-…` block. Ready-made
slide classes include `cover`, `section`, `center`, `quote`, `gradient`, `tight`,
`lead`, plus a `pill` badge and a `cols` two-column layout. Everything is
commented.

---

## 2) md2carousel.py — no browser, fully offline

Pure Python (reportlab). Themes and sizes live in a clearly-marked CONFIG block.

```
pip install reportlab
python3 md2carousel.py slides.md --theme midnight
```

Themes: midnight · ocean · grape · sunset · forest · light · mono.
Supports titles, `kicker:`, paragraphs, bullets (`- **Lead** — rest`), code
fences, and images (`![alt](path)`).
