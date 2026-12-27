"""The Camel: a long bent neck, two shaggy humps one behind the other, and broad two-toed pads.

THE REAL ANIMAL (Camelus bactrianus): two humps of fat with a crest of hair on each, a long neck with a beard down its throat, a small face with a split lip, and feet like cushions.
THE HYPERSEA'S: N = 2, seen from above and spread like a hide; each hump is a filled ring with its crest inside it.

PRISMS: 4 down the flank, 1 on each limb = 6 a side, + 1 sting = 13.
MOTION (science): it paces: both limbs of one side together, so the whole body rolls.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 58.0
FORE = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.4, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10, start=0.0):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(start + 2 * math.pi * i / n), z + rz * math.sin(start + 2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -24.0], [0, 0, -44.0], [0, 0, -LONG]], girth=(1.8, 1.0), design="core", step=3.6)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 7.0], [0, 0, -LONG - 14.0]], girth=(0.6, 0.2), design="spar", step=2.4, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Mask{k}", None, [P(0.3, -1.8), P(0.3, 9.0), P(2.6, 10.6), P(3.6, 7.6), P(2.9, 4.0), P(4.4, 0.4), P(4.0, -4.0), P(2.4, -7.0)], (1.2, 0.9))
    nib = rib(f"Nib{k}", f"Mask{k}", [K.along(face, 0.42)[0], P(2.4, 7.4), P(1.2, 6.6), P(1.4, 8.4)], (0.9, 0.8), 0.9)
    lamp = rib(f"Lamp{k}", f"Mask{k}", [K.along(face, 0.02)[0]] + [P(*q) for q in loop(2.9, 0.8, 0.8, 1.1, 8)], (1.0, 1.0), 0.8)
    lobe = rib(f"Lobe{k}", f"Mask{k}", [K.along(face, 0.80)[0], P(6.4, -3.0), P(8.2, -5.6), P(5.6, -5.8), K.along(face, 0.88)[0]], (0.9, 0.7), 1.2)
    neck = rib(f"Neck{k}", "Core", [P(0.6, -5.4), P(3.0, -9.0), P(3.6, -15.0), P(5.0, -21.0), P(8.4, -25.0)], (1.2, 1.0), 2.2)
    side = rib(f"Side{k}", "Core", [P(0.6, -22.0), P(9.0, -24.4), P(13.0, -30.0), P(13.6, -39.0), P(12.4, -48.0), P(9.4, -55.4), P(0.5, -LONG - 0.4)], (1.4, 1.0), 2.6)
    limbs += [face, nib, lamp, lobe, neck, side]
    for h, (z, r) in enumerate(((-32.6, 7.6), (-47.4, 7.2))):                                          # the two humps, each a shaggy ring with its crest
        hump = rib(f"Hump{k}_{h}", "Core", [P(0.5, z + 6.8), P(r * 0.66, z + 5.4), P(r, z), P(r * 0.66, z - 5.4), P(0.5, z - 6.8)], (1.5, 1.5), 1.9)
        crest = rib(f"Crest{k}_{h}", f"Hump{k}_{h}", [K.along(hump, 0.0)[0], P(r * 0.36, z + 3.0), P(r * 0.44, z), P(r * 0.36, z - 3.0), P(0.5, z - 5.0)], (0.9, 0.9), 1.7)
        limbs += [hump, crest]
    for j, (z, r) in enumerate(((-8.4, 3.0), (-12.4, 3.4), (-16.4, 4.0))):                            # the beard down the neck
        limbs.append(rib(f"Tuft{k}_{j}", f"Neck{k}", [K.along(neck, 0.20 + 0.20 * j)[0], P(r + 2.6, z - 2.0), P(r + 0.8, z - 3.0)], (0.9, 0.3), 1.4))
    fore = K.pawed(f"Fore{k}", side, (0.20, 0.30), [(18.0, -23.0), (21.0, -13.0), (20.6, -3.0)], a, widths=(2.6, 1.7, 3.0), claws=2, reach=1.6, step=2.8, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.70, 0.80), [(17.6, -58.0), (20.6, -67.0), (20.0, -76.0)], a, widths=(2.8, 1.7, 3.0), claws=2, reach=1.6, step=2.8, sway=HIND)
    limbs += fore + hind
    prisms += K.plates(side, (0.16, 0.42, 0.56, 0.68), (0.6, 1.9, 4.0)) + K.plates(fore[0], (0.18,), (0.6, 1.7, 3.6)) + K.plates(hind[0], (0.18,), (0.6, 1.7, 3.6))
    limbs.append(rib(f"Tassel{k}", "Tail", [P(0.2, -LONG - 9.0), P(1.9, -LONG - 11.6), P(1.6, -LONG - 14.6), P(0.2, -LONG - 16.0)], (0.8, 0.4), 1.4, sway=SWING))
membranes += [K.web("Hump0_0", "Hump1_0", 4), K.web("Hump0_1", "Hump1_1", 4), K.web("Neck0", "Neck1", 3), K.web("Mask0", "Mask1", 3)]
tip = K.grown("TailTip", "Tail", [[0, 0, -LONG - 14.0], [0, 0, -LONG - 17.0]], girth=(0.3, 0.1), design="spar", step=1.6, sway=SWING)
limbs.append(tip)
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}", f"Lobe{k}",):
        K.fill(outline, limbs, membranes, prisms)
membranes += [K.web("Side0", "Side1", 4, every=2.6)]
prisms.append(K.sting(tip, -LONG - 16.6, 5.0))
SKIN = ["Side{k}", "Hind{k}", "Mask{k}", "Lobe{k}", "Lamp{k}", "Nib{k}", "Neck{k}", "Tassel{k}"] + [f"{n}{{k}}_{h}" for n in ("Hump", "Crest") for h in (0, 1)]
FORMS = {
    "Time": K.form(limbs, N, "the long pacing run: dust behind both flanks.", grow=[("stream", "Side{k}", 0.24, (0.8, 0.0, -1.0), 26.0)]),
    "Charge": K.form(limbs, N, "in a temper: hooked elbows and barbed shins.", grow=[("blade", "Hind{k}", 0.40, (0.8, 0.0, -0.8), 9.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "loaded for forty days: braced and full.", grow=[("prop", "Side{k}", 0.46, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a small shape on a far ridge: threads trail from its coat.", grow=[("thread", "Side{k}", 0.70, (0.4, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Camel",
    "premise": "A long bent neck, two shaggy humps one behind the other, and broad two-toed pads. It is for going on after everything else has stopped.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 11.6,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Camelus bactrianus (two-humped camel)", "kept": ["two humps", "the long neck with a beard under it", "a split lip and long lashes", "broad two-toed pads"],
              "changed": ["spread flat, so both sides are its top", "a sting past the end of the tail"], "vessel": "no hull is a camel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 27.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 1.6, "feel": "A rolling pace that never seems fast and never stops."},
}
