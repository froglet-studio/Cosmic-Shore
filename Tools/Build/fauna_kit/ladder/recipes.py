#!/usr/bin/env python3
"""RECIPES: what each crystal of a Big, Giant or Kaiju colony is made of (its ELEMENT and its DOMAIN), and the rules
that join shapeshifters into one.

    python3 Tools/Build/fauna_kit/ladder/recipes.py check            # every colony's recipe against the rules, and the roster's balance
    python3 Tools/Build/fauna_kit/ladder/recipes.py table [--md]     # each colony: tier, element and domain shares at its top count
    python3 Tools/Build/fauna_kit/ladder/recipes.py solve Mass/Jade*3 Time/Blue*2 ...   # what a swarm of those crystals converges to
    python3 Tools/Build/fauna_kit/ladder/recipes.py sheet <dir>      # the roster drawn by tier: wire = domain, prisms = element
    python3 Tools/Build/fauna_kit/ladder/recipes.py --self-test

Garrett, 2026-12-13 (shapeshifter decision sheet, item 5): "lets have only one form for large, giant, and Kaiju fauna.
Lets have them be multidomain and multielement. Lets try to balance the domains and elements across all of them, but
each one is an expression of its domains and elements. lets have merger require the larger form as a subset of the
swarm. and splits only form into what they can as well. if flora are consumed then they can grow toward large, giant,
or kaiju. kaiju leaving a cell is how a cell can deal with too many shifters. we will need many more forms."
Item 12: "we can have swarms converge before merging ... so the form they converge to has a connection to the form
they merge to."

THE MODEL. A colony member is one crystal (the ladder's rule). Every member now carries a TOKEN, (element, domain):
the element is how that part of the animal is made (the game's own law per member: Mass shields, Charge stings, Space
thins, Time quickens) and the domain is its colour. A colony file says which part is which with
`RECIPE = [(selector, element, domain), ...]` (first match wins; selector keys: "part", "role", "chain" (a prefix),
"id" (a regular expression matched in full)). Because ids persist and layout(c - 1) is layout(c) less one member,
recipe(c - 1) is recipe(c) less one token: the recipes nest.

    a free shapeshifter's crystals   its heart (its own element and domain) + every crystal it minted by eating
                                     (each the element and domain of what it ate: Garrett's "flora consumed")
    a SWARM's tokens                 the multiset of every crystal of every shapeshifter (and colony) in it
    the form a swarm CONVERGES to    the colony F and count c with recipe(F, c) a SUBSET of the swarm's tokens, c at
                                     least F's bracket floor; the largest c wins (most crystals used), then the
                                     recipe whose element and domain shares are nearest the swarm's
    a MERGE                          the swarm swims into F's layout at c (the converge), then each used crystal is a
                                     member at its station; a crystal no station took is freed (a lime crystal)
    a SPLIT                          only into forms whose recipes the members hold, largest first; every member left
                                     over is a free shapeshifter of its own token
    rules every recipe keeps         at least two elements and two domains at its bracket floor AND at its top count
                                     (multi-element, multi-domain); every station matched; the primary element is the
                                     largest share
    the roster's balance             per tier: each element is the primary element of the same number of colonies,
                                     and each domain the primary domain of the same number (+-1)

The game reads the recipes from the library (unity_export.py writes them; ShapeshifterRecipes.cs is the game's
solver and is held to `solve` here by the harness).
"""
import collections
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import colony as CO  # noqa: E402

ELEMENTS = ("Charge", "Mass", "Space", "Time")        # the game's research order (0 Charge .. 3 Time)
DOMAINS = ("Jade", "Ruby", "Blue", "Gold")            # CosmicShore.Data.Domains 1..4
TIER_ORDER = ("Big", "Giant", "Kaiju")


def selector_matches(sel, st):
    for k, v in sel.items():
        if k == "part" and st["part"] != v:
            return False
        if k == "role" and st["role"] != v:
            return False
        if k == "chain" and not st["chain"].startswith(v):
            return False
        if k == "id" and not re.fullmatch(v, st["id"]):
            return False
    return True


def token(rules, st):
    for sel, element, domain in rules:
        if selector_matches(sel, st):
            return element, domain
    return None


def rules_of(key):
    return getattr(CO.load_colony(key), "RECIPE", None)


def bracket(key):
    col = CO.load_colony(key).COLONY
    lo, hi = col["crystals"]
    return col["tier"], lo, hi, col["hurt_to"]


def tokens(key, c):
    """[(station id, element, domain)] of colony `key` at c crystals."""
    m = CO.load_colony(key)
    rules = m.RECIPE
    out = []
    for st in m.layout(c):
        t = token(rules, st)
        out.append((st["id"], t[0] if t else None, t[1] if t else None))
    return out


