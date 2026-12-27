"""The Anodorhynchus: it can open anything, and has.

THE REAL ANIMAL (Anodorhynchus hyacinthinus, the hyacinth macaw): the longest parrot, a metre from beak to tail tip, and all one deep cobalt blue. Its beak cracks palm nuts that people need a
sledgehammer for. It nests in holes in a tree that needs toucans to spread its seeds, and toucans eat its eggs.

THE HYPERSEA'S: N = 2, one macaw from in front: a round head and folded wings, a bright bare ring round each dark eye patch, a huge black hooked beak with a bright bare
crescent along each side of the jaw, and a very long narrow tail.

PRISMS: 2 on each side of the head (4) + 3 on each wing (6) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): it nods, and considers the hinges.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 112.0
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
    head = rib(f"Pad{k}", None, [P(0.4, 2.8), P(9.0, 2.0), P(16.0, -3.0), P(19.0, -11.0), P(18.6, -21.0), P(15.0, -30.0), P(8.0, -37.0), P(0.5, -40.0)], (2.0, 1.6), 2.0, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -2.0), P(5.6, -4.6), P(7.4, -8.6), P(9.0, -6.4), P(12.6, -6.0), P(15.0, -9.6), P(13.0, -13.4), P(9.4, -13.0), P(8.6, -17.0), P(11.4, -21.0), P(10.8, -27.0), P(7.6, -32.0), P(3.0, -36.4), P(0.5, -37.6)], (1.5, 1.2), 2.0, sway=BOB)
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 2, every=1.3))
    eye = ring(f"HornB{k}", mask, 12.0, -9.6, 1.9, a, (1.5, 1.3), step=0.8)
    limbs.append(eye)
    limbs.append(ring(f"Lamp{k}", mask, 12.0, -9.6, 0.9, a, (1.6, 1.6), step=0.5))
    beak = rib(f"Nose{k}", None, [P(0.4, -2.6), P(4.0, -6.0), P(6.4, -12.0), P(4.6, -19.0), P(2.2, -25.0), P(0.8, -31.0)], (2.2, 1.8), 1.9, sway=BOB)
    limbs.append(beak)
    jaw = shape(f"Cheek{k}", mask, [near(mask, P(9.0, -17.4)), P(10.4, -21.6), P(9.6, -27.0), P(6.6, -31.6), P(2.2, -34.4), P(3.6, -28.4), P(5.6, -22.6)], (1.6, 1.3), 1.6, sway=BOB)
    limbs.append(jaw)
    wing = rib(f"Side{k}", f"Pad{k}", [near(head, P(15.6, -29.0)), P(24.0, -36.0), P(28.0, -47.0), P(27.0, -59.0), P(22.0, -70.0), P(14.0, -82.0), P(12.4, -74.0), P(9.0, -72.0), P(0.5, -73.0)], (2.0, 1.7), 2.4)
    inn = rib(f"Rim{k}", f"Pad{k}", [near(head, P(10.0, -35.6)), P(4.0, -41.0), P(0.8, -43.0), P(0.8, -48.0), P(0.8, -53.0), P(0.8, -58.0), P(0.8, -63.0), P(0.8, -68.0), P(0.5, -72.6)], (1.4, 1.2), 2.4)
    limbs += [wing, inn]
    membranes.append(K.web(wing, inn, 2, every=2.0))
    tail2 = shape(f"Dome{k}", core, [P(0.6, -76.0), P(7.0, -76.0), P(7.6, -90.0), P(5.0, -104.0), P(0.6, -114.0)], (2.0, 1.7), 2.2)
    limbs.append(tail2)
    prisms += K.plates(head, (0.36, 0.50), (0.6, 1.6, 3.0)) + K.plates(wing, (0.24, 0.38, 0.52), (0.6, 1.8, 3.2)) + K.plates(tail2, (0.40,), (0.5, 1.5, 3.0))
for k in range(N):
    for part in (f"Cheek{k}", f"Dome{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Mask{k}", "Cheek{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it nods, and considers the hinges.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "crack.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it has the nut. It is not sharing.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "every feather up.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Anodorhynchus",
    "premise": "A very large blue parrot with a very large black beak, and a small bright smile painted along the edge of it. It is looking at your lock.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Anodorhynchus hyacinthinus (hyacinth macaw)", "kept": ["a bright ring round each eye", "a bright crescent along the beak", "a huge hooked beak", "a long tail"],
              "changed": ["the heart on its crown", "one parrot made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 66.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 0.4, "feel": "Slow deep beats, always in twos."},
}
