"""The Jacobin: it has not seen its own shoulders since it was a chick.

THE REAL ANIMAL (Columba livia domestica): the jacobin, a fancy pigeon kept in India before 1600 and named for the hood of a
Dominican friar. The feathers of its neck grow the wrong way, forward and up, and close round its head in a ruff so deep that it
can only look straight in front. Queen Victoria kept them. Darwin kept them too, and thought about them a good deal.

THE HYPERSEA'S: N = 2, one pigeon from in front: a small plain head at the bottom of an enormous frilled hood that opens over it
like a shell and runs down its chest, wings folded, feathered feet.

PRISMS: 3 round each side of the hood (6) + 2 on each wing (4) + 1 on each foot (2) + 1 sting = 13.
MOTION (science): it turns its whole self to look at you.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 78.0
BOB = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.2}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}

def shape(name, parent, points, girth=(1.4, 1.1), step=2.8, **own):
    """One closed outline, rooted on its parent where its first point falls. K.fill names it afterwards."""
    root = near(parent, points[0]) if parent else points[0]
    return rib(name, parent["name"] if parent else None, [root] + points[1:] + [root], girth, step, **own)



def ring(name, parent, r, z, size, a, girth=(1.0, 1.0), step=1.4):
    """A round outline at (r, z): an eye, a pupil."""
    pts = [K.polar(r + size * math.cos(t * math.pi / 4), a, z + size * math.sin(t * math.pi / 4)) for t in range(9)]
    return shape(name, parent, pts[:-1], girth, step)


HOOD = {"dir": [0, 1, 0], "amp": 2.0, "waves": 0.35, "pow": 1.5}


def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

ZA = -40.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    hood = rib(f"Pad{k}", None, [P(0.3, 1.8), P(6.0, 5.0), P(14.0, 6.0), P(22.0, 3.0), P(28.0, -5.0), P(30.0, -15.0), P(27.0, -26.0), P(20.0, -35.0), P(12.0, -43.0), P(4.0, -50.0), P(0.5, -52.0)], (2.0, 1.6), 2.8, sway=HOOD)
    lining = rib(f"Mask{k}", None, [P(0.4, -2.0), P(5.0, -2.4), P(9.6, -5.0), P(12.0, -10.0), P(12.6, -16.0), P(11.4, -22.0), P(8.0, -27.0), P(5.0, -31.0), P(3.0, -36.0), P(1.4, -42.0), P(0.5, -46.0)], (1.7, 1.4), 2.8, sway=HOOD)          # and inside it, dark
    limbs += [hood, lining]
    membranes.append(K.web(hood, lining, 3, every=2.8))
    for j, (r, z, u, v) in enumerate(((8.0, -3.4, 11.0, 5.0), (11.4, -8.0, 21.0, 2.0), (12.6, -14.6, 28.6, -9.0), (12.0, -20.4, 28.6, -21.0), (8.6, -26.4, 21.0, -33.0))):          # every feather of it the wrong way
        limbs.append(rib(f"Hair{k}_{j}", f"Mask{k}", [near(lining, P(r, z)), P((r + u) / 2, (z + v) / 2 + 0.8), P(u, v)], (3.0, 1.8), 3.2, sway=HOOD))
    head = shape(f"Dome{k}", core, [P(0.4, -7.0), P(4.0, -7.4), P(7.0, -11.0), P(7.6, -16.0), P(5.6, -21.0), P(3.0, -22.0), P(2.4, -17.0), P(0.4, -14.6)], (1.8, 1.5), 1.8)          # a small plain head
    limbs.append(head)
    limbs.append(ring(f"Lamp{k}", head, 5.0, -13.4, 1.2, a, (1.6, 1.6), step=0.9))
    limbs.append(shape(f"Bill{k}", core, [P(0.4, -16.0), P(1.8, -17.4), P(1.8, -20.0), P(0.4, -26.0)], (2.4, 1.9), 1.5))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, ZA)), P(8.0, ZA - 0.4), P(14.0, ZA - 5.0), P(17.6, ZA - 15.0), P(16.0, ZA - 26.0), P(9.0, ZA - 33.0), P(0.5, ZA - 34.0)], (2.0, 1.6), 3.0)
    limbs.append(side)
    wing = shape(f"Vane{k}", side, [near(side, P(13.0, ZA - 4.0)), P(20.0, ZA - 4.0), P(25.0, ZA - 13.0), P(25.6, ZA - 24.0), P(21.0, ZA - 38.0), P(16.6, ZA - 46.0), P(17.6, ZA - 34.0), P(19.4, ZA - 23.0), near(side, P(17.4, ZA - 13.0))], (1.8, 1.4), 3.0)
    limbs.append(wing)
    K.splay(wing, a, -5.0)
    foot = shape(f"Stride{k}", side, [near(side, P(5.0, ZA - 33.6)), P(8.6, ZA - 33.0), P(8.6, ZA - 41.0), P(14.6, ZA - 47.0), P(9.6, ZA - 46.0), P(7.4, ZA - 49.0), P(5.0, ZA - 46.0), P(1.6, ZA - 47.4), P(5.4, ZA - 41.0)], (1.7, 1.4), 2.2)
    limbs.append(foot)
    prisms += K.plates(hood, (0.40, 0.52, 0.64), (0.6, 2.0, 4.0)) + K.plates(wing, (0.18, 0.32), (0.6, 2.0, 4.0)) + K.plates(foot, (0.42,), (0.5, 1.6, 3.0))
membranes += [K.web("Side0", "Side1", 4, every=3.2)]
for k in range(N):
    for part in (f"Dome{k}", f"Bill{k}", f"Vane{k}", f"Stride{k}"):
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebSide0Side1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Bill{k}", "Dome{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it turns its whole self.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a very small bill.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a deeper hood.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "longer wings.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Jacobin",
    "premise": "A pigeon at the bottom of an enormous frilled hood that opens over its head like a shell. It can only see straight ahead. It approves of what it sees.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 7.0,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Columba livia domestica (jacobin pigeon)", "kept": ["a hood of feathers growing forward", "a small plain head", "it can only look ahead"],
              "changed": ["the heart on the crest of the hood", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 44.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.6, "feel": "Stately. Bumps into things on the left."},
}
