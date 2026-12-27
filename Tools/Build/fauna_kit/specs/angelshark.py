"""The Angel Shark: a shark somebody ironed, with wide square wings, a notch behind the head, and a plain shark's tail coming out of the back.

THE REAL ANIMAL (Squatina squatina): it lies under the sand for days with only its eyes out, and takes a fish in a tenth of a second.
THE HYPERSEA'S: N = 2, seen from above. The Stingray has no shoulders and the Guitarfish has no notch; this one has both, and two back fins on its tail.

PRISMS: 2 on the wing, 1 on the hind wing, 1 on the flank a side, + 1 sting = 9.
MOTION (science): the wings only steer; the thick tail does the work, side to side.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 78.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -26.0], [0, 0, -51.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

STEER = {"dir": [0.1, 1, 0], "amp": 3.0, "waves": 0.2, "pow": 1.5}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
WAG = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.5, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 6.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(2.2, 4.6), P(7.0, -7.0), P(11.4, -4.0), P(12.4, 2.0), P(10.0, 8.0), P(5.6, 11.4), P(2.0, 11.6), P(0.3, 10.6)], (1.9, 1.6), 1.8)          # a broad round head, a small dent at the front
    lamp = rib(f"Lamp{k}", f"Cap{k}", [min((K.along(cap, i / 60)[0] for i in range(61)), key=lambda e: math.dist(e, P(7.4, 10.0)))] + [P(*q) for q in loop(5.6, 6.4, 1.2, 1.0, 7)], (1.4, 1.4), 1.2)
    spir = rib(f"Slot{k}", f"Cap{k}", [min((K.along(cap, i / 60)[0] for i in range(61)), key=lambda e: math.dist(e, P(11.6, -3.0))), P(9.6, 0.0), P(7.2, 1.6), P(5.4, 0.8)], (1.0, 0.8), 1.4)          # the breathing hole behind the eye
    side = rib(f"Side{k}", None, [P(2.2, 4.6), P(7.0, -7.0), P(8.6, -14.0), P(9.4, -26.0), P(8.0, -38.0), P(5.6, -52.0), P(3.6, -66.0), P(2.0, -76.0)], (2.0, 1.4), 2.2, sway=STILL)
    limbs += [cap, lamp, spir, side]
    wing = rib(f"Sail{k}", f"Side{k}", [K.along(side, 0.17)[0], P(12.4, -6.4), P(14.4, -5.6), P(22.0, -11.0), P(31.0, -18.4), P(40.0, -26.6), P(41.6, -29.4)], (2.2, 1.2), 2.1, sway=STEER)          # square shoulder, forward of its own root: the notch
    hem = rib(f"Hem{k}", f"Side{k}", [K.along(side, 0.44)[0], P(14.0, -36.0), P(16.4, -36.4), P(24.0, -33.6), P(33.0, -31.0), P(41.6, -29.4)], (1.4, 1.0), 2.1, sway=STEER)
    limbs += [wing, hem]
    membranes.append(K.web(wing, hem, 5))
    aft = rib(f"Aft{k}", f"Side{k}", [K.along(side, 0.52)[0], P(13.6, -43.0), P(19.0, -49.6), P(24.0, -56.4)], (1.7, 1.1), 2.0, sway=STEER)          # a second, smaller pair
    back = rib(f"AftHem{k}", f"Side{k}", [K.along(side, 0.68)[0], P(8.4, -61.6), P(10.4, -62.0), P(17.0, -59.0), P(24.0, -56.4)], (1.2, 0.9), 2.0, sway=STEER)
    limbs += [aft, back]
    membranes.append(K.web(aft, back, 3))
    for j in range(2):          # two small back fins lying on the tail
        z = -61.0 - 8.0 * j
        limbs.append(rib(f"Fin{k}_{j}", "Core", [[0, 0, z - S], P(3.4, z - 3.4), P(4.4, z - 7.0), P(0.2, z - 5.6)], (1.7, 1.3), 1.6, sway=STILL))
    tailfin = rib(f"Fluke{k}", f"Side{k}", [P(2.0, -76.0), P(6.4, -82.0), P(10.6, -90.0), P(6.0, -88.0), P(1.6, -85.0)], (1.6, 1.2), 1.8, sway=WAG)
    limbs.append(tailfin)
    prisms += K.plates(wing, (0.40, 0.68), (0.5, 1.8, 4.0)) + K.plates(aft, (0.52,), (0.5, 1.7, 3.6)) + K.plates(side, (0.80,), (0.5, 1.6, 3.6))
membranes += [K.web("Side0", "Side1", 3), K.web("Cap0", "Cap1", 3)]
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Lamp{k}", "Slot{k}", "Fin{k}_0", "Fin{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "nothing, for days, and then a tenth of a second.", grow=[("stream", "Fluke{k}", 0.6, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "ironed flat, and the creases are sharp.", grow=[("blade", "Side{k}", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Sail{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "wide as a rug and heavier.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "square wings, right to the corners.", grow=[("thread", "Sail{k}", 0.8, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "thin": True,
    "species": "AngelShark",
    "premise": "It has been lying there the whole time. You flew over it twice.",
    "role": "predator",
    "symmetry": N,
    "lead": 5.8,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Angelshark (Squatina squatina)", "kept": ["wide square wings with a notch behind the head", "a second smaller pair", "a plain shark's tail with two back fins"],
              "changed": ["no up: two faces the same", "a sting past the tail fin"], "vessel": "no hull is a shark pressed flat"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 12.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Lie still. Wag once, hard."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
