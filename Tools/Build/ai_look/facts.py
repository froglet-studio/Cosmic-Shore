"""ai_look/facts.py: turn a UI's sources into plain facts the signals read.

Three kinds of fact, each with the file and line it came from:

  Rule   one CSS rule: its selector, its declarations, the @media / @supports it sits in
  Text   one line of words a visitor reads (markup text, a Markdown line, a quoted string in a script)
  Markup one HTML document (for the structure checks: card rows, the hero formula)

Sources: files and folders (.css .html .htm .md .yml .yaml .js .mjs .svg), a single-file build (its <style> blocks are
read as CSS and its <script> blocks as scripts), and the JSON render.js writes (the rules a real browser matched on each
page, and the text it showed). Standard library only.
"""
import colorsys
import html as htmllib
import os
import re
from dataclasses import dataclass, field

CSS_EXT = {".css"}
MARKUP_EXT = {".html", ".htm", ".svg"}
PROSE_EXT = {".md", ".markdown", ".yml", ".yaml", ".txt"}
SCRIPT_EXT = {".js", ".mjs", ".ts", ".jsx", ".tsx"}
SKIP_DIRS = {"node_modules", ".git", "vendor", "_site", "dist", "Library", "Temp", "obj", "bin", ".jekyll-cache"}
MAX_BYTES = 6_000_000
NOT_COPY = ("README", "CHANGELOG", "CONTRIBUTING", "LICENSE", "CLAUDE", "AGENTS")  # notes for the team


@dataclass
class Rule:
    src: str
    line: int
    selector: str
    decls: list  # [(prop, value, line)]
    at: tuple = ()
    pages: tuple = ()

    def get(self, prop):
        for p, v, _ in self.decls:
            if p == prop:
                return v
        return None


@dataclass
class Text:
    src: str
    line: int
    text: str
    kind: str = "markup"  # markup | prose | script | screen


@dataclass
class Markup:
    src: str
    html: str


@dataclass
class Facts:
    rules: list = field(default_factory=list)
    keyframes: list = field(default_factory=list)  # [(src, line, name)]
    texts: list = field(default_factory=list)
    markups: list = field(default_factory=list)
    raw: list = field(default_factory=list)  # [(src, text)] every source as read, for the link and library checks
    screens: list = field(default_factory=list)  # per page measures from render.js
    images: list = field(default_factory=list)
    reduced_motion: bool = False
    sources: list = field(default_factory=list)
    vars: dict = field(default_factory=dict)

    def resolve(self, value, depth=0):
        """Replace var(--x, fallback) with what --x holds, a few levels deep."""
        if "var(" not in value or depth > 5:
            return value

        def sub(m):
            name, fallback = m.group(1), m.group(2)
            if name in self.vars:
                return self.resolve(self.vars[name], depth + 1)
            return self.resolve(fallback.strip(), depth + 1) if fallback else m.group(0)

        return re.sub(r"var\(\s*(--[\w-]+)\s*(?:,\s*((?:[^()]|\([^()]*\))*))?\)", sub, value)


# --- CSS -----------------------------------------------------------------------------------------------------------

def _blank_comments(css):
    return re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), css, flags=re.S)


def _split_decls(body, first_line):
    out, depth, start, line, quote = [], 0, 0, first_line, None
    start_line = first_line
    for i, ch in enumerate(body):
        if ch == "\n":
            line += 1
        if quote:
            if ch == quote:
                quote = None
            continue
        if ch in "\"'":
            quote = ch
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        elif ch == ";" and depth == 0:
            out.append((body[start:i], start_line))
            start, start_line = i + 1, line
    out.append((body[start:], start_line))
    decls = []
    for chunk, ln in out:
        if ":" not in chunk:
            continue
        lead = len(chunk) - len(chunk.lstrip())
        ln += chunk[:lead].count("\n")
        prop, value = chunk.split(":", 1)
        prop = prop.strip().lower()
        if re.fullmatch(r"--[\w-]+|[a-z-]+", prop):
            decls.append((prop, " ".join(value.split()), ln))
    return decls


