"""The Loddigesia: two flags and a very small heart.

THE REAL ANIMAL (Loddigesia mirabilis): the marvellous spatuletail, a hummingbird that lives in one valley in Peru and nowhere
else. The male has four tail feathers, and two of them are bare wires three times as long as he is, crossed, each with a violet
disc at its end. He can steer each one by itself. To court he hovers in front of her for a few seconds with both discs thrown
forward past his own face, which is all the time he can afford: it is the hardest work any bird does.

THE HYPERSEA'S: N = 2, one male from in front, hovering: wings blurred out to both sides, a needle of a bill, a bright gorget
under it, and the two wires sweeping out and down to their discs.

PRISMS: 3 on each wing (6) + 2 on each disc (4) + 1 down each side (2) + 1 sting = 13.
MOTION (science): the discs swing, one after the other.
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


WIRE = {"dir": [0, 1, 0], "amp": 5.0, "waves": 0.35, "pow": 1.7}
WHIR = {"dir": [0, 1, 0], "amp": 5.0, "waves": 0.2, "pow": 1.3}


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
    head = shape(f"Pad{k}", core, [P(0.4, 1.4), P(5.0, 1.2), P(9.0, -2.0), P(10.0, -8.0), P(7.6, -13.0), P(3.6, -12.0), P(2.6, -6.0), P(0.4, -4.0)], (2.0, 1.7), 2.0)
    limbs.append(head)
    limbs.append(ring(f"Lamp{k}", head, 6.2, -5.6, 1.6, a, (1.7, 1.7), step=1.0))
    limbs.append(shape(f"Bill{k}", core, [P(0.4, -6.0), P(1.8, -7.0), P(1.6, -14.0), P(0.8, -26.0), P(0.4, -31.0)], (2.4, 1.8), 2.4))          # a needle
    limbs.append(shape(f"Gorget{k}", core, [P(3.0, -14.4), P(7.6, -15.4), P(10.0, -20.0), P(8.0, -26.6), P(3.0, -32.4), P(0.6, -33.6), P(2.6, -24.0)], (2.2, 1.8), 2.2))          # and under it a light
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -36.6)), P(5.0, -34.4), P(10.0, -29.0), P(12.4, -34.0), P(11.4, -42.0), P(6.0, -50.0), P(0.5, -53.0)], (2.0, 1.6), 2.6)
    limbs.append(side)
    wing = rib(f"Reach{k}", f"Side{k}", [near(side, P(11.0, -29.6)), P(18.0, -20.0), P(29.0, -11.0), P(42.0, -5.0), P(56.0, -3.0), P(66.0, -7.0)], (2.2, 1.4), 3.0, sway=WHIR)
    trail = rib(f"Vane{k}", f"Side{k}", [near(side, P(12.4, -35.0)), P(19.0, -29.0), P(29.0, -21.0), P(41.0, -14.6), P(54.0, -11.0), P(65.0, -9.0)], (1.6, 1.2), 2.8, sway=WHIR)
    limbs += [wing, trail]
    membranes.append(K.web(wing, trail, 3, every=2.8))
    wire = rib(f"Streamer{k}", "Core", [near(core, P(0.0, -51.0)), P(6.0, -55.0), P(16.0, -57.0), P(28.0, -55.0), P(37.0, -58.0), P(41.0, -66.0), P(41.0, -73.0)], (3.4, 2.8), 3.0, sway=WIRE)          # a bare wire
    limbs.append(wire)
    wire2 = rib(f"Barb{k}", "Core", [near(core, P(0.0, -53.0)), P(6.0, -57.0), P(16.0, -59.0), P(28.0, -57.2), P(35.4, -59.8), P(38.8, -67.0), P(39.0, -73.0)], (1.6, 1.3), 3.0, sway=WIRE)
    limbs.append(wire2)
    membranes.append(K.web(wire, wire2, 2, every=3.0))
    disc = shape(f"Disc{k}", wire, [near(wire, P(41.0, -73.0)), P(47.0, -74.0), P(51.6, -79.0), P(52.0, -86.0), P(48.0, -92.0), P(41.0, -94.0), P(34.0, -92.0), P(30.0, -86.0), P(30.4, -79.0), P(35.0, -74.0)], (2.2, 1.8), 2.8, sway=WIRE)
    limbs.append(disc)
    limbs.append(shape(f"Quill{k}", core, [P(0.6, -54.0), P(3.4, -53.4), P(5.4, -66.0), P(6.6, -80.0), P(2.6, -68.0)], (1.8, 1.3), 2.8))          # the other two
    prisms += K.plates(wing, (0.44, 0.62, 0.80), (0.6, 2.0, 4.0)) + K.plates(disc, (0.26, 0.72), (0.6, 2.0, 4.0)) + K.plates(side, (0.56,), (0.6, 2.0, 3.8))
membranes += [K.web("Side0", "Side1", 4, every=2.8)]
for k in range(N):
    for part in (f"Pad{k}", f"Bill{k}", f"Gorget{k}", f"Disc{k}", f"Quill{k}"):
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebSide0Side1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Bill{k}", "Disc{k}", "Streamer{k}"]
FORMS = {
    "Time": K.form(limbs, N, "one flag, then the other.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "the needle.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a whole flower.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "longer wires.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Loddigesia",
    "premise": "A tiny hovering bird trailing two long bare wires with a bright disc at the end of each. He can only keep this up for a few seconds. Watch closely.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 6.0,
    "sway_hz": 2.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Loddigesia mirabilis (marvellous spatuletail)", "kept": ["two bare wires with a disc at the end", "a needle of a bill", "it hovers"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 64.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 8.0, "speed_ease": 0.8, "feel": "Stands still in the air, then is somewhere else."},
}
