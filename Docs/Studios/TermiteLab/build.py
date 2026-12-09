"""Build Docs/Studios/TermiteLab.html from src/shell.html and the three model files.

    python3 Docs/Studios/TermiteLab/build.py

The page inlines exactly the core.js / bots.js / batch.js that Node runs headless, so the page plays the
code the scorecard measured.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src")
OUT = os.path.join(HERE, "..", "TermiteLab.html")

page = open(os.path.join(SRC, "shell.html"), encoding="utf-8").read()
for marker, name in (("/*CORE*/", "core.js"), ("/*BOTS*/", "bots.js"), ("/*BATCH*/", "batch.js")):
    assert page.count(marker) == 1, "src/shell.html must hold exactly one " + marker
    js = open(os.path.join(SRC, name), encoding="utf-8").read()
    assert "</script" not in js, name + " must not contain a closing script tag"
    page = page.replace(marker, js)
open(OUT, "w", encoding="utf-8").write(page)
print("wrote", os.path.relpath(OUT), len(page), "bytes")
