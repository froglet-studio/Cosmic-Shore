"""The Calopteryx: a damselfly, a blue needle with four wings on stalks and an eye at each end of its face.

THE REAL ANIMAL (Calopteryx splendens): a dragonfly's eyes meet in the middle. These are at the two ends of a short bar, like a dumb-bell. It is as thin as a pin and beats its four wings in turn, the front pair and then the back pair, so it can hang quite still. The male has a dark thumbprint on each wing, and opens and shuts them at her, slowly. The young one lived three years under water with its mouth folded beneath its chin on an arm.
THE HYPERSEA'S: N = 2. A bar with an eye at each end, a short barrel of a chest, four narrow wings that start as stalks and end round with a dark band across, and a body like a pin in ten joints with a small pair of tongs at the end.

PRISMS: 2 on each wing (8) + 1 on each side of the chest (2) + 1 sting = 11.
MOTION (science): front pair, back pair, front pair. The needle stays where it is.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 158.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -140.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

BEAT = {"dir": [0, 1, 0], "amp": 24.0, "waves": 0.15, "pow": 1.1}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 22.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.10 * r)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)
    bar = rib(f"Face{k}", None, [P(1.8, 20.4), P(5.0, 23.0), P(9.0, 24.0), P(13.0, 24.0)], (5.0, 4.0), 2.8)          # a short bar
    limbs.append(bar)
    eye = rib(f"Lamp{k}", f"Face{k}", [K.along(bar, 0.80)[0]] + [P(*q) for q in loop(14.6, 24.0, 5.6, 6.8, 10)], (2.8, 2.8), 2.4)          # and an eye at the end of it
    limbs.append(eye)
    lens = rib(f"Lens{k}", f"Face{k}", [K.along(bar, 0.86)[0]] + [P(*q) for q in loop(14.6, 24.0, 2.4, 3.0, 8)], (2.2, 2.2), 1.8)
    limbs.append(lens)
    membranes += [K.web(eye, lens, 2), K.web(bar, eye, 2)]
    chest = rib(f"Side{k}", None, [P(1.8, 20.4), P(5.0, 15.0), P(8.6, 6.0), P(8.6, -8.0), P(4.4, -18.0), P(2.6, -26.0)], (2.8, 2.0), 3.4)
    limbs.append(chest)
    prisms += K.plates(chest, (0.58,), (0.5, 1.8, 4.2))
    limbs.append(rib(f"Prop{k}", f"Side{k}", [K.along(chest, 0.18)[0], Q(9.0, 12.0), Q(15.0, 24.0), Q(12.0, 36.0)], (1.6, 0.6), 3.4))          # legs held in front like a basket
    for w, t, lead_, trail, bz in (("Fore", 0.36, [(20.0, 9.0), (44.0, 16.0), (72.0, 18.0), (92.0, 11.0)], [(22.0, 5.0), (46.0, -4.0), (72.0, -5.0), (90.0, 2.0), (92.0, 9.0)], 0.0), ("Hind", 0.62, [(20.0, -10.0), (42.0, -17.0), (66.0, -29.0), (82.0, -43.0)], [(19.0, -14.0), (36.0, -34.0), (58.0, -50.0), (76.0, -53.0), (82.0, -45.0)], 1.6)):
        sw = dict(BEAT, phase=bz)
        e = K.along(chest, t)[0]
        front = rib(f"{w}Sail{k}", f"Side{k}", [e] + [U(*q) for q in lead_], (2.6, 1.4), 4.6, sway=sw)
        back = rib(f"{w}Hem{k}", f"Side{k}", [e] + [U(*q) for q in trail], (2.0, 1.4), 4.6, sway=sw)
        limbs += [front, back]
        membranes.append(K.web(front, back, 2))
        prisms += K.plates(front, (0.45, 0.80), (0.5, 1.8, 4.4))
        for i, x in enumerate((0.64,)):          # the dark thumbprint
            limbs.append(rib(f"{w}Band{k}_{i}", f"{w}Sail{k}", [K.along(front, x)[0], K.along(back, x - 0.02)[0]], (5.0, 5.0), 5.0, sway=sw))
    pin = rib(f"Pin{k}", f"Side{k}", [K.along(chest, 0.97)[0], P(2.6, -44.0), P(2.6, -80.0), P(2.8, -112.0), P(4.2, -128.0), P(1.2, -136.0)], (2.0, 2.0), 5.4)          # as thin as a pin
    limbs.append(pin)
    for i in range(6):          # in joints
        e = K.along(pin, 0.06 + 0.14 * i)[0]
        r0, z0 = K.rz(e)
        limbs.append(rib(f"Joint{k}_{i}", f"Pin{k}", [e, K.polar(r0 * 1.2, a + math.pi / 2, z0), K.polar(r0, a + math.pi, z0)], (2.2, 2.2), 3.4))
    limbs.append(rib(f"Tong{k}", f"Pin{k}", [K.along(pin, 0.93)[0], P(6.0, -140.0), P(2.4, -148.0)], (1.8, 0.7), 2.8))          # and a small pair of tongs
membranes += [K.web("Side0", "Side1", 2), K.web("Pin0", "Pin1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = ["Lens{k}", "Prop{k}", "Tong{k}", "ForeBand{k}_0", "HindBand{k}_0"] + [f"Joint{{k}}_{i}" for i in range(6)]
FORMS = {
    "Time": K.form(limbs, N, "front pair, back pair, and it has not moved at all.", grow=[("stream", "ForeSail{k}", 0.95, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "it opens them at you, slowly.", grow=[("blade", "HindSail{k}", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["ForeSail{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the eyes do not meet. They never agreed to.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a pin, with somewhere to be.", grow=[("thread", "ForeSail{k}", 0.9, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Calopteryx",
    "premise": "A blue needle with four wings on stalks and an eye at each end of its face.",
    "role": "predator",
    "symmetry": N,
    "lead": 39.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Banded demoiselle (Calopteryx splendens)", "kept": ["an eye at each end of a short bar", "four narrow wings on stalks with a dark band", "a body as thin as a pin, in joints"],
              "changed": ["no top and no underside, because there is no up", "a sting beyond the tongs"], "vessel": "no hull hangs still on four wings"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 28.0, "attack": "whip", "turn_rate": 2.6, "speed_ease": 1.4, "feel": "Front pair, back pair. The needle does not move."},
}
