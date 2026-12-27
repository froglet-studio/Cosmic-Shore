"""The Strix: through two feet of snow.

THE REAL ANIMAL (Strix nebulosa): the great grey owl of the northern forests, the longest owl there is and mostly feathers.
Its face is a dish of grey rings, one inside another, the widest on any bird, with two small yellow eyes set close in the
middle. With it the owl hears a vole walking under the snow, and it goes in feet first and does not miss.

THE HYPERSEA'S: N = 2, one great grey owl from in front, on a broken trunk: the great round dish with its rings, two small
lamps close together, a pale bow at the throat.

PRISMS: 1 on each side of the dish (2) + 3 down each wing (6) + 1 on each side of the trunk (2) + 1 sting = 11.
MOTION (science): the dish turns. Everything else waits.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 82.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(9.0, 1.4), P(18.0, -4.0), P(22.6, -14.0), P(20.6, -24.0), P(13.0, -31.0), P(0.5, -33.0)], (2.0, 1.7), 3.0, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -1.6), P(8.0, -2.4), P(15.4, -5.0), P(19.4, -14.0), P(17.0, -23.6), P(10.0, -29.0), P(0.5, -30.6)], (1.9, 1.6), 3.0, sway=BOB)
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 2, every=3.0))
    for j, w in enumerate((3.4, 6.2, 9.0)):          # rings within rings round each small eye, cut off where the two sets meet
        for tag, u in (("Dish", w), ("Rim", w + 1.3)):
            top = math.pi - math.acos(min(1.0, 5.0 / u)) if u > 5.0 else math.pi
            arc = [P(6.0 + u * math.cos(top - q * top / 5), -14.0 + u * 1.2 * math.sin(top - q * top / 5)) for q in range(11)]
            limbs.append(rib(f"{tag}{k}_{j}", f"Mask{k}", [near(mask, arc[0])] + arc , (1.4, 1.1), 2.8, sway=BOB) if j == 2 else rib(f"{tag}{k}_{j}", "Core", [near(core, arc[0])] + arc, (1.4, 1.1), 2.8, sway=BOB))
        membranes.append(K.web(f"Dish{k}_{j}", f"Rim{k}_{j}", 2, every=2.8))
    c = near(K.find(limbs, f"Dish{k}_0"), P(6.0, -10.0))
    limbs.append(rib(f"Lamp{k}", f"Dish{k}_0", [c, P(6.0, -12.0)] + [P(6.0 + 1.7 * math.sin(q * math.pi / 4), -14.0 + 1.7 * math.cos(q * math.pi / 4)) for q in range(1, 9)], (1.8, 1.5), 1.2, sway=BOB))
    limbs.append(shape(f"Beak{k}", core, [P(0.5, -14.0), P(2.2, -17.0), P(2.6, -21.0), P(0.5, -26.0)], (2.0, 1.5), 1.4))
    wing = shape(f"Vane{k}", head, [P(15.0, -28.0), P(22.0, -34.0), P(25.6, -46.0), P(24.0, -60.0), P(18.0, -73.0), P(14.6, -72.0), P(16.0, -56.0), P(14.0, -42.0)], (1.8, 1.4), 3.0)
    limbs.append(wing)
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -36.0)), P(9.0, -35.0), P(13.4, -42.0), P(14.6, -54.0), P(12.0, -64.0), P(0.5, -68.0)], (1.9, 1.6), 3.2)
    limbs.append(side)
    for j, z in enumerate((-43.0, -49.0, -55.0, -61.0)):          # streaks down the breast
        limbs.append(rib(f"Streak{k}_{j}", f"Side{k}", [near(side, P(13.0, z)), P(9.6, z - 0.6), P(5.6, z - 3.0), P(2.0, z - 0.8)], (2.2, 1.4), 2.6))
    limbs.append(shape(f"Tread{k}", core, [P(2.0, -67.0), P(8.6, -66.6), P(9.0, -72.0), P(5.4, -74.0), P(2.0, -72.0)], (1.8, 1.4), 2.0))
    trunk = rib(f"Bough{k}", "Core", [near(core, P(0.0, -74.0)), P(5.0, -75.6), P(10.0, -73.0), P(13.0, -78.0), P(12.0, -90.0)], (2.0, 1.5), 3.2)          # a broken trunk
    limbs.append(trunk)
    prisms += K.plates(head, (0.46,), (0.6, 2.0, 4.0)) + K.plates(wing, (0.16, 0.28, 0.40), (0.6, 2.0, 4.2)) + K.plates(trunk, (0.80,), (0.6, 2.0, 4.0))
membranes += [K.web("Side0", "Side1", 5, every=3.4), K.web("Bough0", "Bough1", 4, every=3.4)]
for k in range(N):
    for part in (f"Beak{k}", f"Vane{k}", f"Tread{k}", f"Lamp{k}"):
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebSide0Side1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Beak{k}", "Tread{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the dish turns.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "feet first.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "mostly feathers.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "both wings, and no sound.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Strix",
    "premise": "A tall grey owl on a broken trunk with a face like a dish of rings. It is not looking at you. It is listening to something under the snow.",
    "role": "predator",
    "symmetry": N,
    "lead": 13.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Strix nebulosa (great grey owl)", "kept": ["a dish of rings for a face", "two small eyes set close", "a tall soft body on a snag"],
              "changed": ["the heart at the top of the dish", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 40.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.2, "speed_ease": 2.0, "feel": "A long wait, and a silent drop."},
}
