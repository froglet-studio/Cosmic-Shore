#!/usr/bin/env python3
"""ai_look/audit.py: does this UI read as generated? A score, where it loses points, and the fix for each.

    python3 Tools/Build/ai_look/audit.py ../Cosmic-Shore-landing-page --profile website
    python3 Tools/Build/ai_look/audit.py ../TumultTTG/src/ui --profile windrift
    python3 Tools/Build/ai_look/audit.py --rendered Logs/AiLook/render.json --src ../Cosmic-Shore-landing-page
    python3 Tools/Build/ai_look/audit.py shots/*.png                      # screenshots: hints only, the eye decides
    python3 Tools/Build/ai_look/audit.py <target> --review review.json    # add the eye review (the /ai-look skill)
    python3 Tools/Build/ai_look/audit.py <target> --md report.md --json report.json --full
    python3 Tools/Build/ai_look/audit.py <target> --baseline base.json    # record today's score
    python3 Tools/Build/ai_look/audit.py <target> --check base.json       # fail on a lower score or a new tell
    python3 Tools/Build/ai_look/audit.py --self-test

WHAT THE NUMBER IS. 100 means none of the known tells were found; it does not mean a person made it, and a low
number does not prove a model did. Nothing can tell who made a screen. The audit counts the habits people have
learned to read as "generated and unedited" (signals.py lists them) and the places the UI departs from the project's
own style rules (profiles.json). Seven areas are measured from source or from a real browser (render.js). Three more
(composition, art and identity, craft) can only be judged by looking; the /ai-look skill does that from screenshots
and hands the result in with --review.

Reporting only: writes nothing but the report files you name. Standard library; Pillow only for screenshot hints.
"""
import argparse
import glob
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facts as F  # noqa: E402
import signals as S  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
WEIGHTS = {"Colour": 1.0, "Type": 1.0, "Shape and surfaces": 1.0, "Layout": 1.0, "Icons and imagery": 0.8,
           "Words": 1.0, "Motion": 0.7}
EYE_AREAS = ["Composition", "Art and identity", "Craft and finish"]
BANDS = [(85, "reads as made by hand"), (70, "mostly its own, with a few stock habits"),
         (50, "reads as generated in places"), (0, "reads as generated")]


def load_profile(name):
    with open(os.path.join(HERE, "profiles.json"), encoding="utf-8") as fh:
        profiles = json.load(fh)
    if name not in profiles or name.startswith("_"):
        sys.exit(f"ai_look: no profile '{name}'. Profiles: " +
                 ", ".join(k for k in profiles if not k.startswith("_")))
    chain = []
    while name:
        chain.append(profiles[name])
        name = profiles[name].get("extends")
    prof = {}
    for layer in reversed(chain):
        for k, v in layer.items():
            prof[k] = {**prof.get(k, {}), **v} if isinstance(v, dict) and k in ("fix", "kept") else v
    return prof


def band(score):
    return next(label for floor, label in BANDS if score >= floor)


