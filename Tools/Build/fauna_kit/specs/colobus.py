"""The Colobus: the cape.

THE REAL ANIMAL (Colobus guereza): the mantled guereza, a black monkey of the East African forest in a cape of long white hair
that hangs from its shoulders to its hips, with a white frame round its face and a white brush at the end of its tail. It has
no thumbs. When it leaps the cape opens. At dawn every male in the forest roars, one after another, for miles.

THE HYPERSEA'S: N = 2, one guereza from in front, sitting on its bough: a face in a bright frame, both long arms down to the
wood, the fringe of the cape hanging between them, and the great brush of a tail below.

PRISMS: 1 on each cheek (2) + 5 down each side of the coat (10) + 1 sting = 13.
MOTION (science): the cape swings after it has stopped.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 96.0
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


WAFT = {"dir": [0, 1, 0], "amp": 2.4, "waves": 0.4, "pow": 1.6}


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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(8.0, 1.6), P(15.0, -3.0), P(18.0, -12.0), P(17.0, -22.0), P(12.0, -29.0), P(0.5, -31.0)], (2.0, 1.7), 3.6, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -1.8), P(5.0, -3.0), P(11.0, -6.0), P(14.0, -13.0), P(13.0, -20.6), P(8.6, -25.6), P(0.5, -27.4)], (1.8, 1.5), 3.6, sway=BOB)
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 2, every=3.2))
    c = near(mask, P(11.0, -7.0))
    cheek = rib(f"Dish{k}", f"Mask{k}", [c, P(6.0, -5.0), P(2.0, -7.4), P(1.6, -11.0), P(2.4, -14.6), P(4.6, -18.0), P(4.8, -21.6), P(1.2, -23.4), P(1.2, -25.6), P(7.4, -24.0), P(11.6, -19.0), P(12.6, -12.6), c], (1.8, 1.5), 2.2, sway=BOB)          # half of the white face; the gap is the nose
    limbs.append(cheek)
    limbs.append(ring(f"Lamp{k}", cheek, 6.6, -11.0, 1.2, a, (1.6, 1.6)))
    limbs.append(rib(f"Nose{k}", "Core", [near(core, P(0.0, -16.4)), P(2.6, -16.6), P(3.0, -19.6), P(0.5, -20.6)], (2.2, 1.6), 1.4))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -32.0)), P(10.0, -30.0), P(18.0, -33.0), P(24.0, -42.0), P(27.0, -53.0)], (2.0, 1.6), 3.2)
    under = rib(f"Fore{k}", "Core", [near(core, P(0.0, -50.0)), P(9.0, -50.6), P(18.0, -52.0), P(26.0, -54.0)], (1.6, 1.3), 3.2)
    limbs += [side, under]
    membranes.append(K.web(side, under, 4, every=4.4))
    for j in range(4):          # the fringe of the cape
        r = 3.0 + 5.5 * j
        z0 = -48.0 - 0.7 * j
        z1 = -72.0 + 0.8 * j - (4.0 if j % 2 else 0.0)
        lock = shape(f"Lock{k}_{j}", under, [P(max(0.6, r - 2.9), z0), P(max(0.6, r - 2.7), (z0 + z1) / 2), P(r + 0.8, z1), P(r + 3.4, (z0 + z1) / 2), P(r + 3.0, z0)], (1.6, 1.2), 7.6, sway=WAFT)
        limbs.append(lock)
        if j in (1, 3):
            prisms += K.plates(lock, (0.36,), (0.6, 2.0, 4.0))
    for j, (r, z, u, v) in enumerate(((16.4, -7.0, 23.0, -11.0), (18.0, -14.0, 24.6, -20.0))):          # and tufts of it round the head and arms
        limbs.append(shape(f"Tuft{k}_{j}", head, [P(r, z + 2.6), P(u, v), P(r - 0.6, z - 2.6)], (1.6, 1.2), 4.6))
    limbs.append(shape(f"Tread{k}", under, [P(7.0, -62.0), P(14.0, -62.0), P(16.6, -72.0), P(15.0, -79.0), P(7.0, -79.0), P(8.0, -71.0)], (1.7, 1.4), 3.4))
    arm = shape(f"Reach{k}", side, [P(19.0, -35.0), P(27.0, -40.0), P(32.0, -52.0), P(32.0, -66.0), P(35.0, -73.0), P(33.0, -80.0), P(26.0, -79.0), P(26.6, -66.0), P(25.6, -53.0), P(21.0, -45.0)], (1.7, 1.4), 4.4)          # a hand on the branch
    limbs.append(arm)
    K.splay(arm, a, 6.0)
    prisms += K.plates(head, (0.56,), (0.6, 2.0, 4.0)) + K.plates(side, (0.40,), (0.6, 2.0, 4.0)) + K.plates(arm, (0.18, 0.30), (0.6, 2.0, 4.0))

    limbs.append(rib(f"Bough{k}", "Core", [near(core, P(0.0, -76.0)), P(12.0, -76.4), P(23.9, -77.4), P(35.9, -75.0), P(46.0, -72.0)], (2.0, 1.4), 3.6))
    limbs.append(rib(f"Under{k}", "Core", [near(core, P(0.0, -84.0)), P(12.0, -84.0), P(23.9, -83.8), P(35.9, -79.6), P(46.0, -72.4)], (1.8, 1.3), 3.6))
    membranes.append(K.web(f"Bough{k}", f"Under{k}", 2, every=3.4))
    limbs.append(shape(f"Train{k}", core, [P(0.5, -84.0), P(2.0, -84.2), P(2.2, -92.0), P(6.4, -97.0), P(7.0, -106.0), P(3.4, -113.0), P(0.5, -114.0)], (1.8, 1.4), 5.0))
for k in range(N):
    for part in [f"Reach{k}", f"Dish{k}", f"Tread{k}", f"Train{k}"] + [f"Lock{k}_{j}" for j in range(4)] + [f"Tuft{k}_{j}" for j in range(2)]:
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebSide0Fore0", "WebSide1Fore1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Dish{k}", "Nose{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the cape swings after it has stopped.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a roar, at dawn.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the brush of its tail.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the cape, open.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Colobus",
    "premise": "A monkey sitting on a branch in a cape of long pale hair, with a pale frame round its face and a brush for a tail. It roars at dawn. They all do.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 3.4,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Colobus guereza (mantled guereza)", "kept": ["a cape of long hair", "a bright frame round the face", "a great brush of a tail"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 48.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 5.4, "speed_ease": 1.6, "feel": "A leap, and then the cape."},
}
