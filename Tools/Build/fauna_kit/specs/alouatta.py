"""The Alouatta: good morning.

THE REAL ANIMAL (Alouatta): the howler monkey of the American tropics. The male has a hollow bone in his throat the size of
a lemon and, at dawn, makes a noise through it that carries five kilometres and has been taken for a jaguar, a gale and the
end of the world. The rest of the day he eats leaves and lies down.

THE HYPERSEA'S: N = 2, one howler from in front on a bough: the head back, the mouth one great round O, the beard and the
swollen throat under it, two long arms down to the wood.

PRISMS: 2 on each cheek (4) + 2 on each arm (4) + 2 down each side (4) + 1 sting = 13.
MOTION (science): the throat fills. Five kilometres away, somebody sits up.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 92.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(6.0, 2.0), P(11.4, -0.6), P(14.6, -6.0), P(16.0, -13.0), P(17.6, -20.0), P(16.6, -28.0), P(13.0, -35.0), P(6.0, -40.0), P(0.5, -42.0)], (2.0, 1.7), 2.6, sway=BOB)          # a beard to the chest
    mask = rib(f"Mask{k}", None, [P(0.4, -1.8), P(0.5, -6.0), P(0.6, -13.6), P(4.4, -14.4), P(7.6, -18.0), P(8.0, -23.0), P(5.0, -27.6), P(0.5, -29.0)], (1.8, 1.5), 2.2, sway=BOB)          # the O
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 4, every=2.6))
    limbs.append(ring(f"Lamp{k}", head, 6.4, -6.4, 1.8, a, (1.4, 1.4)))
    limbs.append(shape(f"Ear{k}", head, [P(13.6, -4.0), P(16.6, -2.0), P(19.4, -4.4), P(18.6, -9.0), P(15.4, -11.0)], (1.5, 1.3), 1.8))
    limbs.append(rib(f"Nose{k}", f"Mask{k}", [near(mask, P(0.6, -9.0)), P(2.6, -10.0), P(3.0, -12.0), P(1.6, -12.6)], (2.0, 1.4), 1.2))
    for j, (r, z) in enumerate(((5.0, -34.6), (9.6, -31.6))):          # strands of the beard
        limbs.append(rib(f"Beard{k}_{j}", f"Pad{k}", [near(head, P(r + 4.0, z - 1.0)), P(r, z), P(r - 0.6, z - 6.0), P(r - 0.4, z - 12.0)], (1.7, 1.0), 2.2))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -34.0)), P(13.0, -31.0), P(20.0, -35.0), P(21.0, -46.0), P(20.0, -57.0), P(21.0, -67.0), P(13.0, -73.0), P(0.5, -74.0)], (2.0, 1.6), 3.0)
    limbs.append(side)
    arm = shape(f"Reach{k}", side, [P(16.0, -32.0), P(25.0, -34.0), P(32.0, -45.0), P(34.0, -58.0), P(32.0, -70.0), P(36.0, -79.0), P(27.0, -80.0), P(26.0, -70.0), P(27.6, -58.0), P(25.0, -48.0), P(19.0, -42.0)], (1.7, 1.4), 2.6)
    limbs.append(arm)
    K.splay(arm, a, 5.0)
    leg = shape(f"Stride{k}", side, [P(6.0, -60.0), P(17.0, -58.0), P(22.6, -66.0), P(18.0, -75.0), P(21.0, -80.6), P(9.0, -80.6), P(11.0, -74.0), P(13.0, -68.0), P(5.0, -68.0)], (1.6, 1.4), 2.4)
    limbs.append(leg)
    K.splay(leg, a, 7.0)

    limbs.append(rib(f"Bough{k}", "Core", [near(core, P(0.0, -79.0)), P(14.0, -79.4), P(28.1, -80.4), P(42.1, -77.5), P(54.0, -73.0)], (2.0, 1.4), 3.6))
    limbs.append(rib(f"Under{k}", "Core", [near(core, P(0.0, -87.0)), P(14.0, -87.0), P(28.1, -86.8), P(42.1, -82.6), P(54.0, -73.4)], (1.8, 1.3), 3.6))
    membranes.append(K.web(f"Bough{k}", f"Under{k}", 2, every=3.4))
    prisms += K.plates(head, (0.44, 0.60), (0.6, 2.0, 4.0)) + K.plates(arm, (0.20, 0.32), (0.6, 2.0, 4.0)) + K.plates(side, (0.46, 0.60), (0.6, 2.0, 4.2))
membranes += [K.web("Side0", "Side1", 5, every=3.4)]
for k in range(N):
    for part in (f"Ear{k}", f"Reach{k}", f"Stride{k}"):
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 0.9)
K.round_out(membranes, ["WebSide0Side1"], 0.8)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}", "Ear{k}", "Beard{k}_0", "Beard{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "dawn, every day.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "five kilometres of it.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a lot of leaves.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "and an answer, from far off.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Alouatta",
    "premise": "A bearded monkey on a bough with its mouth in a great round O. It is saying good morning to the next valley.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 8.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Alouatta (howler monkey)", "kept": ["a mouth in a great round O", "a beard to the chest", "long arms down to the bough"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 4.4, "speed_ease": 2.2, "feel": "Quiet, until it is not."},
}
