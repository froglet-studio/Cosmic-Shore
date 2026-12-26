"""The Sturgeon: a long armoured fish. A shovel of a nose with four hanging feelers, and rows of diamond plates down its whole length, spread low fins, and a long swept tail.

THE REAL ANIMAL (Acipenser): older than the dinosaurs' end, it tastes the river bed with its feelers and can live a hundred years.
THE HYPERSEA'S: N = 2, seen from above. No other body here wears its plates in rows.

PRISMS: 1 on the fore fin, 3 on the flank and 1 on the tail a side, + 1 sting = 11.
MOTION (science): a slow bend that starts at the shoulder and grows to the tail.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 72.0
FORE = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -24.0], [0, 0, -48.0], [0, 0, -LONG]], girth=(1.7, 0.9), design="core", step=2.8)

BEND = {"dir": [0, 1, 0], "amp": 1.8, "waves": 0.6, "pow": 2.0}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 18.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    nose = rib(f"Shovel{k}", None, [P(0.4, -1.8), P(0.4, 11.6), P(2.0, 9.6), P(3.4, 5.0), P(4.8, -1.0), P(6.4, -8.0), P(7.0, -14.0), P(6.8, -18.4), P(3.0, -15.6), P(0.5, -14.6)], (1.5, 1.1), 1.8)
    lamp = rib(f"Lamp{k}", f"Shovel{k}", [K.along(nose, 0.62)[0]] + [P(*q) for q in loop(3.6, -4.0, 0.8, 0.8, 7)], (1.2, 1.2), 0.8)
    limbs += [nose, lamp]
    for j, (s, r, z) in enumerate(((0.38, 5.6, 6.4), (0.44, 7.4, 3.0))):          # the feelers
        limbs.append(rib(f"Barb{k}_{j}", f"Shovel{k}", [K.along(nose, s)[0], P(r - 1.8, z + 0.6), P(r, z - 1.8), P(r + 0.4, z - 4.6)], (1.0, 0.5), 1.8, sway=FORE))
    side = rib(f"Side{k}", "Core", [P(0.5, -14.8), P(5.4, -14.6), P(7.6, -21.0), P(7.7, -28.0), P(7.0, -38.0), P(5.0, -52.0), P(3.0, -63.0), P(1.8, -LONG)], (1.4, 1.0), 2.4, sway=BEND)
    limbs.append(side)
    for j in range(9):          # diamond plates down the flank, half standing proud of it
        s = 0.17 + 0.082 * j
        q = K.rz(K.along(side, s)[0])
        w = 2.5 - 0.14 * j
        limbs.append(rib(f"Scute{k}_{j}", f"Side{k}", [K.along(side, s)[0], P(q[0] + w * 0.9, q[1] - 0.6), P(q[0] + 0.1, q[1] - w * 1.15), P(q[0] - w * 0.8, q[1] - 0.6), P(q[0], q[1] + w * 0.8)], (1.3, 0.9), 1.5, sway=BEND))
    for j in range(7):          # and half of each plate down the middle: the other side brings the other half
        z = -20.0 - 6.4 * j
        w = 2.4 - 0.18 * j
        limbs.append(rib(f"Keel{k}_{j}", "Core", [P(0.1, z + w), P(w * 0.9, z), P(0.1, z - w * 1.2)], (1.3, 0.9), 1.5))
    def fin(tag, s0, s1, pts, own, count):
        out = rib(f"{tag}{k}", f"Side{k}", [K.along(side, s0)[0]] + [P(*q) for q in pts] + [K.along(side, s1)[0]], (1.3, 0.8), 2.2, sway=own)
        limbs.append(out)
        for j in range(count):
            s = 0.34 + 0.40 * j / max(1, count - 1)
            root = K.along(side, s0 + (s1 - s0) * (j + 1) / (count + 1))[0]
            limbs.append(rib(f"{tag}Ray{k}_{j}", f"Side{k}", [root, K.along(out, s)[0]], (0.8, 0.5), 2.8, sway=own))
        return out
    fore = fin("Oar", 0.13, 0.26, ((13.0, -21.0), (19.0, -28.0), (20.6, -34.0), (17.0, -34.6), (11.6, -30.4)), dict(FORE, dir=[1, 0, 0]), 4)
    fin("Vent", 0.66, 0.74, ((9.0, -55.6), (12.4, -61.0), (11.8, -63.6), (8.0, -61.6)), dict(HIND, dir=[1, 0, 0]), 3)
    lobe = rib(f"Sweep{k}", f"Side{k}", [K.along(side, 0.93)[0], P(5.0, -73.6), P(9.4, -81.0), P(12.0, -89.6), P(8.0, -85.0), P(4.2, -79.6), K.along(side, 1.0)[0]], (1.4, 0.9), 2.2, sway=SWING)
    limbs.append(lobe)
    prisms += K.plates(fore, (0.30,), (0.5, 1.5, 3.4)) + K.plates(side, (0.24, 0.44, 0.64), (0.5, 1.6, 3.6)) + K.plates(lobe, (0.34,), (0.5, 1.5, 3.2))
membranes += [K.web("Shovel0", "Shovel1", 3), K.web("Side0", "Side1", 3)]
prisms.append(K.sting(tail, -LONG - 17.6, 5.4))
SKIN = ["Lamp{k}", "Barb{k}_0", "Barb{k}_1", "Vent{k}"] + [f"Scute{{k}}_{j}" for j in range(9)] + [f"Keel{{k}}_{j}" for j in range(7)] + [f"OarRay{{k}}_{j}" for j in range(4)] + [f"VentRay{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "the same river, a hundred years running.", grow=[("stream", "Sweep{k}", 0.5, (0.5, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the plates have edges.", grow=[("blade", "Scute{k}_2", 0.45, (1.0, 0.0, -0.3), 5.0)], thorns=["Oar{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a row of shields, and something old inside them.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "it goes to the sea and comes back, and the river is still there.", grow=[("thread", "Oar{k}", 0.45, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Sturgeon",
    "premise": "A long fish in rows of diamond plates, with a shovel of a nose, four feelers under it, and a long swept tail.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sturgeon (Acipenser)", "kept": ["rows of diamond plates", "the shovel nose", "the feelers", "the swept tail"],
              "changed": ["no up: two faces the same", "a sting between the lobes"], "vessel": "no hull wears its armour in rows"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 26.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 2.6, "speed_ease": 1.4, "feel": "Heavy and even. It takes a while to turn and nothing much stops it."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
