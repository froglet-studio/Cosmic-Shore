"""The Laphria: a robber fly, which has dressed as a bee so that nobody looks up in time.

THE REAL ANIMAL (Laphria flava): it sits on a warm log with its knees up and watches the sky through two great eyes with a dip between them. Anything that flies over, it goes up and takes, bees and wasps too, folds it in six bristled legs, and puts a stiff beak through the back of its neck. It wears a moustache of bristles to keep the struggling out of its eyes.
THE HYPERSEA'S: N = 2. In one plane, two great round eyes with a dip between, a short stiff beak in a fringe of moustache, a humped thorax, a long tapering furry body in rings, a single pair of narrow wings laid back and out, and six long bristled legs. In the other, the hump.

PRISMS: 2 on each wing (4) + 2 down each side of the body (4) + 1 on each front leg (2) + 1 sting = 11.
MOTION (science): it is a bee. It is sitting very still for a bee. It is up.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 118.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -26.0], [0, 0, -84.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

HUM = {"dir": [0, 1, 0.2], "amp": 9.0, "waves": 0.1, "pow": 1.2}
GRAB = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 22.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 34.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the hump
    eye = rib(f"Lamp{k}", None, [P(1.8, 32.4), P(4.0, 40.0), P(9.0, 48.0), P(16.0, 47.0), P(19.0, 40.0), P(15.0, 33.0), P(7.0, 32.0)], (2.6, 2.2), 2.8)          # a great round eye
    limbs.append(eye)
    beak = rib(f"Beak{k}", None, [P(1.6, 32.4), P(2.4, 42.0), P(1.8, 52.0), P(0.3, 61.0)], (2.2, 0.8), 3.0)          # a short stiff beak
    limbs.append(beak)
    membranes.append(K.web(eye, beak, 2))
    for j in range(3):          # a moustache
        e = K.along(beak, 0.42 + 0.12 * j)[0]
        limbs.append(rib(f"Whisker{k}_{j}", f"Beak{k}", [e, P(6.0 + 1.6 * j, e[2] + S + 8.0 - 2.0 * j)], (0.9, 0.2), 5.0))
    hump = rib(f"Side{k}", None, [P(1.8, 32.4), P(11.0, 28.0), P(18.0, 16.0), P(17.0, 2.0), P(9.0, -9.0), P(12.0, -18.0), P(12.0, -34.0), P(9.0, -54.0), P(4.0, -74.0), P(0.8, -82.0)], (2.8, 1.8), 3.4)          # a thorax, and a long body
    limbs.append(hump)
    prisms += K.plates(hump, (0.24, 0.60), (0.5, 2.0, 4.8))
    for j in range(5):          # in rings
        e = K.along(hump, 0.50 + 0.10 * j)[0]
        limbs.append(rib(f"Band{k}_{j}", f"Side{k}", [e, P(0.9, e[2] + S)], (1.6, 1.4), 6.0))
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.10 * r)
    front = rib(f"Sail{k}", f"Side{k}", [K.along(hump, 0.22)[0], U(38.0, 10.0), U(60.0, -6.0), U(76.0, -30.0), U(78.0, -42.0)], (2.4, 1.0), 4.0, sway=HUM)          # one pair of narrow wings
    back = rib(f"Hem{k}", f"Side{k}", [K.along(hump, 0.30)[0], U(29.0, -6.0), U(46.0, -24.0), U(64.0, -42.0), U(78.0, -42.0)], (1.4, 0.8), 4.6, sway=HUM)
    limbs += [front, back]
    membranes.append(K.web(front, back, 2))
    prisms += K.plates(front, (0.40, 0.66), (0.5, 1.8, 4.6))
    for j, (t, r1, z1, r2, z2, r3, z3) in enumerate(((0.12, 30.0, 34.0, 45.0, 40.0, 50.0, 56.0), (0.26, 34.0, 20.0, 54.0, 26.0, 70.0, 20.0), (0.36, 26.0, -22.0, 36.0, -44.0, 42.0, -80.0))):          # six legs with bristles
        leg = rib(f"Prop{k}_{j}", f"Side{k}", [K.along(hump, t)[0], P(r1, z1), P(r2, z2), P(r3, z3)], (3.0, 0.6), 4.4, sway=dict(GRAB, phase=1.0 * j))
        limbs.append(leg)
        for i in range(2):
            e = K.along(leg, 0.50 + 0.22 * i)[0]
            r0, z0 = K.rz(e)[0], e[2] + S
            limbs.append(rib(f"Hair{k}_{j}_{i}", f"Prop{k}_{j}", [e, P(r0 - 5.0, z0 + (6.0 if j < 2 else -6.0))], (0.9, 0.2), 6.0, sway=dict(GRAB, phase=1.0 * j)))
        if j == 1:
            prisms += K.plates(leg, (0.24,), (0.5, 1.8, 4.0))
    lid = rib(f"Case{k}", None, [Q(1.8, 32.4), Q(10.0, 26.0), Q(17.0, 12.0), Q(9.0, -8.0), Q(10.0, -30.0), Q(1.0, -80.0)], (2.0, 1.4), 5.0)
    limbs.append(lid)
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 21.6, 5.0))
SKIN = ["Case{k}"] + [f"Band{{k}}_{j}" for j in range(5)] + [f"Whisker{{k}}_{j}" for j in range(3)] + [f"Hair{{k}}_{j}_{i}" for j in range(3) for i in range(2)]

K.stout_all(["Prop#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it was sitting very still for a bee.", grow=[("stream", "Sail{k}", 0.95, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "through the back of the neck.", grow=[("blade", "Beak{k}", 0.95, (1.0, 0.0, -0.3), 5.0)], thorns=["Prop{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "dressed as a bee. The bee is inside.", grow=[("prop", "Side{k}", 0.55, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it saw you against the sky some time ago.", grow=[("thread", "Prop{k}_2", 0.95, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Laphria",
    "premise": "Dressed as a bee, so that nobody looks up in time.",
    "role": "predator",
    "symmetry": N,
    "lead": 28.0,
    "sway_hz": 2.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Robber fly (Laphria flava)", "kept": ["two great round eyes with a dip between them", "a stiff beak in a moustache of bristles", "a long tapering ringed body, one pair of narrow wings and bristled legs"],
              "changed": ["humped on both sides, because there is no up", "a sting at the wrong end, for a fly"], "vessel": "no hull is dressed as a bee"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 28.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Sit. Sit. Up."},
}