def recipe(key, c):
    return collections.Counter((e, d) for _, e, d in tokens(key, c))


def shares(counter):
    n = sum(counter.values()) or 1
    el = collections.Counter()
    do = collections.Counter()
    for (e, d), k in counter.items():
        el[e] += k
        do[d] += k
    return {e: el[e] / n for e in ELEMENTS}, {d: do[d] / n for d in DOMAINS}


def primary(counter):
    el, do = shares(counter)
    return max(ELEMENTS, key=lambda e: el[e]), max(DOMAINS, key=lambda d: do[d])


# ------------------------------------------------------------------ the solver (the game's ShapeshifterRecipes holds to this)

def subset(need, have):
    return all(have.get(t, 0) >= k for t, k in need.items())


def distance(a, b):
    """How unlike two token multisets are: the L1 distance of their element shares plus their domain shares."""
    ea, da = shares(a)
    eb, db = shares(b)
    return sum(abs(ea[e] - eb[e]) for e in ELEMENTS) + sum(abs(da[d] - db[d]) for d in DOMAINS)


def converge(have, keys=None, tiers=TIER_ORDER):
    """The (key, c) a swarm holding token multiset `have` converges to, or None. Largest c, then nearest mix, then key."""
    have = collections.Counter(have)
    n = sum(have.values())
    best = None
    for key in keys or CO.colony_keys():
        tier, lo, hi, _ = bracket(key)
        if tier not in tiers or n < lo:
            continue
        c_ok = None
        for c in range(min(hi, n), lo - 1, -1):          # recipes nest: the first c that fits from the top is the largest
            if subset(recipe(key, c), have):
                c_ok = c
                break
        if c_ok is None:
            continue
        score = (c_ok, -round(distance(recipe(key, c_ok), have), 9), key)   # rounded: the C# twin sums in another order
        if best is None or score[:2] > best[0][:2] or (score[:2] == best[0][:2] and key < best[1]):
            best = (score, key, c_ok)
    return (best[1], best[2]) if best else None


def split(members, keys=None):
    """A colony's members (a token multiset) split into the forms they can make, largest first, and the leftovers."""
    left = collections.Counter(members)
    made = []
    while True:
        got = converge(left, keys)
        if not got:
            break
        key, c = got
        left -= recipe(key, c)
        made.append(got)
    return made, left


# ------------------------------------------------------------------ checks

def check_colony(key):
    errs = []
    m = CO.load_colony(key)
    rules = getattr(m, "RECIPE", None)
    if not rules:
        return [f"{key}: no RECIPE"]
    for sel, e, d in rules:
        if e not in ELEMENTS or d not in DOMAINS:
            errs.append(f"{key}: rule {sel} names {e}/{d}; elements are {ELEMENTS}, domains {DOMAINS}")
    tier, lo, hi, hurt = bracket(key)
    for c in range(hurt, hi + 1):
        for sid, e, d in tokens(key, c):
            if e is None:
                errs.append(f"{key}: station {sid} (at {c}) matches no rule")
                break
    for c in (lo, hi):
        r = recipe(key, c)
        els = {e for e, _ in r}
        dos = {d for _, d in r}
        if len(els) < 2:
            errs.append(f"{key}: one element at {c} crystals ({els})")
        if len(dos) < 2:
            errs.append(f"{key}: one domain at {c} crystals ({dos})")
    stated = getattr(m, "EXPRESSES", None)
    if stated:
        pe, pd = primary(recipe(key, hi))
        if (pe, pd) != (stated[0], stated[1]):
            errs.append(f"{key}: EXPRESSES says {stated[0]}/{stated[1]} first, the recipe's largest shares are {pe}/{pd}")
    return errs


def balance():
    """Per tier: how many colonies each element and each domain leads. Errors where a count is off the even share by 2+."""
    rows = collections.defaultdict(list)
    for key in CO.colony_keys():
        if not getattr(CO.load_colony(key), "RECIPE", None):
            continue
        tier, lo, hi, _ = bracket(key)
        rows[tier].append((key,) + primary(recipe(key, hi)))
    errs, report = [], {}
    for tier, items in rows.items():
        pe = collections.Counter(e for _, e, _ in items)
        pd = collections.Counter(d for _, _, d in items)
        report[tier] = {"colonies": len(items), "element": dict(pe), "domain": dict(pd)}
        for name, ctr, keys in (("element", pe, ELEMENTS), ("domain", pd, DOMAINS)):
            even = len(items) / len(keys)
            for k in keys:
                if abs(ctr.get(k, 0) - even) >= 2:
                    errs.append(f"{tier}: {ctr.get(k, 0)} colonies lead with {name} {k} (even share {even:.1f})")
    return errs, report