def image_hints(paths):
    """Weak pixel measures for a screenshot. They cost no points: a picture is judged by the eye review."""
    try:
        from PIL import Image
    except ImportError:
        return [{"image": p, "hints": ["Pillow is not installed, so no pixel hints."]} for p in paths]
    import colorsys
    out = []
    for p in paths:
        try:
            im = Image.open(p).convert("RGB")
        except OSError:
            continue
        im.thumbnail((160, 160))
        px = list(im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata())
        w, h = im.size
        wash = dark = 0
        for r, g, b in px:
            hue, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            if s > 0.45 and 0.2 < l < 0.8 and 230 <= hue * 360 < 320:
                wash += 1
            if l < 0.12:
                dark += 1
        diff = 0
        for y in range(h):
            for x in range(w // 2):
                a, b = px[y * w + x], px[y * w + (w - 1 - x)]
                diff += abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2])
        sym = 1 - diff / (3 * 255 * h * max(1, w // 2))
        hints = []
        if wash / len(px) > 0.18:
            hints.append(f"{wash / len(px):.0%} of the frame is saturated violet-blue: check for a gradient wash.")
        if sym > 0.97 and dark / len(px) < 0.6:
            hints.append(f"The frame is {sym:.0%} mirror-symmetric: check whether everything is centred.")
        out.append({"image": p, "violet_share": round(wash / len(px), 3), "symmetry": round(sym, 3),
                    "dark_share": round(dark / len(px), 3), "hints": hints})
    return out


def audit(targets, profile="froglet", rendered=None, src_root=None, review=None):
    prof = load_profile(profile)
    facts = F.Facts()
    for t in targets:
        if not os.path.exists(t):
            sys.exit(f"ai_look: no such file or folder: {t}")
        F.add_path(t, facts, exclude=prof.get("exclude", []), words_exclude=prof.get("words_exclude", []))
    if rendered:
        with open(rendered, encoding="utf-8") as fh:
            data = json.load(fh)
        F.add_rendered(data, facts, src_root)
    findings, measured = S.run(facts, prof)
    pages = []
    if rendered and len(data.get("pages", [])) > 1:
        for page in data["pages"]:
            one = F.Facts()
            F.add_rendered({"pages": [page]}, one, src_root)
            fs, ms = S.run(one, prof)
            sc = {n: max(0.0, 100 - sum(f.lost for f in fs if f.area == n)) for n in S.AREAS if n in ms}
            w = sum(WEIGHTS[n] for n in sc)
            worst = sorted(fs, key=lambda f: -f.lost)[:3]
            pages.append({"page": page.get("name"), "score": round(sum(sc[n] * WEIGHTS[n] for n in sc) / w) if w else None,
                          "worst": [f.title for f in worst], "screenshots": page.get("screenshots", [])})
        pages.sort(key=lambda p: p["score"] if p["score"] is not None else 101)
    areas = {}
    for name in S.AREAS:
        if name not in measured:
            continue
        mine = sorted((f for f in findings if f.area == name), key=lambda f: -f.lost)
        areas[name] = {"score": round(max(0.0, 100 - sum(f.lost for f in mine))), "weight": WEIGHTS[name],
                       "kind": "measured", "findings": [f.id for f in mine]}
    eye = {}
    if review:
        with open(review, encoding="utf-8") as fh:
            eye = json.load(fh)
        for name, a in (eye.get("areas") or {}).items():
            areas[name] = {"score": round(float(a["score"])), "weight": 1.0, "kind": "judged by eye",
                           "saw": a.get("saw", ""), "fixes": a.get("fixes", []), "findings": []}
    total_w = sum(a["weight"] for a in areas.values())
    overall = round(sum(a["score"] * a["weight"] for a in areas.values()) / total_w) if total_w else None
    by_src = defaultdict(float)
    for f in findings:
        if f.places:
            for src, _, _ in f.places:
                by_src[src] += f.lost / len(f.places)
    return {
        "overall": overall, "band": band(overall) if overall is not None else "nothing to measure",
        "profile": profile, "targets": list(targets) + ([rendered] if rendered else []),
        "mode": "browser" if rendered else "source", "sources": len(facts.sources),
        "rules": len(facts.rules), "words": S._word_count(facts),
        "areas": areas,
        "findings": [{"id": f.id, "area": f.area, "title": f.title, "lost": round(f.lost, 1), "hits": f.hits,
                      "why": f.why, "fix": f.fix, "note": f.note,
                      "places": [{"src": s, "line": ln, "text": tx} for s, ln, tx in f.places]}
                     for f in sorted(findings, key=lambda f: -f.lost)],
        "pages": pages,
        "where": sorted(([s, round(v, 1)] for s, v in by_src.items()), key=lambda kv: -kv[1]),
        "kept": {k: v for k, v in prof.get("kept", {}).items()},
        "not_judged": [a for a in EYE_AREAS if a not in areas],
        "eye": {k: eye.get(k) for k in ("reviewer", "looked_at", "notes") if eye.get(k)},
        "images": image_hints(facts.images),
        "screens": [{"name": s["name"], "screenshots": s.get("screenshots", [])} for s in facts.screens],
    }


# --- the report ----------------------------------------------------------------------------------------------------

def _loc(p):
    return f"{p['src']}:{p['line']}" if p["line"] else p["src"]


def to_markdown(r, full=False, places=6):
    L = []
    L.append("# AI-look audit")
    L.append("")
    if r["overall"] is None:
        L.append("Nothing to measure in these targets (screenshots are judged by the eye review; see /ai-look).")
    else:
        L.append(f"**{r['overall']} / 100: {r['band']}.**  Profile `{r['profile']}`, read from "
                 f"{'a real browser' if r['mode'] == 'browser' else 'source'}: {r['sources']} sources, "
                 f"{r['rules']} style rules, about {r['words']} words.")
        L.append("")
        L.append("100 means none of the known tells were found. The number counts habits readers take for "
                 "generated work; it cannot say who made a screen.")
    L.append("")
    L.append("| Area | Score | How | Loses points on |")
    L.append("|---|---|---|---|")
    titles = {f["id"]: f for f in r["findings"]}
    for name, a in r["areas"].items():
        what = ", ".join(f"{titles[i]['title']} (-{titles[i]['lost']:g})" for i in a["findings"]) or \
            (a.get("saw") or "nothing found")
        L.append(f"| {name} | **{a['score']}** | {a['kind']} | {what} |")
    for name in r["not_judged"]:
        L.append(f"| {name} | not judged | needs the eye review (`/ai-look`) | |")
    L.append("")
    if r["findings"]:
        L.append("## What to fix first")
        L.append("")
        for n, f in enumerate(r["findings"], 1):
            L.append(f"### {n}. {f['title']}  (-{f['lost']:g} in {f['area']}, {f['hits']} found, `{f['id']}`)")
            L.append("")
            L.append(f"{f['why']}" + (f" {f['note']}" if f["note"] else ""))
            L.append("")
            L.append(f"**Fix:** {f['fix']}")
            if f["places"]:
                L.append("")
                show = f["places"] if full else f["places"][:places]
                for p in show:
                    L.append(f"- `{_loc(p)}`  {p['text']}")
                if len(f["places"]) > len(show):
                    L.append(f"- and {len(f['places']) - len(show)} more (`--full` lists them)")
            L.append("")
    for name, a in r["areas"].items():
        if a["kind"] != "measured":
            L.append(f"### {name}: {a['score']} (judged by eye)")
            L.append("")
            if a.get("saw"):
                L.append(a["saw"])
                L.append("")
            for fx in a.get("fixes", []):
                L.append(f"- **Fix:** {fx}")
            L.append("")
    if r.get("pages"):
        L.append("## Page by page, worst first")
        L.append("")
        L.append("| Page | Score | Loses most on |")
        L.append("|---|---|---|")
        for p in r["pages"]:
            L.append(f"| `{p['page']}` | **{p['score']}** | {', '.join(p['worst'])} |")
        L.append("")
    if r["where"]:
        L.append("## Where the points are lost")
        L.append("")
        L.append("| File or page | Points |")
        L.append("|---|---|")
        for src, v in (r["where"] if full else r["where"][:15]):
            L.append(f"| `{src}` | {v:g} |")
        L.append("")
    if r["images"]:
        L.append("## Screenshots (hints only, no points)")
        L.append("")
        for im in r["images"]:
            L.append(f"- `{im['image']}`: " + (" ".join(im["hints"]) or "no pixel hint; look at it."))
        L.append("")
    if r["kept"]:
        L.append("## Kept on purpose")
        L.append("")
        for k, v in r["kept"].items():
            L.append(f"- `{k}`: {v}")
        L.append("")
    return "\n".join(L)


def to_terminal(r):
    if r["overall"] is None:
        print("ai_look: nothing to measure.")
    else:
        print(f"AI-look: {r['overall']} / 100, {r['band']}  [{r['profile']}, {r['mode']}]")
    for name, a in r["areas"].items():
        print(f"  {a['score']:>3}  {name}  ({a['kind']})")
    for name in r["not_judged"]:
        print(f"    -  {name}  (needs the eye review)")
    if r.get("pages"):
        print("  pages, worst first: " + ", ".join(f"{p['page']} {p['score']}" for p in r["pages"]))
    for f in r["findings"][:12]:
        first = f["places"][0] if f["places"] else None
        print(f"  -{f['lost']:<5g} {f['title']} ({f['hits']})" + (f"  e.g. {_loc(first)}" if first else ""))
    for im in r["images"]:
        for h in im["hints"]:
            print(f"  hint  {os.path.basename(im['image'])}: {h}")


def check(r, base_path):
    with open(base_path, encoding="utf-8") as fh:
        base = json.load(fh)
    problems = []
    if r["overall"] is not None and base.get("overall") is not None and r["overall"] < base["overall"] - 1:
        problems.append(f"the score fell from {base['overall']} to {r['overall']}")
    old = {f["id"]: f["hits"] for f in base.get("findings", [])}
    for f in r["findings"]:
        if f["id"] not in old:
            problems.append(f"a new tell: {f['title']} ({f['hits']})")
        elif f["hits"] > old[f["id"]]:
            problems.append(f"more of a tell: {f['title']} {old[f['id']]} -> {f['hits']}")
    for p in problems:
        print("ai_look --check:", p)
    print("ai_look --check:", "FAIL" if problems else f"OK ({r['overall']} / 100, baseline {base.get('overall')})")
    return 1 if problems else 0


def self_test():
    fx = os.path.join(HERE, "fixtures")
    slop = audit([os.path.join(fx, "slop.html")], profile="froglet")
    clean = audit([os.path.join(fx, "clean.html")], profile="froglet")
    ids = {f["id"] for f in slop["findings"]}
    expect = {"ai-gradient", "gradient-text", "stock-font", "glass", "glow", "pills", "soft-corners", "blur-blobs",
              "card-grids", "hero-formula", "emoji-icons", "sparkles", "placeholders", "stock-words", "dashes",
              "not-just", "three-beat", "loops", "hover-lift", "stock-keyframes", "reduced-motion", "icon-library",
              "white-alpha", "eyebrow-caps", "transition-all", "arrow-links"}
    fails = []
    for missing in sorted(expect - ids):
        fails.append(f"the generated-looking fixture did not raise '{missing}'")
    if slop["overall"] > 40:
        fails.append(f"the generated-looking fixture scored {slop['overall']} (must be 40 or less)")
    if clean["overall"] < 95 or clean["findings"]:
        fails.append(f"the clean fixture scored {clean['overall']} with {[f['id'] for f in clean['findings']]}")
    for line in fails:
        print("ai_look --self-test: FAIL:", line)
    if not fails:
        print(f"ai_look --self-test: OK ({len(expect)} tells raised on the generated-looking fixture, which scored "
              f"{slop['overall']}; the clean fixture scored {clean['overall']})")
    return 1 if fails else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Score a UI for the tells of generated design, with fixes.")
    ap.add_argument("targets", nargs="*", help="files, folders or screenshots")
    ap.add_argument("--profile", default="froglet", help="house rules from profiles.json (default: froglet)")
    ap.add_argument("--rendered", help="the JSON render.js wrote (what a real browser showed)")
    ap.add_argument("--src", help="with --rendered: the source folder, to point each finding at its file and line")
    ap.add_argument("--review", help="the eye review JSON written by the /ai-look skill")
    ap.add_argument("--md", help="write the report as Markdown here")
    ap.add_argument("--json", help="write the report as JSON here")
    ap.add_argument("--full", action="store_true", help="list every place, not the first few")
    ap.add_argument("--baseline", help="write today's result here as the baseline")
    ap.add_argument("--check", help="fail if the score fell or a tell is new against this baseline")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    targets = [p for t in a.targets for p in (sorted(glob.glob(t)) or [t])]
    if not targets and not a.rendered:
        ap.error("give a file, a folder, screenshots, or --rendered")
    r = audit(targets, a.profile, a.rendered, a.src, a.review)
    to_terminal(r)
    if a.md:
        os.makedirs(os.path.dirname(os.path.abspath(a.md)), exist_ok=True)
        with open(a.md, "w", encoding="utf-8") as fh:
            fh.write(to_markdown(r, a.full) + "\n")
        print("report:", a.md)
    if a.json:
        os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(r, fh, indent=1, ensure_ascii=False)
    if a.baseline:
        slim = {"overall": r["overall"], "profile": r["profile"],
                "findings": [{"id": f["id"], "hits": f["hits"], "lost": f["lost"]} for f in r["findings"]]}
        with open(a.baseline, "w", encoding="utf-8") as fh:
            json.dump(slim, fh, indent=1)
        print("baseline:", a.baseline)
    return check(r, a.check) if a.check else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        sys.exit(0)
