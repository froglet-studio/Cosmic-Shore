"""The Gurnard: a flying gurnard, a boxy armoured fish that opens two enormous round fans, spotted and edged, each as big as all the rest of it.

THE REAL ANIMAL (Dactylopterus volitans): it cannot fly. It walks on the sea bed on its fingers and opens the fans to surprise you.
THE HYPERSEA'S: N = 2, seen from above. The Flyingfish has narrow wings and does fly; these are plates.

PRISMS: 3 on the fan and 1 on the flank a side, + 1 sting = 9.
MOTION (science): the fans ripple from front to back; the body hardly bends.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 48.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -16.0], [0, 0, -32.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

FAN = {"dir": [0, 1, 0], "amp": 5.0, "waves": 0.4, "pow": 1.4}
STILL = {"dir": [0, 1, 0], "amp": 0.6, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 18.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 6.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(2.0, 4.8), P(5.0, 5.4), P(5.4, 9.0), P(3.6, 12.4), P(0.3, 13.8)], (1.8, 1.4), 1.5)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.32)[0]] + [P(*q) for q in loop(5.6, 7.6, 1.3, 1.4, 9)], (1.7, 1.6), 0.9)
    side = rib(f"Side{k}", None, [P(2.0, 4.8), P(5.8, 2.0), P(6.4, -4.0), P(6.0, -14.0), P(4.8, -25.0), P(3.2, -35.0), P(1.6, -42.0)], (1.7, 1.2), 2.0)
    crest = rib(f"Crest{k}", f"Side{k}", [K.along(side, 0.05)[0], P(3.4, 0.0), P(3.2, -7.0), P(4.4, -13.0), P(5.2, -18.0)], (1.3, 0.8), 1.8)          # the long plate behind the crown
    limbs += [cap, lamp, side, crest]
    n = 9
    ends = []
    for j in range(n):          # the rays of the fan
        t = 0.62 - 2.06 * j / (n - 1)
        long = 27.0 + 2.4 * math.sin(math.pi * j / (n - 1))
        root = K.along(side, 0.16 + 0.17 * j / (n - 1))[0]
        q = K.rz(root)
        r1, z1 = q[0] + long * math.cos(t), q[1] + S + long * math.sin(t)
        r1 = max(r1, 8.0)
        ends.append((r1, z1))
        limbs.append(rib(f"Ray{k}_{j}", f"Side{k}", [root, P(q[0] + 0.5 * (r1 - q[0]), q[1] + S + 0.5 * (z1 - q[1] - S)), P(r1, z1)], (1.1, 0.6), 4.4, sway=dict(FAN, phase=-0.27 * j)))
    for j in range(n - 1):          # the edge of the fan, scalloped from ray to ray
        (r0, z0), (r1, z1) = ends[j], ends[j + 1]
        cr, cz = (r0 + r1) / 2, (z0 + z1) / 2
        d = math.hypot(cr - 6.0, cz + 2.0)
        limbs.append(rib(f"Edge{k}_{j}", f"Ray{k}_{j}", [P(r0, z0), P(cr + (cr - 6.0) / d * 1.5, cz + (cz + 2.0) / d * 1.5), P(r1, z1)], (1.0, 0.8), 3.4, sway=STILL))
    for j, (i, s) in enumerate(((1, 0.70), (4, 0.62), (7, 0.66))):          # spots
        ray = K.find(limbs, f"Ray{k}_{i}")
        c = K.along(ray, s)[0]
        q = K.rz(c)
        limbs.append(rib(f"Spot{k}_{j}", f"Ray{k}_{i}", [c] + [P(q[0] + 1.6 - 1.6 * math.cos(u * 1.257), q[1] + S + 1.6 * math.sin(u * 1.257)) for u in range(1, 6)], (0.9, 0.9), 1.9, sway=STILL))
    for j in range(2):          # the loose fingers it walks on
        limbs.append(rib(f"Stub{k}_{j}", f"Side{k}", [K.along(side, 0.12)[0], P(9.0 + 2.0 * j, 7.6 + 1.6 * j), P(10.6 + 3.6 * j, 13.0 + 0.6 * j)], (0.9, 0.5), 1.7, sway=FORE))
    lobe = rib(f"Lobe{k}", f"Side{k}", [K.along(side, 0.93)[0], P(5.4, -45.0), P(9.0, -52.0), P(8.4, -57.0), P(4.0, -55.4), P(0.4, -54.0)], (1.3, 0.8), 1.9, sway=SWING)
    limbs.append(lobe)
    for j in range(2):          # armour in rows down the flank
        z = -19.0 - 8.4 * j
        limbs.append(rib(f"Hoop{k}_{j}", "Core", [P(0.3, z), P((5.4, 4.3)[j], z - 0.8)], (1.3, 1.2), 1.7))
    prisms += [p for i in (2, 4, 6) for p in K.plates(K.find(limbs, f"Ray{k}_{i}"), (0.90,), (0.5, 1.5, 3.4))] + K.plates(side, (0.56,), (0.5, 1.6, 3.4))
membranes += [K.web("Side0", "Side1", 2), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 17.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Spot{{k}}_{j}" for j in range(3)] + [f"Hoop{{k}}_{j}" for j in range(2)] + ["Crest{k}", "Stub{k}_0", "Stub{k}_1"] + [f"Edge{{k}}_{j}" for j in range(8)]
FORMS = {
    "Time": K.form(limbs, N, "open, close. Open, close.", grow=[("stream", "Lobe{k}", 0.5, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "the fans say go away. So does the rest of it.", grow=[("blade", "Side{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Lobe{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a brick between two dinner plates.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "wide open in the dark, for nobody.", grow=[("thread", "Lobe{k}", 0.7, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Gurnard",
    "premise": "It walks along the bottom like a brick, and then it opens. Nobody has told it that it can't fly.",
    "role": "predator",
    "symmetry": N,
    "lead": 9.6,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Flying gurnard (Dactylopterus volitans)", "kept": ["two huge round spotted fans", "a boxy armoured body", "loose fingers to walk on"],
              "changed": ["no up: two faces the same", "a sting between the tail lobes"], "vessel": "no hull opens like that"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 3.8, "speed_ease": 1.4, "feel": "Steady and square, and wider than you remember. Close the fans in your mind before the gap."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
