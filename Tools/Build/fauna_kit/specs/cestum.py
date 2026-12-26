"""The Cestum: Venus's girdle, a jelly pulled out sideways until it is a ribbon a metre and a half long with the mouth in the middle.

THE REAL ANIMAL (Cestum veneris): a comb jelly. Its cousins are the size and shape of a gooseberry. It has kept the gooseberry in the middle and become all edge. Rows of beating combs run along the rim and split the light into colours. It swims mouth first, slowly, by letting a wave run out to each end. In a hurry it goes sideways like an eel.
THE HYPERSEA'S: N = 2. In one plane, the ribbon, one long clear band out to each side, combs like a fringe all along its trailing edge, canals down the middle of it, and rounded ends. In the other, only the small body at the middle.

PRISMS: 5 along the ribbon a side (10) + 1 sting = 11.
MOTION (science): one slow wave goes out from the middle to both ends, and then another.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 40.0
FORE = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -26.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

WAVE = {"dir": [0, 1, 0], "amp": 16.0, "waves": 0.9, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 4.0], [0, 0, -LONG - 15.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    def P(r, z, a=a):          # the ribbon hangs in a long wave: out of its own plane to one side, then the other
        w = 15.0 * math.sin(math.tau * min(1.0, max(0.0, (r - 6.0) / 104.0)) * 1.15)
        return [u + v for u, v in zip(K.polar(r, a, z - S), K.polar(w, a + math.pi / 2, 0.0))]
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: only the body in the middle
    lead = rib(f"Fore{k}", None, [P(1.8, 10.4), P(8.0, 13.0), P(20.0, 12.0), P(33.0, 11.0), P(46.0, 10.0), P(59.0, 8.0), P(72.0, 6.0), P(85.0, 3.0), P(98.0, -2.0), P(108.0, -10.0)], (2.2, 1.3), 3.4, sway=WAVE)
    trail = rib(f"Hem{k}", "Core", [[0, 0, -26.0 - S], P(8.0, -23.0), P(20.0, -19.0), P(33.0, -17.0), P(46.0, -16.6), P(59.0, -17.0), P(72.0, -19.0), P(85.0, -21.0), P(98.0, -21.0), P(108.0, -10.0)], (2.4, 1.3), 3.4, sway=WAVE)
    limbs += [lead, trail]
    membranes.append(K.web(lead, trail, 5))
    canal = rib(f"Canal{k}", "Core", [[0, 0, -8.0 - S], P(12.0, -5.0), P(26.0, -3.6), P(40.0, -3.6), P(54.0, -4.0), P(68.0, -5.6), P(82.0, -7.6), P(98.0, -10.0)], (1.3, 1.0), 4.6, sway=WAVE)          # the canal down the middle
    limbs.append(canal)
    for j in range(24):          # the combs, a fringe along the trailing edge
        q = K.along(trail, 0.05 + 0.036 * j)[0]
        limbs.append(rib(f"Comb{k}_{j}", f"Hem{k}", [q, [q[0], q[1], q[2] - 5.4]], (2.3, 2.1), 3.0, sway=WAVE))
    prisms += K.plates(trail, (0.18, 0.36, 0.54, 0.72, 0.88), (0.5, 2.0, 4.8))
    body = rib(f"Case{k}", None, [Q(1.8, 10.4), Q(5.0, 6.0), Q(6.6, -6.0), Q(5.0, -18.0), Q(1.6, -26.0)], (2.0, 1.5), 2.8)
    limbs.append(body)
membranes += [K.web("Case0", "Case1", 2)]
prisms.append(K.sting(tail, -LONG - 14.6, 5.0))
SKIN = ["Canal{k}"] + [f"Comb{{k}}_{j}" for j in range(24)]
FORMS = {
    "Time": K.form(limbs, N, "the wave has reached the ends. The middle is somewhere else.", grow=[("stream", "Fore{k}", 0.95, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "it is all edge.", grow=[("blade", "Hem{k}", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the ribbon has closed on something.", grow=[("prop", "Hem{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "nobody has seen both ends at once.", grow=[("thread", "Fore{k}", 0.95, (1.0, 0.0, 0.3), 28.0)]),
}


SPEC = {
    "species": "Cestum",
    "premise": "It is all edge. The mouth is in the middle, if you need it.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Venus's girdle (Cestum veneris)", "kept": ["a long clear ribbon with the mouth in the middle", "combs all along the trailing edge", "a wave from the middle to both ends"],
              "changed": ["the ribbon ends in curves on both sides alike", "a sting behind the middle"], "vessel": "no hull is a ribbon"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 9.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 1.8, "speed_ease": 1.4, "feel": "Let a wave go. Let another go."},
}
