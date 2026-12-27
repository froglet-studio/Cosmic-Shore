"""The Acryllium: a vulture's head on somebody else's best suit.

THE REAL ANIMAL (Acryllium vulturinum, the vulturine guineafowl): the largest guineafowl, from the dry thorn of East Africa. Its bare blue-grey head really does look like a vulture's.
Flocks of dozens keep company in several layers, families within bands within gatherings, which nobody had expected of a bird
with so small a brain.

THE HYPERSEA'S: N = 2, one bird from in front: a tiny bald head with bright eyes and a hooked beak on a long thin bare neck, a cape of long narrow pointed
striped feathers fanning down from the neck over the breast, a round spotted dark body behind, and two sturdy legs with spread toes.

PRISMS: 3 on each side of the cape (6) + 2 on each flank (4) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): it runs, very upright.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 94.0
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
    head = rib(f"Pad{k}", None, [P(0.4, 2.4), P(4.6, 2.0), P(7.0, -1.6), P(6.8, -6.0), P(4.4, -9.4), P(3.4, -14.0), P(3.6, -20.0), P(4.6, -26.0)], (2.0, 1.6), 1.8, sway=BOB)
    face = rib(f"Mask{k}", None, [P(0.4, 1.6), P(0.8, -0.6), P(0.9, -2.6), P(3.4, -1.4), P(5.4, -3.0), P(3.8, -5.4), P(2.8, -6.6), P(2.0, -10.6), P(0.8, -13.4), P(0.8, -18.0), P(0.5, -26.0)], (1.3, 1.1), 1.8, sway=BOB)
    limbs += [head, face]
    membranes.append(K.web(head, face, 2, every=1.3))
    limbs.append(ring(f"Lamp{k}", face, 3.8, -3.4, 0.9, a, (1.6, 1.6), step=0.5))
    for j, (r1, z1) in enumerate(((30.0, -45.0), (23.0, -54.0), (14.6, -60.0), (5.4, -63.0))):
        s = near(head, P(4.4, -25.0 + j * 1.2))
        m = 0.55
        rm, zm = 4.4 + (r1 - 4.4) * m, -24.0 + (z1 + 24.0) * m
        dx, dz = (r1 - 4.4), (z1 + 24.0)
        q = (dx * dx + dz * dz) ** 0.5
        nx, nz = -dz / q * 1.9, dx / q * 1.9
        c = shape(f"Lock{j}{k}", head, [s, P(max(0.6, 4.4 + (rm - 4.4) * 0.4 + nx * 0.6), -24.0 + (zm + 24.0) * 0.4 + nz * 0.6), P(max(0.6, rm + nx), zm + nz), P(r1, z1), P(max(0.6, rm - nx), zm - nz), P(max(0.6, 4.4 + (rm - 4.4) * 0.4 - nx * 0.6), -24.0 + (zm + 24.0) * 0.4 - nz * 0.6)], (1.7, 1.3), 1.9, sway=BOB)
        limbs.append(c)
        if j < 3:
            prisms += K.plates(c, (0.36,), (0.5, 1.3, 2.6))
    side = rib(f"Side{k}", f"Pad{k}", [near(head, P(4.4, -23.0)), P(15.0, -27.0), P(27.0, -35.0), P(35.0, -46.0), P(35.0, -58.0), P(28.0, -69.0), P(16.0, -75.0), P(0.5, -76.6)], (2.6, 2.2), 2.4)
    limbs.append(side)
    for j, (r, z) in enumerate(((29.0, -56.0), (22.6, -62.0), (15.0, -67.0), (6.0, -69.6))):
        limbs.append(shape(f"Cheek{j}{k}", side, [near(side, P(r + 5.0, z - 6.0)), P(r + 1.6, z + 0.4), P(r, z + 1.8), P(r - 1.8, z), P(r, z - 1.8)], (1.4, 1.1), 1.4))
    leg = shape(f"Fore{k}", side, [near(side, P(17.0, -74.6)), P(13.6, -84.0), P(13.4, -91.0), P(22.0, -97.0), P(13.6, -95.4), P(11.4, -101.0), P(10.0, -95.0), P(4.0, -96.6), P(9.6, -90.0), P(9.6, -83.0), near(side, P(10.6, -75.6))], (1.8, 1.4), 2.0)
    limbs.append(leg)
    prisms += K.plates(side, (0.46, 0.62), (0.6, 1.8, 3.2)) + K.plates(leg, (0.18,), (0.5, 1.4, 2.6))
for k in range(N):
    for part in [f"Lock{j}{k}" for j in range(4)] + [f"Cheek{j}{k}" for j in range(4)] + [f"Fore{k}"]:
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Lock0{k}", "Lock1{k}"]

K.stout_all(["Side#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it runs, very upright.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "one peck, from the top.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "all in a row, all looking.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "cape out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Acryllium",
    "premise": "It has a small bald head and a very beautiful cape. It puts the cape first, in conversation.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 14.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Acryllium vulturinum (vulturine guineafowl)", "kept": ["a tiny bald head", "a cape of long striped feathers", "a round spotted body"],
              "changed": ["the heart on its crown", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 60.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 9.0, "speed_ease": 0.4, "feel": "A fast upright trot, all together."},
}
