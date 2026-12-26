"""The Macracantha: the long-horned orb weaver, a spider carrying two horns three times as long as itself.

THE REAL ANIMAL (Macracantha arcuata): only the female has them, curved spines on the back of a hard shield. Nobody is quite sure what they are for; they are very hard to swallow.
THE HYPERSEA'S: N = 2, seen from above. A hard shield with a dimpled pattern, two enormous curved horns sweeping back and in from its corners, a small front body, eight thin legs.

PRISMS: 2 down the shield a side (4) + 3 along each horn (6) + 1 sting = 11.
MOTION (science): the legs pick their way; the horns stay where they are.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 46.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -30.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

WALK = {"dir": [0, 0, 1], "amp": 3.5, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 34.0], [0, 0, -LONG - 70.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 8.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.6, 6.4), P(6.4, 5.0), P(7.6, 9.6), P(5.0, 14.6), P(0.3, 16.0)], (2.0, 1.8), 1.6)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.78)[0]] + [P(*q) for q in loop(3.4, 16.6, 1.3, 1.5, 7)], (1.2, 1.2), 0.9)
    neck = rib(f"Neck{k}", None, [P(1.6, 6.4), P(6.0, 2.0), P(4.4, -4.0)], (1.9, 1.6), 1.6)
    case = rib(f"Side{k}", f"Neck{k}", [K.along(neck, 0.98)[0], P(12.0, -5.0), P(19.0, -8.0), P(21.0, -14.0), P(17.0, -23.0), P(10.0, -31.0), P(0.3, -34.0)], (2.4, 2.0), 1.9)          # the hard shield, widest in front
    limbs += [face, lamp, neck, case]
    for j in range(4):
        limbs.append(K.hoop(f"Hoop{k}_{j}", case, a, (-9.0, -15.0, -21.0, -28.0)[j] - S, 0.40, (1.2, 1.2), 2.6))
    for j in range(3):          # dimples pressed in rows
        r, z = ((13.0, -12.0), (9.0, -20.0), (14.0, -19.0))[j]
        limbs.append(rib(f"Dimple{k}_{j}", "Core", [[0, 0, z - S], P(r - 2.2, z)] + [P(*q) for q in loop(r, z, 1.6, 1.6, 7)], (0.9, 0.9), 1.6))
    horn = rib(f"Horn{k}", f"Side{k}", [K.along(case, 0.34)[0], P(31.0, -14.0), P(42.0, -26.0), P(47.0, -44.0), P(44.0, -64.0), P(33.0, -80.0), P(20.0, -88.0)], (5.4, 0.7), 2.4, normal=[1.0, 0.0, 0.0])          # out, back, and in again
    spike = rib(f"Spike{k}", f"Side{k}", [K.along(case, 0.82)[0], P(11.0, -36.0), P(12.0, -42.0)], (2.2, 0.6), 1.6)
    limbs += [horn, spike]
    for j, (t, pts) in enumerate(((0.52, ((15.0, 20.0), (24.0, 25.0), (31.0, 20.0))), (0.42, ((19.0, 12.0), (31.0, 13.0), (39.0, 5.0))))):
        limbs.append(rib(f"Stride{k}_{j}", f"Face{k}", [K.along(face, t)[0], *(P(*p) for p in pts)], (1.9, 0.6), 2.2, sway=WALK))
    for j, (t, pts) in enumerate(((0.30, ((14.0, 4.0), (20.0, 4.6), (27.0, 0.0))), (0.70, ((8.0, -10.0), (13.0, -28.0), (22.0, -42.0))))):
        limbs.append(rib(f"Reach{k}_{j}", f"Neck{k}", [K.along(neck, t)[0], *(P(*p) for p in pts)], (1.7, 0.6), 2.2, sway=WALK))
    prisms += K.plates(case, (0.44, 0.62), (0.5, 1.9, 4.0)) + K.plates(horn, (0.16, 0.36, 0.56), (0.5, 1.9, 4.6))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 69.6, 5.0))
SKIN = ["Lamp{k}", "Spike{k}"] + [f"Hoop{{k}}_{j}" for j in range(4)] + [f"Dimple{{k}}_{j}" for j in range(3)] + [f"Stride{{k}}_{j}" for j in range(2)] + [f"Reach{{k}}_{j}" for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "the web can wait. The horns are caught in it.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "swallow this.", grow=[("blade", "Horn{k}", 0.6, (1.0, 0.0, -0.3), 7.0)], thorns=["Spike{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "nobody asked what the horns were for.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the spider passed a while ago. These are the horns.", grow=[("thread", "Horn{k}", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Macracantha",
    "premise": "It hangs in the middle of the web and lets the horns explain.",
    "role": "predator",
    "symmetry": N,
    "lead": 17.4,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Long-horned orb weaver (Macracantha arcuata)", "kept": ["two curved horns three times as long as its body", "a hard dimpled shield, widest in front", "eight thin legs"],
              "changed": ["no up: two faces the same", "a sting between the horns"], "vessel": "no hull wears horns behind it"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Go small places. Remember how wide you are."},
}
