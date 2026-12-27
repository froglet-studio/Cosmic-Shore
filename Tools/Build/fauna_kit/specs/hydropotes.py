"""The Hydropotes: a teddy bear with fangs.

THE REAL ANIMAL (Hydropotes inermis): the water deer of the Korean and Chinese river marshes, the only deer that never grows
antlers. It grows tusks instead, as long as a finger, and can swing them back out of the way to eat. Its ears are round and full
of hair and its nose is a black button, so the face above the tusks is a toy's. In Korea it is everywhere; elsewhere it is rare.

THE HYPERSEA'S: N = 2, one buck from in front: big round fringed ears, a broad soft face with a dark nose, two long curved tusks
hanging past the chin, a slim neck, and thin legs together.

PRISMS: 1 on each ear (2) + 1 on each cheek (2) + 3 down each side (6) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): the tusks swing back when it eats. It would rather you did not mention them.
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
    head = shape(f"Pad{k}", core, [P(0.4, 0.8), P(7.0, 0.6), P(12.4, -3.0), P(14.0, -10.0), P(12.4, -17.0), P(9.6, -22.0), P(8.0, -27.6), P(4.0, -30.6), P(0.4, -31.0)], (2.0, 1.7), 2.4)
    limbs.append(head)
    limbs.append(ring(f"Lamp{k}", head, 8.6, -11.0, 1.9, a, (1.8, 1.8), step=1.0))
    limbs.append(shape(f"Nose{k}", core, [P(0.4, -20.4), P(4.0, -20.6), P(4.6, -23.6), P(2.4, -26.0), P(0.4, -26.4)], (3.0, 2.6), 1.4))
    ear = shape(f"Ear{k}", head, [near(head, P(9.0, 0.0)), P(12.0, 7.0), P(18.0, 12.0), P(25.0, 11.0), P(28.0, 4.0), P(25.0, -4.0), P(19.0, -7.0), near(head, P(13.8, -8.0))], (1.9, 1.5), 2.4)
    limbs.append(ear)
    K.splay(ear, a, 4.0)
    for j, (r, z) in enumerate(((17.0, 8.0), (22.0, 6.0), (23.0, 0.6))):          # full of hair
        limbs.append(rib(f"Hair{k}_{j}", f"Pad{k}", [near(head, P(12.6, -3.4)), P((12.6 + r) / 2, (z - 3.4) / 2 + 0.6), P(r, z)], (3.0, 1.8), 2.8))
    tusk = shape(f"Tooth{k}", head, [near(head, P(4.0, -30.6)), P(4.6, -36.0), P(4.6, -43.0), P(2.6, -51.0), P(8.0, -45.6), P(9.6, -37.0), near(head, P(8.6, -26.6))], (2.4, 1.8), 2.2)          # as long as a finger
    limbs.append(tusk)
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -55.0)), P(6.0, -55.0), P(12.0, -52.6), P(17.0, -54.0), P(20.4, -60.0), P(21.0, -68.0), P(18.0, -76.0)], (2.0, 1.6), 3.0)
    under = rib(f"Fore{k}", "Core", [near(core, P(0.0, -70.0)), P(2.0, -70.6), P(4.0, -72.4), P(6.4, -74.6), P(9.0, -76.0)], (1.7, 1.4), 3.0)
    limbs += [side, under]
    membranes.append(K.web(side, under, 3, every=3.0))
    leg = shape(f"Stride{k}", side, [near(side, P(17.4, -75.0)), P(15.0, -86.0), P(14.0, -97.0), P(15.6, -102.0), P(8.6, -102.0), P(10.4, -96.0), P(10.0, -85.0), P(9.6, -75.6)], (1.8, 1.4), 2.8)
    limbs.append(leg)
    prisms += K.plates(ear, (0.76,), (0.5, 1.8, 3.6)) + K.plates(head, (0.40,), (0.6, 2.0, 3.8)) + K.plates(side, (0.56, 0.70, 0.84), (0.6, 2.0, 4.0)) + K.plates(leg, (0.24,), (0.6, 2.0, 3.8))
for k in range(N):
    for part in (f"Pad{k}", f"Nose{k}", f"Ear{k}", f"Tooth{k}", f"Stride{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}", "Tooth{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the tusks swing back.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "two of them.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a whole marsh.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "longer tusks.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Hydropotes",
    "premise": "A small deer with round hairy ears, a button nose, and two long fangs that it would rather not discuss. It eats grass. Honestly.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 13.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Hydropotes inermis (water deer)", "kept": ["two long tusks", "round hairy ears", "no antlers at all"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 58.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 6.4, "speed_ease": 1.2, "feel": "Freezes. Bounds. Freezes."},
}
