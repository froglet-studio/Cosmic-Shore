"""The Gerris: a pond skater, four long legs and a rumour of a body.

THE REAL ANIMAL (Gerris lacustris): a bug that lives on the skin of still water without ever going through it. Its feet are covered in hairs so fine that they hold air, so it stands in four dents. The middle legs row, the hind legs steer, and the short front pair grabs. It feels a drowning fly as a ripple, and gets there first.
THE HYPERSEA'S: N = 2. In one plane, a body like a splinter, two enormous rowing legs, two enormous steering legs, a short pair folded in front, and at the end of each long foot the ring it presses into the water. In the other, almost nothing: a low keel.

PRISMS: 2 on each rowing leg (4) + 2 on each steering leg (4) + 1 on each side (2) + 1 sting = 11.
MOTION (science): it stands still. Then it is standing still somewhere else.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 88.0
FORE = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -28.0], [0, 0, -40.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

SKATE = {"dir": [0, 0, 1], "amp": 13.0, "waves": 0.15, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 22.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 10.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the keel
    face = rib(f"Face{k}", None, [P(1.8, 8.4), P(4.4, 11.0), P(6.4, 14.0), P(5.0, 17.4), P(2.0, 20.0), P(0.3, 23.0)], (2.0, 1.2), 2.0)
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.44)[0]] + [P(*q) for q in loop(5.8, 14.2, 1.7, 1.9, 8)], (1.6, 1.6), 1.2))
    limbs.append(rib(f"Feeler{k}", f"Face{k}", [K.along(face, 0.76)[0], P(9.0, 23.0), P(17.0, 21.4)], (1.3, 0.4), 3.0))
    side = rib(f"Side{k}", None, [P(1.8, 8.4), P(5.4, 4.0), P(7.4, -8.0), P(7.0, -24.0), P(5.0, -42.0), P(3.6, -54.0), P(0.6, -60.0)], (2.3, 1.4), 3.0)
    limbs.append(side)
    prisms += K.plates(side, (0.62,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Grab{k}", f"Side{k}", [K.along(side, 0.12)[0], P(15.0, 9.0), P(13.0, 19.0), P(8.0, 21.6)], (2.2, 0.6), 2.8))          # the short pair that grabs
    for name, t, pts, ph in (("Row", 0.24, ((28.0, -2.0), (54.0, 6.0), (80.0, -2.0), (96.0, -12.0)), 0.0), ("Steer", 0.34, ((26.0, -28.0), (48.0, -48.0), (66.0, -72.0), (76.0, -90.0)), 2.4)):
        leg = rib(f"{name}{k}", f"Side{k}", [K.along(side, t)[0]] + [P(*q) for q in pts], (2.8, 0.7), 3.4, sway=dict(SKATE, phase=ph))
        limbs.append(leg)
        prisms += K.plates(leg, (0.14, 0.34) if name == "Row" else (0.28, 0.54), (0.5, 1.9, 4.6))
        w = K.along(leg, 0.97)[0]
        r0, z0 = K.rz(w)[0], w[2] + S
        for i, R in enumerate((5.4, 9.4)):          # the dent it stands in, as rings on water
            c = [Q(0.0, 0.0)] and [K.polar(r0 + R * math.cos(b), a, z0 - S + R * math.sin(b)) for b in [2 * math.pi * m / 14 for m in range(15)]]
            limbs.append(rib(f"{name}Ring{k}_{i}", f"{name}{k}", [w] + c, (0.9, 0.9), 3.4, sway=dict(SKATE, phase=ph)))
    keel = rib(f"Case{k}", None, [Q(1.8, 8.4), Q(4.6, -2.0), Q(4.8, -24.0), Q(2.6, -44.0), Q(0.8, -58.0)], (1.7, 1.2), 4.4)
    limbs.append(keel)
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 21.6, 5.0))
K.stout_all(["Steer#", "Row#"], limbs, membranes, N, (1.8, 1.4), every=6.0)          # wide enough to see in the game
SKIN = ["Lamp{k}", "Case{k}", "Feeler{k}"] + [f"{n}Ring{{k}}_{i}" for n in ("Row", "Steer") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "it is standing still somewhere else.", grow=[("stream", "Steer{k}", 0.9, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "it felt you land. It is nearly there.", grow=[("blade", "Grab{k}", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Feeler{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "four dents, and it has not gone through.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the ripple goes out. It follows the ripple.", grow=[("thread", "Row{k}", 0.9, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Gerris",
    "premise": "Four long legs and a rumour of a body. It felt you land.",
    "role": "predator",
    "symmetry": N,
    "lead": 13.6,
    "sway_hz": 1.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Common pond skater (Gerris lacustris)", "kept": ["two rowing legs and two steering legs, all enormous", "a body like a splinter", "a short pair in front for grabbing"],
              "changed": ["it carries the rings of the water with it", "a sting behind the splinter"], "vessel": "no hull stands on the surface of anything"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 26.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Stand. Be elsewhere. Stand."},
}
