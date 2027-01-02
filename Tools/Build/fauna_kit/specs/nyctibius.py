"""The Nyctibius: part of the tree.

THE REAL ANIMAL (Nyctibius): the potoo of the American tropics, a night bird with enormous yellow eyes and a mouth nearly as
wide as its head. All day it sits bolt upright on the end of a broken branch with its bill in the air and its eyes shut to a
slit, being a broken branch. At night it opens both, and moths fly in. It has the face of somebody who has seen the bill.

THE HYPERSEA'S: N = 2, one potoo from in front on the end of its stump: two very large ringed lamps, a mouth open from side to
side, a straight body running down into the wood it is pretending to be.

PRISMS: 2 on each cheek (4) + 3 down each side (6) + 1 on each side of the stump (2) + 1 sting = 13.
MOTION (science): none by day. The mouth.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 104.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(8.0, 2.0), P(15.0, 0.4), P(20.6, -5.0), P(23.0, -13.0), P(24.0, -21.0), P(21.0, -29.0), P(13.0, -35.0), P(0.5, -37.0)], (2.0, 1.7), 2.6, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -1.8), P(0.5, -7.0), P(0.5, -13.0), P(2.6, -14.6), P(8.0, -17.4), P(14.0, -18.0), P(19.4, -16.6), P(17.0, -23.0), P(10.0, -28.6), P(0.5, -30.6)], (1.7, 1.4), 2.4, sway=BOB)          # down between the eyes, then round the mouth
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 4, every=2.6))
    limbs.append(ring(f"Lamp{k}", head, 10.6, -7.6, 3.6, a, (1.7, 1.7)))
    limbs.append(rib(f"Beak{k}", "Core", [near(core, P(0.0, -11.0)), P(2.4, -13.0), P(2.0, -17.0), P(0.5, -20.0)], (1.8, 1.4), 1.6))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -34.0)), P(13.0, -33.6), P(18.6, -40.0), P(20.0, -50.0), P(19.0, -62.0), P(16.0, -73.0), P(11.0, -82.0), P(0.5, -84.0)], (2.0, 1.6), 3.0)
    limbs.append(side)
    limbs.append(shape(f"Vane{k}", side, [P(18.4, -40.0), P(24.0, -48.0), P(24.4, -62.0), P(20.0, -77.0), P(14.0, -90.0), P(14.6, -78.0), P(18.6, -64.0), P(19.8, -52.0)], (1.6, 1.3), 2.6))          # the folded wing
    K.splay(limbs[-1], a, 4.0)
    for j, r in enumerate((3.0, 6.0, 9.0)):
        limbs.append(rib(f"Toe{k}_{j}", f"Side{k}", [near(side, P(r, -83.0)), P(r + 0.4, -86.0), P(r + 0.6, -89.6)], (2.2, 1.4), 1.8))
    stump = rib(f"Stump{k}", "Core", [near(core, P(0.0, -85.0)), P(9.0, -86.0), P(15.0, -83.0), P(17.6, -88.0), P(14.0, -92.0), P(14.6, -99.0), P(11.0, -101.0), P(12.0, -104.0), P(0.5, -104.0)], (2.0, 1.5), 3.0)          # broken off, and so is the bird
    limbs.append(stump)
    prisms += K.plates(head, (0.46, 0.62), (0.6, 2.0, 4.0)) + K.plates(side, (0.34, 0.48, 0.62), (0.6, 2.0, 4.2)) + K.plates(stump, (0.50,), (0.6, 2.0, 4.0))
membranes += [K.web("Side0", "Side1", 5, every=3.2), K.web("Beak0", "Beak1", 3, every=1.8), K.web("Stump0", "Stump1", 5, every=3.0)]
for k in range(N):
    K.fill(f"Vane{k}", limbs, membranes, prisms)
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 0.8)
K.round_out(membranes, ["WebSide0Side1", "WebStump0Stump1"], 0.8)
K.round_out(membranes, ["WebBeak0Beak1"], 1.6)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Beak{k}", "Toe{k}_0", "Toe{k}_1", "Toe{k}_2"]
FORMS = {
    "Time": K.form(limbs, N, "a branch, for now.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "open.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a thicker branch.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a taller tree.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Nyctibius",
    "premise": "A bird with enormous eyes and an even larger mouth, sitting very upright on a broken stump. By day it is the stump. Nobody is fooled now.",
    "role": "predator",
    "symmetry": N,
    "lead": 9.6,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Nyctibius (potoo)", "kept": ["enormous ringed eyes", "a mouth as wide as the head", "bolt upright on a stump"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 28.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 2.2, "feel": "Still, still, still, mouth."},
}
