"""The Eunice: the bobbit worm, three metres of worm with a trap on the front.

THE REAL ANIMAL (Eunice aphroditois): it buries itself, leaves five striped feelers on the sand, and takes whatever touches them fast enough to cut a fish in two.
THE HYPERSEA'S: N = 2, seen from above. Two pairs of toothed scissor jaws held wide open, five banded feelers over them, and behind that a very long ringed rope of a body fringed with short bristles.

PRISMS: 6 down the body a side (12) + 1 sting = 13.
MOTION (science): a slow wave runs down it. The jaws do not wave.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 150.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -50.0], [0, 0, -100.0], [0, 0, -LONG]], girth=(2.4, 0.9), design="core", step=2.8)

WAVE = {"dir": [1, 0, 0], "amp": 5.0, "waves": 1.2, "pow": 1.3}
FEEL = {"dir": [1, 0, 0.3], "amp": 3.0, "waves": 0.6, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 10.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.6, 10.4), P(6.4, 7.0), P(8.6, 12.0), P(8.0, 18.0), P(5.0, 21.0), P(0.3, 21.4)], (2.2, 1.9), 1.7)
    jaw = rib(f"Jaw{k}", f"Face{k}", [K.along(face, 0.88)[0], P(11.0, 24.6), P(18.0, 31.0), P(18.6, 40.0), P(11.0, 47.0), P(2.6, 49.0)], (5.0, 0.8), 1.8, normal=[1.0, 0.0, 0.0])          # the great scissors, wide open
    nip = rib(f"Nip{k}", f"Face{k}", [K.along(face, 0.95)[0], P(5.4, 25.0), P(8.4, 30.0), P(6.4, 35.4), P(1.6, 37.4)], (2.6, 0.6), 1.6, normal=[1.0, 0.0, 0.0])          # and a smaller pair inside
    limbs += [face, jaw, nip]
    for i in range(3):          # teeth down the inner edge
        q = K.along(jaw, 0.42 + 0.16 * i)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        limbs.append(rib(f"Tooth{k}_{i}", f"Jaw{k}", [q, P(r0 - 1.8, z0 + 0.2), P(r0 - 3.6, z0 - 0.4)], (1.6, 0.5), 1.6))
    for i, pts in enumerate((((14.0, 15.0), (24.0, 20.0), (34.0, 24.0)), ((14.0, 9.0), (25.0, 8.0), (36.0, 6.0)))):          # striped feelers
        feel = rib(f"Feeler{k}_{i}", f"Face{k}", [K.along(face, 0.42 - 0.14 * i)[0], *(P(*p) for p in pts)], (2.0, 1.4), 3.2, sway=FEEL)
        limbs.append(feel)
    side = rib(f"Side{k}", None, [P(1.6, 10.4), P(5.6, 5.0), P(5.8, -4.0), P(6.0, -40.0), P(5.4, -80.0), P(4.4, -112.0), P(2.4, -134.0), P(0.3, -139.0)], (2.0, 1.5), 2.6, sway=WAVE)
    limbs.append(side)
    for j in range(7):          # rings
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (-5.0 - 18.0 * j) - S, 0.75, (1.2, 1.2), 3.0))
    for j in range(17):          # a dense fringe of bristles
        z = -1.0 - 7.6 * j
        q = K.along(side, min(0.97, (12.0 - z) / 152.0))[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        L = 4.6 - 0.07 * j
        limbs.append(rib(f"Frill{k}_{j}", f"Side{k}", [q, P(r0 + L, z0 - 0.4)], (1.3, 0.5), 3.4))
    prisms += K.plates(side, (0.16, 0.28, 0.40, 0.52, 0.64, 0.76), (0.5, 1.9, 4.6))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 9.6, 5.0))
SKIN = [f"Hoop{{k}}_{j}" for j in range(7)] + [f"Frill{{k}}_{j}" for j in range(17)] + [f"Feeler{{k}}_{i}" for i in range(2)] + [f"Tooth{{k}}_{i}" for i in range(3)]

K.stout_all(["Jaw#", "Feeler#_#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the sand here has been waiting.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "snip.", grow=[("blade", "Jaw{k}", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Nip{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "three metres of it have not come out yet.", grow=[("prop", "Jaw{k}", 0.6, (1.0, 0.0, -0.2), 8.0)]),
    "Space": K.form(limbs, N, "something touched a feeler.", grow=[("thread", "Feeler{k}_0", 0.7, (1.0, 0.0, 0.3), 14.0)]),
}


SPEC = {
    "species": "Eunice",
    "premise": "It has no eyes to speak of. It has five feelers and a very good idea.",
    "role": "predator",
    "symmetry": N,
    "lead": 37.4,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bobbit worm (Eunice aphroditois)", "kept": ["two pairs of toothed scissor jaws held open", "striped feelers over the jaws", "a very long ringed body fringed with bristles"],
              "changed": ["no up: two faces the same", "it swims free instead of waiting in the sand", "a sting at the end of the body"], "vessel": "no hull is a trap with a rope behind it"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 38.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Wait. Wait. Now."},
}
