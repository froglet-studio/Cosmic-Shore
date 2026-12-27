"""The Rhinolophus: a trumpet on its face.

THE REAL ANIMAL (Rhinolophus ferrumequinum): the greater horseshoe bat. It shouts through its nose, not its mouth, and the bare
skin round the nostrils, shaped like a horseshoe with a spear standing up behind it, is the horn that points the shout. It wags
its head to sweep it. Asleep it hangs by its feet, wrapped in its wings.

THE HYPERSEA'S: N = 2, one bat from in front, all face: great pointed ears, tiny eyes, the horseshoe and the spear in the
middle, and a small body under it with its wings half open.

PRISMS: 1 on each ear (2) + 1 on each cheek (2) + 4 on each wing (8) + 1 sting = 13.
MOTION (science): the ears turn, one forward and one back, sixty times a second. Here, slower.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 66.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.0), P(6.0, 0.6), P(13.0, -3.6), P(18.0, -12.0), P(18.6, -22.0), P(14.0, -31.0), P(7.0, -36.0), P(0.5, -37.0)], (2.0, 1.7), 2.8, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -2.0), P(4.6, -9.0), P(5.6, -13.0), P(10.0, -16.4), P(12.0, -22.0), P(10.4, -28.0), P(6.0, -31.0), P(0.5, -31.6)], (1.6, 1.3), 2.8, sway=BOB)          # the dark the leaf stands in
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 3, every=2.8))
    limbs.append(shape(f"Spear{k}", core, [P(0.5, -5.6), P(2.0, -9.6), P(3.4, -14.0), P(0.5, -15.4)], (1.6, 1.3), 2.0))
    shoe = rib(f"Shoe{k}", "Core", [near(core, P(0.0, -17.0)), P(4.4, -17.4), P(8.6, -20.0), P(9.4, -24.6), P(6.6, -28.8), P(4.6, -28.4)], (1.8, 1.5), 2.2)          # the horseshoe
    iron = rib(f"Iron{k}", "Core", [near(core, P(0.0, -20.4)), P(3.2, -20.6), P(5.4, -22.4), P(5.6, -25.0), P(3.6, -27.4), P(4.2, -28.2)], (1.6, 1.3), 2.2)
    limbs += [shoe, iron]
    membranes.append(K.web(shoe, iron, 2, every=2.2))
    limbs.append(ring(f"Lamp{k}", head, 11.4, -11.6, 1.2, a, (1.4, 1.4), step=1.0))
    ear = shape(f"Ear{k}", head, [P(6.6, 0.0), P(11.0, 7.0), P(18.0, 13.0), P(26.0, 15.0), P(28.6, 6.0), P(27.4, -5.0), P(23.0, -13.0), P(18.6, -15.4), P(15.0, -6.4)], (1.8, 1.4), 2.8)
    limbs.append(ear)
    K.splay(ear, a, 5.0)
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -39.0)), P(8.0, -38.0), P(12.0, -44.0), P(11.0, -53.0), P(6.0, -60.0), P(0.5, -62.0)], (2.0, 1.6), 3.0)
    limbs.append(side)
    wing = shape(f"Vane{k}", side, [P(11.0, -41.0), P(24.0, -34.0), P(37.0, -26.0), P(45.0, -24.0), P(54.0, -33.0), P(60.0, -47.0), P(61.0, -60.0), P(52.0, -53.0), P(46.0, -62.0), P(37.0, -53.0), P(30.0, -62.0), P(21.0, -54.0), P(12.0, -56.0)], (1.8, 1.4), 3.4)
    limbs.append(wing)
    K.splay(wing, a, -7.0)
    for j, (r, z) in enumerate(((60.0, -57.0), (46.0, -59.0), (30.6, -59.0))):          # the fingers in it
        limbs.append(rib(f"Finger{k}_{j}", f"Vane{k}", [near(wing, P(44.6, -26.0)), P((44.6 + r) / 2 + (2.4 if j == 0 else 0.0), (z - 26.0) / 2), P(r, z)], (2.8, 2.0), 4.0))
        K.splay(limbs[-1], a, -7.0)
    prisms += K.plates(ear, (0.60,), (0.6, 2.0, 4.0)) + K.plates(head, (0.56,), (0.6, 2.0, 3.8)) + K.plates(wing, (0.10, 0.22, 0.38, 0.50), (0.6, 2.0, 4.0))
membranes += [K.web("Side0", "Side1", 4, every=3.0), K.web("Spear0", "Spear1", 2, every=2.4)]
for k in range(N):
    for part in (f"Ear{k}", f"Vane{k}"):
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 0.9)
K.round_out(membranes, ["WebSide0Side1"], 0.8)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Shoe{k}", "Ear{k}", "Spear{k}"]
FORMS = {
    "Time": K.form(limbs, N, "one ear forward, one back.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "the spear.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a moth, and another moth.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the whole wing.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Rhinolophus",
    "premise": "A bat with a horseshoe on its face and a spear standing up behind it. It shouts through its nose. You cannot hear it, which is a mercy.",
    "role": "predator",
    "symmetry": N,
    "lead": 16.0,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Rhinolophus ferrumequinum (greater horseshoe bat)", "kept": ["a horseshoe of skin round the nose", "a spear above it", "great pointed ears"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 54.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 1.2, "feel": "Flutters, turns inside its own length."},
}
