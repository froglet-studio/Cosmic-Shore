"""The Xiphophorus: two swordtails, lip to lip.

THE REAL ANIMAL (Xiphophorus hellerii): the sword is no weapon. It is the lower corner of the tail, pulled out until it is as long as the rest of the fish, and it is worth nothing in a fight and costs a good deal in a current. The females like it. Females of the nearest species without one, which have never seen a sword, turn out to like it as well.
THE HYPERSEA'S: N = 2. Two small neat fish facing, upturned mouths touching at the heart, a tall sail of a back fin, a round fan of a tail, and from the bottom of it a straight sword as long as the body.

PRISMS: 4 along the belly of each (8) + 1 at the tail of each (2) + 1 sting = 11.
MOTION (science): show the side. Back up. Show the other side.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -94.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

WALK = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.2, "pow": 1.4}
WAG = {"dir": [0, 1, 0], "amp": 8.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(8.0, 4.0), P(18.0, 10.0), P(29.0, 14.0), P(41.0, 13.0), P(54.0, 8.0), P(67.0, 3.0), P(80.0, 0.6)], (2.4, 1.6), 5.0)          # a small upturned mouth, a neat back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5.0, -7.0), P(13.0, -14.0), P(24.0, -20.0), P(36.0, -21.0), P(48.0, -17.0), P(60.0, -13.0), P(71.0, -11.6), K.along(top, 0.985)[0]], (2.4, 1.6), 5.0)          # a round belly, a deep root to the tail
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.24, 0.38, 0.52, 0.66), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.82,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.12)[0]] + [P(13.0 - 2.8 * math.cos(q * 2 * math.pi / 7), 0.0 + 2.8 * math.sin(q * 2 * math.pi / 7)) for q in range(8)], (2.4, 2.4), 2.6, normal=out))
    sail = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.38)[0], P(35.0, 28.0), P(45.0, 34.0), P(60.0, 32.0)], (2.4, 1.0), 5.0, normal=out)          # a tall sail
    foot = rib(f"CrestIn{k}", f"Fore{k}", [K.along(top, 0.42)[0], P(46.0, 13.0), P(56.0, 12.0), P(61.0, 31.0)], (1.4, 0.8), 5.0, normal=out)
    fan = rib(f"Case{k}", f"Fore{k}", [K.along(top, 0.92)[0], P(88.0, 9.0), P(99.0, 11.0), P(106.0, 5.0), P(107.0, -3.0), P(103.0, -9.0)], (2.2, 1.2), 5.0, normal=out, sway=WAG)          # a round fan of a tail
    sword = rib(f"Wake{k}", f"Hind{k}", [K.along(low, 0.86)[0], P(88.0, -16.0), P(108.0, -21.0), P(134.0, -26.0), P(166.0, -32.0)], (3.0, 0.8), 6.0, normal=out, sway=WAG)          # the sword
    edge = rib(f"WakeIn{k}", f"Hind{k}", [K.along(low, 0.94)[0], P(88.0, -10.0), P(108.0, -15.6), P(134.0, -22.0), P(165.0, -31.2)], (2.0, 0.8), 6.0, normal=out, sway=WAG)
    root = rib(f"Fringe{k}", f"Fore{k}", [K.along(top, 0.97)[0], P(88.0, -2.0), P(96.0, -4.0), P(102.4, -8.4)], (1.6, 0.8), 6.0, normal=out, sway=WAG)
    limbs += [sail, foot, fan, root, sword, edge]
    membranes.append(K.web(sail, foot, 2))
    membranes.append(K.web(sword, edge, 2))
    membranes.append(K.web(fan, root, 2))
    limbs.append(rib(f"Barb{k}", f"Hind{k}", [K.along(low, 0.56)[0], P(54.0, -24.0), P(64.0, -32.0), P(74.0, -36.0)], (2.8, 0.8), 5.0, normal=out))          # the fin below
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Hind{k}", [K.along(low, 0.24)[0], V(25.0, 6.0 * up, -9.0), V(36.0, 13.0 * up, -10.0)], (3.0, 1.0), 5.0, sway=WALK))          # a side fin
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "CrestIn{k}", "Case{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask",) for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "no weapon at all.", grow=[("stream", "Wake{k}", 0.6, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "it costs a good deal.", grow=[("blade", "Mask{k}_1", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "small, and neat.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "show the other side.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Xiphophorus",
    "premise": "Two swordtails, lip to lip.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.5,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Green swordtails (Xiphophorus hellerii)", "kept": ["two small neat fish facing, upturned mouths touching", "a tall sail of a back fin and a round fan of a tail", "from the bottom of the tail a straight sword as long as the body"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Show the side. Back up. Show the other side."},
}
