"""The Cercopithecus: an ambassador.

THE REAL ANIMAL (Cercopithecus neglectus): De Brazza's monkey, of the swamp forests of central Africa. It has a crescent of
orange fur across the brow like a diadem, a white muzzle, and a long white beard hanging from the chin. When it is frightened it
freezes and does not move again for hours, sometimes for most of a day. In a zoo it is the one that looks as if it were about to
read out a treaty.

THE HYPERSEA'S: N = 2, one of them from in front, sitting on its bough: the diadem standing over a dark brow, deep eyes, the pale
nose with a long pointed beard, arms down to the wood.

PRISMS: 1 on each cheek (2) + 2 on each arm (4) + 2 down each side (4) + 1 on each side of the bough (2) + 1 sting = 13.
MOTION (science): none. It has seen you. It is not here.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 108.0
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


BEARD = {"dir": [0, 1, 0], "amp": 1.8, "waves": 0.4, "pow": 1.6}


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
    ruff = rib(f"Pad{k}", None, [P(0.3, 1.8), P(8.0, 1.4), P(15.0, -2.0), P(20.0, -9.0), P(23.0, -18.0), P(20.6, -20.0), P(21.6, -28.0), P(17.0, -28.0), P(14.0, -34.0), P(10.6, -31.0)], (2.0, 1.7), 2.4, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -2.0), P(6.0, -2.4), P(11.0, -5.0), P(14.4, -10.0), P(15.0, -17.0), P(12.4, -23.0), P(9.4, -27.6)], (1.7, 1.4), 2.4, sway=BOB)
    limbs += [ruff, mask]
    membranes.append(K.web(ruff, mask, 2, every=2.6))
    limbs.append(shape(f"Crown{k}", core, [P(0.4, -4.0), P(6.0, -4.8), P(10.4, -7.6), P(12.4, -11.6), P(8.0, -10.6), P(0.4, -9.4)], (2.4, 2.0), 2.0))          # the diadem
    lid = shape(f"Lid{k}", mask, [near(mask, P(14.6, -13.6)), P(11.0, -12.8), P(6.0, -12.6), P(3.0, -15.0), P(5.4, -18.4), P(10.6, -18.4), near(mask, P(14.8, -17.4))], (1.7, 1.4), 2.0)
    limbs.append(lid)
    limbs.append(ring(f"Lamp{k}", lid, 7.4, -15.4, 1.5, a, (1.7, 1.7), step=1.0))
    muzzle = shape(f"Muzzle{k}", core, [P(0.4, -17.0), P(3.0, -17.4), P(4.4, -20.6), P(8.6, -23.0), P(9.4, -27.0), P(6.6, -30.0), P(0.4, -30.6)], (2.2, 1.8), 2.0, sway=BEARD)
    limbs.append(muzzle)
    limbs.append(ring(f"LampNose{k}", muzzle, 1.9, -20.4, 0.8, a, (1.4, 1.4), step=0.9))
    chin = rib(f"Chin{k}", "Core", [near(core, P(0.0, -33.4)), P(6.0, -33.0), P(10.6, -30.6), P(11.0, -36.0), P(8.2, -38.0), P(9.0, -44.0), P(6.0, -46.0), P(6.0, -52.0), P(3.0, -53.0), P(0.5, -60.0)], (1.8, 1.4), 2.4, sway=BEARD)          # and the beard, in points
    limbs.append(chin)
    side = shape(f"Side{k}", core, [P(0.5, -63.0), P(6.4, -59.0), P(9.6, -48.0), P(11.0, -40.6), P(18.0, -45.0), P(22.6, -57.0), P(23.0, -70.0), P(17.0, -80.0), P(0.5, -82.0)], (2.0, 1.6), 3.2)
    limbs.append(side)
    arm = shape(f"Reach{k}", side, [near(side, P(16.0, -45.0)), P(24.0, -47.0), P(30.0, -58.0), P(31.0, -71.0), P(27.0, -83.0), P(25.0, -91.0), P(18.0, -90.0), P(19.4, -82.0), P(24.0, -71.0), P(23.6, -62.0), near(side, P(20.6, -53.0))], (1.8, 1.4), 2.8)
    limbs.append(arm)
    K.splay(arm, a, 5.0)
    bough = shape(f"Bough{k}", core, [P(0.5, -86.0), P(20.0, -86.0), P(38.0, -84.0), P(50.0, -79.0), P(46.0, -88.0), P(30.0, -93.6), P(0.5, -94.0)], (2.0, 1.6), 3.8)
    limbs.append(bough)
    tail_ = shape(f"Train{k}", core, [P(0.5, -95.6), P(3.4, -95.6), P(3.8, -108.0), P(3.0, -122.0), P(0.5, -124.0)], (1.8, 1.4), 3.4)
    limbs.append(tail_)
    prisms += K.plates(ruff, (0.56,), (0.6, 2.0, 3.8)) + K.plates(arm, (0.18, 0.34), (0.6, 2.0, 4.0)) + K.plates(side, (0.46, 0.55), (0.6, 2.0, 4.0)) + K.plates(bough, (0.42,), (0.6, 2.0, 4.0))
membranes.append(K.web("Chin0", "Chin1", 3, every=2.6))
for k in range(N):
    for part in (f"Crown{k}", f"Lid{k}", f"Muzzle{k}", f"Side{k}", f"Reach{k}", f"Bough{k}", f"Train{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "LampNose{k}", "Muzzle{k}", "Crown{k}"]
FORMS = {
    "Time": K.form(limbs, N, "nothing at all.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a stare.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a longer treaty.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a longer beard.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Cercopithecus",
    "premise": "A monkey with an orange crescent on its brow and a long white beard, sitting so still that it might be a painting of an ambassador. It is hoping that you think so.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 6.0,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Cercopithecus neglectus (De Brazza's monkey)", "kept": ["a diadem over the brow", "a long pointed white beard", "it freezes for hours"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 44.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.8, "feel": "Stops completely. Then leaps."},
}
