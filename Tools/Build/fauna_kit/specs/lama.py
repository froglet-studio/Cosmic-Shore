"""The Lama: it has decided against you.

THE REAL ANIMAL (Lama glama): the llama, a camel without a hump, bred in the Andes some five thousand years ago to carry
things over mountains. It knows to the pound how much is fair. Load it with more and it lies down, and nothing you say will
matter. Its ears are the shape of bananas, and it spits.

THE HYPERSEA'S: N = 2, one llama from in front: two curved ears, a tuft between them, large dark eyes with a light in each, a
split lip, a very long woolly neck, and a great deal of fleece on two neat feet.

PRISMS: 1 on each cheek (2) + 3 up each side of the neck (6) + 2 on each side of the fleece (4) + 1 sting = 13.
MOTION (science): it chews. One ear turns. It has heard, and it is thinking about it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 118.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(5.0, 2.0), P(9.6, -1.0), P(12.0, -7.0), P(11.0, -13.0), P(8.0, -18.0), P(7.6, -24.0), P(5.0, -28.4), P(0.5, -29.4)], (2.0, 1.7), 2.4, sway=BOB)
    limbs.append(head)
    limbs.append(shape(f"Ear{k}", head, [P(5.0, 1.8), P(6.0, 8.0), P(6.6, 14.0), P(6.0, 20.0), P(10.0, 18.6), P(14.0, 12.0), P(14.0, 4.0), P(10.6, -2.4)], (1.7, 1.4), 2.2))          # a banana
    limbs.append(shape(f"Tuft{k}", core, [P(0.6, 1.0), P(1.0, 7.0), P(3.0, 5.6), P(4.6, 7.4), P(5.6, 2.0), P(6.6, -3.0), P(4.0, -1.6), P(2.6, -5.0), P(0.6, -2.6)], (1.5, 1.2), 1.8))
    limbs.append(ring(f"Lamp{k}", head, 7.2, -8.6, 1.7, a, (1.4, 1.4)))
    limbs.append(rib(f"Nose{k}", "Core", [near(core, P(0.0, -19.0)), P(2.0, -19.6), P(4.2, -21.4), P(2.4, -22.6), P(0.6, -23.0), P(1.8, -26.0), P(4.0, -26.4)], (1.8, 1.4), 1.4))          # nostril, split lip
    neck = rib(f"Neck{k}", "Core", [near(core, P(0.0, -27.0)), P(7.0, -25.0), P(10.4, -30.0), P(9.4, -36.0), P(11.4, -42.0), P(10.4, -49.0), P(13.0, -55.0), P(12.0, -62.0)], (1.9, 1.5), 2.8)
    limbs.append(neck)
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -58.0)), P(12.0, -57.6), P(20.0, -59.6), P(23.0, -65.0), P(27.6, -69.0), P(25.6, -75.0), P(28.6, -81.0), P(24.6, -86.0), P(25.0, -92.0), P(18.0, -91.0), P(13.0, -95.0), P(7.0, -91.0), P(0.5, -93.0)], (2.0, 1.6), 3.0)          # the fleece
    limbs.append(side)
    leg = shape(f"Stride{k}", side, [P(7.0, -88.0), P(16.0, -88.0), P(14.6, -98.0), P(14.0, -108.0), P(16.6, -115.0), P(7.6, -115.0), P(8.6, -108.0), P(8.0, -98.0)], (1.7, 1.4), 2.4)
    limbs.append(leg)
    K.splay(leg, a, 5.0)
    prisms += K.plates(head, (0.52,), (0.6, 2.0, 4.0)) + K.plates(neck, (0.42, 0.62, 0.82), (0.6, 2.0, 4.2)) + K.plates(side, (0.34, 0.50), (0.6, 2.0, 4.4))
membranes += [K.web("Pad0", "Pad1", 5, every=2.8), K.web("Neck0", "Neck1", 5, every=3.0), K.web("Side0", "Side1", 7, every=3.4)]
for k in range(N):
    for part in (f"Ear{k}", f"Tuft{k}", f"Stride{k}"):
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebSide0Side1", "WebPad0Pad1", "WebNeck0Neck1"], 0.8)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}", "Ear{k}", "Tuft{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it is thinking about it.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "it spits.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a fair load, to the pound.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a longer neck.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Lama",
    "premise": "A tall, woolly animal with a very long neck and ears the shape of bananas, looking straight at you. It will not be going anywhere.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 22.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Lama glama (llama)", "kept": ["two ears curved like bananas", "a very long woolly neck", "a split lip"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 32.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 4.2, "speed_ease": 2.4, "feel": "Goes when it is ready."},
}
