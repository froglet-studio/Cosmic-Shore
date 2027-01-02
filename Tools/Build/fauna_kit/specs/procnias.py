"""The Procnias: heard a kilometre off.

THE REAL ANIMAL (Procnias tricarunculatus): the three-wattled bellbird of the cloud forests of Costa Rica. The male is chestnut
with a white hood, and from the base of his bill hang three black worms of skin as long as a finger, one on each side and one in
the middle. He opens a mouth as wide as his head and lets out one of the loudest notes of any bird. He then shuts it and waits.

THE HYPERSEA'S: N = 2, one male from in front, in mid note: the head thrown open into one great round gape, three long wattles
hanging from the top of it, one over the middle, wings folded, and his bough.

PRISMS: 1 on each side of the gape (2) + 3 on each wing (6) + 1 on each side of the bough (2) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): bonk.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 88.0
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


WORM = {"dir": [0, 1, 0], "amp": 3.6, "waves": 0.5, "pow": 1.6}


def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

ZA = -36.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(7.0, 1.0), P(13.0, -3.0), P(16.6, -10.0), P(17.0, -18.0), P(13.6, -27.0), P(7.0, -32.6), P(0.5, -34.0)], (2.0, 1.7), 2.6, sway=BOB)
    gape = rib(f"Mask{k}", None, [P(0.4, -5.4), P(6.0, -7.4), P(10.6, -12.0), P(12.4, -18.0), P(10.6, -25.0), P(6.0, -29.4), P(0.5, -30.6)], (2.2, 1.8), 2.4, sway=BOB)          # as wide as his head
    limbs += [head]
    gape["path"][0] = near(core, P(0.0, -5.4)); gape["parent"] = "Core"
    limbs += [gape]
    membranes.append(K.web(head, gape, 3, every=2.6))
    limbs.append(ring(f"Lamp{k}", head, 11.0, -7.4, 1.3, a, (1.7, 1.7), step=1.0))
    worm = shape(f"Wattle{k}", gape, [near(gape, P(9.4, -10.6)), P(16.0, -9.0), P(23.0, -12.6), P(26.0, -22.0), P(26.6, -36.0), P(25.0, -51.0), P(23.0, -36.0), P(22.0, -23.0), P(18.0, -15.0), near(gape, P(11.0, -13.0))], (2.4, 1.8), 2.4, sway=WORM)
    limbs.append(worm)
    K.splay(worm, a, 5.0)
    mid = shape(f"Drop{k}", core, [P(0.4, -6.4), P(2.0, -7.0), P(2.4, -14.0), P(2.2, -20.0), P(0.4, -25.4)], (3.0, 2.2), 2.4, sway=WORM)          # the third
    limbs.append(mid)
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, ZA)), P(8.0, ZA - 0.4), P(14.0, ZA - 5.0), P(17.6, ZA - 15.0), P(16.0, ZA - 26.0), P(9.0, ZA - 33.0), P(0.5, ZA - 34.0)], (2.0, 1.6), 3.0)
    limbs.append(side)
    wing = shape(f"Vane{k}", side, [near(side, P(13.0, ZA - 4.0)), P(20.0, ZA - 4.0), P(25.0, ZA - 13.0), P(25.6, ZA - 24.0), P(21.0, ZA - 38.0), P(16.6, ZA - 46.0), P(17.6, ZA - 34.0), P(19.4, ZA - 23.0), near(side, P(17.4, ZA - 13.0))], (1.8, 1.4), 3.0)
    limbs.append(wing)
    K.splay(wing, a, -5.0)
    bough = shape(f"Bough{k}", core, [P(0.5, -72.0), P(18.0, -71.0), P(34.0, -69.0), P(44.0, -65.0), P(40.0, -73.0), P(24.0, -78.0), P(0.5, -79.0)], (2.0, 1.6), 3.8)
    limbs.append(bough)
    train = shape(f"Train{k}", core, [P(0.5, -80.6), P(5.6, -80.6), P(8.0, -90.0), P(8.6, -99.0), P(0.5, -100.0)], (1.8, 1.4), 3.0)
    limbs.append(train)
    prisms += K.plates(head, (0.50,), (0.6, 2.0, 3.8)) + K.plates(wing, (0.18, 0.30, 0.42), (0.6, 2.0, 4.0)) + K.plates(bough, (0.40,), (0.6, 2.0, 4.0)) + K.plates(train, (0.36,), (0.6, 2.0, 3.8))
membranes += [K.web("Side0", "Side1", 4, every=3.2)]
for k in range(N):
    for part in (f"Wattle{k}", f"Drop{k}", f"Vane{k}", f"Bough{k}", f"Train{k}"):
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebSide0Side1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Wattle{k}", "Drop{k}"]
FORMS = {
    "Time": K.form(limbs, N, "bonk.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "bonk, closer.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a deeper note.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the next valley.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Procnias",
    "premise": "A bird with its mouth wide open and three long worms of skin hanging from the top of it. The noise is one note. You will hear it from the next valley.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 6.0,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Procnias tricarunculatus (three-wattled bellbird)", "kept": ["three long hanging wattles", "a gape as wide as its head", "a very loud note"],
              "changed": ["the heart on his brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 48.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 5.4, "speed_ease": 1.6, "feel": "Sits. Shouts. Sits."},
}
