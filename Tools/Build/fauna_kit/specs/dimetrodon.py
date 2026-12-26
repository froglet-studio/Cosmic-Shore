"""The Dimetrodon: a low-slung hunter with a sail, and here a second sail, because nobody said which way was up.

THE REAL ANIMAL (Dimetrodon grandis): not a dinosaur, and older than any of them; closer to us than to a lizard. The bones of its back grew into tall spines with skin between them. For the sun, or for show, or for something it did not write down.
THE HYPERSEA'S: N = 2. In one plane, two great round sails on long spines, one each side of the body. In the other, four short sprawling legs. A deep narrow head with a notch in the jaw, and a long tapering tail.

PRISMS: 1 on four of the seven spines a side (8) + 2 down each flank (4) + 1 sting = 13.
MOTION (science): it waddles; the sails lean into the turn a little after the body does.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 122.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -38.0], [0, 0, -78.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

LEAN = {"dir": [1, 0, 0], "amp": 3.4, "waves": 0.2, "pow": 1.4}
WALK = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 18.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 18.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the legs, and the width of the body
    face = rib(f"Face{k}", None, [P(1.8, 16.4), P(8.4, 13.0), P(9.8, 20.0), P(8.8, 28.0), P(6.8, 36.0), P(4.4, 42.4), P(0.3, 44.0)], (2.3, 1.9), 2.8)          # a deep narrow head
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.42)[0]] + [P(*q) for q in loop(5.6, 23.0, 1.6, 1.9, 6)], (1.4, 1.4), 1.0))
    limbs.append(rib(f"Brow{k}", None, [Q(1.8, 16.4), Q(6.0, 17.0), Q(5.8, 25.0), Q(3.6, 35.0), Q(0.3, 44.0)], (1.8, 1.5), 3.2))          # the head has a width too
    for j, (s, q) in enumerate(((0.80, (3.0, 32.6)), (0.68, (4.0, 26.0)))):          # fangs, turned in over the jaw line
        limbs.append(rib(f"Mark{k}_{j}", f"Face{k}", [K.along(face, s)[0], P(*q)], (1.7, 0.4), 2.6))
    side = rib(f"Side{k}", None, [P(1.8, 16.4), P(8.0, 10.0), P(9.6, 0.0), P(9.8, -24.0), P(8.0, -46.0), P(5.0, -64.0), P(2.6, -84.0), P(0.4, -104.0)], (2.2, 1.7), 4.2)
    flank = rib(f"Case{k}", None, [Q(1.8, 16.4), Q(6.6, 12.0), Q(10.6, 2.0), Q(12.6, -18.0), Q(10.6, -42.0), Q(5.8, -60.0), Q(2.6, -84.0), Q(0.4, -104.0)], (2.2, 1.7), 4.2)
    limbs += [side, flank]
    for j in range(7):          # the spines of the sail
        u = j / 6.0
        root = 0.06 + 0.62 * u
        tall = 9.0 + 41.0 * math.sin(math.pi * (0.08 + 0.88 * u)) ** 0.9
        q = K.along(side, root)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        fan = 3.0 * (0.4 - u)
        limbs.append(rib(f"Ray{k}_{j}", f"Side{k}", [q, P(r0 + 0.5 * tall, z0 + 0.35 * fan), P(r0 + tall, z0 + fan)], (1.7, 0.7), 4.4, sway=LEAN))
        if j:
            membranes.append(K.web(f"Ray{k}_{j - 1}", f"Ray{k}_{j}", 2))
        if j in (1, 2, 4, 5):
            prisms += K.plates(limbs[-1], (0.80,), (0.5, 2.0, 4.6))
    for j, (t, pts) in enumerate(((0.20, ((22.0, 3.0), (27.0, 12.0), (29.0, 18.0))), (0.56, ((21.0, -47.0), (27.0, -40.0), (31.0, -36.0))))):          # four sprawling legs
        q = K.along(flank, t)[0]
        leg = rib(f"Stride{k}_{j}", f"Case{k}", [q] + [Q(*p) for p in pts], (3.4, 1.8), 3.0, sway=dict(WALK, phase=3.1 * ((j + k) % 2)))
        limbs.append(leg)
        r2, z2 = pts[-1]
        for i, d in enumerate((-1.8, 2.4)):
            limbs.append(rib(f"Toe{k}_{j}_{i}", f"Stride{k}_{j}", [K.along(leg, 0.98)[0], Q(r2 + d + 0.6, z2 + 5.4 - abs(d))], (1.3, 0.4), 2.4, sway=WALK))
    prisms += K.plates(flank, (0.36, 0.48), (0.5, 2.0, 4.6))
membranes += [K.web("Face0", "Face1", 2), K.web("Case0", "Case1", 2)]
prisms.append(K.sting(tail, -LONG - 17.6, 5.0))
SKIN = ["Lamp{k}", "Brow{k}", "Mark{k}_0", "Mark{k}_1"] + [f"Toe{{k}}_{j}_{i}" for j in range(2) for i in range(2)] + [f"Ray{{k}}_{j}" for j in (0, 2, 3, 6)]
FORMS = {
    "Time": K.form(limbs, N, "the sun is on it. It will be along.", grow=[("stream", "Ray{k}_4", 0.95, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "all of the spines, and none of them for you. Yet.", grow=[("blade", "Ray{k}_4", 0.6, (1.0, 0.0, -0.3), 8.0)], thorns=["Stride{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "a warm morning, and a large breakfast.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it is still putting up the sail.", grow=[("thread", "Ray{k}_4", 0.95, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Dimetrodon",
    "premise": "It is not a dinosaur. It has stopped saying so.",
    "role": "predator",
    "symmetry": N,
    "lead": 27.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Dimetrodon grandis, early Permian", "kept": ["a tall round sail on spines", "a deep narrow head", "short sprawling legs, a long tail"],
              "changed": ["a sail on both sides, because there is no up", "a sting at the tail's tip"], "vessel": "no hull carries a sail on spines"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 2.8, "speed_ease": 1.4, "feel": "Bask. Waddle. Bite."},
}
