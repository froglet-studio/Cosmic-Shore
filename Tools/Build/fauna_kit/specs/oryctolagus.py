"""The Oryctolagus: two rabbits, one flower.

THE REAL ANIMAL (Oryctolagus cuniculus): the rabbit. Its eyes are set so far to the sides that it sees behind itself and
over its own head, and the one place it cannot see is the end of its nose. It finds the flower with its lip. Its teeth
never stop growing, so it never stops eating, and it thumps the ground with a hind foot to say so if anything is wrong.

THE HYPERSEA'S: N = 2, a rabbit to each side, side on, nose to nose over the heart, which is the middle of a daisy: long
ears up, a round back, a big haunch, a long flat hind foot and a puff of a tail.

PRISMS: 4 along each back (8) + 1 on each haunch (2) + 1 sting = 11.
MOTION (science): two noses, very fast; an ear turns.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 84.0
EAR = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.2, "pow": 1.4}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}

def shape(name, parent, points, girth=(1.4, 1.1), step=2.8, **own):
    """One closed outline, rooted on its parent where its first point falls. K.fill names it afterwards."""
    root = near(parent, points[0]) if parent else points[0]
    return rib(name, parent["name"] if parent else None, [root] + points[1:] + [root], girth, step, **own)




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
    top = rib(f"Upper{k}", None, [P(0.3, -1.8), P(6.0, -7.4), P(9.6, -7.0), P(13.0, -1.6), P(19.0, 2.0), P(26.0, 3.4), P(32.0, -1.0), P(35.0, -9.0), P(43.0, -14.0), P(56.0, -22.0), P(66.0, -36.0), P(70.0, -52.0), P(67.0, -67.0), P(60.0, -76.0)], (1.9, 1.5), 3.0)
    low = rib(f"Lower{k}", f"Upper{k}", [near(top, P(6.0, -7.4)), P(9.0, -13.4), P(14.6, -18.4), P(22.0, -21.0), P(24.0, -28.0), P(22.6, -40.0), P(23.6, -52.0), P(29.0, -64.0), P(37.0, -72.0), P(48.0, -76.0), P(60.0, -76.0)], (1.7, 1.4), 3.0)
    limbs += [top, low]
    membranes.append(K.web(top, low, 3, every=2.6))
    for j, pts in enumerate((((22.6, 2.8), (21.6, 11.0), (25.0, 19.4), (30.0, 20.4), (32.0, 12.0), (29.0, 2.4)), ((28.4, 2.6), (33.0, 11.0), (42.0, 19.0), (49.0, 20.0), (46.0, 11.0), (33.6, -3.0)))):
        limbs.append(shape(f"Leaf{k}_{j}", top, [P(*q) for q in pts], (1.6, 1.3), 2.8, sway=dict(EAR, phase=1.7 * j)))
        K.splay(limbs[-1], a, 6.0 - 12.0 * j)
    ring = [P(20.4 + 1.9 * math.cos(t * math.pi / 3), -4.4 + 1.9 * math.sin(t * math.pi / 3)) for t in range(7)]
    limbs.append(rib(f"Lamp{k}", f"Upper{k}", [near(top, ring[1])] + ring[1:] + ring[1:2], (1.2, 1.2), 1.6))
    limbs.append(shape(f"Haunch{k}", low, [P(58.0, -75.0), P(66.0, -64.0), P(65.0, -50.0), P(57.0, -42.0), P(47.0, -45.0), P(41.0, -55.0), P(42.0, -67.0), P(49.0, -75.0)], (1.5, 1.3), 3.0))
    limbs.append(shape(f"Stride{k}_0", low, [P(60.0, -75.0), P(46.0, -77.0), P(33.0, -78.0), P(30.0, -82.0), P(44.0, -83.6), P(60.0, -83.0), P(66.0, -77.0)], (1.5, 1.3), 3.0))
    limbs.append(shape(f"Stride{k}_1", low, [P(24.6, -55.0), P(23.0, -68.0), P(20.0, -79.0), P(15.0, -83.0), P(27.0, -83.6), P(29.0, -74.0), P(33.0, -67.0)], (1.4, 1.2), 2.8))
    puff = [P(75.0 + (6.6 if t % 2 else 5.0) * math.cos(t * math.pi / 5 + 2.6), -65.0 + (6.6 if t % 2 else 5.0) * math.sin(t * math.pi / 5 + 2.6)) for t in range(10)]
    limbs.append(shape(f"Puff{k}", top, puff, (1.4, 1.2), 2.4))
    for j, turn in enumerate((1.18, 0.30, -0.62)):          # the petals of the daisy
        c, s = math.cos(turn), math.sin(turn)
        Q = lambda x, y, c=c, s=s: P(x * c - y * s, x * s + y * c)
        limbs.append(rib(f"Petal{k}_{j}", None, [Q(1.8, 0.0), Q(5.0, 1.9), Q(9.4, 2.0), Q(11.0, 0.0), Q(9.4, -2.0), Q(5.0, -1.9), Q(1.8, 0.0)], (1.2, 1.0), 2.4))
    limbs.append(shape(f"Blade{k}", core, [P(0.4, -80.0), P(3.0, -66.0), P(9.0, -56.0), P(12.0, -54.0), P(11.0, -64.0), P(6.0, -76.0)], (1.4, 1.1), 2.8))          # a leaf at the foot of the stalk
    prisms += K.plates(top, (0.52, 0.64, 0.76, 0.87), (0.6, 2.0, 4.4)) + K.plates(K.find(limbs, f"Haunch{k}"), (0.45,), (0.6, 1.8, 3.8))
for k in range(N):
    for part in [f"Leaf{k}_0", f"Leaf{k}_1", f"Haunch{k}", f"Stride{k}_0", f"Stride{k}_1", f"Puff{k}", f"Blade{k}"] + [f"Petal{k}_{j}" for j in range(3)]:
        K.fill(part, limbs, membranes, prisms, every=3.0)
for k in range(N):          # a body, not a sheet of paper
    K.round_out(membranes, [f"WebUpper{k}Lower{k}", f"WebPuff{k}Puff{k}In"], 0.7)
    K.round_out(membranes, [f"WebHaunch{k}Haunch{k}In"], 1.5)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Puff{k}", "Blade{k}"] + [f"Petal{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "one ear is always awake.", grow=[("stream", "Upper{k}", 0.70, (1.0, 0.0, 0.0), 18.0)]),
    "Charge": K.form(limbs, N, "thump.", grow=[("blade", "Upper{k}", 0.55, (0.6, 0.3, 0.8), 11.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "never stops eating.", grow=[("prop", "Lower{k}", 0.40, (-0.6, 0.0, -0.6), 6.0)]),
    "Space": K.form(limbs, N, "a whole meadow, and every hole in it.", grow=[("thread", "Leaf{k}_1", 0.50, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Oryctolagus",
    "premise": "Two round listeners nose to nose over one daisy. Neither can see it. Both can hear you. It is for being quiet near.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 21.4,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Oryctolagus cuniculus (rabbit)", "kept": ["long ears up", "a big haunch and a long flat foot", "a puff of a tail"],
              "changed": ["the heart is the middle of the flower they share"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 34.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 5.4, "speed_ease": 0.8, "feel": "Still, still, still, gone."},
}
