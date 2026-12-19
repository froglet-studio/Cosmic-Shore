"""ai_look/signals.py: the tells. Each signal reads the facts and returns a Finding, or nothing.

A tell is a pattern people have learned to read as "a model made this and nobody looked twice": the violet to blue
gradient, glass cards, pills, glows, a stock font, three matching cards, emoji for icons, the words "seamless" and
"elevate". No single tell proves anything; the score is how many of them a screen carries at once and how often.

Every signal carries the points it costs (capped, so one habit cannot sink an area alone), the places it was found
and a fix written against the project's own style rules (profiles.json).
"""
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field

from facts import COLOUR_RE, hsl, parse_colour

# Every cost is multiplied by this. Set so that the fixture carrying every tell lands in the lowest band and the
# clean fixture stays at 100 (audit.py --self-test holds both).
STRICT = 1.3

AREAS = ["Colour", "Type", "Shape and surfaces", "Layout", "Icons and imagery", "Words", "Motion"]


@dataclass
class Finding:
    id: str
    area: str
    title: str
    lost: float
    hits: int
    why: str
    fix: str
    places: list = field(default_factory=list)  # [(src, line, snippet)]
    note: str = ""


def _clamp(x, lo, hi):
    return max(lo, min(hi, x))


def _px(tok):
    m = re.fullmatch(r"(-?[\d.]+)(px|rem|em)?", tok.strip())
    if not m:
        return None
    v = float(m.group(1))
    return v * 16 if m.group(2) in ("rem", "em") else v


def _share(base, span, hits, total, cap):
    """A price that does not grow with the size of the codebase: a base for having the habit at all, plus its share of
    the places it could have been (58 rounded corners of 105 corner rules)."""
    return _clamp(base + span * hits / max(total, 1), 0, cap) if hits else 0


def _per_hundred(base, per, hits, facts, cap):
    """For habits with no natural total: a base, plus so much per hundred style rules."""
    return _clamp(base + per * 100 * hits / max(len(facts.rules), 60), 0, cap) if hits else 0


def _count(facts, *props, test=lambda v: True):
    return sum(1 for _ in (1 for r, p, v, ln in _decls(facts, *props) if test(v)))


def _place(rule, prop=None, value=None, line=None):
    snippet = f"{rule.selector[:60]} {{ {prop}: {value[:90]} }}" if prop else rule.selector[:80]
    return (rule.src, line if line is not None else rule.line, snippet)


def _decls(facts, *props):
    for rule in facts.rules:
        for p, v, ln in rule.decls:
            if p in props:
                yield rule, p, v, ln


# --- Colour --------------------------------------------------------------------------------------------------------

def _gradient_stops(facts, value):
    out = []
    for g in re.finditer(r"(?:linear|radial)-gradient\(((?:[^()]|\((?:[^()]|\([^()]*\))*\))*)\)", value):
        cols = [parse_colour(t) for t in COLOUR_RE.findall(facts.resolve(g.group(1)))]
        out.append([c for c in cols if c])
    return out


def ai_gradient(facts, prof):
    places = []
    for rule, p, v, ln in _decls(facts, "background", "background-image", "border-image", "fill", "stroke",
                                 "border-image-source", "mask", "-webkit-mask"):
        for stops in _gradient_stops(facts, v):
            vivid = [hsl(c) for c in stops if c[3] > 0.25]
            vivid = [(h, s, l) for h, s, l in vivid if s > 0.45 and 0.25 < l < 0.85]
            violet = any(250 <= h < 320 for h, s, l in vivid)
            partner = any(170 <= h < 250 or 320 <= h < 350 for h, s, l in vivid)
            if violet and partner:
                places.append(_place(rule, p, v, ln))
    if not places:
        return None
    total = _count(facts, "background", "background-image", test=lambda v: "gradient(" in v)
    return Finding("ai-gradient", "Colour", "Violet to blue or pink gradients",
                   _share(8, 40, len(places), total, 24), len(places),
                   "The violet-blue-pink sweep is the single most recognised mark of a generated page.",
                   prof["fix"]["gradient"], places)


def gradient_text(facts, prof):
    uniq = []
    for rule in facts.rules:
        clip = rule.get("background-clip") or rule.get("-webkit-background-clip") or ""
        if "text" in clip:
            uniq.append(_place(rule, "background-clip", clip))
    if not uniq:
        return None
    return Finding("gradient-text", "Colour", "Gradient-filled headline text", _per_hundred(6, 6, len(uniq), facts, 18), len(uniq),
                   "A headline word painted with a gradient is the stock hero of a generated landing page.",
                   prof["fix"]["gradient_text"], uniq)


