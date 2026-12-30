#!/usr/bin/env python3
"""
Build report/Pentest-Report-OWASP-Juice-Shop.pdf from the Markdown report.

Needs the packages in requirements.txt and `python -m playwright install chromium`.

Usage:
    python scripts/build_report_pdf.py
"""
import base64
import re
from pathlib import Path

from markdown_it import MarkdownIt
from playwright.sync_api import sync_playwright

REPORT = Path(__file__).resolve().parents[1] / "report" / "Pentest-Report-OWASP-Juice-Shop.md"
CSS = """
body { font: 10.5pt/1.5 'Segoe UI', Arial, sans-serif; color: #1c2430; }
h1 { font-size: 22pt; margin: 0 0 8pt; }
h2 { font-size: 15pt; border-bottom: 1px solid #c9d1db; padding-bottom: 3pt; margin-top: 22pt; }
h3 { font-size: 12.5pt; margin-top: 18pt; }
h1, h2, h3 { line-height: 1.25; break-after: avoid; }
table { border-collapse: collapse; width: 100%; margin: 8pt 0; font-size: 9.5pt; }
th, td { border: 1px solid #c9d1db; padding: 4pt 6pt; text-align: left; vertical-align: top; }
th { background: #eef2f6; }
tr, img, pre { break-inside: avoid; }
p:has(> strong:only-child) { break-after: avoid; } /* keep labels with their text */
code { font: 9pt Consolas, monospace; background: #f2f4f7; padding: 0 2pt; overflow-wrap: anywhere; }
pre { background: #f2f4f7; border: 1px solid #dde3ea; padding: 7pt; white-space: pre-wrap; overflow-wrap: anywhere; }
pre code { padding: 0; background: none; font-size: 8.5pt; }
img { max-width: 100%; border: 1px solid #c9d1db; }
hr { display: none; }
a { color: #1c2430; text-decoration: none; }
"""


def inline_image(match: re.Match) -> str:
    data = base64.b64encode((REPORT.parent / match.group(1)).read_bytes()).decode()
    return f'src="data:image/png;base64,{data}"'


def main():
    text = REPORT.read_text(encoding="utf-8")
    body = MarkdownIt("commonmark").enable("table").render(text)  # same rules as GitHub
    body = re.sub(r'src="(\.\./[^"]+\.png)"', inline_image, body)
    body = re.sub(r'<a href="(?!https?:)[^"]*">(.*?)</a>', r"\1", body)  # local links do not work in a PDF
    html = f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Web Application Penetration Test Report</title><style>{CSS}</style></head><body>{body}</body></html>'

    output = REPORT.with_suffix(".pdf")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.set_content(html, wait_until="load")
        page.pdf(path=output, format="A4", print_background=True, display_header_footer=True,
                 margin={"top": "18mm", "bottom": "18mm", "left": "17mm", "right": "17mm"},
                 header_template="<span></span>",
                 footer_template='<div style="font-size:8px;width:100%;text-align:center;color:#666">'
                                 'OWASP Juice Shop penetration test &middot; page <span class="pageNumber"></span>'
                                 ' of <span class="totalPages"></span></div>')
        browser.close()
    print(f"Wrote {output.name}")


if __name__ == "__main__":
    main()
