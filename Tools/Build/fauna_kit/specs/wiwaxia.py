"""The Wiwaxia: a small scaled mound with two rows of tall blades, half a billion years old and still overdressed.

THE REAL ANIMAL (Wiwaxia corrugata): a soft slug of the Burgess Shale under rows of ribbed leaf-shaped scales, with a line of long flat spines up each side. Nobody is sure who its relatives are.
THE HYPERSEA'S: N = 2, seen from above. A plain oval body, shingled all over with leaf scales, five broad sword blades a side sweeping up and back, longest in the middle.

PRISMS: 1 on each blade (10) + 2 on the hem a side (4) + 1 sting = 15.
MOTION (science): the hem ripples along; the blades nod one after another, a beat late.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 70.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -24.0], [0, 0, -48.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 30.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    side = rib(f"Side{k}", None, [P(1.8, 10.4), P(9.0, 9.0), P(16.0, 1.0), P(20.0, -13.0), P(20.5, -28.0), P(17.0, -43.0), P(9.0, -54.0), P(0.3, -58.0)], (2.4, 2.4), 1.8, sway={"dir": [1, 0, 0], "amp": 1.2, "waves": 1.6, "pow": 0.6})
    limbs.append(side)
    for j in range(3):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (-4.0, -23.0, -42.0)[j] - S, 0.62, (1.2, 1.2), 2.8))
    for j in range(5):          # shingles, a row down each half: pointed leaf scales, each lying over the next
        z = 4.0 - 11.5 * j
        r = (4.6, 6.4, 7.2, 6.6, 4.2)[j]
        w = (4.0, 5.4, 6.0, 5.4, 3.6)[j]
        limbs.append(rib(f"Scale{k}_{j}", "Core", [[0, 0, z - S], P(r, z + 1.0), P(r + w, z - 4.0), P(r + 0.72 * w, z - 11.0), P(r, z - 17.0), P(r - 0.72 * w, z - 11.0), P(max(0.6, r - w), z - 4.0), P(r - 0.4, z + 0.8)], (1.2, 1.2), 2.8))
    for j in range(5):          # the blades: broad flat swords, narrow at the root, rooted up on the back
        t = 0.20 + 0.15 * j
        q = K.along(side, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        L = (32.0, 47.0, 54.0, 48.0, 32.0)[j]
        w = (3.0, 3.8, 4.2, 3.8, 3.0)[j]
        tilt = (0.42, 0.10, -0.20, -0.55, -1.0)[j]
        ux, uz = math.cos(tilt), math.sin(tilt)
        E = lambda u, s: P(r0 + L * u * ux - s * w * uz, z0 + L * u * uz + s * w * ux - 13.0 * u * u)
        nod = {"dir": [0, 0, 1], "amp": 2.8, "waves": 0.2, "pow": 1.5, "phase": 0.7 * j}
        for i, s in enumerate((1, -1)):
            limbs.append(rib(f"Blade{k}_{j}_{i}", f"Side{k}", [q, E(0.10, 0.45 * s), E(0.34, 0.95 * s), E(0.60, 1.0 * s), E(0.84, 0.62 * s), E(1.0, 0.0)], (1.5, 0.8), 3.2, sway=nod))
        membranes.append(K.web(f"Blade{k}_{j}_0", f"Blade{k}_{j}_1", 2))
        prisms += K.plates(limbs[-1], (0.40,), (0.5, 2.0, 5.0))
    prisms += K.plates(side, (0.27, 0.92), (0.5, 1.9, 4.2))
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 29.6, 5.0))
SKIN = [f"Hoop{{k}}_{j}" for j in range(3)] + [f"Scale{{k}}_{j}" for j in range(5)] + [f"Blade{{k}}_{j}_0" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "it has worn this outfit for five hundred million years.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "ten blades and no idea what for.", grow=[("blade", "Blade{k}_2_1", 0.7, (1.0, 0.0, -0.3), 8.0)], thorns=["Blade{k}_1_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "a small hill with opinions.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "nobody could say what it was related to. Now there is more of it.", grow=[("thread", "Blade{k}_2_1", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Wiwaxia",
    "premise": "Nobody knows what it is related to. It has stopped going to reunions.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 18.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Wiwaxia corrugata, Burgess Shale", "kept": ["two rows of long curved blades", "leaf-shaped scales in rows", "a plain oval body with no face"],
              "changed": ["no up: two faces the same", "a sting behind"], "vessel": "no hull is shingled"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 11.0, "mouth_reach": 17.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Slide. Bristle. Slide."},
}
