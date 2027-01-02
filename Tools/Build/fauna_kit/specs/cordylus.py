"""The Cordylus: a girdled lizard. Rings of keeled square scales from the neck to the end of a thick thorny tail, every ring ending in a point on each side, a broad flat three-cornered face, and short stout limbs.

THE REAL ANIMAL (Ouroborus cataphractus): when it is frightened it takes its own tail in its mouth and becomes a ring of thorns.
THE HYPERSEA'S: N = 2, seen from above. The Moloch's thorns are tall and scattered; these are in rows, like tiles.

PRISMS: 4 on the girdles and 1 on the hind limb a side, + 1 sting = 11.
MOTION (science): a slow bend that runs from shoulder to tail, the rings sliding on one another.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 46.0
FORE = {"dir": [0, 0, 1], "amp": 3.2, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -30.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

BEND = {"dir": [0, 1, 0], "amp": 2.6, "waves": 0.7, "pow": 1.8}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 28.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []
rope = tail
tail = K.grown("Tip", "Tail", [[0, 0, -LONG - 28.0], [0, 0, -LONG - 32.0], [0, 0, -LONG - 36.0]], girth=(0.7, 0.2), design="spar", step=2.0, sway=SWING)
limbs.append(rope)
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Cap{k}", None, [P(0.3, -1.8), P(0.3, 9.4), P(2.6, 8.4), P(5.4, 4.0), P(8.0, -2.4), P(9.0, -6.4), P(6.0, -8.0), P(0.4, -8.6)], (1.7, 1.3), 1.7)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(face, 0.48)[0]] + [P(*q) for q in loop(4.6, 1.6, 0.9, 1.2, 8)], (1.4, 1.3), 0.9)
    plate = rib(f"Plate{k}", f"Cap{k}", [K.along(face, 0.02)[0], P(2.0, -0.6), P(2.6, -3.4), P(0.4, -4.6)], (1.1, 0.9), 1.4)
    limbs += [face, lamp, plate]
    side = rib(f"Side{k}", "Core", [P(0.5, -8.8), P(6.0, -10.0), P(8.0, -15.0), P(9.6, -24.0), P(9.0, -33.0), P(6.0, -40.0), P(1.0, -LONG)], (1.2, 1.0), 2.2, sway=BEND)
    limbs.append(side)
    for j in range(8):          # the girdles: a bent row right across the back, ending in a thorn that stands off the flank
        z = -11.6 - 4.0 * j
        s = min((i / 200 for i in range(20, 190)), key=lambda s: abs(K.along(side, s)[0][2] - z) + (0 if K.rz(K.along(side, s)[0])[0] > 5 else 9))
        q = K.rz(K.along(side, s)[0])
        limbs.append(rib(f"Girdle{k}_{j}", f"Side{k}", [K.along(side, s)[0], P(q[0] + 2.9, q[1] - 2.6), P(q[0] - 0.4, q[1] - 2.7), P(q[0] * 0.62, q[1] - 1.7), P(q[0] * 0.34, q[1] - 2.5), P(0.2, q[1] - 1.6)], (1.5, 1.0), 1.7, sway=BEND))
    whorls = []
    for j in range(9):          # the tail: ring after ring of thorns, each a small collar
        z = -LONG + 1.0 - 3.3 * j
        w = 5.2 - 0.40 * j
        whorls.append(rib(f"Whorl{k}_{j}", "Tail" if j else "Core", [[0, 0, min(z, -LONG) if j else z], P(w * 0.72, z + 0.2), P(w + 2.4, z - 3.4), P(w * 0.62, z - 2.6), [0, 0, z - 2.7]], (1.4, 1.0), 1.6, sway=SWING))
    limbs += whorls
    fore = K.pawed(f"Fore{k}", side, (0.12, 0.24), [(14.6, -13.0), (18.6, -8.0), (20.6, -4.6)], a, widths=(2.2, 1.5, 1.5), claws=4, step=2.4, reach=2.8, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.70, 0.82), [(14.6, -37.6), (18.0, -43.0), (20.6, -46.4)], a, widths=(2.5, 1.6, 1.6), claws=4, step=2.4, reach=2.8, sway=HIND)
    limbs += fore + hind
    prisms += [p for j in (1, 3, 5) for p in K.plates(K.find(limbs, f"Girdle{k}_{j}"), (0.52,), (0.5, 1.5, 3.2))] + K.plates(whorls[3], (0.36,), (0.5, 1.3, 2.8)) + K.plates(hind[0], (0.18,), (0.5, 1.5, 3.0))
membranes += [K.web("Cap0", "Cap1", 3)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
membranes += [K.web("Side0", "Side1", 4, every=2.6)]
prisms.append(K.sting(tail, -LONG - 35.6, 5.0))
SKIN = ["Lamp{k}", "Plate{k}"] + [f"Girdle{{k}}_{j}" for j in range(8)] + [f"Whorl{{k}}_{j}" for j in range(9)]
FORMS = {
    "Time": K.form(limbs, N, "into the crack in the rock before you turned round.", grow=[("stream", "Hind{k}", 0.45, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "its tail in its mouth, and thorns all the way round.", grow=[("blade", "Side{k}", 0.5, (1.0, 0.0, -0.3), 4.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a wall of tiles, breathing.", grow=[("prop", "Side{k}", 0.42, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a ring with no beginning.", grow=[("thread", "Side{k}", 0.45, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Cordylus",
    "premise": "Rings of keeled tiles from its neck to the end of a thick thorny tail, and a flat three-cornered face. Frighten it and it will take its tail in its mouth and be a circle until you leave.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 9.4,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Armadillo girdled lizard (Ouroborus cataphractus)", "kept": ["rows of keeled tiles", "the thorny ringed tail", "the flat three-cornered face", "short stout limbs"],
              "changed": ["no up: two faces the same", "a sting past the last ring"], "vessel": "no hull is tiled"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 26.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.4, "feel": "Low, quick and heavy. It stops dead, and then it is not where it was."},
}
