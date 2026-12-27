"""The Argusianus: the great argus, a plain brown pheasant that opens its wings and has a hundred eyes.

THE REAL ANIMAL (Argusianus argus): the male clears a stage on the forest floor, sweeps it clean, and throws his wing feathers up into a cone taller than he is, every feather with a row of balls painted on it so well that they look round.
THE HYPERSEA'S: N = 2, seen from above. A small bare-faced bird under two enormous fans, six broad feathers in each with two eyes to a feather, and two tail feathers longer than all of it.

PRISMS: 1 on each feather (12) + 1 on each long tail feather (2) + 1 sting = 15.
MOTION (science): the fans open and close by a hand's breadth and the light runs along the eyes.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 44.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -30.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

FAN = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.2, "pow": 1.4}
TRAIL = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.6, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 22.0], [0, 0, -LONG - 46.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.6, 10.4), P(3.4, 10.0), P(3.8, 14.0), P(1.8, 17.0), P(0.3, 20.4)], (1.5, 0.9), 1.5)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.40)[0]] + [P(*q) for q in loop(3.0, 13.4, 0.8, 0.9, 7)], (0.9, 0.9), 0.8)
    side = rib(f"Side{k}", None, [P(1.6, 10.4), P(3.2, 6.0), P(6.6, -1.0), P(8.4, -10.0), P(6.6, -20.0), P(3.0, -28.0), P(0.3, -31.0)], (1.7, 1.3), 1.7)
    limbs += [face, lamp, side]
    for j in range(3):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (-3.0, -11.0, -20.0)[j] - S, 0.95, (1.1, 1.1), 2.6))
    for j in range(6):          # the fan: broad round-ended feathers, each with two eyes
        ang = 0.42 - 0.31 * j
        L = (44.0, 52.0, 58.0, 60.0, 58.0, 53.0, 45.0)[j]
        c, s = math.cos(ang), math.sin(ang)
        q = K.along(side, 0.24 + 0.055 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        W_ = lambda u: 1.0 + 6.6 * u ** 1.15
        E = lambda u, e: P(r0 + L * u * c - e * W_(u) * s, z0 + L * u * s + e * W_(u) * c)
        rim = rib(f"Plume{k}_{j}", f"Side{k}", [q, E(0.25, 0.9), E(0.55, 0.95), E(0.82, 0.95), E(0.95, 0.62), E(1.0, 0.0), E(0.95, -0.62), E(0.82, -0.95), E(0.55, -0.95), E(0.25, -0.9)], (1.1, 0.8), 2.9, sway=dict(FAN, phase=-0.16 * j))
        limbs.append(rim)
        for i, u in enumerate((0.60, 0.84)):          # the eyes, larger toward the end
            g = (2.2, 3.0)[i]
            cr, cz = r0 + L * u * c, z0 + L * u * s
            near = K.along(rim, (0.26, 0.37)[i])[0]
            limbs.append(rib(f"Spot{k}_{j}_{i}", f"Plume{k}_{j}", [near] + [P(*p) for p in loop(cr, cz, g, g, 6)], (0.9, 0.9), 2.4, sway=dict(FAN, phase=-0.16 * j)))
        prisms += K.plates(rim, (0.13,), (0.5, 1.7, 4.2))
    long = [rib(f"Train{k}_{i}", f"Side{k}", [K.along(side, 0.93)[0], P(4.6 + 1.4 * e, -44.0), P(8.0 + 1.6 * e, -68.0), P(13.0 + 1.5 * e, -92.0), P(20.0, -112.0)], (1.1, 0.6), 2.8, sway=TRAIL) for i, e in enumerate((1, -1))]          # one of the two long tail feathers
    limbs += long
    membranes.append(K.web(f"Train{k}_0", f"Train{k}_1", 2))
    prisms += K.plates(long[0], (0.34,), (0.5, 1.7, 4.4))
membranes += [K.web("Side0", "Side1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Plume{k}_0", f"Plume{k}_1", f"Plume{k}_2", f"Plume{k}_3", f"Plume{k}_4", f"Plume{k}_5",):
        K.fill(outline, limbs, membranes, prisms, across=2, every=9.0)
prisms.append(K.sting(tail, -LONG - 45.6, 5.0))
SKIN = ["Lamp{k}", "Train{k}_1"] + [f"Hoop{{k}}_{j}" for j in range(3)] + [f"Spot{{k}}_{j}_{i}" for j in range(6) for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "he has swept the floor. Please do not step on it.", grow=[("stream", "Train{k}_0", 0.95, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "twenty-four eyes, and none of them blinks.", grow=[("blade", "Plume{k}_3", 0.2, (1.0, 0.0, -0.3), 5.0)], thorns=["Plume{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "a very small bird holding up a very large opinion.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 3.4)]),
    "Space": K.form(limbs, N, "the eyes at the back have already seen you leave.", grow=[("thread", "Train{k}_0", 0.95, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Argusianus",
    "premise": "He is a plain brown bird. Give him a moment.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 10.4,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Great argus (Argusianus argus)", "kept": ["enormous fans of broad feathers", "a row of round eyes on every feather", "two tail feathers longer than all the rest"],
              "changed": ["no up: two faces the same", "a sting between the tail feathers"], "vessel": "no hull keeps its own stage"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Sweep. Bow. Open."},
}
