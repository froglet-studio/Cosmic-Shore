"""school_lab.py - the schooling swimmer roster: list, measure, refit, render and check every species.

Each species is one JSON under species/<family>/<slug>.json (fitted genome, target signature, measured
signature, score, render style, game note). This script is the one way to work with them:

    python3 school_lab.py list
    python3 school_lab.py measure [slug ...]            # re-simulate, print signature and score
    python3 school_lab.py refit <slug> [--budget=N]     # ES refit from the stored genome; writes the JSON if better
    python3 school_lab.py render [slug ...|all] [--out=DIR]   # GIFs (default out/, which git ignores)
    python3 school_lab.py sheet [--out=DIR]             # one contact sheet of every species
    python3 school_lab.py check                         # the gate: stored scores reproduce; split is smooth

Score: 0 is a perfect match to the target, more negative is worse.
"""
from __future__ import annotations
import glob, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from school_sim import Genome, avg_metrics, score, fit, render_gif, PARAMS  # noqa: E402

SPECIES_DIR = os.path.join(HERE, "species")
TOL = 0.02   # a stored score must reproduce within this (the sim is seeded, so drift means the code changed)


def roster():
    out = {}
    for p in sorted(glob.glob(os.path.join(SPECIES_DIR, "*", "*.json"))):
        slug = os.path.basename(p)[:-5]
        out[slug] = (os.path.basename(os.path.dirname(p)), p)
    return out


def load(slug):
    fam, p = roster()[slug]
    d = json.load(open(p))
    g = Genome({k: d["genome"].get(k, PARAMS[k][0]) for k in PARAMS}, d["n"])
    return fam, p, d, g


def measure(slug):
    _, _, d, g = load(slug)
    m = avg_metrics(g)
    return m, score(m, d["target"])


def _args(argv):
    opts = {a.split("=")[0][2:]: (a.split("=", 1)[1] if "=" in a else True) for a in argv if a.startswith("--")}
    return [a for a in argv if not a.startswith("--")], opts


def main(argv):
    if not argv:
        print(__doc__); return 0
    cmd, (rest, opts) = argv[0], _args(argv[1:])
    R = roster()
    slugs = rest if rest and rest != ["all"] else list(R)
    if cmd == "list":
        for s in R:
            fam, _, d, _ = load(s)
            print(f"{fam:11s} {s:22s} {d['score']:+.3f}  {d['name']}")
        return 0
    if cmd == "measure":
        for s in slugs:
            m, sc = measure(s)
            print(f"{s:22s} {sc:+.3f}  " + " ".join(f"{k}={v:.2f}" for k, v in m.items()))
        return 0
    if cmd == "refit":
        for s in slugs:
            fam, p, d, g = load(s)
            free = d.get("free") or None
            best, sc, _ = fit(d["target"], g, budget=int(opts.get("budget", 48)), steps=260, free=free,
                              log=lambda *_: None, seeds=(0, 1))
            m = avg_metrics(best); sc = score(m, d["target"])
            old = score(avg_metrics(g), d["target"])
            print(f"{s:22s} {old:+.3f} -> {sc:+.3f}")
            if sc > old:
                d.update(genome=best.p, achieved=m, score=sc,
                         notes=d.get("notes", "").replace(" (unfitted)", ""))
                json.dump(d, open(p, "w"), indent=2)
        return 0
    if cmd == "render":
        out = opts.get("out", os.path.join(HERE, "out")); os.makedirs(out, exist_ok=True)
        for s in slugs:
            _, _, d, g = load(s)
            path = render_gif(g, os.path.join(out, s + ".gif"), d["style"], steps=300, every=3, size=360, title=d["name"])
            print(path)
        return 0
    if cmd == "sheet":
        from PIL import Image, ImageDraw
        out = opts.get("out", os.path.join(HERE, "out")); os.makedirs(out, exist_ok=True)
        S, cols = 240, 6
        rows = (len(R) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * S, rows * S))
        for i, s in enumerate(R):
            gif = os.path.join(out, s + ".gif")
            if not os.path.exists(gif):
                main(["render", s, f"--out={out}"])
            im = Image.open(gif); im.seek(min(60, im.n_frames - 1)); im = im.convert("RGB").resize((S, S))
            ImageDraw.Draw(im).text((4, S - 14), f"{R[s][0]}/{s}", fill=(255, 255, 120))
            sheet.paste(im, ((i % cols) * S, (i // cols) * S))
        sheet.save(os.path.join(out, "contact_sheet.png")); print(os.path.join(out, "contact_sheet.png"))
        return 0
    if cmd == "check":
        bad = 0
        # 1. split is smooth: a half split must change the school, not do nothing (the old step did nothing below 0.5)
        g0 = Genome().with_(split=0.0); g1 = Genome().with_(split=0.45)
        if abs(avg_metrics(g0, seeds=(0,), steps=120)["polar"] - avg_metrics(g1, seeds=(0,), steps=120)["polar"]) < 1e-9:
            print("FAIL split=0.45 behaves exactly like split=0 (the step is back)"); bad += 1
        # 2. every stored score reproduces
        for s in slugs:
            _, _, d, _ = load(s)
            for key in ("name", "genome", "target", "style", "score", "n"):
                if key not in d:
                    print(f"FAIL {s}: missing {key}"); bad += 1
            m, sc = measure(s)
            if abs(sc - d["score"]) > TOL:
                print(f"FAIL {s}: stored score {d['score']:+.3f}, measures {sc:+.3f} (run `refit` or `measure --write`)"); bad += 1
            else:
                print(f"ok   {s:22s} {sc:+.3f}")
        print("PASS" if not bad else f"{bad} failure(s)")
        return 1 if bad else 0
    print(__doc__); return 2


if __name__ == "__main__":
    if "--write" in sys.argv and sys.argv[1] == "measure":   # store the current measurement as the species' record
        for s in [a for a in sys.argv[2:] if not a.startswith("--")] or list(roster()):
            fam, p, d, g = load(s)
            m = avg_metrics(g); d.update(achieved=m, score=score(m, d["target"]))
            json.dump(d, open(p, "w"), indent=2); print(f"{s:22s} {d['score']:+.3f}")
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