COLOUR_PROPS = ("color", "background", "background-color", "border", "border-color", "border-top", "border-bottom",
                "border-left", "border-right", "outline", "outline-color", "box-shadow", "text-shadow", "fill",
                "stroke", "background-image", "caret-color", "text-decoration-color")


def colour_literals(facts, prof):
    typed, tokened, places, distinct = 0, 0, [], set()
    for rule, p, v, ln in _decls(facts, *COLOUR_PROPS):
        if rule.selector.startswith(":root") or "[data-" in rule.selector and all(d[0].startswith("--") for d in rule.decls):
            continue
        lits = [t for t in COLOUR_RE.findall(v) if t.lower() not in ("white", "black")]
        lits = [t for t in lits if (c := parse_colour(t)) and not (c[0] == c[1] == c[2])]
        tokened += v.count("var(")
        if lits:
            typed += len(lits)
            for t in lits:
                c = parse_colour(t)
                distinct.add(tuple(round(x * 15) for x in c[:3]))
            if len(places) < 400:
                places.append(_place(rule, p, v, ln))
    total = typed + tokened
    if total < 20:
        return None
    share = typed / total
    lost = _clamp((share - 0.25) * 36, 0, 18)
    if lost < 1:
        return None
    return Finding("typed-colours", "Colour", "Colours typed in place, not taken from the colour set", lost, typed,
                   "A page with a system names each colour once and uses the name. Colours typed rule by rule are how "
                   "a page looks when each part was generated on its own.",
                   prof["fix"]["tokens"], places,
                   note=f"{typed} typed colours against {tokened} named ones ({share:.0%} typed); "
                        f"about {len(distinct)} different colours.")


def white_alpha(facts, prof):
    places = []
    for rule, p, v, ln in _decls(facts, "background", "background-color", "border", "border-color", "border-top",
                                 "border-bottom"):
        for t in re.findall(r"rgba?\([^()]*\)", v):
            c = parse_colour(t)
            if c and min(c[:3]) > 0.94 and 0 < c[3] <= 0.14:
                places.append(_place(rule, p, v, ln))
                break
    if len(places) <= 3:
        return None
    return Finding("white-alpha", "Colour", "Faint white films for panels and borders",
                   _per_hundred(3, 1.5, len(places), facts, 10), len(places),
                   "White at 3 to 12 percent over a dark ground is the generated dark theme's panel recipe; "
                   "it gives every surface the same grey haze.",
                   prof["fix"]["white_alpha"], places)


# --- Type ----------------------------------------------------------------------------------------------------------

STOCK_FONTS = {"inter", "poppins", "space grotesk", "orbitron", "montserrat", "roboto", "plus jakarta sans",
               "manrope", "outfit", "sora", "dm sans", "geist", "open sans", "lato", "nunito", "raleway", "rajdhani",
               "exo 2", "exo", "audiowide", "syne", "urbanist", "figtree", "lexend", "satoshi", "playfair display"}
GENERIC = {"sans-serif", "serif", "monospace", "system-ui", "ui-sans-serif", "ui-monospace", "ui-serif", "inherit",
           "initial", "unset", "cursive", "fantasy", "-apple-system", "blinkmacsystemfont", "revert"}


def _families(facts):
    """Counter of the first real family of every font-family (or font) declaration, and where each is set."""
    count, where = Counter(), defaultdict(list)
    for rule, p, v, ln in _decls(facts, "font-family", "font"):
        v = facts.resolve(v)
        if p == "font":
            m = re.search(r"[\d.]+(?:px|rem|em|%)(?:\s*/\s*[\d.a-z%]+)?\s+(.+)", v)
            if not m:
                continue
            v = m.group(1)
        for fam in v.split(","):
            fam = fam.replace("!important", "").strip().strip("\"'").lower()
            if fam and fam not in GENERIC and "var(" not in fam:
                count[fam] += 1
                where[fam].append(_place(rule, p, v, ln))
                break
    return count, where


def stock_font(facts, prof):
    count, where = _families(facts)
    own = {f.lower() for f in prof.get("own_fonts", [])} | {f.lower() for f in prof.get("allowed_fonts", [])}
    screen = Counter()
    for s in facts.screens:
        for fam, chars in (s.get("fontChars") or {}).items():
            screen[fam.lower()] += chars
    basis = screen if screen else count
    total = sum(basis.values())
    stock = {f: n for f, n in basis.items() if f in STOCK_FONTS and f not in own}
    if not stock or not total:
        return None
    share = sum(stock.values()) / total
    if share < 0.02:
        return None
    places = [pl for f in stock for pl in where.get(f, [])]
    names = ", ".join(f"{f.title()} ({n / total:.0%})" for f, n in sorted(stock.items(), key=lambda kv: -kv[1]))
    unit = "of the text on screen" if screen else "of the font rules"
    return Finding("stock-font", "Type", "Stock fonts", _clamp(8 + 22 * share, 0, 30),
                   len(places) or len(stock),
                   "These are the faces a model reaches for first, so a page set in them reads as a default.",
                   prof["fix"]["fonts"], places, note=f"{names} {unit}.")


