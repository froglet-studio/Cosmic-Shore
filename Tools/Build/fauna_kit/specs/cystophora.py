"""The Cystophora: two balloons.

THE REAL ANIMAL (Cystophora cristata): the hooded seal of the North Atlantic pack ice. The bull can blow up the top of his nose
into a black bladder twice the size of a football. When that does not settle the matter he shuts one nostril, and blows the
lining of his nose out through the other as a bright red balloon, and shakes it. The pup is fed for four days, the shortest
time of any mammal, and in those four days it doubles its weight.

THE HYPERSEA'S: N = 2, one bull from in front, up on his flippers on the ice: the great hood on top of the face, the
round balloon hanging from the nose, whiskers, a fat body with dark blotches.

PRISMS: 1 on each side of the hood (2) + 1 on each side of the balloon (2) + 3 down each side (6) + 1 on each flipper (2) + 1 sting = 13.
MOTION (science): he shakes it. It makes a pinging noise.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 72.0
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


WAFT = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.4, "pow": 1.6}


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
    hood = rib(f"Dome{k}", None, [P(0.3, 1.8), P(7.0, 1.4), P(12.6, -2.6), P(14.0, -9.0), P(11.6, -15.0), P(0.5, -17.6)], (2.0, 1.7), 2.4, sway=BOB)          # the hood, blown up
    limbs.append(hood)
    head = rib(f"Pad{k}", "Core", [near(core, P(0.0, -13.0)), P(8.0, -12.0), P(14.0, -13.4), P(18.0, -20.0), P(18.6, -29.0), P(16.0, -36.0), P(12.0, -40.0)], (2.0, 1.7), 2.6, sway=BOB)
    hole = rib(f"Mask{k}", "Core", [near(core, P(0.0, -23.0)), P(4.6, -23.4), P(9.4, -27.0), P(11.6, -33.0), P(11.4, -40.0)], (1.7, 1.4), 2.4, sway=BOB)          # the head stops short of the balloon, so the balloon shows
    limbs += [head, hole]
    membranes.append(K.web(head, hole, 3, every=2.6))
    limbs.append(ring(f"Lamp{k}", head, 12.6, -20.0, 1.7, a, (1.6, 1.6)))
    ball = rib(f"Dish{k}", "Core", [near(core, P(0.0, -25.0)), P(3.0, -25.6), P(7.4, -30.0), P(10.0, -37.0), P(8.4, -45.0), P(0.5, -48.6)], (2.4, 2.0), 2.0, sway=WAFT)          # the balloon
    limbs.append(ball)
    for j, z in enumerate((-28.0, -31.6)):
        limbs.append(rib(f"Whisker{k}_{j}", f"Pad{k}", [near(head, P(16.6, z)), P(22.0, z - 0.6), P(28.0, z - 3.0)], (1.6, 1.0), 3.0))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -76.0)), P(18.0, -75.4), P(28.4, -70.0), P(29.0, -59.0), P(24.6, -47.0), P(17.0, -40.0), P(13.4, -39.0)], (2.0, 1.6), 3.4)
    hollow = rib(f"Fore{k}", "Core", [near(core, P(0.0, -51.0)), P(7.0, -50.6), P(11.4, -47.0), P(13.0, -41.6)], (1.7, 1.4), 2.8)          # the chest, hollowed round the balloon
    limbs += [side, hollow]
    membranes.append(K.web(side, hollow, 4, every=3.6))
    for j, (r, z, w) in enumerate(((25.0, -56.0, 1.8), (22.0, -49.0, 1.6), (24.6, -65.0, 2.0), (18.0, -72.0, 1.8))):          # blotches
        limbs.append(rib(f"Spot{k}_{j}", f"Side{k}", [near(side, P(r, z))] + [P(r + w * math.cos(q * math.pi / 3), z + w * 0.8 * math.sin(q * math.pi / 3)) for q in range(7)], (1.6, 1.3), 2.6))
    fin = shape(f"Vane{k}", side, [P(24.0, -47.0), P(33.0, -52.0), P(41.0, -62.0), P(47.0, -73.0), P(50.0, -80.0), P(40.0, -80.0), P(34.0, -72.0), P(28.6, -62.0)], (1.8, 1.4), 2.8)
    limbs.append(fin)
    K.splay(fin, a, 6.0)
    prisms += K.plates(hood, (0.56,), (0.6, 2.0, 4.0)) + K.plates(ball, (0.60,), (0.6, 2.0, 3.6)) + K.plates(side, (0.34, 0.46, 0.58), (0.6, 2.0, 4.2)) + K.plates(fin, (0.36,), (0.6, 2.0, 4.0))
membranes += [K.web("Dome0", "Dome1", 5, every=2.6), K.web("Dish0", "Dish1", 5, every=2.4)]
for k in range(N):
    K.fill(f"Vane{k}", limbs, membranes, prisms)
K.round_out(membranes, ["WebDome0Dome1", "WebDish0Dish1"], 1.6)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Dish{k}", "Dome{k}"]
FORMS = {
    "Time": K.form(limbs, N, "he shakes it.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "it makes a pinging noise.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "both balloons.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a bigger hood.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Cystophora",
    "premise": "A fat seal with a great bladder blown up on top of its face and a round balloon hanging out of its nose. This is how arguments are settled.",
    "role": "predator",
    "symmetry": N,
    "lead": 3.4,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Cystophora cristata (hooded seal)", "kept": ["a hood blown up on top of the face", "a balloon out of the nose", "up on its flippers, with blotches"],
              "changed": ["the heart at the top of the hood", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 38.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 3.8, "speed_ease": 2.2, "feel": "A heavy flop, and then very fast in the water."},
}
