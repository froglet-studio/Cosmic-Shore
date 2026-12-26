"""The Lophius: a goosefish, which is a mouth, with enough fish behind it to move it about.

THE REAL ANIMAL (Lophius americanus): flat as a doormat, and a third of it is jaw. Its teeth lean inward and fold down when something goes in, and do not when it wants to come out. A fringe of torn skin runs round its edge, so there is no edge to see. It fishes with a flag on a rod between its eyes, and has been opened and found to hold a goose.
THE HYPERSEA'S: N = 2. In one plane, a vast round head with the jaw as its front edge, rows of teeth leaning in, a fringe of rags all round, two broad arms like fins with elbows, and a short thin tail. In the other, almost nothing, a doormat, and a rod with a flag on it.

PRISMS: 3 round the edge of each side (6) + 1 on each arm (2) + 1 on each side of the tail (2) + 1 sting = 11.
MOTION (science): it is the floor. Then it is not.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 148.0
FORE = {"dir": [0, 0, 1], "amp": 3.8, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -28.0], [0, 0, -92.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

RAG = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.3, "pow": 1.2}
PAT = {"dir": [0, 0, 1], "amp": 7.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 30.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: hardly anything
    side = rib(f"Side{k}", None, [P(1.8, 28.4), P(10.0, 34.0), P(26.0, 36.0), P(41.0, 24.0), P(47.0, 6.0), P(43.0, -14.0), P(30.0, -32.0), P(16.0, -46.0), P(9.0, -62.0), P(5.0, -84.0), P(3.0, -98.0)], (2.8, 1.6), 3.8)
    limbs.append(side)
    prisms += K.plates(side, (0.40, 0.50, 0.60), (0.5, 2.1, 5.0)) + K.plates(side, (0.84,), (0.5, 1.8, 4.2))
    jaw = rib(f"Jaw{k}", f"Side{k}", [K.along(side, 0.30)[0], P(43.0, 42.0), P(36.0, 58.0), P(20.0, 69.0), P(0.4, 73.0)], (4.4, 3.4), 3.0)          # the front edge is the lower jaw
    limbs.append(jaw)
    gum = rib(f"Gum{k}", f"Side{k}", [K.along(side, 0.24)[0], P(26.0, 40.0), P(12.0, 43.0), P(0.4, 44.0)], (1.8, 1.4), 3.4)          # the upper one is shorter
    limbs.append(gum)
    for j in range(6):          # teeth that lean in
        q = K.along(jaw, 0.26 + 0.13 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        L = 20.0 if j % 2 else 12.0
        limbs.append(rib(f"Fang{k}_{j}", f"Jaw{k}", [q, P(max(0.5, r0 - 0.35 * L), z0 - 0.94 * L)], (4.6, 0.3), 3.4))
    for j in range(3, 8):          # the fringe of rags
        on, t = (jaw, 0.16 + 0.26 * j) if j < 3 else (side, 0.36 + 0.088 * (j - 3))
        q = K.along(on, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        n = math.hypot(r0, z0 - 6.0)
        u, v = r0 / n, (z0 - 6.0) / n
        limbs.append(rib(f"Rag{k}_{j}", f"{'Jaw' if j < 3 else 'Side'}{k}", [q, P(r0 + 4.0 * u + 1.0, z0 + 4.0 * v - 1.6), P(r0 + 8.0 * u, z0 + 8.0 * v - 4.0)], (1.4, 0.5), 3.4, sway=dict(RAG, phase=0.8 * j)))
    limbs.append(rib(f"Lamp{k}", f"Side{k}", [K.along(side, 0.13)[0]] + [P(*q) for q in loop(12.6, 29.0, 2.6, 2.8, 9)], (1.8, 1.8), 1.4))
    arm = rib(f"Fore{k}", f"Side{k}", [K.along(side, 0.60)[0], P(46.0, -26.0), P(54.0, -30.0)], (3.4, 2.4), 3.0, sway=PAT)          # an arm with an elbow
    limbs.append(arm)
    prisms += K.plates(arm, (0.50,), (0.5, 1.8, 4.0))
    w = K.along(arm, 0.96)[0]
    rays = [rib(f"Ray{k}_{i}", f"Fore{k}", [w, P(r, z)], (1.6, 0.6), 4.0, sway=PAT) for i, (r, z) in enumerate(((69.0, -23.0), (70.0, -38.0), (61.0, -49.0)))]
    limbs += rays
    membranes += [K.web(rays[0], rays[1], 2), K.web(rays[1], rays[2], 2)]
    fan = [rib(f"Fan{k}_{i}", f"Side{k}", [K.along(side, 0.985)[0], P(r, z)], (1.7, 0.7), 4.6, sway=RAG) for i, (r, z) in enumerate(((3.0, -118.0), (13.0, -114.0)))]
    limbs += fan
    membranes.append(K.web(fan[0], fan[1], 2))
    rod = rib(f"Rod{k}", None, [Q(1.8, 28.4), Q(9.0, 34.0), Q(24.0, 40.0), Q(33.0, 50.0), Q(35.0, 58.0)], (1.4, 0.7), 4.0, sway=RAG)          # a fishing rod
    limbs.append(rod)
    e = K.along(rod, 0.98)[0]
    flag = [rib(f"Flag{k}_{i}", f"Rod{k}", [e, Q(r, z)], (1.6, 0.6), 3.0, sway=RAG) for i, (r, z) in enumerate(((31.0, 73.0), (44.0, 71.0)))]
    limbs += flag
    membranes.append(K.web(flag[0], flag[1], 2))
    flank = rib(f"Case{k}", None, [Q(1.8, 28.4), Q(6.0, 18.0), Q(7.0, -6.0), Q(5.0, -40.0), Q(1.4, -92.0)], (1.8, 1.3), 6.0)
    limbs.append(flank)
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Lamp{k}", "Rod{k}", "Flag{k}_0", "Flag{k}_1", "Case{k}", "Gum{k}", "Fan{k}_0"] + [f"Rag{{k}}_{j}" for j in range(3, 8)] + [f"Ray{{k}}_{i}" for i in range(3)] + [f"Fang{{k}}_{j}" for j in range(6)]
FORMS = {
    "Time": K.form(limbs, N, "the floor has moved.", grow=[("stream", "Ray{k}_1", 0.95, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "they fold inward. Only inward.", grow=[("blade", "Fore{k}", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Ray{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "one was opened. There was a goose.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a flag on a rod, and a great deal of patience.", grow=[("thread", "Ray{k}_2", 0.95, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Lophius",
    "premise": "A mouth, with enough fish behind it to move it about.",
    "role": "predator",
    "symmetry": N,
    "lead": 43.4,
    "sway_hz": 0.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Goosefish (Lophius americanus)", "kept": ["a vast round head whose front edge is the jaw", "teeth that lean in, and a fringe of rags", "two fins with elbows and a thin tail"],
              "changed": ["the jaw opens forward, because there is no up", "a sting behind the tail"], "vessel": "no hull has swallowed a goose"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 10.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Be the floor. Be the floor. Open."},
}
