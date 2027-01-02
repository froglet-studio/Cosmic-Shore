"""The Nymphicus: it knows one tune.

THE REAL ANIMAL (Nymphicus hollandicus): the cockatiel, the smallest cockatoo, a nomad of dry Australia. Its crest says what it
thinks: straight up for surprise, flat back for anger, half way for a nap. It has a round orange spot on each cheek. The male
learns to whistle, chooses a tune, and gets most of it right, every morning, for twenty years.

THE HYPERSEA'S: N = 2, one cockatiel from in front, on its bough: a tall thin crest curling back, a round spot on each cheek,
a very small hooked beak, and a long tail below with the sting in it.

PRISMS: 1 on each cheek (2) + 5 down each wing (10) + 1 sting = 13.
MOTION (science): the crest goes up. It has thought of the tune.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 94.0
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




def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(6.0, 1.4), P(11.0, -2.6), P(13.6, -9.0), P(13.0, -16.0), P(9.0, -21.0), P(0.5, -22.6)], (2.0, 1.7), 2.6, sway=BOB)
    limbs.append(head)
    limbs.append(ring(f"Lamp{k}", head, 7.2, -6.0, 1.5, a, (1.6, 1.6)))
    c = near(head, P(13.0, -14.6))
    limbs.append(rib(f"Spot{k}", f"Pad{k}", [c] + [P(8.6 + 3.0 * math.cos(q * math.pi / 5), -14.6 + 3.0 * math.sin(q * math.pi / 5)) for q in range(11)], (2.4, 2.0), 1.8))          # the spot on its cheek
    limbs.append(shape(f"Beak{k}", core, [P(0.5, -7.6), P(2.6, -8.4), P(2.6, -11.6), P(0.5, -14.6)], (2.4, 1.8), 1.2))
    for j, (u, v, w) in enumerate(((2.0, 22.0, 0.8), (7.0, 20.0, 1.2), (11.0, 14.0, 2.0))):          # the crest, thin feathers curling out
        limbs.append(shape(f"Crest{k}_{j}", core, [P(0.5 + j * 0.8, 0.6), P(w * 0.4 + 0.2, v * 0.5), P(u, v), P(w + u * 0.4 + 0.8, v * 0.45), P(2.2 + j * 1.2, 0.4)], (1.7, 1.2), 2.4, sway=BOB))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -23.6)), P(8.0, -22.4), P(13.0, -28.0), P(15.0, -39.0), P(12.6, -52.0), P(6.0, -60.0), P(0.5, -61.6)], (2.0, 1.6), 3.2)
    limbs.append(side)
    wing = shape(f"Vane{k}", side, [P(12.4, -27.0), P(18.6, -33.0), P(20.6, -45.0), P(16.0, -59.0), P(8.0, -72.0), P(9.0, -60.0), P(14.0, -50.0), P(15.6, -39.0)], (1.8, 1.4), 2.8)
    limbs.append(wing)
    limbs.append(shape(f"Tread{k}", core, [P(2.0, -60.0), P(7.4, -59.0), P(8.0, -65.0), P(2.0, -65.0)], (1.8, 1.4), 1.8))
    limbs.append(shape(f"Train{k}", core, [P(0.5, -72.0), P(4.6, -72.6), P(4.0, -84.0), P(1.6, -96.0), P(0.5, -92.0)], (1.8, 1.4), 3.4))

    limbs.append(rib(f"Bough{k}", "Core", [near(core, P(0.0, -64.0)), P(12.0, -64.4), P(23.9, -65.4), P(35.9, -63.0), P(46.0, -60.0)], (2.0, 1.4), 3.6))
    limbs.append(rib(f"Under{k}", "Core", [near(core, P(0.0, -72.0)), P(12.0, -72.0), P(23.9, -71.8), P(35.9, -67.6), P(46.0, -60.4)], (1.8, 1.3), 3.6))
    membranes.append(K.web(f"Bough{k}", f"Under{k}", 2, every=3.4))
    prisms += K.plates(head, (0.56,), (0.6, 2.0, 3.8)) + K.plates(wing, (0.08, 0.16, 0.24, 0.32, 0.40), (0.6, 2.0, 4.0))
membranes += [K.web("Pad0", "Pad1", 5, every=2.8), K.web("Side0", "Side1", 5, every=3.4)]
for k in range(N):
    for part in [f"Spot{k}", f"Beak{k}", f"Vane{k}", f"Tread{k}", f"Train{k}"] + [f"Crest{k}_{j}" for j in range(3)]:
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebPad0Pad1", "WebSide0Side1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Beak{k}"] + [f"Crest{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "it has thought of the tune.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "the crest, flat back.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "both cheeks.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a longer tail.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Nymphicus",
    "premise": "A small bird on a branch with a tall curling crest and a round spot on each cheek. It knows one tune, and most of it is right.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 22.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Nymphicus hollandicus (cockatiel)", "kept": ["a tall thin crest that curls", "a round spot on each cheek", "a very small hooked beak"],
              "changed": ["the heart at the root of the crest", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 50.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.4, "feel": "Quick, straight, and singing."},
}