def parse_css(css, src, facts, line0=1, pages=()):
    """A small CSS reader: rules, the @rules around them, @keyframes names. Nested rules are read as their own rule."""
    css = _blank_comments(css)
    if "prefers-reduced-motion" in css:
        facts.reduced_motion = True
    i, n, line = 0, len(css), line0
    stack = []  # (kind, text) of open blocks
    prelude_start, prelude_line = 0, line0
    body_start = None
    while i < n:
        ch = css[i]
        if ch == "\n":
            line += 1
        elif ch in "\"'":
            j = i + 1
            while j < n and css[j] != ch:
                j += 2 if css[j] == "\\" else 1
            line += css[i:j].count("\n")
            i = j
        elif ch == "{":
            prelude = " ".join(css[prelude_start:i].split())
            lead = css[prelude_start:i]
            pl = prelude_line + (len(lead) - len(lead.lstrip()) and lead[: len(lead) - len(lead.lstrip())].count("\n"))
            if prelude.startswith("@keyframes") or prelude.startswith("@-webkit-keyframes"):
                facts.keyframes.append((src, pl, prelude.split()[-1]))
                depth, j = 1, i + 1
                while j < n and depth:
                    depth += css[j] == "{"
                    depth -= css[j] == "}"
                    j += 1
                line += css[i:j].count("\n")
                i = j
                prelude_start, prelude_line = i, line
                continue
            if prelude.startswith("@") and not prelude.startswith(("@font-face", "@page")):
                stack.append(("at", prelude, pl, None))
            else:
                stack.append(("rule", prelude, pl, i + 1))
            prelude_start, prelude_line = i + 1, line
        elif ch == "}":
            if stack:
                kind, prelude, pl, bstart = stack.pop()
                if kind == "rule":
                    body = css[bstart:i]
                    # a nested rule's text is inside this body: drop nested blocks before reading declarations
                    flat = re.sub(r"[^{};]*\{[^{}]*\}", lambda m: re.sub(r"[^\n]", " ", m.group(0)), body)
                    body_line = pl + css[css.rfind(prelude[:12], 0, bstart) if prelude else bstart:bstart].count("\n")
                    decls = _split_decls(flat, body_line)
                    if decls:
                        at = tuple(p for k, p, _, _ in stack if k == "at")
                        facts.rules.append(Rule(src, pl, prelude, decls, at, tuple(pages)))
                        for p, v, _ in decls:
                            if p.startswith("--"):
                                facts.vars[p] = v
            prelude_start, prelude_line = i + 1, line
        elif ch == ";" and (not stack or stack[-1][0] == "at"):
            prelude_start, prelude_line = i + 1, line
        i += 1


# --- colour --------------------------------------------------------------------------------------------------------

NAMED = {"white": (255, 255, 255), "black": (0, 0, 0), "red": (255, 0, 0), "blue": (0, 0, 255), "cyan": (0, 255, 255),
         "magenta": (255, 0, 255), "purple": (128, 0, 128), "violet": (238, 130, 238), "indigo": (75, 0, 130),
         "pink": (255, 192, 203), "gold": (255, 215, 0), "orange": (255, 165, 0), "yellow": (255, 255, 0),
         "green": (0, 128, 0), "lime": (0, 255, 0), "teal": (0, 128, 128), "navy": (0, 0, 128)}
COLOUR_RE = re.compile(
    r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?)\(\s*[^()]*\)|\b(?:" + "|".join(NAMED) + r")\b", re.I)


def parse_colour(tok):
    """A CSS colour as (r, g, b, a), each 0..1, or None."""
    t = tok.strip().lower()
    if t.startswith("#"):
        h = t[1:]
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h)
        if len(h) not in (6, 8):
            return None
        r, g, b = (int(h[k:k + 2], 16) / 255 for k in (0, 2, 4))
        return (r, g, b, int(h[6:8], 16) / 255 if len(h) == 8 else 1.0)
    if t in NAMED:
        r, g, b = NAMED[t]
        return (r / 255, g / 255, b / 255, 1.0)
    m = re.match(r"(rgba?|hsla?)\((.*)\)", t)
    if not m:
        return None
    parts = [p for p in re.split(r"[\s,/]+", m.group(2).strip()) if p]
    try:
        def num(p, scale):
            return float(p[:-1]) / 100 if p.endswith("%") else float(p) / scale
        if m.group(1).startswith("rgb"):
            r, g, b = (min(1.0, num(p, 255)) for p in parts[:3])
        else:
            hue = float(parts[0].replace("deg", "")) % 360 / 360
            r, g, b = colorsys.hls_to_rgb(hue, num(parts[2], 100), num(parts[1], 100))
        a = num(parts[3], 1) if len(parts) > 3 else 1.0
        return (r, g, b, a)
    except (ValueError, IndexError):
        return None


def hsl(c):
    """(hue in degrees, saturation, lightness) of an (r, g, b, a) colour."""
    h, l, s = colorsys.rgb_to_hls(c[0], c[1], c[2])
    return h * 360, s, l


# --- words ---------------------------------------------------------------------------------------------------------