def table(md=False):
    keys = sorted(CO.colony_keys(), key=lambda k: (TIER_ORDER.index(bracket(k)[0]), k))
    head = ["colony", "tier", "crystals", "elements at top (C/M/S/T)", "domains at top (J/R/B/G)", "leads"]
    rows = []
    for key in keys:
        if not getattr(CO.load_colony(key), "RECIPE", None):
            rows.append([key, bracket(key)[0], "", "no recipe", "", ""])
            continue
        tier, lo, hi, _ = bracket(key)
        el, do = shares(recipe(key, hi))
        pe, pd = primary(recipe(key, hi))
        rows.append([key, tier, f"{lo}-{hi}", " / ".join(f"{round(100 * el[e])}" for e in ELEMENTS),
                     " / ".join(f"{round(100 * do[d])}" for d in DOMAINS), f"{pe} {pd}"])
    if md:
        print("| " + " | ".join(head) + " |")
        print("|" + "---|" * len(head))
        for r in rows:
            print("| " + " | ".join(r) + " |")
    else:
        for r in [head] + rows:
            print("  ".join(str(x).ljust(w) for x, w in zip(r, (14, 6, 9, 27, 26, 14))))


def export():
    """{key: {"tokens": {station id: [element index, domain]}}} for unity_export.py: every station id of every count."""
    out = {}
    for key in CO.colony_keys():
        m = CO.load_colony(key)
        if not getattr(m, "RECIPE", None):
            continue
        tier, lo, hi, hurt = bracket(key)
        ids = {}
        for c in range(hurt, hi + 1):
            for sid, e, d in tokens(key, c):
                ids[sid] = [ELEMENTS.index(e), DOMAINS.index(d) + 1]
        out[key] = ids
    return out


# ------------------------------------------------------------------ the roster sheet (what Garrett looks at)

DOMAIN_RGB = {"Jade": (0, 190, 120), "Ruby": (235, 40, 95), "Blue": (50, 130, 255), "Gold": (255, 200, 30)}
ELEMENT_RGB = {"Charge": (255, 255, 255), "Mass": (150, 150, 160), "Space": (190, 150, 255), "Time": (255, 140, 40)}


def _tile(g, origin, size, key, c):
    """Side and above of colony `key` at c: each member's wire in its DOMAIN's colour, its prisms in its ELEMENT's."""
    m = CO.load_colony(key)
    sts = m.layout(c)
    tok = {sid: (e, d) for sid, e, d in tokens(key, c)}
    W, H = size
    half = W // 2
    per = []
    for st in sts:
        segs, boxes, hearts = CO._gather([st])
        per.append((tok[st["id"]], segs, boxes, hearts))
    allp = [q for _, segs, boxes, hearts in per for a, b, _ in segs for q in (a, b)] + [h for *_, hs in per for h in hs]
    views = [(2, 1, "side"), (2, 0, "above"), (0, 1, "ahead")]
    span = lambda a: max(q[a] for q in allp) - min(q[a] for q in allp)
    views = sorted(views, key=lambda v: -span(v[0]) * span(v[1]))[:2]       # the two views that show the most of it
    views.sort(key=lambda v: ("side", "above", "ahead").index(v[2]))
    for vi, (hx, vx, name) in enumerate(views):
        ox = origin[0] + vi * half
        lo = [min(q[i] for q in allp) for i in range(3)]
        hi = [max(q[i] for q in allp) for i in range(3)]
        sc = 0.86 / max((hi[hx] - lo[hx]) / half, (hi[vx] - lo[vx]) / (H - 40), 1e-9)
        ch, cv = (hi[hx] + lo[hx]) / 2, (hi[vx] + lo[vx]) / 2
        px = lambda q: (ox + half / 2 - (q[hx] - ch) * sc, origin[1] + 20 + (H - 40) / 2 - (q[vx] - cv) * sc)
        for (e, d), segs, boxes, hearts in per:
            col = DOMAIN_RGB[d]
            dim = tuple(int(v * 0.45) for v in col)
            for a, b, mem in segs:
                g.line([px(a), px(b)], fill=dim if mem else col, width=1)
        for (e, d), segs, boxes, hearts in per:
            col = ELEMENT_RGB[e]
            for cs, kind in boxes:
                pts = [px(q) for q in cs]
                xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                g.rectangle([min(xs), min(ys), max(xs) + 1, max(ys) + 1], outline=col)
        g.text((ox + 6, origin[1] + 4), name, fill=(150, 160, 180))
    col_ = m.COLONY
    el, do = shares(recipe(key, c))
    line = (f"{col_['name']} ({col_['tier']}, {c} crystals)   " + " ".join(f"{e} {round(100 * el[e])}" for e in ELEMENTS if el[e])
            + "   |   " + " ".join(f"{d} {round(100 * do[d])}" for d in DOMAINS if do[d]))
    g.text((origin[0] + 6, origin[1] + H - 16), line, fill=(225, 230, 240))


