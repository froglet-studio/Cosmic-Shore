"""The Polishhen: is somebody there?

THE REAL ANIMAL (Gallus gallus domesticus): the Polish, a fancy chicken painted by the Dutch masters. A knob on top of its skull
carries a globe of feathers so large that the bird cannot see past it, and so it is startled, gently, by everything. People who
keep them talk before they walk up. Its brain sits partly up inside the knob, and it lays well enough.

THE HYPERSEA'S: N = 2, one hen from in front: a great shaggy pompom with a short beak and two round wattles just showing below
it, a plump breast, wings folded and two big feet.

PRISMS: 4 round each side of the pompom (8) + 1 on each wing (2) + 1 on each foot (2) + 1 sting = 13.
MOTION (science): it looks round quickly. The pompom looks round afterwards.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 78.0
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


MOP = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.4, "pow": 1.5}


def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

ZA = -38.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    mop = rib(f"Pad{k}", None, [P(0.3, 1.8), P(4.0, 9.0), P(8.0, 5.0), P(15.0, 11.0), P(16.6, 4.0), P(26.0, 6.0), P(24.0, -2.0), P(33.0, -5.0), P(27.0, -10.0), P(33.0, -18.0), P(25.0, -18.6), P(27.0, -28.0), P(19.0, -24.0), P(16.0, -31.0), P(11.0, -25.0)], (2.0, 1.6), 2.6, sway=MOP)          # a globe of feathers
    brow = rib(f"Mask{k}", None, [P(0.4, -2.0), P(0.6, -8.0), P(0.6, -14.0), P(3.0, -13.6), P(6.0, -15.0), P(8.6, -18.0), P(10.0, -23.0)], (1.7, 1.4), 2.6, sway=MOP)
    limbs += [mop, brow]
    membranes.append(K.web(mop, brow, 4, every=2.6))
    for j, (r, z, u, v) in enumerate(((0.6, -6.0, 11.0, 6.0), (0.6, -9.0, 21.0, 1.0), (0.6, -12.0, 27.0, -9.0), (4.6, -14.0, 23.0, -20.0))):
        limbs.append(rib(f"Hair{k}_{j}", f"Mask{k}", [near(brow, P(r, z)), P((r + u) / 2, (z + v) / 2 + 2.0), P(u, v)], (3.0, 1.8), 3.2, sway=MOP))
    limbs.append(shape(f"Bill{k}", core, [P(0.4, -16.0), P(3.4, -17.4), P(3.0, -20.6), P(0.4, -26.0)], (2.4, 2.0), 1.7))
    limbs.append(shape(f"Wattle{k}", core, [near(core, P(0.0, -23.0)), P(2.6, -22.6), P(6.0, -25.0), P(7.0, -30.0), P(4.4, -34.0), P(1.6, -31.0), P(1.6, -26.6)], (2.0, 1.7), 1.8))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, ZA)), P(8.0, ZA - 0.4), P(14.0, ZA - 5.0), P(17.6, ZA - 15.0), P(16.0, ZA - 26.0), P(9.0, ZA - 33.0), P(0.5, ZA - 34.0)], (2.0, 1.6), 3.0)
    limbs.append(side)
    wing = shape(f"Vane{k}", side, [near(side, P(13.0, ZA - 4.0)), P(20.0, ZA - 4.0), P(25.0, ZA - 13.0), P(25.6, ZA - 24.0), P(21.0, ZA - 38.0), P(16.6, ZA - 46.0), P(17.6, ZA - 34.0), P(19.4, ZA - 23.0), near(side, P(17.4, ZA - 13.0))], (1.8, 1.4), 3.0)
    limbs.append(wing)
    K.splay(wing, a, -5.0)
    foot = shape(f"Stride{k}", side, [near(side, P(5.0, ZA - 33.6)), P(8.6, ZA - 33.0), P(8.6, ZA - 41.0), P(14.6, ZA - 47.0), P(9.6, ZA - 46.0), P(7.4, ZA - 49.0), P(5.0, ZA - 46.0), P(1.6, ZA - 47.4), P(5.4, ZA - 41.0)], (1.7, 1.4), 2.2)
    limbs.append(foot)
    prisms += K.plates(mop, (0.60, 0.70, 0.80, 0.90), (0.6, 2.0, 4.0)) + K.plates(wing, (0.24,), (0.6, 2.0, 4.0)) + K.plates(foot, (0.42,), (0.5, 1.6, 3.0))
membranes += [K.web("Side0", "Side1", 4, every=3.2)]
for k in range(N):
    for part in (f"Bill{k}", f"Wattle{k}", f"Vane{k}", f"Stride{k}"):
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebSide0Side1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Bill{k}", "Wattle{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the pompom looks round afterwards.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a startled peck.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a larger pompom.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "all of it on end.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Polishhen",
    "premise": "A plump hen under a shaggy pompom so big that she cannot see past it. Everything is a surprise. Say hello before you come closer.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Gallus gallus domesticus (Polish chicken)", "kept": ["a globe of feathers on the head", "round wattles", "easily startled"],
              "changed": ["the heart in the pompom", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 36.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.4, "feel": "Quick small rushes, mostly by accident."},
}