_TAG = re.compile(r"<[^>]*>")
_LIQUID = re.compile(r"\{%.*?%\}|\{\{.*?\}\}", re.S)
_STRING = re.compile(r"""(["'`])((?:\\.|(?!\1).)*)\1""", re.S)


def _blank(m):
    return re.sub(r"[^\n]", " ", m.group(0))


def _words(s):
    return len(re.findall(r"[A-Za-z][A-Za-z'’-]+", s))


def read_markup(text, src, facts):
    facts.markups.append(Markup(src, text))
    body = text
    # <style> and <script> blocks are read as CSS and script, then blanked so their text is not taken for copy
    for m in re.finditer(r"<style\b[^>]*>(.*?)</style>", text, flags=re.S | re.I):
        parse_css(m.group(1), src, facts, line0=text.count("\n", 0, m.start(1)) + 1)
    for m in re.finditer(r"<script\b(?![^>]*\bsrc=)(?![^>]*(?:ld\+json|application/json))[^>]*>(.*?)</script>", text, flags=re.S | re.I):
        read_script(m.group(1), src, facts, line0=text.count("\n", 0, m.start(1)) + 1)
    body = re.sub(r"<(style|script)\b.*?</\1>", _blank, body, flags=re.S | re.I)
    body = re.sub(r"<!--.*?-->", _blank, body, flags=re.S)
    body = re.sub(r"\{%-?\s*comment\s*-?%\}.*?\{%-?\s*endcomment\s*-?%\}", _blank, body, flags=re.S)
    front = re.match(r"---\n(.*?)\n---\n", body, flags=re.S)
    if front:
        for k, line in enumerate(front.group(1).split("\n")):
            m = re.match(r"\s*(title|description|subtitle|summary|tagline|lede|kicker)\w*:\s*(.+)", line)
            if m:
                facts.texts.append(Text(src, k + 2, _TAG.sub(" ", m.group(2)).strip("\"' "), "markup"))
        body = _blank(front) + body[front.end():]
    for m in re.finditer(r"""\b(?:alt|title|aria-label|placeholder|content)=(["'])(.*?)\1""", body, flags=re.S):
        if _words(m.group(2)) >= 3 and "{" not in m.group(2):
            facts.texts.append(Text(src, body.count("\n", 0, m.start()) + 1, htmllib.unescape(m.group(2)), "markup"))
    body = _LIQUID.sub(_blank, body)
    body = _TAG.sub(_blank, body)
    for k, line in enumerate(body.split("\n")):
        line = htmllib.unescape(" ".join(line.split()))
        if line and re.search(r"[^\W\d_]|[^\x00-\x7f]", line):
            facts.texts.append(Text(src, k + 1, line, "markup"))


def read_prose(text, src, facts):
    for k, line in enumerate(text.split("\n")):
        line = _TAG.sub(" ", _LIQUID.sub(" ", line)).strip()
        if src.endswith((".yml", ".yaml")):
            m = re.match(r"[\s-]*[\w-]+:\s*(.*)", line)
            line = m.group(1).strip("\"' ") if m else line.lstrip("- ").strip("\"' ")
            if _words(line) < 3 or line.startswith(("http", "/", "#")):
                continue
        if line and not line.startswith(("```", "---")):
            facts.texts.append(Text(src, k + 1, line, "prose"))


def read_script(text, src, facts, line0=1):
    """The words in a script are its quoted strings; only a string that reads like a sentence or a label is kept."""
    code = re.sub(r"/\*.*?\*/", _blank, text, flags=re.S)
    code = re.sub(r"(?m)(^|[^:'\"`\\])//[^\n]*", lambda m: m.group(1) + " " * (len(m.group(0)) - len(m.group(1))), code)
    for m in _STRING.finditer(code):
        s = m.group(2)
        if len(s) > 4000:
            continue
        has_tell = re.search(r"[^\x00-\x7f]", s) is not None
        if (_words(s) >= 3 and " " in s and not re.search(r"[{};=]|^\s*[.#\[]|\bfunction\b|=>", s)) or \
                (has_tell and len(s) <= 400 and "<svg" not in s):
            plain = htmllib.unescape(_TAG.sub(" ", s.replace("\\n", " ").replace("\\'", "'")))
            plain = re.sub(r"\$\{[^}]*\}", "…", plain)
            facts.texts.append(Text(src, line0 + code.count("\n", 0, m.start()), " ".join(plain.split()), "script"))


# --- loading -------------------------------------------------------------------------------------------------------

def _read(path):
    try:
        if os.path.getsize(path) > MAX_BYTES:
            return None
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return None


