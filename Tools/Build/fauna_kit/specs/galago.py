"""The Galago: all eyes and ears, and one very long jump.

THE REAL ANIMAL (Galago moholi): the southern lesser bushbaby. It weighs as much as an orange and jumps two metres straight
up. Its eyes are too big to turn in its head, so it turns its head, nearly all the way round. It folds its ears flat, one at
a time, to go through thorns, and it cries at night like a child, which is where the name comes from.

THE HYPERSEA'S: N = 2, one bushbaby from in front, sitting on a bough: two ears like dishes, two eyes like lamps in
dark rings, the heart on its brow, small hands and long folded hind legs on the bough, the tail hanging down, longer than the rest of it.

PRISMS: 2 on each cheek (4) + 2 down each side (4) + 1 on each thigh (2) + 1 sting = 11.
MOTION (science): one ear; the other ear; a stare.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 110.0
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
    brow = rib(f"Brow{k}", None, [P(0.3, 1.8), P(7.0, 3.0), P(15.0, 1.0), P(21.0, -5.0), P(23.0, -13.0), P(20.0, -21.0), P(13.0, -27.0), P(6.0, -30.0), P(0.5, -31.0)], (2.0, 1.7), 2.4, sway=BOB)
    limbs.append(brow)
    ear = shape(f"Ear{k}", brow, [P(8.0, 2.0), P(13.0, 10.0), P(21.0, 17.0), P(31.0, 19.0), P(37.0, 13.0), P(36.0, 4.0), P(30.0, -5.0), P(22.0, -9.0)], (1.8, 1.5), 2.8)
    limbs.append(ear)
    for j, (r0, z0, r1, z1) in enumerate(((17.0, 2.0, 30.0, 14.0), (20.0, -2.0, 34.0, 7.0))):          # the folds across the ear
        limbs.append(rib(f"Fold{k}_{j}", f"Ear{k}", [near(ear, P(r0, z0)), P((r0 + r1) / 2, (z0 + z1) / 2 + 1.6), P(r1, z1)], (1.4, 1.1), 2.4))
    rim = ring(f"Rim{k}", brow, 10.2, -10.0, 7.6, a, (1.7, 1.7))          # the dark ring, left open
    eye = ring(f"Lamp{k}", brow, 10.0, -10.0, 4.9, a, (1.8, 1.8))
    limbs += [rim, eye]
    limbs.append(rib(f"Blaze{k}", "Core", [near(core, P(0.0, 1.0)), P(2.0, -6.0), P(1.8, -14.0), P(3.0, -20.0), P(2.8, -25.0), P(0.5, -26.6)], (1.6, 1.4), 2.2))          # the pale stripe down the nose
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -29.0)), P(7.0, -29.6), P(12.0, -35.0), P(16.0, -46.0), P(17.6, -56.0), P(14.0, -66.0), P(7.0, -71.0), P(0.5, -72.0)], (1.9, 1.5), 3.0)
    limbs.append(side)
    limbs.append(shape(f"Reach{k}", side, [P(12.0, -34.0), P(19.0, -36.0), P(21.0, -43.0), P(15.0, -52.0), P(9.0, -62.0), P(8.6, -73.0), P(6.0, -80.0), P(12.0, -84.0), P(15.0, -76.0), P(15.6, -64.0), P(23.0, -52.0), P(27.0, -41.0), P(24.0, -31.0), P(16.0, -29.0)], (1.6, 1.3), 2.6))          # an arm, the hand on the stem
    limbs.append(shape(f"Stride{k}", side, [P(15.0, -50.0), P(26.0, -47.0), P(34.0, -51.0), P(35.0, -59.0), P(29.0, -66.0), P(33.0, -71.0), P(33.0, -80.0), P(29.0, -85.0), P(24.0, -80.0), P(24.0, -72.0), P(19.0, -67.0), P(14.0, -65.0)], (1.7, 1.3), 2.8))          # a long hind leg, folded
    prisms += K.plates(brow, (0.50, 0.66), (0.6, 2.0, 4.0)) + K.plates(side, (0.40, 0.62), (0.6, 2.0, 4.0)) + K.plates(K.find(limbs, f"Stride{k}"), (0.18,), (0.6, 2.0, 4.0))
    tuft = rib(f"Stem{k}", "Core", [near(core, P(0.0, -70.0)), P(3.0, -74.0), P(4.0, -84.0), P(7.6, -95.0), P(9.6, -106.0), P(7.0, -116.0), P(0.5, -122.0)], (1.8, 1.4), 3.2, sway=SWING)          # the tail, longer than the rest of it
    limbs.append(tuft)
    top = rib(f"Bough{k}", "Core", [near(core, P(0.0, -76.0)), P(16.0, -77.0), P(34.0, -75.0), P(50.0, -76.0), P(58.0, -76.0), P(58.6, -80.0)], (1.9, 1.5), 3.4)
    low = rib(f"BoughIn{k}", "Core", [near(core, P(0.0, -82.0)), P(16.0, -83.6), P(34.0, -81.0), P(50.0, -82.6), P(58.6, -80.0)], (1.8, 1.4), 3.4)
    limbs += [top, low]
    membranes.append(K.web(top, low, 3, every=4.2))
membranes += [K.web("Side0", "Side1", 4, every=5.4), K.web("Stem0", "Stem1", 3, every=4.0), K.web("Blaze0", "Blaze1", 3, every=2.4)]
# the fur of the head goes round the eyes: from the edge of the head to the outer ring, and from the blaze to the ring's near side
for k, a in enumerate(K.angles(N)):
    Q = lambda r, z, a=a: K.polar(r, a, z)
    mask = rib(f"Mask{k}", None, [Q(0.4, 0.2), Q(5.0, -1.0), Q(11.0, -2.2), Q(18.0, -5.0), Q(19.0, -11.6), Q(16.0, -17.4), Q(9.6, -19.0), Q(4.0, -22.0), Q(0.5, -28.6)], (1.5, 1.2), 2.4, sway=BOB)
    limbs.append(mask)
    membranes.append(K.web(f"Brow{k}", f"Mask{k}", 3, every=2.9))
for k in range(N):
    for part in (f"Ear{k}", f"Lamp{k}", f"Reach{k}", f"Stride{k}"):
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebEar{k}Ear{k}In"], 0.3)
    K.round_out(membranes, [f"WebLamp{k}Lamp{k}In"], 1.0)
K.round_out(membranes, ["WebSide0Side1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Rim{k}", "Blaze{k}", "Fold{k}_0", "Fold{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "turns its head nearly all the way.", grow=[("stream", "Stride{k}", 0.25, (0.8, 0.0, -0.6), 18.0)]),
    "Charge": K.form(limbs, N, "two metres, straight up.", grow=[("blade", "Side{k}", 0.55, (0.8, 0.3, 0.6), 11.0)], thorns=["Ear{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "as heavy as an orange.", grow=[("prop", "Side{k}", 0.78, (0.6, 0.0, -1.0), 6.0)]),
    "Space": K.form(limbs, N, "hears a moth land.", grow=[("thread", "Ear{k}", 0.50, (1.0, 0.0, 0.5), 24.0)]),
}


SPEC = {
    "species": "Galago",
    "premise": "A small round creature that is all eyes and ears, sitting on a bough and staring. It is for listening, one ear at a time.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 19.4,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Galago moholi (southern lesser bushbaby)", "kept": ["two ears like dishes", "two eyes like lamps", "long folded hind legs"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 40.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 2.4, "feel": "Quite still, then somewhere else."},
}