def font_sprawl(facts, prof):
    count, where = _families(facts)
    limit = prof.get("max_font_families", 3)
    if len(count) <= limit:
        return None
    return Finding("font-sprawl", "Type", "Too many typefaces", _clamp(4 * (len(count) - limit), 0, 12), len(count),
                   "A drawn design keeps to two or three faces; more means parts were made apart.",
                   prof["fix"]["font_sprawl"], [where[f][0] for f in count],
                   note=", ".join(f"{f.title()} x{n}" for f, n in count.most_common()))


def size_sprawl(facts, prof):
    sizes = Counter()
    where = {}
    for rule, p, v, ln in _decls(facts, "font-size"):
        v = facts.resolve(v)
        sizes[v] += 1
        where.setdefault(v, _place(rule, p, v, ln))
    limit = prof.get("max_font_sizes", 14)
    if len(sizes) <= limit:
        return None
    once = [s for s, n in sizes.items() if n == 1]
    return Finding("size-sprawl", "Type", "No type scale", _clamp(0.6 * (len(sizes) - limit), 0, 12), len(sizes),
                   "Many one-off sizes mean each block chose its own; a scale makes a page feel set by one hand.",
                   prof["fix"]["type_scale"], [where[s] for s in once[:40]],
                   note=f"{len(sizes)} different font sizes, {len(once)} of them used once.")


def eyebrow_caps(facts, prof):
    places = []
    for rule in facts.rules:
        if (rule.get("text-transform") or "").startswith("uppercase"):
            ls = facts.resolve(rule.get("letter-spacing") or "0")
            m = re.match(r"([\d.]+)(em|px|rem)", ls)
            if m and ((m.group(2) == "em" and float(m.group(1)) >= 0.12) or
                      (m.group(2) == "px" and float(m.group(1)) >= 2) or
                      (m.group(2) == "rem" and float(m.group(1)) >= 0.12)):
                places.append(_place(rule, "letter-spacing", ls + "; text-transform: uppercase"))
    free = prof.get("free_eyebrows", 4)
    if len(places) <= free:
        return None
    return Finding("eyebrow-caps", "Type", "Wide-spaced capital labels everywhere",
                   _per_hundred(3, 1.5, len(places) - free, facts, 10), len(places),
                   "The small wide-tracked capital label over every heading is a generated page's habit.",
                   prof["fix"]["eyebrow"], places)


# --- Shape and surfaces --------------------------------------------------------------------------------------------

def glass(facts, prof):
    places = [_place(r, p, v, ln) for r, p, v, ln in _decls(facts, "backdrop-filter")
              if "blur" in v]
    free = prof.get("free_glass", 1)
    if len(places) <= free:
        return None
    surfaces = sum(1 for r in facts.rules if r.get("background") or r.get("background-color"))
    return Finding("glass", "Shape and surfaces", "Frosted glass panels",
                   _share(6, 90, len(places), surfaces, 20), len(places),
                   "Blurred see-through panels are the default surface of generated dark pages.",
                   prof["fix"]["glass"], places)


def glow(facts, prof):
    places = []
    for rule, p, v, ln in _decls(facts, "box-shadow", "text-shadow", "filter"):
        rv = facts.resolve(v)
        layers = re.findall(r"drop-shadow\(([^()]*(?:\([^()]*\))?[^()]*)\)", rv) if p == "filter" else \
            re.split(r",(?![^()]*\))", rv)
        for layer in layers:
            if "inset" in layer:
                continue
            cols = [parse_colour(t) for t in COLOUR_RE.findall(layer)]
            nums = [_px(t) for t in re.sub(COLOUR_RE, " ", layer).split()]
            nums = [x for x in nums if x is not None]
            if len(nums) >= 3 and nums[0] == 0 and nums[1] == 0 and nums[2] >= 10 and \
                    any(c and hsl(c)[1] > 0.35 and hsl(c)[2] > 0.3 for c in cols):
                places.append(_place(rule, p, v, ln))
                break
    free = prof.get("free_glows", 2)
    if len(places) <= free:
        return None
    total = _count(facts, "box-shadow", "text-shadow", test=lambda v: v != "none") + \
        _count(facts, "filter", test=lambda v: "drop-shadow" in v)
    return Finding("glow", "Shape and surfaces", "Coloured glows", _share(5, 30, len(places), total, 20),
                   len(places),
                   "A neon halo on buttons, cards and headings is the look of a generated sci-fi page.",
                   prof["fix"]["glow"], places)


