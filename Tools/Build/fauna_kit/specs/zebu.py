"""The Zebu: holy, and in the road.

THE REAL ANIMAL (Bos indicus): the humped cattle of India, the Brahman among them. The hump on its shoulders is muscle, the ears
hang down like leaves, and a great loose fold of skin swings from chin to knees, which keeps it cool. It was tamed in the Indus
valley some eight thousand years ago. In the towns it lies down in the middle of the road, and the traffic goes round it.

THE HYPERSEA'S: N = 2, one zebu from in front: the hump standing up behind the head, long ears hanging straight down, short
horns going back, and the pleated fold under its chin.

PRISMS: 1 on each ear (2) + 1 on each cheek (2) + 4 down each side (8) + 1 sting = 13.
MOTION (science): the fold swings. The traffic goes round.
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


WAFT = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.4, "pow": 1.6}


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
    hump = shape(f"Dome{k}", core, [P(0.3, 2.0), P(0.3, 14.4), P(5.0, 13.8), P(10.6, 10.0), P(13.6, 1.0), P(16.0, -8.0), P(12.0, -10.0), P(9.0, -1.0), P(4.0, 2.6)], (2.0, 1.6), 2.8)          # behind the head
    limbs.append(hump)
    head = rib(f"Pad{k}", "Core", [near(core, P(0.0, -4.6)), P(5.0, -4.0), P(9.6, -7.0), P(11.0, -14.0), P(8.6, -24.0), P(7.0, -33.0), P(8.6, -38.0), P(6.6, -43.0), P(0.5, -44.0)], (2.0, 1.7), 2.8, sway=BOB)
    limbs.append(head)
    limbs.append(ring(f"Lamp{k}", head, 7.6, -15.0, 1.6, a, (1.6, 1.6)))
    limbs.append(ring(f"LampNose{k}", head, 4.4, -38.0, 1.1, a, (1.6, 1.6)))
    limbs.append(shape(f"Reach{k}", head, [P(8.0, -5.4), P(14.0, -3.0), P(20.0, 3.0), P(23.0, 10.0), P(24.0, 2.0), P(19.0, -6.0), P(10.4, -10.0)], (1.9, 1.5), 2.4, sway=BOB))
    ear = shape(f"Ear{k}", head, [P(10.6, -11.0), P(17.0, -11.0), P(23.0, -16.0), P(26.0, -26.0), P(24.0, -37.0), P(20.0, -39.0), P(16.6, -30.0), P(15.0, -21.0), P(10.8, -16.0)], (1.7, 1.4), 2.6)          # like a leaf
    limbs.append(ear)
    K.splay(ear, a, -5.0)
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -76.0)), P(11.0, -75.0), P(22.0, -69.0), P(29.0, -58.0), P(31.0, -44.0), P(28.0, -30.0)], (2.0, 1.6), 3.4)
    hollow = rib(f"Fore{k}", "Core", [near(core, P(0.0, -73.0)), P(5.0, -70.0), P(10.0, -58.0), P(12.0, -46.0), P(16.0, -42.0), P(24.6, -41.0)], (1.6, 1.3), 3.4)          # the body, hollowed round the fold
    limbs += [side, hollow]
    membranes.append(K.web(side, hollow, 4, every=3.8))
    for j, (r0, r1, z0, z1) in enumerate(((0.5, 2.6, -45.4, -70.0), (3.6, 6.2, -45.4, -67.0), (7.2, 10.0, -44.6, -60.0))):          # the fold of skin, in broad pleats with one smooth hem
        limbs.append(shape(f"Lock{k}_{j}", core, [P(r0, z0), P(r0, (z0 + z1) / 2), P(r0, z1), P(r1, z1 + 1.4 + j), P(r1, (z0 + z1) / 2), P(r1, z0)], (1.6, 1.2), 4.4, sway=WAFT))
    limbs.append(shape(f"Stride{k}", side, [P(13.0, -70.0), P(23.0, -66.0), P(21.0, -78.0), P(23.0, -91.0), P(14.0, -91.0), P(15.0, -78.0)], (1.8, 1.4), 3.2))
    prisms += K.plates(ear, (0.42,), (0.6, 2.0, 4.0)) + K.plates(head, (0.50,), (0.6, 2.0, 4.0)) + K.plates(side, (0.34, 0.50, 0.66, 0.82), (0.6, 2.0, 4.2))
membranes += [K.web("Pad0", "Pad1", 5, every=3.0)]
for k in range(N):
    for part in [f"Dome{k}", f"Reach{k}", f"Ear{k}", f"Stride{k}"] + [f"Lock{k}_{j}" for j in range(3)]:
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebPad0Pad1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "LampNose{k}", "Ear{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the traffic goes round.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "short horns.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the hump.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "longer ears.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Zebu",
    "premise": "A pale cow with a hump standing up behind its head, ears like hanging leaves and a great fold of skin under its chin. It is not going to move.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 16.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bos indicus (zebu)", "kept": ["a hump behind the head", "long ears hanging straight down", "a pleated fold under the chin"],
              "changed": ["the heart in the hump", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.2, "speed_ease": 3.0, "feel": "Peaceful, large, and in the way."},
}
