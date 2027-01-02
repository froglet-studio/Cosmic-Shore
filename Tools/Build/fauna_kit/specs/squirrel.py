"""The Squirrel: tufted lobes, quick little hands and a plume of a tail bigger than the rest of it.

THE REAL ANIMAL (Sciurus vulgaris): a small round face with big lamps, long tufts on its lobes in winter, hind limbs folded to spring, and a tail as long and wide as its body.
THE HYPERSEA'S: N = 2, seen from above, stretched out in the leap. The Squirrel vessel shares only the name.

PRISMS: 1 on the flank, 2 down the brush, 1 on the hind limb = 4 a side, + 1 sting = 9.
MOTION (science): a spring from the hind limbs, the tail steering behind.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 27.0
FORE = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.4, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10, start=0.0):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(start + 2 * math.pi * i / n), z + rz * math.sin(start + 2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -9.0], [0, 0, -18.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.6)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 28.0], [0, 0, -LONG - 41.0]], girth=(1.0, 0.3), design="spar", step=2.8, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Mask{k}", None, [P(0.3, -1.8), P(0.3, 7.8), P(1.8, 6.6), P(3.8, 3.4), P(5.4, -0.6), P(5.0, -4.6), P(2.8, -7.2)], (1.1, 0.8), 1.5)
    nib = rib(f"Nib{k}", f"Mask{k}", [K.along(face, 0.44)[0], P(1.2, 6.0), P(0.3, 5.4)], (1.0, 0.8), 0.7)
    lamp = rib(f"Lamp{k}", f"Mask{k}", [K.along(face, 0.02)[0]] + [P(*q) for q in loop(3.2, 0.4, 1.0, 1.2, 9)], (1.1, 1.1), 0.8)
    lobe = rib(f"Lobe{k}", f"Mask{k}", [K.along(face, 0.74)[0], P(7.0, -3.0), P(9.4, -8.6), P(8.0, -9.0), P(9.0, -11.6), P(6.4, -8.4), P(4.4, -6.0)], (1.0, 0.5), 1.3)
    side = rib(f"Side{k}", "Core", [P(0.6, -7.0), P(5.0, -8.6), P(7.0, -12.6), P(7.0, -17.4), P(9.0, -22.6), P(6.4, -26.4), P(0.5, -LONG - 0.4)], (1.2, 0.9), 2.0)
    limbs += [face, nib, lamp, lobe, side]
    plume = [P(0.4, -LONG + 1.0), P(3.0, -LONG - 3.0)]
    for j in range(9):                                                             # the brush: tufts that lie back along it, widest past the middle
        z = -LONG - 5.0 - 3.9 * j
        r = 4.6 + 8.4 * math.sin(math.pi * (j + 1.0) / 10.5) ** 0.8
        plume += [P(r, z - 2.6), P(r - 2.2, z - 2.4)]
    plume += [P(3.4, -LONG - 42.6), P(0.3, -LONG - 43.6)]
    brush = rib(f"Brush{k}", "Core", plume, (1.0, 0.6), 1.9, sway=SWING)
    inner = rib(f"Shade{k}", "Tail", [P(0.3, -LONG - 5.0), P(4.0, -LONG - 13.0), P(6.4, -LONG - 23.0), P(5.4, -LONG - 32.0), P(0.3, -LONG - 39.6)], (0.9, 0.7), 2.4, sway=SWING)
    limbs += [brush, inner]
    fore = K.pawed(f"Fore{k}", side, (0.18, 0.30), [(9.6, -6.6), (11.4, -2.6), (10.6, 1.4)], a, widths=(1.6, 1.1, 1.5), claws=4, reach=2.4, step=1.9, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.62, 0.78), [(13.4, -23.0), (16.4, -18.4), (17.6, -12.6)], a, widths=(2.6, 1.4, 1.7), claws=5, reach=2.6, step=2.1, sway=HIND)
    limbs += fore + hind
    prisms += K.plates(side, (0.40,), (0.5, 1.6, 3.0)) + K.plates(inner, (0.42, 0.68), (0.6, 1.9, 3.8)) + K.plates(hind[0], (0.16,), (0.5, 1.5, 2.8))
membranes += [K.web("Brush0", "Brush1", 3), K.web("Side0", "Side1", 3)]
tip = K.grown("TailTip", "Tail", [[0, 0, -LONG - 41.0], [0, 0, -LONG - 44.4]], girth=(0.3, 0.1), design="spar", step=1.6, sway=SWING)
limbs.append(tip)
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}", f"Lobe{k}",):
        K.fill(outline, limbs, membranes, prisms)
membranes += [K.web("Mask0", "Mask1", 4, every=2.6)]
prisms.append(K.sting(tip, -LONG - 44.0, 5.0))
SKIN = ["Side{k}", "Hind{k}", "Mask{k}", "Lobe{k}", "Lamp{k}", "Nib{k}", "Brush{k}", "Shade{k}"]
FORMS = {
    "Time": K.form(limbs, N, "bough to bough to bough: ribbons off its elbows.", grow=[("stream", "Side{k}", 0.70, (0.9, 0.0, -0.9), 20.0)]),
    "Charge": K.form(limbs, N, "somebody has found the store.", grow=[("blade", "Side{k}", 0.64, (1.0, 0.0, -0.3), 7.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "ready for winter: twice as wide and not sorry.", grow=[("prop", "Side{k}", 0.48, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "the top of the tallest tree: threads drift off its brush.", grow=[("thread", "Shade{k}", 0.60, (0.6, 0.0, -1.0), 24.0)]),
}


SPEC = {
    "species": "Squirrel",
    "premise": "Tufted lobes, quick little hands and a plume of a tail bigger than the rest of it. It is for having hidden something and forgotten where.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 9.0,
    "sway_hz": 1.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sciurus vulgaris (red squirrel)", "kept": ["the great brush of a tail", "tufts on the lobes", "folded hind limbs", "small quick hands"],
              "changed": ["spread flat, so both sides are its top", "a sting past the end of the tail"], "vessel": "no hull is this one: the Squirrel hull is a fast wedge with no brush"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 33.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 1.6, "feel": "Stop, start, stop. It leaps from still and turns in the air with its tail."},
}
