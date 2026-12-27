"""The Zebra: a long dark-nosed face, a stiff crest, and bars that wrap its whole barrel and run down every limb.

THE REAL ANIMAL (Equus quagga): bars run round the barrel, lean back over the hips and circle the limbs; the crest stands straight up; hard round hooves; a thin tail with a tassel.
THE HYPERSEA'S: N = 2, seen from above. Every bar is two edges with skin between, on a bare barrel.

PRISMS: 3 on the flank, 1 on each limb = 5 a side, + 1 sting = 11.
MOTION (science): a gallop, forelimbs and hind limbs in turn.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 46.0
FORE = {"dir": [0, 0, 1], "amp": 4.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -16.0], [0, 0, -31.0], [0, 0, -LONG]], girth=(1.9, 1.0), design="core", step=3.4)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 7.0], [0, 0, -LONG - 15.0]], girth=(0.5, 0.2), design="spar", step=2.4, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Mask{k}", None, [P(0.3, -1.8), P(0.3, 14.0), P(2.0, 13.6), P(2.7, 11.0), P(2.6, 7.0), P(4.0, 2.4), P(4.4, -1.6), P(3.4, -4.6)], (1.1, 0.9))
    nib = rib(f"Nib{k}", f"Mask{k}", [P(0.3, 9.6), P(2.0, 10.0), P(1.7, 12.6), P(0.3, 13.0)], (1.6, 1.6), 1.0)
    lamp = rib(f"Lamp{k}", f"Mask{k}", [K.along(face, 0.72)[0]] + [P(*q) for q in loop(3.0, 2.4, 0.7, 0.9, 8)], (1.0, 1.0), 0.8)
    lobe = rib(f"Lobe{k}", f"Mask{k}", [K.along(face, 0.86)[0], P(5.4, 0.8), P(6.6, 3.0), P(6.0, -0.2), K.along(face, 0.98)[0]], (1.0, 0.8), 1.1)
    throat = rib(f"Throat{k}", "Core", [P(0.5, -4.0), P(3.6, -5.0), P(4.4, -9.0), P(5.6, -13.4), P(0.5, -14.6)], (1.1, 0.9), 1.9)
    side = rib(f"Side{k}", "Core", [P(0.6, -12.6), P(6.0, -14.6), P(7.8, -20.0), P(8.0, -28.0), P(8.4, -36.0), P(6.4, -43.4), P(0.5, -LONG - 0.4)], (1.3, 1.0), 2.4)
    crest = [P(0.3, -1.0)]
    for j in range(5):
        crest += [P(2.2, -2.6 - 2.3 * j), P(0.7, -3.4 - 2.3 * j)]
    crest = rib(f"Crest{k}", "Core", crest + [P(0.3, -14.0)], (0.9, 0.7), 1.1)
    limbs += [face, nib, lamp, lobe, throat, side, crest]
    for j, (z0, out, back, w) in enumerate(((-6.6, 3.0, 0.4, 1.7), (-16.4, 6.0, 0.6, 2.3), (-21.6, 7.4, 1.0, 2.4), (-27.0, 7.7, 2.0, 2.4), (-32.4, 7.9, 3.4, 2.4), (-37.6, 7.4, 4.8, 2.0))):       # solid bars: two edges and the skin between
        one = rib(f"Bar{k}_{j}", "Core", [P(0.3, z0), P(out * 0.55, z0 - back * 0.35), P(out, z0 - back)], (1.2, 1.2), 2.0)
        two = rib(f"Hem{k}_{j}", "Core", [P(0.3, z0 - w), P(out * 0.55, z0 - w - back * 0.35), P(out, z0 - w * 0.75 - back)], (1.2, 1.2), 2.0)
        limbs += [one, two]
        membranes.append(K.web(one, two, 4))
    fore = K.pawed(f"Fore{k}", side, (0.12, 0.26), [(14.4, -10.6), (16.0, -4.6), (17.0, 2.4)], a, widths=(2.4, 1.0, 1.2), claws=0, step=2.3, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.66, 0.82), [(14.6, -45.0), (15.6, -51.0), (18.0, -57.0)], a, widths=(2.7, 1.0, 1.2), claws=0, step=2.4, sway=HIND)
    limbs += fore + hind
    for h, (limb, rows) in enumerate(((fore[0], (0.26, 0.36)), (hind[0], (0.24, 0.34)))):
        for j, t in enumerate(rows):                                               # bars across the limbs
            p, q = K.along(limb, t)[0], K.along(limb, 1.0 - t)[0]
            mid = [(p[c] + q[c]) / 2 for c in range(3)]
            limbs.append(dict(rib(f"Band{k}_{h}{j}", limb["name"], [p, mid, q], (1.6, 1.6), 1.6, sway=limb.get("sway"))))
    prisms += K.plates(side, (0.32, 0.46, 0.60), (0.6, 1.9, 3.8)) + K.plates(fore[0], (0.16,), (0.6, 1.6, 3.2)) + K.plates(hind[0], (0.16,), (0.6, 1.6, 3.2))
    limbs.append(rib(f"Tuft{k}", "Tail", [P(0.3, -LONG - 9.0), P(1.8, -LONG - 13.0), P(1.4, -LONG - 18.4), P(0.3, -LONG - 14.8)], (0.7, 0.4), 1.6, sway=SWING))
tip = K.grown("TailTip", "Tail", [[0, 0, -LONG - 15.0], [0, 0, -LONG - 19.0]], girth=(0.3, 0.1), design="spar", step=1.6, sway=SWING)
limbs.append(tip)
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
membranes += [K.web("Side0", "Side1", 4, every=2.6), K.web("Mask0", "Mask1", 4, every=2.6)]
prisms.append(K.sting(tip, -LONG - 18.6, 5.0))
SKIN = ["Side{k}", "Hind{k}", "Mask{k}", "Lobe{k}", "Lamp{k}", "Nib{k}", "Throat{k}", "Crest{k}", "Tuft{k}"] + [f"{n}{{k}}_{j}" for n in ("Bar", "Hem") for j in range(6)] + [f"Band{{k}}_{h}{j}" for h in range(2) for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "the whole herd turning at once.", grow=[("stream", "Side{k}", 0.66, (0.9, 0.0, -0.9), 22.0)]),
    "Charge": K.form(limbs, N, "ears flat, and both hind hooves off the ground.", grow=[("blade", "Side{k}", 0.52, (1.0, 0.0, -0.3), 7.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "after the rains, round as a drum.", grow=[("prop", "Side{k}", 0.46, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "heat over the flats: where do the bars end?", grow=[("thread", "Tuft{k}", 0.60, (0.6, 0.0, -1.0), 24.0)]),
}


SPEC = {
    "species": "Zebra",
    "premise": "Bars round its barrel and down every limb, and a stiff crest. It is for running among others like it until nobody can say which one it was.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 14.4,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Equus quagga (plains zebra)", "kept": ["bars that lean back over the hips", "the standing crest", "the dark nose", "hard round hooves"],
              "changed": ["spread flat, so both sides are its top", "a sting past the tassel"], "vessel": "no hull is a zebra"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 42.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Fast and straight, with a hard swerve when you ask for it."},
}
