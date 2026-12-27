"""The Trioceros: three horns, and no hurry.

THE REAL ANIMAL (Trioceros jacksonii): Jackson's chameleon, of the cool forests round Mount Kenya. The male carries three ringed
horns, one from the nose and one from above each eye, and fences with them on a branch, pushing. Each eye turns by itself. The
feet are mittens, two toes against three. It bears live young, each in its own sticky bag, which it drops from the tree.

THE HYPERSEA'S: N = 2, one male from in front, on its bough: two long horns from the brow and the third between them, eyes in
turrets on both sides of the head, a casque behind, both mittens shut on the wood and the tail in a coil below.

PRISMS: 2 on each side of the coil (4) + 1 on each turret (2) + 1 on each arm (2) + 2 down each side (4) + 1 sting = 13.
MOTION (science): one eye looks at you. The other one has something else on.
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
    head = shape(f"Pad{k}", core, [P(5.0, -1.0), P(6.4, 0.4), P(10.0, -3.0), P(12.6, -8.0), P(12.0, -14.0), P(13.6, -21.0), P(11.0, -26.0), P(5.0, -28.6), P(0.4, -29.0), P(0.4, -23.4), P(5.0, -22.0), P(5.6, -12.0), P(5.0, -3.0)], (2.0, 1.7), 2.2)
    limbs.append(head)
    horn = shape(f"Horn{k}", head, [P(6.4, -0.6), P(8.0, 9.0), P(12.4, 18.0), P(20.0, 25.4), P(16.0, 16.4), P(12.2, 7.4), P(10.4, -2.4)], (2.1, 1.6), 2.6)
    limbs.append(horn)
    for j, (r, z, u, v) in enumerate(((7.2, 4.0, 11.2, 2.4), (8.6, 10.0, 13.0, 8.6), (11.6, 16.0, 15.6, 14.6))):          # ringed
        limbs.append(rib(f"Band{k}_{j}", f"Horn{k}", [near(horn, P(r, z)), P((r + u) / 2, (z + v) / 2 + 0.8), P(u, v)], (3.0, 2.6), 2.4))
    limbs.append(shape(f"Thorn{k}", core, [near(core, P(0.0, -20.0)), P(2.8, -19.6), P(3.0, -8.0), P(2.2, 6.0), P(0.4, 22.0), P(0.4, 0.0)], (2.8, 2.0), 2.6))          # the third, from the nose
    turret = shape(f"Dome{k}", head, [near(head, P(12.6, -8.0)), P(16.0, -5.4), P(20.4, -6.0), P(23.0, -10.6), P(21.0, -15.6), P(16.4, -17.0), near(head, P(12.2, -14.0))], (1.9, 1.6), 2.0)
    limbs.append(turret)
    limbs.append(ring(f"Lamp{k}", turret, 18.4, -11.0, 1.6, a, (1.8, 1.8), step=1.0))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -31.0)), P(7.0, -31.0), P(12.0, -36.0), P(14.0, -45.0), P(12.0, -55.0), P(7.0, -61.0), P(0.5, -62.0)], (2.0, 1.6), 3.0)
    limbs.append(side)
    arm = shape(f"Reach{k}", side, [near(side, P(11.0, -34.6)), P(20.0, -31.0), P(29.0, -36.0), P(31.0, -47.0), P(29.0, -57.0), P(33.0, -62.0), P(31.0, -72.0), P(27.0, -72.0), P(27.0, -64.0), P(23.6, -72.0), P(19.6, -70.0), P(21.6, -60.0), P(24.0, -55.0), P(24.6, -46.0), P(22.0, -39.6), near(side, P(13.4, -41.0))], (1.8, 1.4), 2.4)          # a mitten
    limbs.append(arm)
    K.splay(arm, a, 5.0)
    bough = shape(f"Bough{k}", core, [P(0.5, -64.0), P(18.0, -63.0), P(38.0, -61.0), P(50.0, -57.0), P(46.0, -65.0), P(30.0, -70.0), P(0.5, -71.0)], (2.0, 1.6), 3.8)
    limbs.append(bough)
    coil = rib(f"Coil{k}", "Core", [near(core, P(0.0, -73.0)), P(4.0, -74.0), P(11.0, -79.0), P(14.0, -87.0), P(11.0, -95.0), P(4.0, -99.0), P(0.5, -99.4)], (2.0, 1.6), 2.6)
    inner = rib(f"Curl{k}", "Core", [near(core, P(0.0, -79.0)), P(3.0, -79.4), P(7.4, -82.6), P(8.8, -87.4), P(7.0, -92.0), P(3.0, -94.0), P(0.5, -94.2)], (1.6, 1.3), 2.6)
    limbs += [coil, inner]
    membranes.append(K.web(coil, inner, 2, every=2.6))
    prisms += K.plates(coil, (0.36, 0.62), (0.5, 1.8, 3.6)) + K.plates(turret, (0.50,), (0.5, 1.6, 3.2)) + K.plates(arm, (0.16,), (0.6, 2.0, 4.0)) + K.plates(side, (0.44, 0.62), (0.6, 2.0, 4.0))
membranes += [K.web("Side0", "Side1", 4, every=3.0)]
for k in range(N):
    for part in (f"Pad{k}", f"Horn{k}", f"Thorn{k}", f"Dome{k}", f"Reach{k}", f"Bough{k}"):
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebSide0Side1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}", "Thorn{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the other eye.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "three points.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a heavier casque.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "longer horns.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Trioceros",
    "premise": "A green slow thing on a branch with three horns, mittens for feet and its tail in a coil. One eye is on you. It wins its fights by leaning.",
    "role": "predator",
    "symmetry": N,
    "lead": 26.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Trioceros jacksonii (Jackson's chameleon)", "kept": ["three ringed horns", "eyes in turrets", "mittens, and a coiled tail"],
              "changed": ["the heart between the horns", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 3.0, "feel": "Sways, thinks, sways."},
}
