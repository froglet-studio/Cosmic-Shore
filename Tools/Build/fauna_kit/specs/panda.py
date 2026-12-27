"""The Panda: a great round pale face with two dark patches, two round lobes, and a dark band over the shoulders into dark limbs.

THE REAL ANIMAL (Ailuropoda melanoleuca): the widest face of any bear, eye patches that slope down and out, small round black ears, a black yoke that runs into both forelimbs, a white barrel and black hind limbs.
THE HYPERSEA'S: N = 2, seen from above. The dark parts are drawn double, the pale parts as bare outline.

PRISMS: 1 on the yoke, 2 on the barrel, 1 on each limb = 5 a side, + 1 sting = 11.
MOTION (science): a rolling, pigeon-toed walk.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 38.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -13.0], [0, 0, -26.0], [0, 0, -LONG]], girth=(2.0, 1.1), design="core", step=3.0)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 3.0], [0, 0, -LONG - 5.4]], girth=(0.6, 0.2), design="spar", step=1.6, sway=SWING)
limbs, membranes, prisms = [], [], []


def dark(name, limb, a, sway, inset=0.62):
    """The same limb again inside itself: a dark limb is a double line."""
    pts = [K.along(limb, i / 16)[0] for i in range(17)]
    mid = [sum(p[c] for p in pts) / len(pts) for c in range(3)]
    ring = [K.along(limb, 0.02)[0]] + [[mid[c] + (p[c] - mid[c]) * inset for c in range(3)] for p in pts[1:-1]] + [K.along(limb, 0.98)[0]]
    return rib(name, limb["name"], ring, (1.3, 1.1), 2.2, sway=sway)


for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Mask{k}", None, [P(0.3, -1.8), P(0.3, 9.6), P(2.8, 9.4), P(4.0, 7.2), P(7.2, 4.8), P(9.4, 0.4), P(9.4, -4.6), P(6.6, -8.6)], (1.2, 1.0))
    nib = rib(f"Nib{k}", f"Mask{k}", [P(0.3, 9.2), P(1.6, 8.8), P(1.0, 7.4), P(0.3, 7.0)], (1.4, 1.2), 0.8)
    patch = rib(f"Patch{k}", f"Mask{k}", [K.along(face, 0.62)[0], P(4.4, 4.4), P(2.6, 3.8), P(2.2, 1.6), P(3.8, -0.8), P(5.8, -1.6), P(6.8, 0.2), P(6.0, 2.6), P(4.4, 4.4)], (1.8, 1.8), 1.0)
    lamp = rib(f"Lamp{k}", f"Patch{k}", [P(2.6, 1.8)] + [P(*q) for q in loop(4.2, 1.6, 0.9, 1.0, 8)], (1.2, 1.2), 0.8)
    lobe = rib(f"Lobe{k}", f"Mask{k}", [K.along(face, 0.86)[0], P(10.8, -1.4), P(12.4, -3.0), P(12.2, -5.4), P(10.0, -6.2), K.along(face, 0.96)[0]], (1.8, 1.6), 1.1)
    inner = rib(f"Inner{k}", f"Lobe{k}", [K.along(lobe, 0.30)[0], P(11.2, -3.2), P(11.0, -4.6), P(9.8, -4.8), K.along(lobe, 0.84)[0]], (1.6, 1.6), 1.0)
    side = rib(f"Side{k}", "Core", [P(0.6, -9.0), P(8.4, -10.4), P(12.0, -14.6), P(14.0, -21.4), P(14.2, -28.0), P(10.8, -34.6), P(0.5, -LONG - 0.4)], (1.2, 1.0), 2.4)
    yoke = rib(f"Yoke{k}", "Core", [P(0.5, -10.6), P(6.0, -11.8), P(11.4, -14.8), P(12.6, -18.6), P(7.0, -17.6), P(0.5, -16.8)], (1.8, 1.6), 1.8)
    bar = rib(f"Bar{k}", "Core", [P(0.5, -13.6), P(6.0, -14.6), P(11.6, -16.8)], (1.6, 1.4), 1.8)
    limbs += [face, nib, patch, lamp, lobe, inner, side, yoke, bar]
    fore = K.pawed(f"Fore{k}", side, (0.20, 0.36), [(17.0, -10.6), (20.0, -5.4), (19.6, 0.0)], a, widths=(3.4, 2.9, 3.0), claws=5, reach=2.4, step=2.3, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.70, 0.84), [(16.4, -38.0), (18.4, -42.6), (18.0, -47.4)], a, widths=(3.4, 2.8, 2.9), claws=5, reach=1.8, step=2.3, sway=HIND)
    limbs += fore + hind + [dark(f"Dusk{k}_0", fore[0], a, FORE), dark(f"Dusk{k}_1", hind[0], a, HIND)]
    prisms += K.plates(yoke, (0.36,), (0.6, 1.9, 3.8)) + K.plates(side, (0.48, 0.62), (0.6, 2.0, 4.0)) + K.plates(fore[0], (0.18,), (0.6, 1.8, 3.4)) + K.plates(hind[0], (0.18,), (0.6, 1.8, 3.4))
    limbs.append(rib(f"Tuft{k}", "Core", [P(0.4, -LONG + 0.4), P(2.4, -LONG - 1.4), P(1.8, -LONG - 4.6), P(0.3, -LONG - 5.8)], (0.7, 0.5), 1.4))
membranes += [K.web("Yoke0", "Yoke1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}", f"Lobe{k}", f"Patch{k}",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 6.0, 5.0))
SKIN = ["Side{k}", "Hind{k}", "Mask{k}", "Lobe{k}", "Inner{k}", "Lamp{k}", "Patch{k}", "Nib{k}", "Yoke{k}", "Bar{k}", "Dusk{k}_0", "Dusk{k}_1", "Tuft{k}"]

K.stout_all(["Side#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "rolling down the hill, for no reason.", grow=[("stream", "Side{k}", 0.66, (0.9, 0.0, -0.9), 20.0)]),
    "Charge": K.form(limbs, N, "that was its bamboo.", grow=[("blade", "Side{k}", 0.56, (1.0, 0.0, -0.3), 7.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "sixteen hours of eating later.", grow=[("prop", "Side{k}", 0.48, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "mist between the stems, and it asleep in it.", grow=[("thread", "Side{k}", 0.70, (0.8, 0.0, -0.8), 22.0)]),
}


SPEC = {
    "species": "Panda",
    "premise": "A great round face with two dark patches, and dark limbs hung from a dark yoke. It is for sitting down in the middle of things.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 10.6,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ailuropoda melanoleuca (giant panda)", "kept": ["the sloping eye patches", "round dark lobes", "the yoke across the shoulders", "the wide flat face"],
              "changed": ["spread flat, so both sides are its top", "a sting past the stub of a tail"], "vessel": "no hull is a panda"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 26.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 3.6, "speed_ease": 1.4, "feel": "Heavy, round and in no hurry. It will roll if you let it."},
}