def _radii(facts):
    for rule, p, v, ln in _decls(facts, "border-radius", "border-top-left-radius", "border-top-right-radius",
                                 "border-bottom-left-radius", "border-bottom-right-radius"):
        rv = facts.resolve(v).replace("!important", "")
        vals = [_px(t) for t in re.split(r"[\s/]+", rv.strip())]
        vals = [x for x in vals if x is not None]
        yield rule, p, v, ln, rv, (max(vals) if vals else None)


def pills(facts, prof):
    places = [_place(r, p, v, ln) for r, p, v, ln, rv, mx in _radii(facts) if mx is not None and mx >= 99]
    free = prof.get("free_pills", 0)
    if len(places) <= free:
        return None
    total = sum(1 for _ in _radii(facts))
    return Finding("pills", "Shape and surfaces", "Pill shapes", _share(4, 40, len(places), total, 14),
                   len(places),
                   "Fully rounded chips and buttons are the generated page's badge and call to action.",
                   prof["fix"]["pill"], places)


def soft_corners(facts, prof):
    vals = [(r, p, v, ln, mx) for r, p, v, ln, rv, mx in _radii(facts) if mx is not None and "%" not in rv]
    soft = [x for x in vals if 4 <= x[4] <= 32]
    if not soft:
        return None
    places = [_place(r, p, v, ln) for r, p, v, ln, mx in soft]
    if prof.get("corners") == "cut":
        total = sum(1 for _ in _radii(facts))
        return Finding("soft-corners", "Shape and surfaces", "Rounded corners", _share(4, 18, len(soft), total, 16),
                       len(soft), "Soft 8 to 16 pixel corners on everything are the framework default.",
                       prof["fix"]["corners"], places,
                       note="Radii in use: " + ", ".join(f"{int(k)}px x{n}" for k, n in
                                                         Counter(x[4] for x in soft).most_common(6)))
    top, n = Counter(x[4] for x in soft).most_common(1)[0]
    if len(soft) >= 10 and n / len(soft) > 0.6 and top in (8, 12, 16):
        return Finding("soft-corners", "Shape and surfaces", f"One {int(top)}px radius on everything", 8, n,
                       "One framework radius on every box is the default nobody chose.",
                       prof["fix"]["corners"], places)
    return None


def blur_blobs(facts, prof):
    places = []
    for rule, p, v, ln in _decls(facts, "filter"):
        m = re.search(r"blur\(([\d.]+)px\)", facts.resolve(v))
        if m and float(m.group(1)) >= 30:
            places.append(_place(rule, p, v, ln))
    if not places:
        return None
    return Finding("blur-blobs", "Shape and surfaces", "Blurred colour blobs", _per_hundred(5, 6, len(places), facts, 12),
                   len(places), "Big blurred orbs of colour behind the content are a generated backdrop.",
                   prof["fix"]["blob"], places)


# --- Layout --------------------------------------------------------------------------------------------------------

def centred(facts, prof):
    chars = sum(s.get("textChars", 0) for s in facts.screens)
    if chars:
        mid = sum(s.get("centredChars", 0) for s in facts.screens)
        share = mid / chars
        lost = _clamp((share - 0.35) * 40, 0, 14)
        if lost < 1:
            return None
        worst = sorted(facts.screens, key=lambda s: -(s.get("centredChars", 0) / max(1, s.get("textChars", 1))))
        places = [(s["name"], 0, f"{s.get('centredChars', 0) / max(1, s.get('textChars', 1)):.0%} of the text is "
                                 f"centred") for s in worst[:8]]
        return Finding("centred", "Layout", "Everything centred", lost, mid,
                       "A page where every block sits on the middle line has no composition; it is the layout a "
                       "model gives when it has no picture to lay text against.",
                       prof["fix"]["centred"], places, note=f"{share:.0%} of the text on screen is centred.")
    places = [_place(r, p, v, ln) for r, p, v, ln in _decls(facts, "text-align") if v.startswith("center")]
    free = prof.get("free_centred", 8)
    if len(places) <= free:
        return None
    return Finding("centred", "Layout", "Centred text in many rules",
                   _per_hundred(2, 2.5, len(places) - free, facts, 12), len(places),
                   "Centring block after block is the layout a model gives when it has no picture to lay text "
                   "against.", prof["fix"]["centred"], places)