def add_file(path, facts, root=None, words=True):
    ext = os.path.splitext(path)[1].lower()
    src = os.path.relpath(path, root) if root else path
    if ext in {".png", ".jpg", ".jpeg", ".webp"}:
        if root is None:  # a screenshot named on the command line; pictures inside a folder are the site's own art
            facts.images.append(path)
        return
    if ext not in CSS_EXT | MARKUP_EXT | PROSE_EXT | SCRIPT_EXT:
        return
    text = _read(path)
    if text is None:
        return
    facts.sources.append(src)
    facts.raw.append((src, text))
    if ext in CSS_EXT:
        parse_css(text, src, facts)
    elif ext in MARKUP_EXT:
        before = len(facts.texts)
        read_markup(text, src, facts)
        if not words:
            del facts.texts[before:]
    elif ext in PROSE_EXT and words:
        read_prose(text, src, facts)
    elif ext in SCRIPT_EXT and words:
        read_script(text, src, facts)


def add_path(path, facts, exclude=(), words_exclude=()):
    """A file, or every UI source under a folder. `exclude` and `words_exclude` are path fragments."""
    if os.path.isfile(path):
        is_image = os.path.splitext(path)[1].lower() in {".png", ".jpg", ".jpeg", ".webp"}
        add_file(path, facts, None if is_image else (os.path.dirname(path) or "."))
        return
    for base, dirs, files in os.walk(path):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
        for name in sorted(files):
            full = os.path.join(base, name)
            rel = os.path.relpath(full, path).replace(os.sep, "/")
            if name.endswith((".min.js", ".min.css", ".gen.js")) or any(x in rel for x in exclude) or \
                    name.upper().startswith(NOT_COPY):
                continue
            add_file(full, facts, path, words=not any(x in rel for x in words_exclude))


def add_rendered(data, facts, src_root=None):
    """The JSON render.js wrote: the rules a browser matched on each page, the text it showed, a few screen measures."""
    seen = {}
    local = {}
    if src_root:
        for base, dirs, files in os.walk(src_root):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
            for name in files:
                if name.endswith((".css", ".html")):
                    local.setdefault(name, os.path.join(base, name))
    cache = {}
    for page in data.get("pages", []):
        name = page.get("name") or page.get("url", "page")
        for r in page.get("usedRules", []):
            key = (r.get("href", ""), r.get("css", ""))
            if key in seen:
                seen[key].pages = tuple(sorted(set(seen[key].pages) | {name}))
                continue
            href = r.get("href") or name
            base = os.path.basename(href.split("?")[0]) or name
            src, line = base, 0
            path = local.get(base)
            sel0 = r.get("selector", "").split(",")[0].strip()
            if not path and sel0 and local:
                # an inline <style> (a single-file build): find the stylesheet that holds this selector
                for cand in sorted(local.values()):
                    if cand.endswith(".css"):
                        if cand not in cache:
                            cache[cand] = _blank_comments(_read(cand) or "")
                        if sel0 + " {" in cache[cand] or sel0 + "{" in cache[cand] or sel0 + "," in cache[cand]:
                            path = cand
                            break
            if path:
                if path not in cache:
                    cache[path] = _blank_comments(_read(path) or "")
                sel = r.get("selector", "").split(",")[0].strip()
                at = cache[path].find(sel) if sel else -1
                src = os.path.relpath(path, src_root)
                line = cache[path].count("\n", 0, at) + 1 if at >= 0 else 0
            tmp = Facts()
            parse_css(r.get("css", ""), src, tmp)
            for k in tmp.keyframes:
                if (src, k[2]) not in seen:
                    seen[(src, k[2])] = True
                    facts.keyframes.append((src, line, k[2]))
            facts.reduced_motion = facts.reduced_motion or tmp.reduced_motion
            for rule in tmp.rules:
                rule.line, rule.pages = line, (name,)
                rule.decls = [(p, v, line) for p, v, _ in rule.decls]
                rule.at = tuple(r.get("at", [])) or rule.at
                facts.rules.append(rule)
                seen[key] = rule
                for p, v, _ in rule.decls:
                    if p.startswith("--"):
                        facts.vars[p] = v
        for k, line in enumerate((page.get("text") or "").split("\n")):
            if line.strip():
                facts.texts.append(Text(name, k + 1, " ".join(line.split()), "screen"))
        facts.raw.append((name, page.get("html", "")))
        if page.get("html"):
            facts.markups.append(Markup(name, page["html"]))
        facts.screens.append({"name": name, **page.get("dom", {}), "screenshots": page.get("screenshots", [])})
        facts.reduced_motion = facts.reduced_motion or bool(page.get("reducedMotionRule"))
        facts.sources.append(name)
