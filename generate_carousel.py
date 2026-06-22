#!/usr/bin/env python3
"""
generate_carousel.py
====================
Turn a Markdown file + a CSS stylesheet into a LinkedIn/Instagram carousel,
exporting BOTH:
  • a multi-page PDF  (one slide per page)
  • individual PNG images  (slide-01.png, slide-02.png, ...)

You style everything in carousel.css using normal CSS classes. The Markdown
just supplies the content and (optionally) which classes each slide/element
should use — so you can produce many different looks from the same content.

--------------------------------------------------------------------------
QUICK START  (run on your machine — needs a headless browser for real CSS)
--------------------------------------------------------------------------
    pip install markdown playwright pillow reportlab
    python3 -m playwright install chromium      # one-time browser download

    python3 generate_carousel.py slides.md
    python3 generate_carousel.py slides.md --css carousel.css --theme light \\
            --out out/post --scale 2

Outputs (next to --out, default "carousel"):
    carousel.html      the rendered HTML (open it in a browser to preview)
    carousel.pdf       the multi-page carousel
    carousel-01.png …  one PNG per slide

--------------------------------------------------------------------------
MARKDOWN SYNTAX
--------------------------------------------------------------------------
    ---                         a line with only "---" starts a NEW slide
    <!-- class: cover dark -->  put at the top of a slide to add CSS classes
                                to THAT slide's <section>
    kicker: SMALL LABEL         becomes <p class="kicker">…</p>
    # Heading {.big}            standard Markdown; the {.class} adds a CSS
                                class to that element (attr_list extension)
    - bullet                    lists, **bold**, `code`, tables all work
    ![alt](img.png)             local or remote image (CSS controls its size)
    ```code fences```           styled by the .slide pre/code CSS

    <!-- theme: ocean -->       optional default <body> theme class (theme-ocean)
                                (the --theme flag overrides it)

Because it renders with a real browser, ANY CSS works: flexbox, grid,
gradients, web fonts (@import in the CSS), shadows, etc.
"""
import sys, os, re, argparse

# ----------------------------- markdown -> html ----------------------------
try:
    import markdown as _md
    def md_to_html(text):
        return _md.markdown(text, extensions=["fenced_code", "tables", "attr_list", "sane_lists"])
except Exception:
    # Minimal fallback if the `markdown` package isn't installed (no {.class} support).
    def md_to_html(text):
        out, in_code = [], False
        for ln in text.splitlines():
            if ln.strip().startswith("```"):
                out.append("</pre>" if in_code else "<pre>"); in_code = not in_code; continue
            if in_code:
                out.append(ln.replace("&", "&amp;").replace("<", "&lt;")); continue
            m = re.match(r"(#{1,6})\s+(.*)", ln)
            if m:
                lvl = len(m.group(1)); out.append(f"<h{lvl}>{m.group(2)}</h{lvl}>")
            elif ln.strip().startswith(("- ", "* ")):
                out.append(f"<ul><li>{ln.strip()[2:]}</li></ul>")
            elif ln.strip():
                out.append(f"<p>{ln}</p>")
        return "\n".join(out)

