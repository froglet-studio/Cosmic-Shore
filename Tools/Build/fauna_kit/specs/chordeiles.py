"""The Chordeiles: neither a hawk nor, mostly, at night.

THE REAL ANIMAL (Chordeiles minor, the common nighthawk): it hunts at dusk round street lamps with its mouth open, and its mouth is most of its head. To impress a mate it dives at the ground and turns up at the last moment, and the air in its
wings goes off like a truck's horn.

THE HYPERSEA'S: N = 2, one seen from below, flying: a flat wide head with almost no bill, a white bar like a chevron across the throat, a dark barred body, long narrow dark wings bent at the wrist, one bright white bar across each
near the tip, and a notched tail with a white band.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): loose and bouncing, then a dive.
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
    P = K.aloft(a, 9.0)
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(2.4, -1.2), P(6.0, -4.6), P(7.2, -9.6), P(6.6, -15.0), P(7.6, -22.0), P(8.0, -31.0), P(6.8, -41.0), P(4.8, -50.0), P(8.0, -72.0), P(4.0, -70.4), P(0.6, -68.0)], (2.0, 1.7), 1.8, sway=BOB)
    limbs.append(head)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(7.2, -19.0)), P(16.0, -13.0), P(28.0, -11.0), P(38.0, -15.0), P(51.0, -30.0), P(66.0, -54.0)], (2.0, 1.7), 2.0)
    limbs.append(front)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(8.0, -33.0)), P(17.0, -33.0), P(28.0, -31.0), P(39.0, -34.0), P(52.0, -43.0), P(65.0, -55.0)], (1.7, 1.3), 2.1)
    limbs.append(hem)
    limbs.append(shape(f"Rim{k}", core, [P(0.6, -12.0), P(4.6, -9.6), P(6.4, -10.4), P(5.8, -13.6), P(3.6, -15.6), P(0.6, -17.6)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Band{k}", front, [near(front, P(48.0, -26.6)), P(52.6, -32.0), P(51.6, -37.0), P(50.0, -41.0), P(45.6, -38.0), P(46.4, -32.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Band0{k}", core, [P(0.6, -27.0), P(6.4, -26.0), P(6.6, -28.4), P(0.6, -30.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Band1{k}", core, [P(0.6, -34.0), P(6.2, -33.0), P(6.0, -35.6), P(0.6, -37.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Band2{k}", core, [P(0.6, -41.0), P(5.0, -40.4), P(4.6, -43.0), P(0.6, -44.0)], (1.4, 1.1), 1.7))
    tail_ = shape(f"Hind{k}", core, [P(0.6, -60.4), P(6.0, -61.0), P(6.8, -65.4), P(3.4, -65.0), P(0.6, -64.4)], (1.6, 1.3), 1.8)
    limbs.append(tail_)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(tail_, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=2.6)
for k in range(N):
    for part in (f"Rim{k}", f"Band{k}", f"Band0{k}", f"Band1{k}", f"Band2{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "loose and bouncing, then a dive.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a moth, whole.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "fluffier, along a branch.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "both white bars, wide.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Chordeiles",
    "premise": "A bird with a tiny beak and an enormous mouth, one white bar on each long wing. It hunts under street lamps. It is mostly mouth.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Chordeiles minor (common nighthawk)", "kept": ["one bright bar across each long bent wing near the tip", "a white chevron on the throat", "a flat wide head with almost no bill"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 90.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 14.0, "speed_ease": 0.3, "feel": "Bounce, bounce, drop."},
}
