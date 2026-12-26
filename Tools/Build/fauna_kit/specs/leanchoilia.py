"""The Leanchoilia: two arms, six whips, and it feels the whole room at once.

THE REAL ANIMAL (Leanchoilia superlata): a palm-long hunter of the old Cambrian mud, four eyes under a pointed hood. Each of its two great arms split into three branches and each branch ran out into a whip longer than the animal.
THE HYPERSEA'S: N = 2, seen from above. A pointed hood, eleven short plates down a tapering body, a spined triangle at the end, and two great arms at the front, each splitting into three long whips that sweep out and back past everything.

PRISMS: 1 on each of six plates a side (12) + 1 sting = 13.
MOTION (science): the six whips trail and feel, each a little later than the one before; the plates row.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 104.0
FORE = {"dir": [0, 0, 1], "amp": 3.2, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 1.8, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -34.0], [0, 0, -70.0], [0, 0, -LONG]], girth=(1.9, 0.9), design="core", step=2.8)

ROW = {"dir": [0.2, 1, 0], "amp": 3.0, "waves": 0.3, "pow": 1.3}
WHIP = {"dir": [1, 0, 0], "amp": 7.0, "waves": 0.8, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 18.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 14.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    hood = rib(f"Face{k}", None, [P(1.8, 12.4), P(0.6, 27.0), P(7.0, 21.0), P(13.0, 10.0), P(16.4, -4.0), P(17.0, -16.0)], (2.2, 1.7), 2.0)          # the hood, pointed in front
    hem = rib(f"Hoop{k}", "Core", [[0, 0, -16.0 - S], P(8.0, -15.0), P(17.0, -16.0)], (1.6, 1.4), 2.4)
    limbs += [hood, hem]
    membranes.append(K.web(f"Face{k}", f"Hoop{k}", 3))
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(hood, 0.50)[0]] + [P(*q) for q in loop(6.4, 12.4, 1.8, 2.2, 8)], (1.4, 1.4), 1.1))
    arm = rib(f"Horn{k}", f"Face{k}", [K.along(hood, 0.44)[0], P(16.0, 22.0), P(23.0, 25.0), P(29.0, 22.0)], (4.2, 3.0), 2.0)          # the great arm
    limbs.append(arm)
    for j, pts in enumerate((((36.0, 25.0), (48.0, 20.0), (60.0, 4.0), (66.0, -22.0), (64.0, -54.0), (58.0, -82.0)),
                             ((35.0, 17.0), (43.0, 8.0), (50.0, -12.0), (51.0, -40.0), (47.0, -68.0), (41.0, -94.0)),
                             ((31.0, 13.0), (35.0, 0.0), (37.0, -22.0), (36.0, -48.0), (32.0, -76.0), (26.0, -104.0)))):          # three whips from its end
        limbs.append(rib(f"Whip{k}_{j}", f"Horn{k}", [K.along(arm, 0.98)[0]] + [P(*q) for q in pts], (1.9, 0.5), 3.4, sway=dict(WHIP, phase=0.7 * j)))
    for j in range(9):          # the plates down the body
        z = -22.0 - 7.4 * j
        L = 17.0 - 1.25 * j
        limbs.append(rib(f"Bar{k}_{j}", "Core", [[0, 0, z - S], P(L * 0.55, z + 0.8), P(L * 0.95, z - 2.0), P(L, z - 6.6)], (2.4, 1.3), 3.0, sway=dict(ROW, phase=0.6 * j)))
        if j:
            membranes.append(K.web(f"Bar{k}_{j - 1}", f"Bar{k}_{j}", 2))
        if j < 6:
            prisms += K.plates(limbs[-1], (0.66,), (0.5, 1.6, 3.6))
    end = rib(f"Fluke{k}", "Core", [[0, 0, -84.0 - S], P(6.0, -87.0), P(4.0, -95.0), P(0.5, -103.0)], (1.8, 1.2), 2.2)          # the spined triangle
    limbs.append(end)
    for j, t in enumerate((0.45, 0.68)):
        q = K.along(end, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        limbs.append(rib(f"Spike{k}_{j}", f"Fluke{k}", [q, P(r0 + 4.6, z0 - 5.0)], (1.2, 0.4), 2.4))
membranes.append(K.web("Fluke0", "Fluke1", 2))
prisms.append(K.sting(tail, -LONG - 17.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Spike{{k}}_{j}" for j in range(2)] + [f"Bar{{k}}_{j}" for j in range(1, 9, 2)]
FORMS = {
    "Time": K.form(limbs, N, "its hands are still arriving.", grow=[("stream", "Whip{k}_0", 0.95, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "all six of them have something to say.", grow=[("blade", "Whip{k}_0", 0.5, (1.0, 0.0, -0.3), 7.0)], thorns=["Bar{k}_2"], bare=SKIN),
    "Mass": K.form(limbs, N, "the reach is the same. There is more behind it.", grow=[("prop", "Face{k}", 0.7, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it has touched both walls. It would like further walls.", grow=[("thread", "Whip{k}_0", 0.95, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Leanchoilia",
    "premise": "It has already felt you. It is being polite.",
    "role": "predator",
    "symmetry": N,
    "lead": 17.6,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Leanchoilia superlata, Burgess Shale", "kept": ["two great arms, three whips on each", "a pointed hood", "a spined triangle for a tail"],
              "changed": ["no up: two faces the same", "a sting behind the triangle"], "vessel": "no hull feels ahead with whips"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Reach. Feel. Decide."},
}
