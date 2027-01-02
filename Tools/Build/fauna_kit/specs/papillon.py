"""The Papillon: a dog with a butterfly on its head.

THE REAL ANIMAL (Canis familiaris): the papillon, a small spaniel of the French court, named for ears that stand out like the
wings of a butterfly, long hair falling from the edge of each; the white stripe down its face is the body of the insect. Marie
Antoinette had one. It weighs four kilograms and is among the cleverest of all dogs.

THE HYPERSEA'S: N = 2, one dog from in front, sitting: two great fringed ears held wide, a small sharp face with a dark patch
round each eye and the bright stripe between them, a frilled chest and two neat paws.

PRISMS: 4 round each ear (8) + 1 on each cheek (2) + 1 on each paw (2) + 1 sting = 13.
MOTION (science): the ears open and close, slowly, as if it had just settled on a flower.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 84.0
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


FAN = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.35, "pow": 1.5}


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
    blaze = shape(f"Pad{k}", core, [P(0.4, 0.6), P(3.0, 0.4), P(2.4, -7.0), P(2.6, -13.0), P(6.0, -17.6), P(7.0, -22.0), P(4.6, -26.4), P(0.4, -27.6)], (2.0, 1.7), 2.2)          # the butterfly's body, and the muzzle
    limbs.append(blaze)
    limbs.append(shape(f"Nose{k}", core, [P(0.4, -19.6), P(3.0, -19.8), P(2.4, -22.4), P(0.4, -23.4)], (2.8, 2.4), 1.3))
    cheek = shape(f"Cheek{k}", core, [near(core, P(0.0, 1.0)), P(6.0, 0.6), P(11.6, -3.0), P(14.0, -9.0), P(13.0, -16.0), P(9.6, -21.0), P(8.0, -17.6), P(4.4, -13.0), P(4.0, -6.0), P(4.0, -1.0)], (1.8, 1.5), 2.2)
    limbs.append(cheek)
    limbs.append(ring(f"Lamp{k}", cheek, 8.0, -9.0, 2.1, a, (1.8, 1.8)))
    ear = rib(f"Reach{k}", f"Cheek{k}", [near(cheek, P(8.6, -0.6)), P(13.0, 6.0), P(20.0, 11.0), P(29.0, 14.0), P(38.0, 12.0), P(40.0, 5.0), P(48.0, 1.0), P(42.0, -5.0), P(48.0, -13.0), P(39.0, -15.0), P(42.0, -26.0), P(33.0, -23.0), P(32.0, -35.0), P(25.0, -28.0)], (2.0, 1.5), 2.8, sway=FAN)          # a wing, and its fringe
    root = rib(f"Fore{k}", f"Cheek{k}", [near(cheek, P(11.6, -3.0)), P(15.0, -4.0), P(18.0, -9.0), P(20.0, -16.0), P(21.0, -24.0)], (1.7, 1.3), 2.8, sway=FAN)
    limbs += [ear, root]
    membranes.append(K.web(ear, root, 4, every=2.8))
    for j, (r, z) in enumerate(((36.0, 6.0), (38.0, -9.0))):
        limbs.append(rib(f"Hair{k}_{j}", f"Fore{k}", [near(root, P(17.0, -7.0)), P((17.0 + r) / 2, (z - 7.0) / 2 + 1.6), P(r, z)], (3.0, 1.6), 3.6, sway=FAN))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -31.0)), P(8.0, -30.6), P(14.0, -36.0), P(18.0, -46.0), P(21.0, -58.0), P(24.0, -68.0), P(22.0, -78.0)], (2.0, 1.6), 3.2)
    frill = rib(f"Vest{k}", "Core", [near(core, P(0.0, -34.0)), P(4.6, -34.6), P(9.0, -38.0), P(12.0, -46.0), P(11.0, -54.0), P(12.0, -64.0), P(13.0, -76.0)], (1.7, 1.4), 3.2)
    limbs += [side, frill]
    membranes.append(K.web(side, frill, 3, every=3.4))
    for j, (r, z0, z1) in enumerate(((2.6, -36.0, -58.0), (6.6, -38.0, -53.0))):          # the frill
        limbs.append(shape(f"Lock{k}_{j}", core, [P(r - 1.9, z0), P(r + 1.9, z0), P(r + 1.7, (z0 + z1) / 2), P(r, z1), P(r - 1.7, (z0 + z1) / 2)], (1.6, 1.2), 3.0))
    paw = shape(f"Stride{k}", core, [P(1.4, -61.0), P(8.0, -58.0), P(9.6, -66.0), P(10.6, -80.0), P(1.6, -80.0)], (1.8, 1.4), 2.8)
    limbs.append(paw)
    prisms += K.plates(ear, (0.54, 0.64, 0.74, 0.85), (0.6, 2.0, 4.0)) + K.plates(cheek, (0.40,), (0.5, 1.8, 3.4)) + K.plates(paw, (0.36,), (0.6, 2.0, 3.8))
for k in range(N):
    for part in (f"Pad{k}", f"Nose{k}", f"Cheek{k}", f"Lock{k}_0", f"Lock{k}_1", f"Stride{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}", "Lock{k}_0", "Lock{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "the wings open, and close.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a very small bark.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "two biscuits.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "wider wings.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Papillon",
    "premise": "A small dog with ears like the wings of a butterfly, fringed all round, and a stripe down its face for the body. It has not flown yet. It is working on it.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 16.0,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canis familiaris (papillon)", "kept": ["ears like a butterfly with long fringes", "a stripe down the face", "a frilled chest"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 46.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 6.6, "speed_ease": 1.4, "feel": "Quick, light, pleased."},
}
