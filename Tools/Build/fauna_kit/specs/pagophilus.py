"""The Pagophilus: born on the ice, twelve days ago.

THE REAL ANIMAL (Pagophilus groenlandicus): the harp seal, whose name means ice lover. A pup is born white on the drifting
ice off Greenland and Newfoundland and drinks milk that is half fat. In twelve days it is three times as heavy. Then its
mother goes to sea, and it lies there for six weeks, getting thinner, until it is hungry enough to work out swimming.

THE HYPERSEA'S: N = 2, one pup from in front, lying on the ice with its chin up: two great dark eyes that are holes in a
white face, whisker pads, the heart on its brow, a body like a bell, a flipper out to each side.

PRISMS: 2 on each cheek (4) + 2 down each side (4) + 1 on each flipper (2) + 1 under the ice to each side (2) + 1 sting = 13.
MOTION (science): it breathes; it looks; it breathes.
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(8.0, 2.4), P(16.0, -1.0), P(22.0, -8.0), P(25.0, -17.0), P(24.0, -26.0), P(19.0, -34.0), P(10.0, -39.0), P(0.5, -40.0)], (2.0, 1.7), 2.8, sway=BOB)
    # the inner edge of the white: round the outside of the eye, then down beside the whisker pad
    mask = rib(f"Mask{k}", None, [P(0.4, -1.8), P(4.6, -7.4), P(8.0, -10.0), P(12.6, -10.4), P(16.0, -14.6), P(15.6, -19.6), P(12.0, -23.0), P(12.0, -29.0), P(8.0, -34.6), P(0.5, -36.0)], (1.6, 1.4), 2.4, sway=BOB)
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 3, every=2.8))
    limbs.append(rib(f"Blaze{k}", "Core", [near(core, P(0.0, -2.0)), P(5.0, -7.0), P(6.4, -12.0), P(6.0, -17.0), P(6.0, -22.0), P(0.5, -26.0)], (1.6, 1.4), 2.4))          # between the eyes
    limbs.append(ring(f"Lamp{k}", mask, 12.4, -13.6, 2.0, a, (1.5, 1.5)))          # the light in the eye
    limbs.append(ring(f"Whisk{k}", mask, 6.0, -27.6, 5.6, a, (1.7, 1.7)))          # a whisker pad
    limbs.append(shape(f"Muzzle{k}", core, [P(0.6, -19.0), P(4.4, -19.0), P(4.6, -22.0), P(0.6, -25.0)], (1.6, 1.4), 1.8))
    for j, (z0, z1) in enumerate(((-25.6, -21.0), (-28.0, -27.0), (-30.4, -33.6))):
        limbs.append(rib(f"Whisker{k}_{j}", f"Mask{k}", [near(mask, P(12.0, z0)), P(24.0, (z0 + z1) / 2), P(37.0, z1)], (1.1, 0.7), 3.0))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -30.0)), P(14.0, -30.0), P(27.0, -34.0), P(36.0, -44.0), P(41.0, -56.0), P(41.0, -66.0), P(33.0, -71.0), P(16.0, -72.0), P(0.5, -72.0)], (2.0, 1.6), 3.2)
    limbs.append(side)
    fin = shape(f"Reach{k}", side, [P(28.0, -56.0), P(37.0, -57.0), P(48.0, -62.0), P(58.0, -69.0), P(57.0, -73.0), P(46.0, -73.0), P(34.0, -71.0), P(27.0, -65.0)], (1.7, 1.3), 2.6)
    K.splay(fin, a, 6.0)
    limbs.append(fin)
    for j, (r, z) in enumerate(((58.0, -69.6), (57.6, -71.6), (55.0, -73.0))):
        limbs.append(rib(f"Claw{k}_{j}", f"Reach{k}", [near(fin, P(r, z)), P(r + 3.0, z - 0.6), P(r + 5.0, z - 2.4)], (1.4, 0.8), 1.8))
    top = rib(f"Floe{k}", "Core", [near(core, P(0.0, -74.0)), P(20.0, -74.6), P(42.0, -75.0), P(62.0, -75.6), P(76.0, -75.0)], (1.9, 1.6), 4.0)
    low = rib(f"FloeIn{k}", "Core", [near(core, P(0.0, -82.0)), P(12.0, -85.0), P(26.0, -81.6), P(40.0, -86.0), P(54.0, -81.0), P(65.0, -82.6), P(76.0, -75.0)], (1.8, 1.5), 4.0)
    limbs += [top, low]
    membranes.append(K.web(top, low, 3, every=3.6))
    prisms += K.plates(head, (0.40, 0.58), (0.6, 2.0, 4.2)) + K.plates(side, (0.42, 0.55), (0.6, 2.0, 4.2)) + K.plates(fin, (0.24,), (0.6, 2.0, 4.0)) + K.plates(low, (0.60,), (0.6, 2.0, 4.4))
membranes += [K.web("Side0", "Side1", 5, every=3.6), K.web("Blaze0", "Blaze1", 3, every=2.6)]
for k in range(N):
    for part in (f"Lamp{k}", f"Whisk{k}", f"Muzzle{k}", f"Reach{k}"):
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 0.9)
    K.round_out(membranes, [f"WebWhisk{k}Whisk{k}In"], 1.0)
    K.round_out(membranes, [f"WebLamp{k}Lamp{k}In"], 0)
K.round_out(membranes, ["WebSide0Side1"], 0.7)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Muzzle{k}", "Whisk{k}", "Blaze{k}"] + [f"Whisker{{k}}_{j}" for j in range(3)] + [f"Claw{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "twelve days.", grow=[("stream", "Side{k}", 0.40, (1.0, 0.0, 0.2), 18.0)]),
    "Charge": K.form(limbs, N, "very cold, and very bright.", grow=[("blade", "Pad{k}", 0.50, (1.0, 0.3, 0.5), 10.0)], thorns=["Floe{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "three times as heavy as last week.", grow=[("prop", "Side{k}", 0.50, (1.0, 0.0, 0.1), 7.0)]),
    "Space": K.form(limbs, N, "ice, as far as there is.", grow=[("thread", "Floe{k}", 0.92, (1.0, 0.0, 0.3), 26.0)]),
}


SPEC = {
    "species": "Pagophilus",
    "premise": "A white pup lying on the ice with its chin up and two very large dark eyes. It has not worked out swimming yet. It is for being looked at, and looking back.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pagophilus groenlandicus (harp seal pup)", "kept": ["two great dark eyes in a white face", "a body like a bell", "a flipper out to each side"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Manta"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Not very good at this yet."},
}
