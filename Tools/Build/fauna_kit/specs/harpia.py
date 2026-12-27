"""The Harpia: it is looking at you and at what is behind you.

THE REAL ANIMAL (Harpia harpyja): the harpy eagle of the rainforests of Central and South America. It weighs as much as a
small dog, eats sloths and monkeys, and has back talons as long as a grizzly bear's claws. When it hears something it raises
a double crest and the feathers of its face, and they turn the sound in to its ears, as an owl's do.

THE HYPERSEA'S: N = 2, one harpy eagle from in front on a bough: the double crest up, the hooked bill, the dark band across
the throat, wings folded at both sides, barred thighs, and the feet.

PRISMS: 1 on each cheek (2) + 3 down each wing (6) + 2 down each side (4) + 1 sting = 13.
MOTION (science): the crest rises. Nothing else does.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 100.0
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


RAISE = {"dir": [1, 0, 0], "amp": 1.8, "waves": 0.2, "pow": 1.4}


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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(6.0, 2.0), P(12.0, -1.0), P(16.0, -7.0), P(17.6, -14.0), P(15.0, -20.0), P(8.0, -24.0), P(0.5, -24.6)], (2.0, 1.7), 2.6, sway=BOB)
    limbs.append(head)
    for j, pts in enumerate(([(4.6, 1.8), (7.0, 9.0), (12.0, 16.6), (13.4, 8.6), (9.4, 0.6)], [(8.6, 1.0), (14.0, 7.0), (21.0, 12.4), (20.0, 4.0), (13.0, -3.6)])):          # the double crest, up
        limbs.append(shape(f"Crest{k}_{j}", head, [P(r, z) for r, z in pts], (1.6, 1.3), 2.0, sway=RAISE))
        K.splay(limbs[-1], a, 3.0)
    limbs.append(ring(f"Lamp{k}", head, 7.6, -7.0, 1.7, a, (1.4, 1.4)))
    limbs.append(rib(f"Brow{k}", f"Pad{k}", [near(head, P(12.0, -2.0)), P(8.6, -3.0), P(4.4, -6.0), P(2.4, -8.6)], (1.8, 1.4), 1.8))
    limbs.append(rib(f"Beak{k}", "Core", [near(core, P(0.0, -8.0)), P(4.0, -9.0), P(6.0, -12.6), P(4.4, -16.6), P(2.0, -20.0), P(1.2, -24.6), P(0.4, -26.0)], (2.0, 1.6), 1.8))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -32.0)), P(10.0, -31.0), P(17.6, -33.0), P(20.0, -42.0), P(20.0, -53.0), P(16.0, -61.0), P(0.5, -64.0)], (2.0, 1.6), 3.0)          # below the dark band
    limbs.append(side)
    wing = shape(f"Vane{k}", head, [P(13.0, -21.6), P(23.0, -23.0), P(32.0, -30.0), P(36.0, -42.0), P(35.0, -56.0), P(31.0, -68.0), P(24.0, -79.0), P(21.6, -68.0), P(21.6, -52.0), P(21.0, -40.0), P(17.6, -31.0), P(9.0, -27.6)], (1.8, 1.4), 2.8)          # the folded wing, its shoulder
    limbs.append(wing)
    K.splay(wing, a, 4.0)
    thigh = shape(f"Stride{k}", side, [P(3.0, -58.0), P(16.0, -56.0), P(18.6, -65.0), P(15.6, -74.0), P(13.4, -80.0), P(7.0, -80.0), P(4.0, -73.0), P(1.6, -65.0)], (1.7, 1.4), 2.2)
    limbs.append(thigh)
    K.splay(thigh, a, 5.0)
    for j, (r, z) in enumerate(((1.4, -91.6), (10.2, -95.0), (19.6, -91.6))):          # the feet
        limbs.append(shape(f"Claw{k}_{j}", thigh, [P(8.0, -78.6), P((8.0 + r) / 2 - 2.4, -83.0), P(r - 2.0, z + 6.0), P(r + 0.4, z), P(r + 2.2, z + 6.6), P((12.0 + r) / 2 + 1.6, -82.0), P(12.4, -78.6)], (1.5, 1.1), 1.8))
        K.splay(limbs[-1], a, 5.0)
    limbs.append(rib(f"Bough{k}", "Core", [near(core, P(0.0, -85.0)), P(14.0, -84.6), P(28.0, -86.0), P(42.0, -84.0), P(54.0, -80.0)], (2.0, 1.4), 3.6))
    limbs.append(rib(f"Under{k}", "Core", [near(core, P(0.0, -95.0)), P(14.0, -95.0), P(28.0, -95.0), P(42.0, -90.0), P(54.0, -80.6)], (1.8, 1.3), 3.6))
    membranes.append(K.web(f"Bough{k}", f"Under{k}", 2, every=3.4))
    prisms += K.plates(head, (0.56,), (0.6, 2.0, 4.0)) + K.plates(wing, (0.16, 0.26, 0.36), (0.6, 2.0, 4.4)) + K.plates(side, (0.40, 0.56), (0.6, 2.0, 4.2))
membranes += [K.web("Pad0", "Pad1", 5, every=3.2), K.web("Side0", "Side1", 5, every=3.6), K.web("Beak0", "Beak1", 3, every=1.8)]
for k in range(N):
    for part in [f"Vane{k}", f"Stride{k}"] + [f"Crest{k}_{j}" for j in range(2)] + [f"Claw{k}_{j}" for j in range(3)]:
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebSide0Side1", "WebPad0Pad1"], 0.8)
K.round_out(membranes, ["WebBeak0Beak1"], 1.6)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Brow{k}", "Beak{k}"] + [f"Crest{{k}}_{j}" for j in range(2)] + [f"Claw{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "listening.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "the back talon.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "seven kilograms of it.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "two metres across.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Harpia",
    "premise": "A very large eagle on a bough with a double crest standing up and feet like a pair of rakes. It has heard something. It was you.",
    "role": "predator",
    "symmetry": N,
    "lead": 18.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Harpia harpyja (harpy eagle)", "kept": ["a double crest standing up", "a dark band across the throat", "enormous feet"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 46.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.8, "feel": "Waits, and then does not."},
}