def card_grids(facts, prof):
    places = []
    for rule, p, v, ln in _decls(facts, "grid-template-columns"):
        if re.search(r"repeat\(\s*(?:auto-fit|auto-fill|3|4)\s*,", v):
            places.append(_place(rule, p, v, ln))
    for mk in facts.markups:
        for m in re.finditer(r"((?:<(div|article|li|a)\b[^>]*class=\"([^\"]*)\"[^>]*>(?:(?!<\2\b).){20,900}?"
                             r"<h[2-4]\b.{0,500}?<p\b.{0,700}?</\2>\s*){3,4})", mk.html, flags=re.S):
            classes = re.findall(r"<(?:div|article|li|a)\b[^>]*class=\"([^\"]*)\"", m.group(1))
            if classes and Counter(classes).most_common(1)[0][1] >= 3:
                places.append((mk.src, mk.html.count("\n", 0, m.start()) + 1,
                               f"three or four matching cards (class \"{classes[0][:40]}\")"))
    free = prof.get("free_card_grids", 2)
    if len(places) <= free:
        return None
    total = _count(facts, "grid-template-columns") + len(places) - sum(1 for p in places if "{" in p[2])
    return Finding("card-grids", "Layout", "Rows of matching cards", _share(4, 14, len(places), total, 14),
                   len(places),
                   "Three equal cards, each an icon, a heading and two lines, is the generated page's feature row.",
                   prof["fix"]["cards"], places)


def spacing_scale(facts, prof):
    scale = set(prof.get("spacing_scale") or [])
    if not scale:
        return None
    on, off, places, offvals = 0, 0, [], Counter()
    for rule, p, v, ln in _decls(facts, "margin", "padding", "gap", "margin-top", "margin-bottom", "margin-left",
                                 "margin-right", "padding-top", "padding-bottom", "padding-left", "padding-right",
                                 "row-gap", "column-gap"):
        bad = False
        for t in facts.resolve(v).replace("!important", "").split():
            x = _px(t)
            if x is None or "em" in t and "rem" not in t:
                continue
            x = abs(x)
            if x <= 2 or x in scale:
                on += 1
            else:
                off += 1
                offvals[t] += 1
                bad = True
        if bad and len(places) < 300:
            places.append(_place(rule, p, v, ln))
    if on + off < 30:
        return None
    share = off / (on + off)
    lost = _clamp((share - 0.2) * 28, 0, 14)
    if lost < 1:
        return None
    return Finding("spacing", "Layout", "Spacing off the scale", lost, off,
                   "Gaps picked by eye one at a time (14, 18, 22, 28) are how separately generated parts sit "
                   "together; a scale gives the page one rhythm.",
                   prof["fix"]["spacing"], places,
                   note=f"{share:.0%} of spacing values are off the scale. Most used: " +
                        ", ".join(f"{k} x{n}" for k, n in offvals.most_common(8)))


def hero_formula(facts, prof):
    places = []
    for mk in facts.markups:
        for m in re.finditer(r"<h1\b[^>]*>(.*?)</h1>", mk.html, flags=re.S | re.I):
            line = mk.html.count("\n", 0, m.start()) + 1
            if re.search(r"class=\"[^\"]*(gradient|grad-|shimmer|glow|highlight)", m.group(1)):
                places.append((mk.src, line, "a gradient or glowing word inside the main heading"))
            before = mk.html[max(0, m.start() - 600):m.start()]
            after = mk.html[m.end():m.end() + 1500]
            badge = re.search(r"class=\"[^\"]*(eyebrow|badge|pill|kicker|chip|tag)[^\"]*\"", before)
            buttons = len(re.findall(r"class=\"[^\"]*(btn|button|cta)[^\"]*\"", after))
            if badge and buttons >= 2:
                places.append((mk.src, line, "a small label, the heading, one line, then two buttons"))
    if not places:
        return None
    return Finding("hero-formula", "Layout", "The stock hero", _clamp(4 + 4 * len(places), 0, 12), len(places),
                   "Label, big heading with one coloured word, a sentence and two buttons is the opening every "
                   "generated landing page shares.", prof["fix"]["hero"], places)


# --- Icons and imagery ---------------------------------------------------------------------------------------------

EMOJI = re.compile("[\U0001F300-\U0001FAFF\U00002600-\U000026FF\U00002700-\U000027BF\U0001F1E6-\U0001F1FF]️?")
SPARKLE = set("✨✦✧⭐🌟🚀💫⚡🔥🎯💡🎉")
KEPT_GLYPHS = set("✓✔✕✖✗✘❌")  # marks that are type, not decoration


def _text_hits(facts, pattern, keep=lambda s: True, kinds=None):
    out = []
    for t in facts.texts:
        if kinds and t.kind not in kinds:
            continue
        found = [m for m in pattern.findall(t.text) if keep(m)]
        if found:
            out.append((t, found))
    return out


