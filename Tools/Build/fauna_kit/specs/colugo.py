"""The Colugo: a small big-eyed face at the front of a kite, one sheet of skin stretched from its chin to its fingers to its toes to the very tip of its tail.

THE REAL ANIMAL (Galeopterus variegatus): nothing with fur has more sail. It cannot jump well and it does not need to.
THE HYPERSEA'S: N = 2, seen from above. The SugarGlider has two side sails and a free tail; here the tail is inside the kite.

PRISMS: 4 along the edge of the kite a side, + 1 sting = 9.
MOTION (science): it hardly beats at all. The edge ripples and the corners steer.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 42.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -28.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

KITE = {"dir": [0.2, 1, 0], "amp": 5.0, "waves": 0.5, "pow": 1.4}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 20.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 4.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(2.2, 2.0), P(5.4, 3.0), P(5.8, 6.0), P(4.0, 9.6), P(1.8, 12.4), P(0.3, 13.2)], (1.6, 1.2), 1.5)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.36)[0]] + [P(*q) for q in loop(3.4, 6.8, 1.9, 2.0, 10)], (1.7, 1.6), 1.1)
    flap = rib(f"Flap{k}", f"Cap{k}", [K.along(cap, 0.24)[0], P(8.2, 5.6), P(8.8, 3.0), P(6.4, 1.4)], (1.1, 0.8), 1.4)          # a small round ear
    side = rib(f"Side{k}", None, [P(2.2, 2.0), P(6.2, -1.4), P(6.8, -8.0), P(6.6, -18.0), P(6.4, -28.0), P(4.0, -36.0), P(1.6, -44.0), P(0.5, -58.0)], (1.7, 0.9), 2.2)
    limbs += [cap, lamp, flap, side]
    arm = rib(f"Reach{k}", f"Side{k}", [K.along(side, 0.05)[0], P(13.0, -1.0), P(21.0, 0.6), P(29.0, 3.4)], (2.0, 1.1), 2.2, sway=KITE)
    thigh = rib(f"Thigh{k}", f"Side{k}", [K.along(side, 0.52)[0], P(13.0, -34.0), P(20.0, -39.0), P(27.0, -45.0)], (2.0, 1.1), 2.2, sway=KITE)
    limbs += [arm, thigh]
    for n, base, at, ends in (("Digit", arm, (29.0, 3.4), ((31.0, 7.0), (33.4, 5.6), (34.4, 2.8))), ("Claw", thigh, (27.0, -45.0), ((31.6, -43.6), (31.6, -47.0), (29.4, -49.6)))):
        for j, (r, z) in enumerate(ends):          # fingers and toes at the corners
            limbs.append(rib(f"{n}{k}_{j}", base["name"], [P(*at), P(r, z)], (0.9, 0.4), 1.5, sway=FORE if n == "Digit" else HIND))
    chin = rib(f"Chin{k}", f"Side{k}", [K.along(side, 0.02)[0], P(10.0, 4.4), P(19.0, 4.8), P(29.0, 3.4)], (0.9, 0.8), 2.2, sway=KITE)          # the sheet in front of the arm
    edge = rib(f"Edge{k}", f"Reach{k}", [P(29.0, 3.4), P(28.0, -8.0), P(27.0, -20.0), P(26.6, -33.0), P(27.0, -45.0)], (1.4, 1.2), 2.2, sway=KITE)
    hem = rib(f"Hem{k}", f"Thigh{k}", [P(27.0, -45.0), P(18.0, -49.0), P(9.0, -55.0), P(0.6, -62.0)], (1.3, 1.0), 2.2, sway=KITE)
    limbs += [chin, edge, hem]
    membranes += [K.web(chin, arm, 2), K.web(edge, side, 4)]
    inner = rib(f"Inner{k}", f"Thigh{k}", [K.along(thigh, 0.86)[0], P(16.0, -40.0), P(8.0, -44.0), P(1.6, -52.0)], (0.7, 0.6), 2.4, sway=KITE)
    limbs.append(inner)
    membranes.append(K.web(hem, inner, 2))
    for j in range(4):          # pale blotches on its back
        z = -10.0 - 6.4 * j
        limbs.append(rib(f"Blot{k}_{j}", "Core", [[0, 0, z - S], P(1.6, z)] + [P(3.4 - 1.7 * math.cos(u * 0.9), z + 1.5 * math.sin(u * 0.9)) for u in range(1, 8)], (0.8, 1.2), 1.7))
    prisms += K.plates(edge, (0.30, 0.55, 0.80), (0.5, 1.7, 3.8)) + K.plates(hem, (0.42,), (0.5, 1.6, 3.6))
membranes += [K.web("Side0", "Side1", 2), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 19.6, 5.0))
SKIN = ["Lamp{k}", "Flap{k}"] + [f"Blot{{k}}_{j}" for j in range(4)] + [f"Digit{{k}}_{j}" for j in range(3)] + [f"Claw{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "a hundred metres, and one of them down.", grow=[("stream", "Edge{k}", 0.7, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "chin to tail, all of it is wing.", grow=[("blade", "Side{k}", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Edge{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "somebody let go of a rug.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "a kite with a face, going the long way over.", grow=[("thread", "Edge{k}", 0.5, (1.0, 0.0, 0.3), 26.0)]),
}


SPEC = {
    "species": "Colugo",
    "premise": "It is not a lemur and it does not fly. It has a face like a question and it has already left.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 10.0,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sunda colugo (Galeopterus variegatus)", "kept": ["one kite of skin from chin to tail tip", "very big eyes", "claws at the corners"],
              "changed": ["no up: two faces the same", "a sting past the kite"], "vessel": "no hull is one single sail"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 10.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 1.4, "feel": "One push, then a very long glide. Lean on a corner to turn."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