def sheet(out_dir, tiers=TIER_ORDER, top=True):
    from PIL import Image, ImageDraw
    os.makedirs(out_dir, exist_ok=True)
    made = []
    for tier in tiers:
        keys = sorted(k for k in CO.colony_keys() if getattr(CO.load_colony(k), "RECIPE", None) and bracket(k)[0] == tier)
        cols, W, H = 2, 1200, 520
        rows = (len(keys) + cols - 1) // cols
        img = Image.new("RGB", (cols * W, rows * H + 60), (8, 12, 24))
        g = ImageDraw.Draw(img)
        for i, key in enumerate(keys):
            t, lo, hi, _ = bracket(key)
            _tile(g, ((i % cols) * W, (i // cols) * H), (W - 8, H - 8), key, hi if top else lo)
        y = rows * H + 8
        x = 10
        g.text((x, y), "wire = domain:", fill=(200, 210, 230))
        x += 110
        for d, rgb in DOMAIN_RGB.items():
            g.rectangle([x, y + 2, x + 14, y + 12], fill=rgb); g.text((x + 18, y), d, fill=rgb); x += 80
        x += 40
        g.text((x, y), "prisms = element:", fill=(200, 210, 230))
        x += 130
        for e, rgb in ELEMENT_RGB.items():
            g.rectangle([x, y + 2, x + 14, y + 12], outline=rgb); g.text((x + 18, y), e, fill=rgb); x += 90
        g.text((10, y + 24), f"{tier} forms at their {'top' if top else 'smallest'} crystal count. Each crystal (member) is one element and one domain; "
               "a swarm whose crystals hold a form's recipe converges to it and merges.", fill=(160, 170, 190))
        p = os.path.join(out_dir, f"roster_{tier.lower()}{'' if top else '_floor'}.png")
        img.save(p)
        made.append(p)
    return made


def parse_tokens(args):
    have = collections.Counter()
    for a in args:
        k = 1
        if "*" in a:
            a, k = a.split("*")
            k = int(k)
        e, d = a.split("/")
        have[(e, d)] += k
    return have


def self_test():
    # nesting: recipe(c - 1) is recipe(c) less one token, for every colony with a recipe
    for key in CO.colony_keys():
        if not getattr(CO.load_colony(key), "RECIPE", None):
            continue
        tier, lo, hi, hurt = bracket(key)
        for c in range(hurt + 1, hi + 1):
            diff = recipe(key, c) - recipe(key, c - 1)
            assert sum(diff.values()) == 1 and not (recipe(key, c - 1) - recipe(key, c)), (key, c)
    # a swarm made of exactly a colony's floor recipe converges to that colony at its floor (or a bigger fit)
    for key in CO.colony_keys():
        if not getattr(CO.load_colony(key), "RECIPE", None):
            continue
        tier, lo, hi, _ = bracket(key)
        got = converge(recipe(key, lo))
        assert got is not None and got[1] >= lo, (key, got)
    # nothing converges from one domain alone (every form is multi-domain)
    assert converge({("Mass", "Jade"): 200, ("Time", "Jade"): 200, ("Space", "Jade"): 200, ("Charge", "Jade"): 200}) is None
    # a split never makes crystals
    for key in CO.colony_keys():
        if not getattr(CO.load_colony(key), "RECIPE", None):
            continue
        tier, lo, hi, _ = bracket(key)
        made, left = split(recipe(key, hi))
        assert sum(recipe(k, c).total() for k, c in made) + left.total() == hi
    print("recipes self-test: PASS")


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "check"
    if cmd == "--self-test":
        self_test()
        return 0
    if cmd == "table":
        table("--md" in argv)
        return 0
    if cmd == "solve":
        have = parse_tokens(argv[2:])
        got = converge(have)
        print(f"{sum(have.values())} crystals converge to: {got[0]} at {got[1]}" if got else "nothing: no form's recipe is a subset")
        if got:
            print("  crystals left over:", dict(have - recipe(*got)))
        return 0
    if cmd == "sheet":
        out = argv[2] if len(argv) > 2 else "/tmp/ladder/roster"
        for p in sheet(out) + sheet(out, top=False):
            print(p)
        return 0
    if cmd == "export":
        print(json.dumps(export(), separators=(",", ":"))[:400])
        return 0
    errs = []
    for key in CO.colony_keys():
        errs += check_colony(key)
    berrs, report = balance()
    errs += berrs
    table()
    print(json.dumps(report))
    for e in errs:
        print("FAIL", e)
    print("recipes:", "PASS" if not errs else f"{len(errs)} failures")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