def emoji_icons(facts, prof):
    allowed = set(prof.get("allowed_glyphs", ""))
    hits = _text_hits(facts, EMOJI, lambda e: e[0] not in SPARKLE and e[0] not in KEPT_GLYPHS and e[0] not in allowed)
    for rule, p, v, ln in _decls(facts, "content"):
        if any(e[0] not in KEPT_GLYPHS and e[0] not in allowed for e in EMOJI.findall(v)):
            hits.append((type("T", (), {"src": rule.src, "line": ln, "text": f"{rule.selector} {{ content: {v} }}"}),
                         EMOJI.findall(v)))
    n = sum(len(f) for _, f in hits)
    if not n:
        return None
    return Finding("emoji-icons", "Icons and imagery", "Emoji and typed symbols used as icons", _clamp(6 + 1.5 * n, 0, 22), n,
                   "An emoji where an icon should be is the clearest sign nobody drew this screen.",
                   prof["fix"]["emoji"], [(t.src, t.line, "".join(f) + "  " + t.text[:80]) for t, f in hits],
                   note="Most used: " + " ".join(f"{e}x{k}" for e, k in
                                                 Counter(e for _, f in hits for e in f).most_common(10)))


def sparkles(facts, prof):
    allowed = set(prof.get("allowed_glyphs", ""))
    pat = re.compile("[" + "".join(SPARKLE) + "]")
    hits = _text_hits(facts, pat, lambda e: e not in allowed)
    n = sum(len(f) for _, f in hits)
    if not n:
        return None
    return Finding("sparkles", "Icons and imagery", "Sparkles, stars and rockets", _clamp(5 + 3 * n, 0, 12), n,
                   "The sparkle is the mark products use to say \"AI\"; readers take it that way.",
                   prof["fix"]["emoji"], [(t.src, t.line, "".join(f) + "  " + t.text[:80]) for t, f in hits])


def icon_library(facts, prof):
    pat = re.compile(r"lucide|heroicons|font-?awesome|feather-icons|phosphor-icons|material-icons|bootstrap-icons|"
                     r"cdn\.tailwindcss|unpkg\.com/@?shadcn", re.I)
    places = []
    for src, text in facts.raw:
        for m in pat.finditer(text):
            places.append((src, text.count("\n", 0, m.start()) + 1, m.group(0)))
            break
    if not places:
        return None
    return Finding("icon-library", "Icons and imagery", "A stock icon or component library", 8, len(places),
                   "The same outline icons ship on most generated pages, so they carry no identity.",
                   prof["fix"]["icons"], places)


def placeholders(facts, prof):
    pat = re.compile(r"images\.unsplash\.com|source\.unsplash|picsum\.photos|placehold\.co|via\.placeholder|"
                     r"placekitten|dummyimage\.com|lorem ipsum|ui-avatars\.com|pravatar\.cc", re.I)
    places = []
    for src, text in facts.raw:
        for m in pat.finditer(text):
            places.append((src, text.count("\n", 0, m.start()) + 1, m.group(0)))
    if not places:
        return None
    return Finding("placeholders", "Icons and imagery", "Placeholder pictures or text", _clamp(6 + 4 * len(places), 0, 16),
                   len(places), "Stock or placeholder media left in place shows the page was never finished by hand.",
                   prof["fix"]["placeholder"], places)


def arrow_links(facts, prof):
    pat = re.compile(r"(?:[→➜➔⟶»›]|&rarr;|-&gt;)\s*(?:</span>\s*)?</(?:a|button)>")
    places = []
    for mk in facts.markups:
        for m in pat.finditer(mk.html):
            start = mk.html.rfind("<", 0, mk.html.rfind(">", 0, m.start()))
            places.append((mk.src, mk.html.count("\n", 0, m.start()) + 1,
                           " ".join(re.sub(r"<[^>]*>", " ", mk.html[start:m.end()]).split())[:80]))
    free = prof.get("free_arrows", 3)
    n = len(places)
    if n <= free:
        return None
    return Finding("arrow-links", "Icons and imagery", "Arrows typed on the end of links",
                   _clamp(2 + 0.8 * (n - free), 0, 6), n, "\"Learn more →\" on every card is a generated page's link.",
                   prof["fix"]["arrows"], places)


# --- Words ---------------------------------------------------------------------------------------------------------

