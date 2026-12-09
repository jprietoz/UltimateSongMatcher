"""Render guidelines/annotation_guidelines.md to a PDF using headless Chrome.

Usage: python scripts/build_guidelines_pdf.py
Needs the `markdown` package and Google Chrome (macOS path below, or set CHROME).
"""
import os
import subprocess
import tempfile
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "guidelines" / "annotation_guidelines.md"
OUT = ROOT / "guidelines" / "annotation_guidelines.pdf"
CHROME = os.environ.get(
    "CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
)

CSS = """
@page { size: Letter; margin: 0.75in; }
body { font-family: -apple-system, Helvetica, Arial, sans-serif; font-size: 10.5pt;
       line-height: 1.45; color: #1a1a1a; }
h1 { font-size: 18pt; margin-bottom: 4pt; }
h2 { font-size: 13.5pt; margin-top: 18pt; border-bottom: 1px solid #ccc; padding-bottom: 2pt; }
h3 { font-size: 11.5pt; margin-top: 14pt; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 10pt; page-break-inside: avoid; }
th, td { border: 1px solid #bbb; padding: 4pt 6pt; vertical-align: top; text-align: left; }
th { background: #f0f0f0; }
code { font-family: Menlo, monospace; font-size: 8.5pt; }
hr { border: none; border-top: 1px solid #ccc; }
"""


def main() -> None:
    body = markdown.markdown(SRC.read_text(encoding="utf-8"), extensions=["tables"])
    html = f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>Annotation Guidelines (DRAFT)</title><style>{CSS}</style></head><body>{body}</body></html>"
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "guidelines.html"
        page.write_text(html, encoding="utf-8")
        subprocess.run(
            [CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
             f"--print-to-pdf={OUT}", page.as_uri()],
            check=True, capture_output=True,
        )
    print(f"Wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
