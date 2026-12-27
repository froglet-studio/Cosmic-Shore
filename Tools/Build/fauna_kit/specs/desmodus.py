"""The Desmodus: a very small amount.

THE REAL ANIMAL (Desmodus rotundus): the common vampire bat. It lands near a sleeping cow, folds its wings and walks over on
its wrists, the only bat that can run. It takes two spoonfuls, and the cow does not wake. If a neighbour in the roost has
had a bad night it gives the neighbour some, and it remembers who did the same.

THE HYPERSEA'S: N = 2, one vampire bat from in front, walking: up on its two thumbs, elbows out, folded wings behind
the arms like a cloak put back, pointed ears, a pleated nose and two teeth.

PRISMS: 1 on each cheek (2) + 3 on each arm (6) + 2 on each wing (4) + 1 sting = 13.
MOTION (science): one wrist, then the other. It is very polite about it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 62.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(5.0, 1.8), P(10.0, -0.6), P(13.6, -6.0), P(14.4, -12.6), P(12.0, -19.0), P(6.6, -23.6), P(0.5, -24.6)], (2.0, 1.7), 2.4, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -1.8), P(0.5, -5.0), P(0.6, -8.0), P(3.0, -8.4), P(4.6, -11.4), P(2.0, -13.6), P(0.7, -13.0), P(0.7, -15.0), P(5.0, -15.4), P(8.6, -13.6), P(7.0, -18.0), P(3.0, -20.6), P(0.5, -20.8)], (1.6, 1.3), 1.8, sway=BOB)          # the leaf of the nose, then a wide mouth
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 4, every=2.4))
    limbs.append(shape(f"Ear{k}", head, [P(6.0, 1.4), P(9.0, 8.0), P(14.6, 14.6), P(17.6, 6.6), P(17.0, -1.4), P(13.4, -5.4)], (1.8, 1.4), 2.2))
    limbs.append(ring(f"Lamp{k}", head, 8.6, -7.0, 1.5, a, (1.5, 1.5)))
    limbs.append(shape(f"Tooth{k}", mask, [P(1.2, -14.8), P(4.2, -15.2), P(3.0, -21.4)], (1.8, 1.2), 1.4))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -22.0)), P(8.0, -21.0), P(14.0, -22.0), P(17.6, -29.0), P(16.6, -38.0), P(10.0, -44.0), P(0.5, -46.0)], (2.0, 1.6), 3.0)
    limbs.append(side)
    arm = shape(f"Reach{k}", side, [P(14.0, -23.0), P(24.0, -17.0), P(34.0, -13.6), P(39.6, -16.0), P(39.0, -26.0), P(35.0, -40.0), P(32.0, -52.0), P(27.6, -52.6), P(29.0, -40.0), P(31.6, -27.0), P(31.0, -21.0), P(24.0, -23.6), P(17.0, -30.0)], (1.8, 1.4), 2.6)          # an elbow high, a wrist on the ground
    limbs.append(arm)
    K.splay(arm, a, 6.0)
    limbs.append(shape(f"Thumb{k}", arm, [near(arm, P(32.6, -49.6)), P(23.0, -55.0), P(17.6, -57.6), P(24.0, -57.4), near(arm, P(31.6, -52.0))], (1.7, 1.2), 1.8))
    K.splay(limbs[-1], a, 6.0)
    wing = shape(f"Vane{k}", arm, [P(35.6, -41.0), P(44.0, -34.0), P(54.0, -20.0), P(59.0, -6.0), P(60.6, -20.0), P(58.0, -36.0), P(50.0, -34.0), P(48.0, -46.0), P(41.0, -42.6), P(37.6, -52.0), P(33.0, -50.0)], (1.5, 1.2), 2.6)          # the wing, folded and put back
    limbs.append(wing)
    K.splay(wing, a, -7.0)
    leg = shape(f"Stride{k}", side, [P(5.0, -40.0), P(13.0, -39.0), P(17.0, -45.0), P(13.0, -51.0), P(15.0, -57.6), P(5.0, -57.6), P(7.0, -50.0), P(8.0, -46.0)], (1.6, 1.3), 2.0)
    limbs.append(leg)
    K.splay(leg, a, -6.0)
    prisms += K.plates(head, (0.56,), (0.6, 2.0, 3.8)) + K.plates(arm, (0.12, 0.22, 0.32), (0.6, 2.0, 4.0)) + K.plates(wing, (0.16, 0.44), (0.6, 2.0, 3.8))
membranes += [K.web("Side0", "Side1", 5, every=3.0)]
for k in range(N):
    for part in (f"Ear{k}", f"Tooth{k}", f"Reach{k}", f"Thumb{k}", f"Vane{k}", f"Stride{k}"):
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 0.9)
K.round_out(membranes, ["WebSide0Side1"], 0.8)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Tooth{k}", "Ear{k}", "Thumb{k}"]
FORMS = {
    "Time": K.form(limbs, N, "one wrist, then the other.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "two teeth.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "two spoonfuls.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the cloak, out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Desmodus",
    "premise": "A bat walking towards you on its wrists with its wings folded back like a cloak, two teeth and a pleated nose. It only wants a very small amount.",
    "role": "predator",
    "symmetry": N,
    "lead": 15.4,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Desmodus rotundus (common vampire bat)", "kept": ["it walks on its wrists", "a pleated nose and two teeth", "wings folded back like a cloak"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 42.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.6, "feel": "Tiptoes, then bites."},
}