VOCAB = [r"seamless(?:ly)?", r"elevat(?:e|es|ed|ing)", r"unleash(?:es|ed|ing)?", r"unlock(?:s|ed|ing)? (?:the|your)",
         r"delv(?:e|es|ing)", r"embark(?:s|ed|ing)?", r"immers(?:e|ive) (?:yourself|experience|world)",
         r"cutting[- ]edge", r"state[- ]of[- ]the[- ]art", r"revolutioni[sz]\w+", r"game[- ]chang\w+", r"next-level",
         r"robust", r"leverag\w+", r"tapestry", r"testament to", r"meticulous(?:ly)?", r"ever[- ]evolving",
         r"look no further", r"whether you(?:'|’)re", r"like never before", r"redefin\w+", r"reimagin\w+",
         r"boundless", r"limitless", r"effortless(?:ly)?", r"supercharg\w+", r"empower\w*", r"harness(?:es|ing)? the",
         r"in the (?:realm|world) of", r"a world of", r"at your fingertips",
         r"experience the (?:thrill|power|magic|future)", r"vibrant", r"breathtaking", r"stunning(?:ly)?",
         r"captivat\w+", r"unparalleled", r"unforgettable", r"awaits\b", r"adventure awaits", r"dive (?:in|into|deep)",
         r"get ready to", r"prepare to", r"say goodbye to", r"the ultimate", r"your journey (?:begins|starts)",
         r"crafted (?:with|for)", r"designed to", r"built for the", r"where \w+ meets \w+", r"more than (?:just )?a game",
         r"rich(?:ly)? (?:detailed|tapestry|world)", r"endless possibilit\w+", r"pushing the boundaries", r"truly"]
VOCAB_RE = re.compile(r"\b(?:" + "|".join(VOCAB) + r")", re.I)
NOT_JUST_RE = re.compile(r"\b(?:not just|more than just|isn(?:'|’)t just|not only|not merely)\b[^.!?]{3,90}?"
                         r"(?:\bbut\b|[—–-]\s*it(?:'|’)s|[.;,]\s*it(?:'|’)s)|"
                         r"\b(?:it|this)(?:'|’)s not (?:a |an |about )?[^.!?]{2,40}[.—–;,]\s*(?:it|this)(?:'|’)s\b", re.I)
THREE_BEAT_RE = re.compile(r"(?:^|[.!?]\s+)([A-Z][\w'’-]{2,14}\.\s+[A-Z][\w'’-]{2,14}\.\s+[A-Z][\w'’-]{2,14}[.!])")
DASH_RE = re.compile(r"\s[—–]\s|\w—\w")


def _word_count(facts):
    return sum(len(re.findall(r"[A-Za-z][A-Za-z'’-]+", t.text)) for t in facts.texts)


def _per_thousand(n, words):
    return 1000 * n / max(words, 300)


def vocabulary(facts, prof):
    allowed = [re.compile(a, re.I) for a in prof.get("allowed_words", [])]
    # a line that is only the word is a name or a label (a game called Tapestry), not copy
    hits = [(t, [f for f in fs if not any(a.search(f) for a in allowed) and f.lower() != t.text.strip().lower()])
            for t, fs in _text_hits(facts, VOCAB_RE)]
    hits = [(t, fs) for t, fs in hits if fs]
    n = sum(len(f) for _, f in hits)
    words = _word_count(facts)
    if not n:
        return None
    rate = _per_thousand(n, words)
    return Finding("stock-words", "Words", "Stock phrases", _clamp(2 + 5 * rate, 0, 28), n,
                   "These words appear in generated copy far more than in anything a person writes about their own "
                   "game; readers now stop trusting a page that uses them.",
                   prof["fix"]["words"], [(t.src, t.line, ", ".join(f) + ":  " + t.text[:90]) for t, f in hits],
                   note=f"{n} in about {words} words ({rate:.1f} per thousand). Most used: " +
                        ", ".join(f"{w} x{k}" for w, k in
                                  Counter(f.lower() for _, fs in hits for f in fs).most_common(8)))


def dashes(facts, prof):
    hits = _text_hits(facts, DASH_RE)
    n = sum(len(f) for _, f in hits)
    words = _word_count(facts)
    rate = _per_thousand(n, words)
    lost = _clamp((rate - 1.5) * 2.5, 0, 12)
    if lost < 1:
        return None
    return Finding("dashes", "Words", "Long dashes in running text", lost, n,
                   "A long dash in every other sentence is the punctuation readers most connect with generated text.",
                   prof["fix"]["dashes"], [(t.src, t.line, t.text[:100]) for t, f in hits],
                   note=f"{n} in about {words} words ({rate:.1f} per thousand).")


def not_just(facts, prof):
    hits = _text_hits(facts, NOT_JUST_RE)
    if not hits:
        return None
    return Finding("not-just", "Words", "\"Not just X, it's Y\"", _clamp(5 + 3 * len(hits), 0, 15), len(hits),
                   "Setting up a claim nobody made in order to top it is the most copied sentence shape in "
                   "generated copy.", prof["fix"]["not_just"], [(t.src, t.line, t.text[:110]) for t, f in hits])


