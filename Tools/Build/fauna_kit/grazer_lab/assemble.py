#!/usr/bin/env python3
"""Merge learned + designed results into a bestiary (JSON + Markdown) and render visuals."""
import glob
import json
import os
import sys

import imageio.v2 as imageio
import numpy as np
from PIL import Image

import designed_fauna as df
import grazer_lab as gl
from render import frame_img

out = sys.argv[1]
os.makedirs(f"{out}/gifs", exist_ok=True)

# ---------- learned
learned = [json.load(open(p)) for p in sorted(glob.glob("out/*.json"))]
stills = []
for r in learned:
    g = (r["hidden"], tuple(r["genome"]))
    _, fr = gl.run_episode(r["species"], g, 101, record=True)
    imgs = [frame_img(f, f"{r['species']} t={i*2}") for i, f in enumerate(fr)]
    imageio.mimsave(f"{out}/gifs/learned_{r['species']}.gif", [np.array(i) for i in imgs], duration=0.08, loop=0)
    stills.append(imgs[-1])

# ---------- designed
cells = {}
for p in glob.glob("dout/arch_*.json"):
    d = json.load(open(p))
    for e in d["archive"]:
        k = tuple(e["cell"])
        if k not in cells or e["fit"] > cells[k]["fit"]:
            cells[k] = e
designed = []
for i, (k, e) in enumerate(sorted(cells.items(), key=lambda kv: (kv[0][2], kv[0][0], kv[0][1]))):
    t = df.traits(e["g"]); m = e["m"]; sig = k[2]
    designed.append(dict(name=df.name_of(e["g"], sig, i), niche=dict(depth_bin=k[0], cohesion_bin=k[1], signature=sig),
                         fitness=round(e["fit"], 3), metrics={a: round(b, 3) for a, b in m.items()},
                         traits={a: (round(b, 3) if isinstance(b, float) else b) for a, b in t.items()},
                         rule_params=[round(x, 3) for x in e["g"]["p"]], body=df.body_plan(t, m),
                         game=df.game_hooks(t, m, sig)))
# render one GIF per signature (best in it) + stills of all
dstills = []
best_by_sig = {}
for d, (k, e) in zip(designed, sorted(cells.items(), key=lambda kv: (kv[0][2], kv[0][0], kv[0][1]))):
    _, fr = gl.run_episode("designed", ("rule", np.array(e["g"]["p"])), 101, record=True, traits=df.traits(e["g"]))
    dstills.append(frame_img(fr[-1], d["name"]))
    if k[2] not in best_by_sig or e["fit"] > best_by_sig[k[2]][0]:
        best_by_sig[k[2]] = (e["fit"], d["name"], fr)
for sig, (_, nm, fr) in best_by_sig.items():
    imgs = [frame_img(f, f"{nm} t={i*2}") for i, f in enumerate(fr)]
    imageio.mimsave(f"{out}/gifs/designed_{nm.replace(' ', '_')}.gif", [np.array(i) for i in imgs], duration=0.08, loop=0)


def sheet(ims, path, cols=6):
    if not ims:
        return
    w, h = ims[0].size
    w2, h2 = w // 2, h // 2
    rows = (len(ims) + cols - 1) // cols
    s = Image.new("RGB", (cols * w2, rows * h2))
    for i, im in enumerate(ims):
        s.paste(im.resize((w2, h2)), ((i % cols) * w2, (i // cols) * h2))
    s.save(path)


sheet(stills, f"{out}/learned_contact_sheet.png", cols=4)
sheet(dstills, f"{out}/designed_contact_sheet.png", cols=8)

for r in learned:
    r.pop("genome", None)
json.dump(dict(learned=learned, designed=designed), open(f"{out}/bestiary.json", "w"), indent=1)

L = ["# Burrowing grazer fauna: bestiary", "",
     f"{len(learned)} learned species (evolved neural controllers, ParetoSearch over score vs params) and "
     f"{len(designed)} designed species (procedural rule controllers, MAP-Elites over depth x cohesion x signature).",
     "", "Legend for GIFs: green = flora, brown = tunnels/soil, cream dots = fauna on the surface, red dots = fauna underground.",
     "", "## Learned species", "",
     "| Species | Held-out score | Train score | Params (hidden) | Signature metrics |", "|---|---|---|---|---|"]
for r in sorted(learned, key=lambda r: -r["heldout_score"]):
    sig = ", ".join(f"{k} {r['heldout_metrics'][k]}" for k in r["weights"])
    L.append(f"| **{r['species']}** | {r['heldout_score']:.3f} | {r['train_score']:.3f} | {int(r['params'])} ({r['hidden']}) | {sig} |")
L += [""]
for r in learned:
    L.append(f"- **{r['species']}**: {r['desc']}")
L += ["", "## Designed species", ""]
by_sig = {}
for d in designed:
    by_sig.setdefault(d["niche"]["signature"], []).append(d)
for sig, ds in sorted(by_sig.items()):
    L += [f"### {df.ROLE[sig]}s ({sig}, {len(ds)} species)", ""]
    for d in sorted(ds, key=lambda d: -d["fitness"]):
        b = d["body"]
        L.append(f"- **{d['name']}**, fitness {d['fitness']}, {int(d['metrics']['depth']*100)}% of time underground, "
                 f"group of {b['group_size']}, {b['size_m']} m, {b['segments']} segments, {b['limbs']} limbs, "
                 f"{b['forelimb']}, {b['snout']}, {b['plating']}{', seed pouch' if b['pouch'] else ''}. "
                 f"In game it {d['game']['protect_mode']}.")
    L.append("")
open(f"{out}/BESTIARY.md", "w").write("\n".join(L))
print(len(learned), len(designed))
