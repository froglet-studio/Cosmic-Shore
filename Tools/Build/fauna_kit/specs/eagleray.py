"""The Eagle Ray: two long pointed wings covered in white rings, a round head with a bill like a duck's, and a thin tail far longer than all of it.

THE REAL ANIMAL (Aetobatus narinari): it flies in formation with others, and sometimes clean out of the water.
THE HYPERSEA'S: N = 2, seen from above. The Stingray is a disc on the bottom; this one has wings with points, and a neck, and it never lies down.

PRISMS: 4 along the front of the wing a side, + 1 sting = 9.
MOTION (science): a deep slow beat, the tips a long way behind the shoulder.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 38.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -13.0], [0, 0, -25.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

BEAT = {"dir": [0.2, 1, 0], "amp": 11.0, "waves": 0.2, "pow": 1.5}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 34.0], [0, 0, -LONG - 74.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 6.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(2.2, 4.0), P(6.4, 2.6), P(6.0, 6.0), P(4.0, 8.4), P(4.2, 11.6), P(2.6, 14.4), P(0.3, 15.4)], (1.8, 1.4), 1.6)          # a round head with a bill
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.26)[0]] + [P(*q) for q in loop(6.2, 3.6, 1.5, 1.5, 8)], (1.6, 1.5), 1.0)
    lead = rib(f"Sail{k}", f"Cap{k}", [K.along(cap, 0.18)[0], P(9.0, -3.0), P(18.0, -5.4), P(30.0, -9.6), P(41.0, -17.0), P(50.0, -28.0)], (2.1, 1.0), 2.2, sway=BEAT)
    side = rib(f"Side{k}", None, [P(2.2, 4.0), P(4.6, -2.0), P(5.6, -12.0), P(5.4, -24.0), P(3.6, -33.0), P(0.5, -37.0)], (1.5, 1.1), 2.2)
    hem = rib(f"Hem{k}", f"Side{k}", [K.along(side, 0.86)[0], P(10.0, -33.0), P(20.0, -28.0), P(32.0, -24.6), P(42.0, -25.0), P(50.0, -28.0)], (1.2, 0.9), 2.2, sway=BEAT)
    limbs += [cap, lamp, lead, side, hem]
    membranes.append(K.web(lead, hem, 5))
    for j, (r, z, w) in enumerate(((10.0, -9.6, 1.6), (17.0, -11.0, 1.9), (25.0, -14.0, 1.9), (33.0, -18.0, 1.7), (40.6, -22.6, 1.3), (11.0, -18.0, 1.9), (18.6, -19.6, 1.9), (26.6, -21.0, 1.5), (10.4, -26.6, 1.7))):          # rings on the wing
        root = lead if j < 5 else hem
        e = min((K.along(root, i / 90)[0] for i in range(91)), key=lambda p: math.dist(p, P(r, z + (4 if j < 5 else -4))))
        m = 1 if j < 5 else -1
        limbs.append(rib(f"Ring{k}_{j}", root["name"], [e, P(r, z + m * w)] + [P(r + w * math.sin(u * 2 * math.pi / 8), z + m * w * math.cos(u * 2 * math.pi / 8)) for u in range(1, 9)], (0.6, 1.4), 2.0, sway=STILL))
    small = rib(f"Fin{k}", f"Side{k}", [K.along(side, 0.90)[0], P(5.4, -37.0), P(6.6, -42.0), P(4.0, -43.6), P(1.0, -39.0)], (1.3, 0.9), 1.9, sway=STILL)
    limbs.append(small)
    for j in range(3):          # gill lines
        z = -8.0 - 3.4 * j
        limbs.append(rib(f"Slot{k}_{j}", f"Side{k}", [min((K.along(side, i / 60)[0] for i in range(61)), key=lambda p: math.dist(p, P(5.4, z))), P(2.6, z - 0.8)], (1.0, 0.6), 1.6))
    prisms += K.plates(lead, (0.30, 0.48, 0.66, 0.84), (0.5, 1.7, 3.8))
membranes += [K.web("Side0", "Side1", 3), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 73.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Ring{{k}}_{j}" for j in range(9)] + [f"Slot{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "down, and a long while later the tips come too.", grow=[("stream", "Sail{k}", 0.8, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "one wing up. You have seen the underside now.", grow=[("blade", "Side{k}", 0.4, (1.0, 0.0, -0.3), 4.0)], thorns=["Sail{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "slow and wide, and not stopping for you.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "wings to there, and then the tail.", grow=[("thread", "Hem{k}", 0.7, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "thin": True,
    "species": "EagleRay",
    "premise": "It is covered in rings, as if it had been set down on a wet table.",
    "role": "predator",
    "symmetry": N,
    "lead": 9.8,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Spotted eagle ray (Aetobatus narinari)", "kept": ["pointed wings covered in rings", "a bill like a duck's", "a tail far longer than the body"],
              "changed": ["no up: two faces the same", "the sting is at the end of the tail, not its root"], "vessel": "no hull is this wide and this quiet"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 26.0, "mouth_reach": 12.0, "attack": "whip", "turn_rate": 3.8, "speed_ease": 1.4, "feel": "One deep beat, then ride it. Bank to turn."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