def three_beat(facts, prof):
    hits = _text_hits(facts, THREE_BEAT_RE)
    if not hits:
        return None
    return Finding("three-beat", "Words", "Three one-word sentences", _clamp(4 + 2 * len(hits), 0, 12), len(hits),
                   "\"Fast. Fierce. Fun.\" is a tagline shape generated copy leans on.",
                   prof["fix"]["three_beat"], [(t.src, t.line, f[0]) for t, f in hits])


# --- Motion --------------------------------------------------------------------------------------------------------

def looping_motion(facts, prof):
    places = [_place(r, p, v, ln) for r, p, v, ln in _decls(facts, "animation", "animation-iteration-count")
              if "infinite" in facts.resolve(v)]
    free = prof.get("free_loops", 3)
    running = sum(s.get("loopingEls", 0) for s in facts.screens)
    if len(places) <= free:
        return None
    note = f"{running} elements were looping on the pages looked at." if facts.screens else ""
    return Finding("loops", "Motion", "Things that move forever",
                   _per_hundred(5, 5, len(places) - free, facts, 18), len(places),
                   "Floating, pulsing and shimmering on a loop is decoration nobody asked for; it is added because "
                   "it is cheap to generate.", prof["fix"]["loops"], places, note=note)


def hover_lift(facts, prof):
    places = []
    for rule in facts.rules:
        if ":hover" in rule.selector:
            t = facts.resolve(rule.get("transform") or "")
            if re.search(r"translateY\(\s*-\d|scale\(\s*1\.0[2-9]|scale\(\s*1\.1", t):
                places.append(_place(rule, "transform", t))
    free = prof.get("free_hover_lifts", 2)
    if len(places) <= free:
        return None
    hovers = sum(1 for r in facts.rules if ":hover" in r.selector)
    return Finding("hover-lift", "Motion", "Everything lifts on hover", _share(3, 24, len(places), hovers, 12),
                   len(places), "The card that rises a few pixels and grows a glow on hover is a framework default.",
                   prof["fix"]["hover"], places)


def transition_all(facts, prof):
    places = [_place(r, p, v, ln) for r, p, v, ln in _decls(facts, "transition")
              if re.match(r"all\b", facts.resolve(v))]
    if len(places) <= 2:
        return None
    total = _count(facts, "transition")
    return Finding("transition-all", "Motion", "\"transition: all\"", _share(2, 12, len(places), total, 8),
                   len(places), "Animating every property at one speed is the unchosen default.",
                   prof["fix"]["transition"], places)


def stock_keyframes(facts, prof):
    pat = re.compile(r"float|pulse|shimmer|glow|blob|sparkle|twinkle|bounce|gradient|shine|breath", re.I)
    places = [(src, line, f"@keyframes {name}") for src, line, name in facts.keyframes if pat.search(name)]
    free = prof.get("free_stock_keyframes", 1)
    if len(places) <= free:
        return None
    return Finding("stock-keyframes", "Motion", "Stock animations (float, pulse, shimmer, glow)",
                   _clamp(3 + 1.5 * (len(places) - free), 0, 10), len(places),
                   "These are the animations a model adds by name to make a page feel alive.",
                   prof["fix"]["loops"], places)


def reduced_motion(facts, prof):
    if facts.reduced_motion or not (facts.keyframes or any(True for _ in _decls(facts, "animation"))):
        return None
    return Finding("reduced-motion", "Motion", "No \"reduce motion\" rule", 8, 1,
                   "Nothing here answers a visitor who asked their device for less motion.",
                   prof["fix"]["reduced_motion"], [])


CSS_SIGNALS = [ai_gradient, gradient_text, colour_literals, white_alpha, stock_font, font_sprawl, size_sprawl,
               eyebrow_caps, glass, glow, pills, soft_corners, blur_blobs, centred, card_grids, spacing_scale,
               looping_motion, hover_lift, transition_all, stock_keyframes, reduced_motion]
MARKUP_SIGNALS = [hero_formula, emoji_icons, sparkles, icon_library, placeholders, arrow_links]
WORD_SIGNALS = [vocabulary, dashes, not_just, three_beat]


def run(facts, prof):
    """Every finding, and which areas had anything to measure."""
    measured = set()
    findings = []
    groups = []
    if facts.rules:
        groups.append(CSS_SIGNALS)
        measured |= {"Colour", "Type", "Shape and surfaces", "Layout", "Motion"}
    if facts.markups or facts.texts:
        groups.append(MARKUP_SIGNALS)
        measured.add("Icons and imagery")
    if _word_count(facts) >= 40:
        groups.append(WORD_SIGNALS)
        measured.add("Words")
    off = set(prof.get("off", []))
    for group in groups:
        for sig in group:
            f = sig(facts, prof)
            if f and f.id not in off and f.lost >= 0.5:
                f.lost = round(f.lost * STRICT, 1)
                findings.append(f)
    return findings, measured
