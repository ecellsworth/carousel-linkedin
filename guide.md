<!-- footer: carousel-tools -->
<!-- theme: midnight -->

kicker: MARKDOWN → PDF + IMAGES
# Build LinkedIn carousels from a text file

A creative kit — one script, one Markdown file, one stylesheet — that turns plain text into polished, on-brand slides. No design software.

---

kicker: The kit
# Three files, four steps

- **The script** — runs the build and sets options.
- **The Markdown** — your slide content, in plain .md.
- **The CSS** — colors, fonts, and layout, like a webpage.

1. Adjust the script's options
2. Create the content
3. Style it with CSS
4. Run it — get a PDF + images

---

kicker: Step 1 — The script
# Set your output options

Flags control the build — size, theme, density, and where files land:

```
python3 generate_carousel.py slides.md \
  --theme ocean \
  --css carousel.css \
  --out posts/launch \
  --scale 2          # 2 = crisp 2160px PNGs
```

---

kicker: Step 2 — The Markdown
# Create the Content

Standard Markdown. A line with only --- starts a new slide:

```
# A bold title
kicker: SECTION LABEL

- a bullet point
- **bold lead** — and detail

![chart](images/chart.png)
`inline code`, tables, and ```fences``` too
```

---

kicker: Step 3 — The CSS
# Style it like a webpage

Apply classes per slide or per element — themes are just CSS variables:

```
<!-- class: cover center -->     (whole slide)

# Big title {: .gradient-text }  (one element)

.theme-brand { --accent:#FFB400; --bg:#101820; }
```

---

kicker: Step 4 — Run it
# One command, two formats

Out comes a multi-page PDF and one PNG per slide:

```
python3 generate_carousel.py slides.md --theme ocean
```

![terminal](examples/assets/terminal.png)

---

kicker: Feature — Images
# Import and customize images

Reference any local image; it scales to the slide and keeps its aspect ratio:

```
![diagram](images/architecture.png)
<img src="logo.png" width="420">
```

<img src="examples/guide/logo.png" width="300">

---

kicker: Feature — Layouts
# Compose unique slides

Mix ready-made classes — or write your own CSS — for custom looks:

```
<!-- class: cover -->        oversized hero title
<!-- class: section -->      full-bleed divider
<!-- class: quote -->        large pull-quote
<div class="cols"> ... </div>  two columns
<span class="pill">NEW</span>  badge
```

---

kicker: Feature — Themes
# Restyle everything instantly

Same content, seven built-in themes — swap with one flag, or add your own:

![themes](examples/all-themes-contact-sheet.png)

---

kicker: The workflow

<img src="examples/assets/workflow.png" width="620">

One text file in. A swipeable PDF and shareable images out.
