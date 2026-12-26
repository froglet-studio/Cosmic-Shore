"""The Pegasus: the seamoth, a fish in armour that walks along the bottom on its wings.

THE REAL ANIMAL (Pegasus volitans): bony rings all the way down, a long flat snout, and great pectoral fins it spreads like a moth. It sheds its skin in one piece.
THE HYPERSEA'S: N = 2, seen from above. A flat ribbed snout, a square armoured body, two broad fans of wings with stiff rays, a tail in rings.

PRISMS: 3 along each wing (6) + 4 down the armour a side (8) + 1 sting = 15.
MOTION (science): the wings hold out flat and tilt; it goes by in small shuffles.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 78.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -26.0], [0, 0, -52.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

FANNED = {"dir": [0, 1, 0.3], "amp": 5.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 11.0], [0, 0, -LONG - 23.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    snout = rib(f"Snout{k}", None, [P(1.8, 10.4), P(3.0, 16.0), P(2.6, 23.0), P(3.8, 30.0), P(3.0, 34.0), P(0.3, 35.0)], (1.8, 1.5), 1.7)          # a flat paddle of a nose
    face = rib(f"Face{k}", None, [P(1.8, 10.4), P(6.4, 10.4), P(8.4, 6.0), P(8.0, 0.0)], (2.0, 1.8), 1.6)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.40)[0]] + [P(*q) for q in loop(8.6, 9.6, 1.7, 1.8, 8)], (1.5, 1.5), 0.9)
    side = rib(f"Side{k}", f"Face{k}", [K.along(face, 0.98)[0], P(13.4, -4.0), P(15.0, -14.0), P(12.0, -26.0), P(6.0, -33.0), P(4.6, -46.0), P(3.0, -60.0), P(1.6, -66.0)], (2.2, 1.8), 1.9)          # a square box, then a thin ringed tail
    limbs += [snout, face, lamp, side]
    for j in range(4):          # ribs across the snout
        z = 16.0 + 4.4 * j
        limbs.append(rib(f"Rung{k}_{j}", f"Snout{k}", [K.along(snout, 0.26 + 0.155 * j)[0], P(0.3, 16.6 + 4.2 * j)], (0.9, 0.9), 1.6))
    for j in range(6):          # armour rings all the way down
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (-6.0, -15.0, -24.0, -36.0, -46.0, -56.0)[j] - S, 0.75, (1.5, 1.5), 2.6))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -19.0, -LONG + 10.0, step=3.0))
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.10 * r)
    root = K.along(side, 0.12)[0]
    for j in range(7):          # stiff rays in a broad fan
        d = 0.52 - 0.24 * j
        l = 36.0 - 0.5 * (j - 3) ** 2
        r1, z1 = 13.0 + l * math.cos(d), -5.0 + l * math.sin(d)
        limbs.append(rib(f"Vane{k}_{j}", f"Side{k}", [root, U((13.0 + r1) / 2, (-5.0 + z1) / 2 + 1.0), U(r1, z1)], (1.7, 1.0) if j else (2.6, 1.2), 2.6, sway=FANNED))
    membranes += [K.web(f"Vane{k}_{j}", f"Vane{k}_{j + 1}", 2) for j in range(6)]
    fan = [rib(f"Fan{k}_{j}", f"Side{k}", [K.along(side, 0.98)[0], P(2.0 + 3.0 * j, -72.0), P(1.4 + 6.4 * j, -80.0 + 1.6 * j)], (1.4, 0.8), 1.9, sway=SWING) for j in range(2)]
    limbs += fan
    membranes.append(K.web(f"Fan{k}_0", f"Fan{k}_1", 2))
    prisms += K.plates(limbs[[h["name"] for h in limbs].index(f"Vane{k}_0")], (0.36, 0.60, 0.82), (0.5, 1.7, 4.0)) + K.plates(side, (0.24, 0.40, 0.60, 0.78), (0.5, 1.8, 4.0))
membranes += [K.web("Side0", "Side1", 2), K.web("Snout0", "Snout1", 2)]
prisms.append(K.sting(tail, -LONG - 22.6, 5.0))
SKIN = ["Ridge{k}", "Lamp{k}"] + [f"Rung{{k}}_{j}" for j in range(4)] + [f"Hoop{{k}}_{j}" for j in range(6)] + [f"Fan{{k}}_{j}" for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "it could swim. It has decided to walk.", grow=[("stream", "Vane{k}_3", 0.7, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "the armour goes all the way down.", grow=[("blade", "Vane{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Fan{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "last week's suit is over there. It still fits, badly.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the nose is long for a reason, and here it is.", grow=[("thread", "Fan{k}_1", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Pegasus",
    "premise": "It has wings, and it is a fish, and it walks.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 23.4,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Seamoth (Pegasus volitans)", "kept": ["two broad fans of wings with stiff rays", "a long flat ribbed snout", "armour in rings to the end of the tail"],
              "changed": ["no up: two faces the same", "a sting it does not have in life"], "vessel": "no hull is a fish in armour"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Shuffle. Spread. Glide a body length. Shuffle."},
}