# ------------------------------ build the HTML -----------------------------
def build_html(md_text, css_href, theme):
    # pull a default theme from a comment if present (CLI --theme still wins)
    m = re.search(r"<!--\s*theme:\s*([a-zA-Z0-9_-]+)\s*-->", md_text)
    file_theme = m.group(1) if m else None
    md_text = re.sub(r"<!--\s*theme:.*?-->", "", md_text)
    body_theme = theme or file_theme or "midnight"

    # split into slides on lines that are exactly "---"
    raw_slides, cur = [], []
    for line in md_text.splitlines():
        if line.strip() == "---":
            raw_slides.append(cur); cur = []
        else:
            cur.append(line)
    raw_slides.append(cur)
    raw_slides = [s for s in raw_slides if any(x.strip() for x in s)]
    total = len(raw_slides)

    sections = []
    for idx, lines in enumerate(raw_slides):
        text = "\n".join(lines)
        # per-slide classes:  <!-- class: cover center -->
        cm = re.search(r"<!--\s*class:\s*(.+?)\s*-->", text)
        slide_classes = cm.group(1).strip() if cm else ""
        text = re.sub(r"<!--\s*class:.*?-->", "", text)
        # footer:  <!-- footer: text -->  (optional, per slide or once at top)
        text = re.sub(r"<!--\s*footer:\s*(.+?)\s*-->", "", text)
        # kicker: line -> styled paragraph
        text = re.sub(r"(?m)^\s*kicker:\s*(.+?)\s*$", r'<p class="kicker">\1</p>', text)
        inner = md_to_html(text)
        sections.append(
            f'<section class="slide {slide_classes}">\n'
            f'  <div class="content">\n{inner}\n  </div>\n'
            f'  <div class="pagenum">{idx + 1:02d} / {total:02d}</div>\n'
            f'</section>'
        )

    # optional global footer (first <!-- footer: --> found anywhere)
    fm = re.search(r"<!--\s*footer:\s*(.+?)\s*-->", md_text)
    footer = fm.group(1) if fm else ""
    if footer:
        sections = [s.replace("</section>", f'  <div class="footer">{footer}</div>\n</section>') for s in sections]

    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<link rel="stylesheet" href="{css_href}">
</head>
<body class="theme-{body_theme}">
{chr(10).join(sections)}
</body></html>"""
    return html, total

# --------------------------------- render ----------------------------------
def render(html_path, total, out_prefix, scale):
    """Use Playwright (headless Chromium) to screenshot each .slide to PNG,
    then assemble the PNGs into a PDF with Pillow."""
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        print("\n[skip render] Playwright isn't installed, so only the HTML was created.")
        print("  Install it, then re-run:")
        print("    pip install playwright pillow markdown")
        print("    python3 -m playwright install chromium")
        print(f"  Meanwhile you can open {html_path} in a browser and Print → Save as PDF.")
        return
    pngs = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(device_scale_factor=scale)
        page.goto("file://" + os.path.abspath(html_path))
        page.wait_for_timeout(300)  # let fonts/images settle
        slides = page.query_selector_all(".slide")
        for i, el in enumerate(slides):
            out = f"{out_prefix}-{i + 1:02d}.png"
            el.screenshot(path=out)
            pngs.append(out)
        browser.close()
    # assemble a PDF — one PNG per page (matches the images exactly).
    # reportlab embeds PNGs directly (no libjpeg needed); Pillow only reads sizes.
    from reportlab.pdfgen import canvas as _canvas
    from reportlab.lib.utils import ImageReader
    from PIL import Image
    if pngs:
        cv = _canvas.Canvas(f"{out_prefix}.pdf")
        for p in pngs:
            iw, ih = Image.open(p).size
            pw, ph = iw / scale, ih / scale          # logical page size (points)
            cv.setPageSize((pw, ph))
            cv.drawImage(ImageReader(p), 0, 0, pw, ph)
            cv.showPage()
        cv.save()
    print(f"wrote {out_prefix}.pdf and {len(pngs)} PNG(s)")

# ---------------------------------- main -----------------------------------
def main():
    ap = argparse.ArgumentParser(description="Markdown + CSS -> carousel PDF and PNGs")
    ap.add_argument("markdown", help="input .md file")
    ap.add_argument("--css", default="carousel.css", help="stylesheet to use (default: carousel.css)")
    ap.add_argument("--theme", default=None, help="body theme class, e.g. midnight/light/ocean")
    ap.add_argument("--out", default="carousel", help="output prefix (default: carousel)")
    ap.add_argument("--scale", type=int, default=2, help="pixel density of PNGs (1=1080px, 2=2160px)")
    a = ap.parse_args()

    md_text = open(a.markdown, encoding="utf-8").read()
    out_dir = os.path.dirname(os.path.abspath(a.out))
    os.makedirs(out_dir, exist_ok=True)

    # copy/point the CSS next to the HTML so file:// can load it
    css_href = os.path.relpath(os.path.abspath(a.css), out_dir)
    html, total = build_html(md_text, css_href, a.theme)
    html_path = f"{a.out}.html"
    open(html_path, "w", encoding="utf-8").write(html)
    print(f"built {html_path}  ({total} slides)")

    render(html_path, total, a.out, a.scale)

if __name__ == "__main__":
    main()
