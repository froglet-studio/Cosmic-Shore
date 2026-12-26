"""The Zeus: a John Dory, a fish like a dinner plate with a thumbprint on it, trailing its own rigging.

THE REAL ANIMAL (Zeus faber): so thin from the front that what it hunts does not see it coming. It drifts up, edge on, and shoots its whole mouth forward. There is a dark round spot on each side. People say it is a saint's thumb. The fish has not confirmed this.
THE HYPERSEA'S: N = 2. In one plane, a deep round plate of a body with one great ringed spot a side, a sour jutting jaw, and seven long spines whose threads trail far past the tail. In the other, almost nothing, on purpose, and two small round fins.

PRISMS: 4 round the rim a side (8) + 1 on the longest spine a side (2) + 1 sting = 11.
MOTION (science): the body holds still, the small fins flutter, the threads arrive a good while later.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 84.0
FORE = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -28.0], [0, 0, -56.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

TRAIL = {"dir": [1, 0, 0], "amp": 8.0, "waves": 0.8, "pow": 1.6}
FLUT = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.3, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane, where there is hardly any fish
    face = rib(f"Face{k}", None, [P(1.8, 10.4), P(1.4, 21.0), P(4.0, 32.0), P(6.4, 30.0), P(9.0, 22.0), P(15.0, 12.0), P(22.0, 2.0)], (2.2, 1.9), 2.2)          # the jaw, and up over the brow
    side = rib(f"Side{k}", f"Face{k}", [K.along(face, 1.0)[0], P(27.0, -8.0), P(30.0, -22.0), P(28.0, -38.0), P(20.0, -54.0), P(9.0, -64.0), P(3.6, -70.0)], (2.4, 1.9), 2.4)
    limbs += [face, side]
    limbs.append(rib(f"Slit{k}", f"Face{k}", [K.along(face, 0.44)[0], P(3.0, 26.0), P(4.6, 18.0)], (1.4, 1.1), 2.0))          # a very sour mouth
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.74)[0]] + [P(*q) for q in loop(8.6, 14.0, 2.4, 2.6, 9)], (1.6, 1.6), 1.3))
    gill = rib(f"Collar{k}", "Core", [[0, 0, -6.0 - S], P(9.0, -4.0), P(17.0, 0.0), K.along(face, 0.94)[0]], (1.6, 1.3), 2.8)
    limbs.append(gill)
    ring0 = rib(f"Mark{k}_0", "Core", [[0, 0, -28.0 - S]] + [P(*q) for q in loop(13.0, -26.0, 7.0, 7.0, 12)], (1.8, 1.8), 2.2)          # the thumbprint, two rings
    limbs.append(ring0)
    limbs.append(rib(f"Mark{k}_1", f"Mark{k}_0", [K.along(ring0, 0.40)[0]] + [P(*q) for q in loop(13.0, -26.0, 4.0, 4.0, 10)], (1.5, 1.5), 2.2))
    spines = []
    for j in range(6):          # the back spines, each with a thread
        u = j / 5.0
        q = K.along(side, 0.04 + 0.44 * u)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        L = 1.0 - 0.10 * j
        spines.append(rib(f"Ray{k}_{j}", f"Side{k}", [q, P(r0 + 13.0 * L, z0 - 1.0 - 3.0 * u), P(r0 + 24.0 * L, z0 - 10.0), P(r0 + 29.0 * L - 2.0 * j, z0 - 28.0), P(r0 + 27.0 * L - 3.0 * j, z0 - 54.0 * L - 4.0), P(r0 + 23.0 * L - 3.6 * j, z0 - 82.0 * L)], (2.0, 0.4), 3.2, sway=dict(TRAIL, phase=0.5 * j)))
    limbs += spines
    prisms += K.plates(spines[1], (0.30,), (0.5, 1.9, 4.4))
    soft = [rib(f"Fin{k}_{i}", f"Side{k}", [K.along(side, t)[0], P(*q1), P(*q2)], (1.7, 0.8), 2.8) for i, (t, q1, q2) in enumerate(((0.62, (29.0, -51.0), (32.0, -58.0)), (0.86, (14.0, -66.0), (17.0, -73.0))))]          # the soft fin behind
    limbs += soft
    membranes.append(K.web(soft[0], soft[1], 4))
    fan = rib(f"Fluke{k}", f"Side{k}", [K.along(side, 0.98)[0], P(7.0, -78.0), P(12.0, -92.0), P(7.0, -96.0), P(0.4, -94.0)], (1.9, 1.2), 2.6)
    limbs.append(fan)
    flank = rib(f"Case{k}", None, [Q(1.8, 10.4), Q(4.0, 0.0), Q(4.6, -18.0), Q(3.4, -44.0), Q(1.0, -68.0)], (1.7, 1.3), 4.0)
    limbs.append(flank)
    oar = [rib(f"Oar{k}_{i}", f"Case{k}", [K.along(flank, 0.34)[0], Q(11.0, -9.0 - 7.0 * i), Q(18.0, -13.0 - 6.0 * i), Q(20.0, -21.0)], (1.5, 0.9), 2.6, sway=FLUT) for i in range(2)]
    limbs += oar
    membranes.append(K.web(oar[0], oar[1], 2))
    prisms += K.plates(side, (0.20, 0.34, 0.48, 0.62), (0.5, 2.1, 4.8))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2), K.web("Fluke0", "Fluke1", 2)]
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = ["Lamp{k}", "Slit{k}", "Collar{k}", "Case{k}", "Mark{k}_1", "Fin{k}_1", "Oar{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "the threads are still in the last place it was.", grow=[("stream", "Ray{k}_1", 0.95, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "from the front there is only the edge.", grow=[("blade", "Side{k}", 0.3, (1.0, 0.0, -0.3), 8.0)], thorns=["Ray{k}_4"], bare=SKIN),
    "Mass": K.form(limbs, N, "the plate has been filled.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it leaned forward. All of it leaned forward.", grow=[("thread", "Ray{k}_0", 0.95, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Zeus",
    "premise": "There is a thumbprint on it. Nobody will say whose.",
    "role": "predator",
    "symmetry": N,
    "lead": 20.6,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "John Dory (Zeus faber)", "kept": ["one great ringed spot on each side", "long spines with trailing threads", "a body like a plate, a sour jutting jaw"],
              "changed": ["spines on both sides, because there is no up", "a sting through the tail"], "vessel": "no hull is a plate with rigging"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 2.4, "speed_ease": 1.4, "feel": "Hang. Turn edge on. Open the mouth."},
}
