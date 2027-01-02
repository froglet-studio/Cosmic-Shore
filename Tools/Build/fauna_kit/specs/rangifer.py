"""The Rangifer: the only deer where she has them too.

THE REAL ANIMAL (Rangifer tarandus): the reindeer, or caribou. Both sexes grow antlers, and the cows keep theirs through the
winter, after the bulls have dropped theirs, to defend a hole dug in the snow. Its eyes are gold in summer and blue in winter.
When it walks, a tendon in each foot clicks, and in the dark a herd follows itself by the sound.

THE HYPERSEA'S: N = 2, one reindeer from in front: two great swept antlers with a flat hand at the top of each, a shovel down
over the nose, a pale mane hanging from the throat.

PRISMS: 3 on each antler (6) + 1 on each cheek (2) + 2 on each side of the mane (4) + 1 sting = 13.
MOTION (science): click, click, click, click.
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.0), P(5.0, 0.6), P(8.6, -3.0), P(10.0, -10.0), P(8.0, -20.0), P(7.0, -29.0), P(8.4, -34.0), P(6.0, -39.0), P(0.5, -40.0)], (2.0, 1.7), 2.8, sway=BOB)
    limbs.append(head)
    limbs.append(ring(f"Lamp{k}", head, 7.0, -11.0, 1.7, a, (1.6, 1.6)))
    limbs.append(shape(f"Nose{k}", core, [P(0.5, -32.0), P(4.6, -32.4), P(4.4, -36.0), P(0.5, -36.6)], (2.0, 1.5), 1.6))
    beam = shape(f"Reach{k}", head, [P(6.0, -0.4), P(14.0, -4.4), P(25.0, -6.0), P(33.0, 0.0), P(35.6, 9.0), P(32.0, 16.4), P(35.0, 16.8), P(40.0, 9.0), P(37.6, -3.0), P(27.0, -10.4), P(14.0, -8.6), P(8.4, -4.6)], (1.9, 1.5), 3.0, sway=BOB)          # out, back and up
    limbs.append(beam)
    for j, (r, z, u, v) in enumerate(((39.4, 3.0, 51.0, 4.0), (39.0, 9.6, 50.0, 12.6), (35.6, 14.6, 45.0, 17.6), (33.4, 14.0, 24.0, 17.6), (35.0, 6.6, 24.0, 9.0), (36.6, -5.0, 49.0, -6.0))):          # the points
        c = near(beam, P(r, z))
        limbs.append(shape(f"Tine{k}_{j}", beam, [P(r - 0.8, z - 2.6), P((r + u) / 2, (z + v) / 2 - 1.5), P(u, v), P((r + u) / 2, (z + v) / 2 + 1.5), P(r - 0.2, z + 2.4)], (1.6, 1.2), 3.0, sway=BOB))
    limbs.append(shape(f"Shovel{k}", head, [P(3.4, -0.6), P(2.6, 3.0), P(1.0, 7.0), P(1.6, 12.4), P(3.4, 9.4), P(5.0, 13.6), P(6.6, 9.4), P(9.4, 12.4), P(8.8, 6.4), P(6.4, 3.0), P(6.0, -1.0)], (1.7, 1.3), 1.5, sway=BOB))          # the shovel over the brow, a small hand
    ear = shape(f"Ear{k}", head, [P(9.4, -9.0), P(16.0, -13.0), P(22.0, -15.0), P(20.6, -19.0), P(14.0, -18.6), P(9.4, -14.0)], (1.6, 1.3), 2.4)
    limbs.append(ear)
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -34.0)), P(10.0, -29.0), P(17.0, -33.0), P(21.0, -44.0), P(20.0, -58.0), P(13.0, -66.0), P(0.5, -68.0)], (2.0, 1.6), 3.4)
    limbs.append(side)
    for j, (r, z1) in enumerate(((2.6, -66.0), (7.4, -61.0), (11.6, -54.0))):          # the mane
        lock = shape(f"Lock{k}_{j}", core, [P(max(0.6, r - 2.6), -41.0 + j * 1.4), P(max(0.6, r - 2.2), -52.0 + j * 2.0), P(r + 0.4, z1), P(r + 2.6, -51.0 + j * 2.0), P(r + 2.2, -40.0 + j * 1.4)], (1.8, 1.3), 4.0, sway=BOB)
        limbs.append(lock)
        if j:
            prisms += K.plates(lock, (0.62,), (0.6, 2.0, 4.0))
    limbs.append(shape(f"Stride{k}", side, [P(6.0, -64.0), P(16.0, -62.0), P(13.4, -72.0), P(15.6, -82.0), P(7.0, -82.0), P(7.6, -72.0)], (1.7, 1.4), 3.0))
    prisms += K.plates(beam, (0.70, 0.78, 0.86), (0.6, 2.0, 4.0)) + K.plates(head, (0.50,), (0.6, 2.0, 4.0))
membranes += [K.web("Pad0", "Pad1", 5, every=3.0), K.web("Side0", "Side1", 5, every=3.8)]
for k in range(N):
    for part in [f"Nose{k}", f"Reach{k}", f"Shovel{k}", f"Ear{k}", f"Stride{k}"] + [f"Tine{k}_{j}" for j in range(6)] + [f"Lock{k}_{j}" for j in range(3)]:
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebPad0Pad1", "WebSide0Side1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}", "Shovel{k}"] + [f"Tine{{k}}_{j}" for j in range(6)]
FORMS = {
    "Time": K.form(limbs, N, "click, click, click, click.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "every point.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "she has them too.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "antlers, all the way out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Rangifer",
    "premise": "A deer with more antler than deer, a flat shovel over its nose and a pale mane at its throat. Its feet click when it walks.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 19.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Rangifer tarandus (reindeer)", "kept": ["great swept antlers with many points", "a shovel over the brow", "a pale mane at the throat"],
              "changed": ["the heart between the antlers", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 48.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 2.0, "feel": "A steady trot that never stops."},
}
