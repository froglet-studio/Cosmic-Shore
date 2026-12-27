"""The Kentrosaurus: plates in front, spikes behind, and a tail that knows where you are.

THE REAL ANIMAL (Kentrosaurus aethiopicus): the size of a cow and armed like a gate. Small plates run down its neck and shoulders and turn, half way along, into pairs of spikes as long as an arm; one more spike stands out sideways from each shoulder. The tail could swing right round to either side, quickly enough to go through bone.
THE HYPERSEA'S: N = 2. In one plane, a high arched back seen from its side, plates that become long spikes from the hip to the tip of the tail. In the other, a small head on a narrow neck, a spike out from each shoulder and four pillars of legs.

PRISMS: 4 along each arched back (8) + 1 on each shoulder spike (2) + 1 sting = 11.
MOTION (science): grazing. Grazing. Behind you.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 172.0
FORE = {"dir": [0, 0, 1], "amp": 3.8, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -30.0], [0, 0, -104.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

WALK = {"dir": [0, 0, 1], "amp": 6.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 24.0], [0, 0, -LONG - 28.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 30.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: legs, shoulders and the head's width
    back = rib(f"Ridge{k}", None, [P(1.8, 28.4), P(5.0, 20.0), P(9.0, 8.0), P(20.0, -10.0), P(29.0, -32.0), P(27.0, -54.0), P(15.0, -78.0), P(8.0, -104.0), P(3.4, -134.0)], (3.0, 1.6), 3.8)
    limbs.append(back)
    prisms += K.plates(back, (0.22, 0.38, 0.54, 0.70), (0.5, 2.1, 5.0))
    for j in range(3):          # the small plates of the neck and shoulders
        t = 0.11 + 0.105 * j
        q, e = K.along(back, t)[0], K.along(back, t + 0.075)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        r1, z1 = K.rz(e)[0], e[2] + S
        L = 8.0 + 2.6 * j
        limbs.append(rib(f"Plate{k}_{j}", f"Ridge{k}", [q, P(r0 + 0.55 * L, z0 + 2.4), P((r0 + r1) / 2 + 1.25 * L, (z0 + z1) / 2 - 3.0), P(r1 + 0.4 * L, z1 - 3.4), e], (2.6, 2.0), 3.0))
    for j in range(6):          # and then the spikes
        t = 0.46 + 0.098 * j
        q = K.along(back, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        L = (22.0, 27.0, 29.0, 28.0, 26.0, 24.0)[j]
        limbs.append(rib(f"Spike{k}_{j}", f"Ridge{k}", [q, P(r0 + 0.86 * L, z0 - 0.50 * L)], (4.4, 0.3), 3.4))
    neck = rib(f"Neck{k}", None, [Q(1.8, 28.4), Q(3.4, 34.0), Q(7.0, 42.0), Q(6.0, 50.0), Q(3.4, 58.0), Q(3.0, 64.0), Q(0.4, 67.0)], (2.4, 1.8), 2.8)          # a small narrow head
    limbs.append(neck)
    brow = rib(f"Brow{k}", None, [P(1.8, 28.4), P(4.4, 34.0), P(9.0, 41.0), P(6.4, 51.0), P(3.6, 59.0), P(0.4, 65.0)], (2.6, 1.8), 2.8)          # and its profile
    limbs.append(brow)
    limbs.append(rib(f"Lamp{k}", f"Neck{k}", [K.along(neck, 0.48)[0]] + [Q(*q) for q in loop(9.0, 45.0, 1.8, 2.0, 8)], (1.6, 1.6), 1.3))
    flank = rib(f"Case{k}", None, [Q(1.8, 28.4), Q(5.0, 14.0), Q(14.0, -4.0), Q(19.0, -28.0), Q(16.0, -52.0), Q(7.0, -78.0), Q(2.4, -112.0)], (2.4, 1.4), 4.4)
    limbs.append(flank)
    shoulder = rib(f"Shoulder{k}", f"Case{k}", [K.along(flank, 0.24)[0], Q(30.0, -12.0), Q(46.0, -25.0)], (3.6, 0.4), 3.6)          # a spike out sideways
    limbs.append(shoulder)
    prisms += K.plates(shoulder, (0.36,), (0.5, 1.7, 4.0))
    for j, (t, kn, an, toe) in enumerate(((0.32, (28.0, 4.0), (34.0, 3.0), (39.0, 11.0)), (0.60, (32.0, -48.0), (37.0, -62.0), (43.0, -55.0)))):
        leg = rib(f"Pillar{k}_{j}", f"Case{k}", [K.along(flank, t)[0], Q(*kn), Q(*an), Q(*toe)], (5.0, 3.2), 3.4, sway=dict(WALK, phase=3.1 * j + 3.1 * k))
        limbs.append(leg)
membranes += [K.web("Ridge0", "Ridge1", 2), K.web("Neck0", "Neck1", 2), K.web("Brow0", "Brow1", 2)]
prisms.append(K.sting(tail, -LONG - 27.6, 6.0))
SKIN = ["Case{k}", "Lamp{k}", "Pillar{k}_0", "Pillar{k}_1"] + [f"Plate{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "the tail was over there a moment ago.", grow=[("stream", "Spike{k}_3", 0.95, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "every spike is a pair, and every pair is pointing.", grow=[("blade", "Spike{k}_1", 0.95, (1.0, 0.0, -0.3), 8.0)], thorns=["Spike{k}_4"], bare=SKIN),
    "Mass": K.form(limbs, N, "armed like a gate.", grow=[("prop", "Ridge{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it does not need to see you.", grow=[("thread", "Spike{k}_5", 0.95, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Kentrosaurus",
    "premise": "Plates in front, spikes behind, and a tail that knows where you are.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 37.4,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Kentrosaurus aethiopicus", "kept": ["small plates in front that turn into long spikes behind", "a spike out from each shoulder", "a small narrow head and four pillars of legs"],
              "changed": ["it is armed above and below, because there is no up", "a sting beyond the last spike"], "vessel": "no hull is armed like a gate"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Grazing. Grazing. Behind you."},
}
