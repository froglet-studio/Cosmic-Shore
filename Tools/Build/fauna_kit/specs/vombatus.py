"""The Vombatus: the door is shut.

THE REAL ANIMAL (Vombatus ursinus): the common wombat, a burrowing marsupial of south eastern Australia, built like a barrel
with a wide bare nose. It lives at the end of a tunnel it dug itself. Chased home, it goes in head first and plugs the hole
with its rump, which is mostly cartilage and cannot be bitten through. Its droppings are cubes. Nobody asked it why.

THE HYPERSEA'S: N = 2, one wombat from in front, walking out of the round mouth of its burrow: a broad flat head, small
eyes set wide, small ears, one enormous nose, four short feet with long claws, and the earth in a ring all round.

PRISMS: 2 on each cheek (4) + 3 along each side of the burrow (6) + 1 on each foot (2) + 1 sting = 13.
MOTION (science): the head swings, slowly, from one side to the other. The burrow does not move.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 80.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(8.0, 2.0), P(14.0, -0.4), P(20.0, -6.0), P(23.0, -14.0), P(22.0, -22.0), P(15.0, -28.6), P(0.5, -30.6)], (2.0, 1.7), 2.6, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -1.8), P(0.5, -8.0), P(0.6, -13.0), P(5.0, -12.4), P(9.0, -15.0), P(9.4, -19.0), P(6.0, -21.6), P(2.6, -20.6), P(0.5, -22.4), P(0.5, -26.0)], (1.6, 1.4), 2.2, sway=BOB)          # down the forehead, then round the nose, which is bare and black
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 4, every=2.6))
    limbs.append(shape(f"Ear{k}", head, [P(13.0, -0.4), P(15.4, 4.0), P(19.4, 3.6), P(20.4, -1.0), P(18.6, -5.0)], (1.7, 1.4), 2.2))
    limbs.append(ring(f"Lamp{k}", head, 13.4, -10.0, 1.6, a, (1.4, 1.4)))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -27.0)), P(16.0, -25.6), P(25.0, -24.0), P(31.0, -33.0), P(32.0, -44.0), P(27.0, -52.0), P(14.0, -53.0), P(0.5, -51.0)], (2.0, 1.6), 3.0)
    limbs.append(side)
    leg = shape(f"Stride{k}", side, [P(9.0, -44.0), P(20.0, -44.0), P(22.4, -53.0), P(23.0, -61.0), P(8.0, -61.0), P(8.6, -53.0)], (1.7, 1.4), 2.4)
    limbs.append(leg)
    K.splay(leg, a, 7.0)
    for j, r in enumerate((10.4, 14.0, 17.6, 21.2)):
        limbs.append(shape(f"Claw{k}_{j}", leg, [P(r - 1.2, -60.8), P(r - 0.6, -65.0), P(r + 0.4, -68.4), P(r + 1.2, -65.0), P(r + 1.4, -60.8)], (1.3, 1.0), 1.8))
        K.splay(limbs[-1], a, 7.0)
    limbs.append(rib(f"Inner{k}", "Core", [near(core, P(0.0, -69.0)), P(20.0, -69.0), P(36.0, -66.0), P(42.0, -50.0), P(42.0, -30.0), P(38.0, -12.0), P(29.0, 1.0)], (1.8, 1.5), 3.4))
    limbs.append(rib(f"Outer{k}", "Core", [near(core, P(0.0, -80.0)), P(22.0, -80.0), P(44.0, -84.0), P(62.0, -80.0), P(56.0, -62.0), P(60.0, -46.0), P(54.0, -30.0), P(55.0, -14.0), P(44.0, -2.0), P(33.0, 9.0)], (2.0, 1.6), 3.4))          # the earth round the door
    membranes.append(K.web(f"Outer{k}", f"Inner{k}", 3, every=3.2))
    prisms += K.plates(head, (0.50, 0.68), (0.6, 2.0, 4.0)) + K.plates(K.find(limbs, f"Outer{k}"), (0.40, 0.56, 0.70), (0.6, 2.2, 4.8)) + K.plates(leg, (0.40,), (0.6, 2.0, 4.0))
membranes += [K.web("Side0", "Side1", 5, every=3.4)]
for k in range(N):
    for part in [f"Ear{k}", f"Stride{k}"] + [f"Claw{k}_{j}" for j in range(4)]:
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 0.8)
K.round_out(membranes, ["WebSide0Side1"], 0.8)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Ear{k}"] + [f"Claw{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "one foot, then a rest.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "claws for digging.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a barrel.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a longer tunnel.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Vombatus",
    "premise": "A broad, low animal with an enormous nose, standing in its own front door. It dug the door. You may look at it.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 9.6,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Vombatus ursinus (common wombat)", "kept": ["a very wide nose", "small eyes set far apart", "a burrow all round it"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 3.6, "speed_ease": 2.8, "feel": "A barrel with a plan."},
}
