"""The Ptilonorhynchus: anything blue.

THE REAL ANIMAL (Ptilonorhynchus violaceus): the satin bowerbird of eastern Australia. The male builds two walls of sticks with
an avenue between, paints them with chewed berries, and lays out in front of the door every blue thing he can find: feathers,
flowers, bottle tops, pegs. It is not a nest. Nobody lives in it. He stands there and hopes.

THE HYPERSEA'S: N = 2, one bowerbird from in front, standing in the avenue between two walls of leaning sticks, with
his collection on the floor before him.

PRISMS: 1 on each cheek (2) + 4 on each wall (8) + 1 on each wing (2) + 1 sting = 13.
MOTION (science): he straightens one stick. Then he straightens it back.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 70.0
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


WAFT = {"dir": [0, 1, 0], "amp": 1.6, "waves": 0.4, "pow": 1.6}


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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(5.0, 1.6), P(9.6, -2.4), P(11.4, -8.0), P(10.4, -14.0), P(12.6, -21.0), P(15.0, -31.0), P(14.0, -42.0), P(8.0, -49.0), P(0.5, -51.0)], (2.0, 1.7), 3.6, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -1.8), P(0.5, -5.0), P(0.6, -7.6), P(3.6, -8.4), P(4.4, -12.0), P(2.4, -17.0), P(0.5, -18.0)], (1.6, 1.3), 1.8, sway=BOB)          # the dark round the beak
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 4, every=2.6))
    limbs.append(ring(f"Lamp{k}", head, 6.4, -5.0, 1.8, a, (1.6, 1.6)))
    limbs.append(shape(f"Beak{k}", core, [P(0.5, -9.2), P(2.6, -10.0), P(2.0, -13.4), P(0.5, -16.0)], (2.0, 1.5), 1.2))
    wing = shape(f"Vane{k}", head, [P(11.0, -20.0), P(16.6, -24.0), P(19.0, -34.0), P(17.0, -46.0), P(12.0, -52.0), P(12.6, -40.0)], (1.6, 1.3), 2.6)
    limbs.append(wing)
    leg = rib(f"Stride{k}", f"Pad{k}", [near(head, P(6.0, -50.0)), P(5.6, -57.0), P(5.0, -64.0), P(9.0, -65.6)], (2.0, 1.6), 2.6)
    limbs.append(leg)
    floor = rib(f"Floor{k}", "Core", [near(core, P(0.0, -66.0)), P(12.0, -67.4), P(26.0, -67.4), P(42.0, -66.0), P(54.0, -67.0)], (1.8, 1.4), 6.0)
    limbs.append(floor)
    for j, (r, top, bend) in enumerate(((22.0, 9.0, 13.0), (27.0, 15.0, 17.0), (32.0, 8.0, 12.0), (37.0, 15.0, 15.0), (42.0, 6.0, 8.0))):          # sticks, bent in over the avenue
        limbs.append(shape(f"Stick{k}_{j}", floor, [P(r - 0.8, -66.6), P(r - 0.2, -36.0), P(r - bend * 0.35, -10.0), P(r - bend, top), P(r - bend * 0.35 + 1.8, -9.4), P(r + 1.8, -36.0), P(r + 0.8, -66.6)], (1.6, 1.1), 17.0, sway=WAFT))
    line = rib(f"Line{k}", f"Floor{k}", [near(floor, P(6.0, -67.0)), P(7.0, -75.0), P(17.0, -73.0), P(26.0, -76.0), P(30.0, -75.0)], (0.8, 0.7), 7.0)
    limbs.append(line)
    for j, (r, z, w) in enumerate(((7.0, -75.0, 3.4), (17.0, -73.6, 2.8), (26.0, -76.0, 3.4))):          # the collection
        ball = [K.polar(r + w * math.cos(q * math.pi / 3 + 0.5), a, z + w * math.sin(q * math.pi / 3 + 0.5)) for q in range(6)]
        c = near(line, P(r, z))
        limbs.append(rib(f"Prize{k}_{j}", f"Line{k}", [c] + ball + [ball[0], c], (1.6, 1.3), 2.8))
    prisms += K.plates(head, (0.62,), (0.6, 2.0, 4.0)) + K.plates(wing, (0.34,), (0.6, 2.0, 4.0))
    for j, v in ((0, 0.18), (1, 0.30), (3, 0.24), (4, 0.16)):
        prisms += K.plates(K.find(limbs, f"Stick{k}_{j}"), (v,), (0.6, 2.0, 4.4))
for k in range(N):
    for part in [f"Beak{k}", f"Vane{k}"] + [f"Stick{k}_{j}" for j in range(5)] + [f"Prize{k}_{j}" for j in range(3)]:
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Beak{k}"] + [f"Prize{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "one stick, straightened.", grow=[("stream", "Vane{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "the beak.", grow=[("blade", "Vane{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "more blue things.", grow=[("prop", "Vane{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a longer avenue.", grow=[("thread", "Vane{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Ptilonorhynchus",
    "premise": "A bird standing between two walls of sticks with its collection laid out at the door. Nobody lives there. It is for show, and so is he.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 17.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ptilonorhynchus violaceus (satin bowerbird)", "kept": ["two walls of leaning sticks", "a collection laid out at the door", "he stands in the avenue between"],
              "changed": ["the heart on his brow", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 4.4, "speed_ease": 2.2, "feel": "Fussy, proud, and never quite finished."},
}
