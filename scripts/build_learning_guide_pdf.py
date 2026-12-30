#!/usr/bin/env python3
"""
Build report/Learning-Guide-Hinglish.pdf from the Hinglish learning guide Markdown.

Needs the packages in requirements.txt and `python -m playwright install chromium`.

Usage:
    python scripts/build_learning_guide_pdf.py
"""
import re
from pathlib import Path

from markdown_it import MarkdownIt
from playwright.sync_api import sync_playwright

GUIDE = Path(__file__).resolve().parents[1] / "report" / "Learning-Guide-Hinglish.md"
CSS = """
body { font: 11.5pt/1.65 'Segoe UI', Arial, sans-serif; color: #232a33; max-width: 100%; }
h1 { font-size: 23pt; color: #0f2d4a; margin: 0 0 4pt; line-height: 1.2; }
h2 { font-size: 15.5pt; color: #0f2d4a; background: #eef3f8; border-left: 5px solid #2f6fb0;
     padding: 6pt 10pt; margin: 24pt 0 10pt; border-radius: 3px; }
h3 { font-size: 12.5pt; color: #1c3f63; margin-top: 16pt; }
h1, h2, h3 { break-after: avoid; }
p, li { break-inside: avoid; }
table { border-collapse: collapse; width: 100%; margin: 10pt 0; font-size: 10.5pt; }
th, td { border: 1px solid #cdd6e0; padding: 5pt 8pt; text-align: left; vertical-align: top; }
th { background: #eef3f8; color: #0f2d4a; }
tr { break-inside: avoid; }
code { font: 10pt 'Consolas', monospace; background: #eef1f5; padding: 0 3pt; border-radius: 3px;
       overflow-wrap: anywhere; }
pre { background: #0f2d4a; color: #e8eef5; padding: 10pt 12pt; border-radius: 5px;
      white-space: pre-wrap; overflow-wrap: anywhere; break-inside: avoid; }
pre code { padding: 0; background: none; color: inherit; font-size: 9.5pt; }
blockquote { margin: 10pt 0; padding: 8pt 14pt; background: #fff8e6; border-left: 5px solid #e0a90f;
             border-radius: 3px; }
blockquote p { margin: 4pt 0; }
hr { border: none; border-top: 1px solid #d5dce4; margin: 18pt 0; }
strong { color: #10344f; }
a { color: #232a33; text-decoration: none; }
"""


def main():
    text = GUIDE.read_text(encoding="utf-8")
    body = MarkdownIt("commonmark").enable("table").render(text)
    body = re.sub(r'<a href="(?!https?:)[^"]*">(.*?)</a>', r"\1", body)  # local links don't work in a PDF
    html = (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            f'<title>Juice Shop Pentest — Hinglish Learning Guide</title>'
            f'<style>{CSS}</style></head><body>{body}</body></html>')

    output = GUIDE.with_suffix(".pdf")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.set_content(html, wait_until="load")
        page.pdf(path=output, format="A4", print_background=True, display_header_footer=True,
                 margin={"top": "17mm", "bottom": "17mm", "left": "16mm", "right": "16mm"},
                 header_template="<span></span>",
                 footer_template='<div style="font-size:8px;width:100%;text-align:center;color:#777">'
                                 'Juice Shop Pentest &middot; Hinglish Learning Guide &middot; page '
                                 '<span class="pageNumber"></span> of <span class="totalPages"></span></div>')
        browser.close()
    print(f"Wrote {output.name}")


if __name__ == "__main__":
    main()
