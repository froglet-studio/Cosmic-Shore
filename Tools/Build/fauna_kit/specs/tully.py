"""The Tully: a plump ringed torpedo with a long jointed trunk in front that ends in a little toothed claw, a bar straight across its shoulders with an eye at each end, and a spade of a tail.

THE REAL ANIMAL (Tullimonstrum gregarium): known from one creek bed, and nobody has ever agreed what it was.
THE HYPERSEA'S: N = 2, seen from above. The Opabinia has five eyes and side flaps; this has a crossbar and none.

PRISMS: 3 on the flank and 1 on the tail a side, + 1 sting = 9.
MOTION (science): the tail sculls; the trunk feels ahead, bending at its joints.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 54.0
FORE = {"dir": [0, 0, 1], "amp": 6.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -28.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)

SCULL = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.4, "pow": 1.8}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 20.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - 9.0)
    side = rib(f"Side{k}", None, [P(1.9, 8.2), P(3.6, 4.0), P(5.6, -1.0), P(7.6, -8.0), P(8.6, -16.0), P(7.6, -25.0), P(4.6, -34.0), P(1.6, -41.0)], (1.7, 1.2), 1.9)
    limbs.append(side)
    for j in range(7):          # rings round the body
        z = -5.4 - 4.6 * j
        r = 8.6 * math.sin(math.pi * min(1.0, 0.24 + 0.095 * (j + 0.6))) ** 0.7
        limbs.append(rib(f"Hoop{k}_{j}", "Core", [P(0.3, z), P(0.6 * r, z - 0.7), P(r, z - 0.2)], (1.0, 0.9), 1.9))
    bar = rib(f"Bar{k}", f"Side{k}", [K.along(side, 0.13)[0], P(9.0, 0.6), P(15.6, 0.4)], (1.3, 1.1), 1.7)
    lamp = rib(f"Lamp{k}", f"Bar{k}", [P(15.6, 0.4)] + [P(*q) for q in loop(17.6, 0.4, 2.0, 2.0, 10)], (2.0, 1.7), 1.1)
    trunk = rib(f"Trunk{k}", f"Side{k}", [K.along(side, 0.0)[0], P(1.5, 11.6), P(1.4, 15.6), P(1.3, 19.4)], (1.1, 0.8), 1.6, sway=FORE)
    limbs += [bar, lamp, trunk]
    claw = rib(f"Claw{k}", f"Trunk{k}", [P(1.3, 19.4), P(3.6, 20.8), P(4.2, 23.6), P(3.2, 26.2), P(0.8, 27.2), P(2.0, 24.2), P(1.7, 21.4), P(0.1, 19.6)], (1.2, 0.8), 1.2, sway=FORE)
    limbs.append(claw)
    for j, z in enumerate((10.6, 13.0, 15.4, 17.8)):          # rungs across the two rails, so they read as one hose
        limbs.append(rib(f"Knot{k}_{j}", f"Trunk{k}", [P(1.45, z), P(0.0, z - 0.3)], (1.0, 0.9), 0.8, sway=FORE))
    fan = rib(f"Fan{k}", f"Side{k}", [K.along(side, 0.80)[0], P(6.0, -37.0), P(10.0, -42.0), P(13.4, -49.0), P(12.0, -53.4), P(6.4, -53.0), P(0.5, -50.4)], (1.4, 0.8), 1.9, sway=SCULL)
    limbs.append(fan)
    rays = []
    for j, (s, r, z) in enumerate(((0.30, 1.0, -37.0), (0.50, 1.0, -41.0), (0.68, 1.0, -46.0))):
        rays.append(rib(f"Ray{k}_{j}", f"Fan{k}", [K.along(fan, s)[0], MID(K.along(fan, s)[0], P(r, z)), P(r, z)], (0.8, 0.6), 1.9, sway=SCULL))
    limbs += rays
    prisms += K.plates(side, (0.34, 0.50, 0.66), (0.5, 1.7, 3.6)) + K.plates(fan, (0.42,), (0.5, 1.4, 3.2))
membranes += [K.web("Side0", "Side1", 2), K.web("Fan0", "Fan1", 2)]
prisms.append(K.sting(tail, -LONG - 19.6, 5.0))
SKIN = ["Lamp{k}", "Claw{k}"] + [f"Hoop{{k}}_{j}" for j in range(7)] + [f"Ray{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "one creek bed, a very long time ago.", grow=[("stream", "Fan{k}", 0.6, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "what does it want with that claw?", grow=[("blade", "Side{k}", 0.45, (1.0, 0.0, -0.3), 5.0)], thorns=["Bar{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a fat ringed barrel with a question on the front.", grow=[("prop", "Side{k}", 0.45, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "nobody ever did find out.", grow=[("thread", "Bar{k}", 0.7, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Tully",
    "premise": "A ringed barrel with a claw on a hose and its eyes on a crossbar. Nobody has ever agreed what it is, least of all the Tully.",
    "role": "predator",
    "symmetry": N,
    "lead": 18.4,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Tully monster (Tullimonstrum gregarium)", "kept": ["the claw at the end of a jointed trunk", "eyes at the ends of a crossbar", "rings round the body", "a spade tail"],
              "changed": ["no up: two faces the same", "a sting past the tail"], "vessel": "no hull carries its eyes on a bar"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 4.2, "speed_ease": 1.4, "feel": "A steady scull with a long reach in front. Steer the claw and the rest will follow."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
