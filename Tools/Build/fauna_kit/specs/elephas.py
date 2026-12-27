"""The Elephas: two elephants, how do you do.

THE REAL ANIMAL (Elephas maximus): the Asian elephant, small-eared, two domes to the brow. When one is frightened, another
walks up, puts the tip of its trunk to her mouth, and makes a small chirp. Then they stand with their trunks wound
together. It has been measured: it works.

THE HYPERSEA'S: N = 2, an elephant to each side, side on, brow to brow, and the two trunks coming up between them to meet
at the heart.

PRISMS: 2 on each rump (4) + 3 along each belly (6) + 1 on each foreleg (2) + 1 sting = 13.
MOTION (science): the trunks turn a little; an ear flaps; then the other's.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 84.0
HOLD = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.6, "pow": 1.0}
FLAP = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.2, "pow": 1.4}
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
    back = rib(f"Upper{k}", None, [P(0.5, 1.8), P(4.4, -2.0), P(6.0, -12.0), P(9.4, -18.0), P(14.0, -13.0), P(17.0, -3.0), P(22.0, 4.4), P(29.0, 5.4), P(35.0, 1.0), P(42.0, 3.0), P(55.0, 7.0), P(68.0, 3.0), P(78.0, -7.0), P(83.0, -20.0), P(82.0, -36.0)], (2.0, 1.6), 3.8)
    belly = rib(f"Lower{k}", None, [P(0.3, -1.8), P(0.5, -14.0), P(3.0, -24.0), P(9.4, -29.0), P(16.0, -25.0), P(21.0, -21.0), P(27.0, -24.0), P(35.0, -29.0), P(45.0, -35.0), P(58.0, -37.0), P(70.0, -36.0), P(82.0, -36.0)], (1.9, 1.5), 3.8)
    limbs += [back, belly]
    membranes.append(K.web(back, belly, 3, every=2.8))
    for j, (one, two) in enumerate((((5.6, -8.0), (0.5, -9.0)), ((6.4, -13.0), (0.8, -15.0)), ((8.0, -17.0), (3.0, -23.0)), ((11.0, -17.0), (10.0, -28.6)), ((14.6, -11.0), (17.0, -24.0)))):          # the rings of the trunk
        limbs.append(rib(f"Ring{k}_{j}", f"Upper{k}", [near(back, P(*one)), near(belly, P(*two))], (1.3, 1.2), 3.0))
    limbs.append(ring(f"Lamp{k}", back, 22.6, -6.4, 1.7, a, (1.3, 1.3)))
    limbs.append(shape(f"Flap{k}", back, [P(29.0, 0.6), P(36.0, 1.6), P(43.0, -4.0), P(43.4, -13.0), P(38.0, -24.0), P(33.0, -19.0), P(29.0, -10.0)], (1.6, 1.3), 2.8, sway=FLAP))          # a small ear
    K.splay(limbs[-1], a, 7.0)
    limbs.append(shape(f"Tooth{k}", belly, [P(23.6, -20.0), P(17.0, -30.0), P(8.0, -35.6), P(2.6, -34.0), P(10.0, -32.0), P(17.0, -25.6), P(20.0, -21.0)], (1.5, 1.0), 2.8))
    for j, (r, z, bend, out) in enumerate(((34.0, -21.0, -2.0, 6.0), (41.0, -25.0, 1.0, -6.0), (61.0, -25.0, -3.0, -6.0), (69.0, -18.0, 1.0, 6.0))):          # a fore pair, a hind pair, daylight between
        limbs.append(shape(f"Stride{k}_{j}", belly, [P(r, z), P(r - 1.4, -40.0), P(r + bend, -56.0), P(r + bend - 1.4, -71.0), P(r + bend + 4.0, -73.0), P(r + bend + 9.6, -71.0), P(r + bend + 9.0, -56.0), P(r + 11.4, -40.0), P(r + 12.0, z - 2.0)], (1.6, 1.4), 3.6))
        K.splay(limbs[-1], a, out)
    limbs.append(rib(f"Whisk{k}", f"Upper{k}", [near(back, P(82.0, -14.0)), P(88.0, -22.0), P(89.0, -36.0), P(87.0, -48.0)], (1.5, 0.9), 3.6))
    prisms += K.plates(back, (0.82, 0.90), (0.6, 2.0, 4.4)) + K.plates(belly, (0.58, 0.70, 0.82), (0.6, 2.0, 4.4)) + K.plates(K.find(limbs, f"Stride{k}_0"), (0.70,), (0.6, 2.0, 4.4))
for k in range(N):
    for part in [f"Lamp{k}", f"Flap{k}", f"Tooth{k}"] + [f"Stride{k}_{j}" for j in range(4)]:
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebUpper{k}Lower{k}"], 0.8)
    K.round_out(membranes, [f"WebLamp{k}Lamp{k}In", f"WebFlap{k}Flap{k}In"], 0)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Tooth{k}", "Whisk{k}"] + [f"Ring{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "a long walk, one behind the other.", grow=[("stream", "Whisk{k}", 0.90, (0.6, 0.0, -0.8), 20.0)]),
    "Charge": K.form(limbs, N, "ears out, trunk down.", grow=[("blade", "Upper{k}", 0.46, (0.3, 0.3, 1.0), 13.0)], thorns=["Lower{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "four tons, very gently.", grow=[("prop", "Stride{k}_3", 0.45, (0.4, 0.0, -1.0), 7.0)]),
    "Space": K.form(limbs, N, "a sound too low to hear, six miles off.", grow=[("thread", "Upper{k}", 0.72, (0.7, 0.0, 1.0), 28.0)]),
}


SPEC = {
    "species": "Elephas",
    "premise": "Two elephants brow to brow, their trunks wound together. One of them was frightened, a minute ago. It is for being told it is all right.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Elephas maximus (Asian elephant)", "kept": ["two trunks wound together", "a small ear and a domed brow", "four columns"],
              "changed": ["a pair whose trunks meet at the heart"], "vessel": "Rhino"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 3.6, "speed_ease": 1.6, "feel": "Slow to start, and then nothing stops it."},
}
