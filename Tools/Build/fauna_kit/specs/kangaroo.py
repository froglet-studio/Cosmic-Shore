"""The Kangaroo: tall upright lobes over a narrow face, tiny forelimbs held in, great folded thighs with feet as long as its back, and a tail like a third limb.

THE REAL ANIMAL (Osphranter rufus): it leaves the ground with both feet at once and lands on the same spring, and the faster it goes the less it costs.
THE HYPERSEA'S: N = 2, seen from above.

PRISMS: 1 on the flank, 2 on the thigh, 1 on the tail = 4 a side, + 1 sting = 9.
MOTION (science): both hind feet together, the tail swinging down as they swing up.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 27.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 8.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -18.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)

HEAVY = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.4, "pow": 1.5, "phase": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 24.0], [0, 0, -LONG - 36.0]], girth=(1.0, 0.4), design="spar", step=2.4, sway=HEAVY)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Face{k}", None, [P(0.3, -1.8), P(0.3, 10.4), P(1.6, 10.0), P(2.2, 7.0), P(3.0, 3.4), P(3.8, 0.4), P(3.2, -2.6), P(1.9, -5.4), P(1.8, -9.0)], (1.1, 0.9), 1.6)
    nib = rib(f"Nib{k}", f"Face{k}", [K.along(face, 0.42)[0], P(1.2, 8.6), P(0.3, 8.2)], (1.3, 1.2), 0.7)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.60)[0]] + [P(*q) for q in loop(1.9, 2.6, 0.7, 1.1, 7)], (1.1, 1.1), 0.8)
    lobe = rib(f"Lobe{k}", f"Face{k}", [K.along(face, 0.70)[0], P(5.0, 2.6), P(9.0, 5.2), P(13.0, 5.6), P(10.8, 2.4), P(7.0, -0.4), P(3.4, -2.2)], (1.1, 0.9), 1.6)
    inner = rib(f"Inner{k}", f"Lobe{k}", [K.along(lobe, 0.16)[0], P(8.0, 3.2), P(11.0, 4.4), P(7.8, 1.4)], (0.8, 0.6), 1.8)
    limbs += [face, nib, lamp, lobe, inner]
    side = rib(f"Side{k}", "Core", [P(0.6, -7.4), P(3.4, -9.4), P(4.0, -13.0), P(5.2, -18.0), P(7.0, -23.0), P(5.8, -27.4), P(3.0, -LONG - 4.0), P(0.6, -LONG - 5.4)], (1.3, 1.0), 1.8)
    limbs.append(side)
    fore = K.pawed(f"Fore{k}", side, (0.16, 0.26), [(6.8, -9.6), (9.0, -6.6), (8.6, -3.4)], a, widths=(1.0, 0.7, 0.9), claws=3, step=1.8, reach=1.3, sway=FORE)
    thigh = rib(f"Thigh{k}", f"Side{k}", [K.along(side, 0.50)[0], P(9.6, -13.0), P(14.0, -12.8), P(16.6, -16.6), P(16.6, -22.0), P(13.4, -26.4), P(6.6, -27.6)], (1.3, 1.0), 1.8, sway=HIND)
    spring = rib(f"Spring{k}", f"Thigh{k}", [K.along(thigh, 0.52)[0], P(16.8, -26.0), P(17.6, -30.4), P(19.6, -31.0), P(21.2, -26.0), P(21.8, -17.0), P(22.0, -8.0), P(21.4, -3.0), P(20.0, -1.0), P(19.0, -4.0), P(18.6, -12.0), P(17.8, -18.0)], (1.2, 1.0), 1.8, sway=HIND)
    toe = rib(f"Toe{k}", f"Spring{k}", [K.along(spring, 0.66)[0], P(23.6, -6.0), P(23.8, -2.4)], (0.9, 0.5), 1.8, sway=HIND)
    ham = rib(f"Ham{k}", f"Thigh{k}", [K.along(thigh, 0.16)[0], P(10.6, -16.4), P(12.8, -19.4), P(11.0, -23.0), P(8.0, -25.0)], (0.9, 0.7), 1.8, sway=HIND)
    shin = rib(f"Shin{k}", f"Thigh{k}", [K.along(thigh, 0.34)[0], P(18.0, -18.0), P(19.6, -24.0), P(19.4, -29.6), P(17.6, -26.4), P(16.4, -21.0)], (1.1, 0.9), 1.8, sway=HIND)
    limbs += fore + [thigh, spring, toe, ham, shin]
    heavy = rib(f"Heavy{k}", "Core", [P(0.6, -LONG + 0.4), P(3.2, -LONG - 6.0), P(2.9, -LONG - 14.0), P(2.2, -LONG - 23.0), P(1.4, -LONG - 32.0), P(0.3, -LONG - 37.4)], (1.4, 1.0), 2.2, sway=HEAVY)
    limbs.append(heavy)
    prisms += K.plates(side, (0.36,), (0.5, 1.5, 3.0)) + K.plates(thigh, (0.36, 0.78), (0.5, 1.6, 3.4)) + K.plates(heavy, (0.34,), (0.5, 1.5, 3.4))
membranes += [K.web("Face0", "Face1", 4), K.web("Side0", "Side1", 4), K.web("Heavy0", "Heavy1", 4), K.web("Thigh0", "Ham0", 2), K.web("Thigh1", "Ham1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Spring{k}", f"Lobe{k}",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 37.8, 4.6))
SKIN = ["Side{k}", "Face{k}", "Nib{k}", "Lamp{k}", "Lobe{k}", "Inner{k}", "Thigh{k}", "Shin{k}", "Spring{k}", "Toe{k}", "Heavy{k}"]
FORMS = {
    "Time": K.form(limbs, N, "one bound, and the plain has moved.", grow=[("stream", "Heavy{k}", 0.5, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "it leans back on its tail, and both feet are free.", grow=[("blade", "Thigh{k}", 0.3, (1.0, 0.0, -0.3), 8.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "lying on one elbow in the shade, too heavy to argue.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 6.0)]),
    "Space": K.form(limbs, N, "a row of pairs of marks, each further apart than the last.", grow=[("thread", "Lobe{k}", 0.45, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Kangaroo",
    "premise": "Tall lobes over a narrow face, tiny forelimbs held in, great folded thighs with long feet, and a tail as heavy as a limb.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 10.4,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Red kangaroo (Osphranter rufus)", "kept": ["the long hind feet and folded thighs", "the tiny forelimbs", "the heavy tail"],
              "changed": ["no up: two faces the same", "a sting at the end of the tail"], "vessel": "no hull bounds"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 36.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Bounds: a long push, a longer glide, and hardly any turn in the air."},
}
