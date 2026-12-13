#!/usr/bin/env python3
"""RECIPES: what each crystal of a Big, Giant or Kaiju colony is made of (its ELEMENT and its DOMAIN), and the rules
that join shapeshifters into one.

    python3 Tools/Build/fauna_kit/ladder/recipes.py check            # every colony's recipe against the rules, and the roster's balance
    python3 Tools/Build/fauna_kit/ladder/recipes.py table [--md]     # each colony: tier, element and domain shares at its top count
    python3 Tools/Build/fauna_kit/ladder/recipes.py solve Mass/Jade*3 Time/Blue*2 ...   # what a swarm of those crystals converges to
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
        score = (c_ok, -distance(recipe(key, c_ok), have), key)
        if best is None or score[:2] > best[0][:2] or (score[:2] == best[0][:2] and key < best[1]):
            best = (score, key, c_ok)
    return (best[1], best[2]) if best else None


def split(members):
    """A colony's members (a token multiset) split into the forms they can make, largest first, and the leftovers."""
    left = collections.Counter(members)
    made = []
    while True:
        got = converge(left)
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
