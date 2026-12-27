"""The Turdus: two robins, one worm.

THE REAL ANIMAL (Turdus migratorius): the American robin. It runs, stops, turns its head to look at the ground with one
eye, and strikes. The worm holds on with bristles along its whole length, so the bird leans back on its heels and pulls
slowly, because a worm pulled fast is half a worm.

THE HYPERSEA'S: N = 2, a round-breasted bird to each side, side on, heels dug in and leaning away, and between their two
bills one long ringed worm, pulled tight, with the heart in the middle of it.

PRISMS: 5 along each back (10) + 1 on each breast (2) + 1 sting = 13.
MOTION (science): a slow pull; the worm gives a little; a slow pull.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 74.0
TUG = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.8, "pow": 1.0}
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
    top = rib(f"Worm{k}", None, [P(0.3, 1.9), P(6.0, 3.0), P(12.0, 2.6), P(18.0, 1.4), P(24.0, 0.8)], (1.5, 1.3), 2.0, sway=TUG)
    low = rib(f"WormIn{k}", None, [P(0.3, -1.9), P(6.0, -2.8), P(12.0, -3.4), P(18.0, -4.4), P(24.0, -2.0)], (1.5, 1.3), 2.0, sway=TUG)
    limbs += [top, low]
    membranes.append(K.web(top, low, 2, every=2.0))
    for j, share in enumerate((0.2, 0.36, 0.52, 0.68, 0.84)):          # its rings
        one = rib(f"Ring{k}_{j}", f"Worm{k}", [K.along(top, share)[0], K.along(low, share)[0]], (1.2, 1.2), 2.0)
        two = rib(f"RingIn{k}_{j}", f"Worm{k}", [K.along(top, share + 0.07)[0], K.along(low, share + 0.07)[0]], (1.2, 1.2), 2.0)
        limbs += [one, two]
        membranes.append(K.web(one, two, 2, every=2.6))
    limbs.append(rib(f"Curl{k}", f"Worm{k}", [P(24.0, 0.8), P(27.6, -5.0), P(24.6, -11.0), P(26.6, -17.0), P(23.0, -22.0), P(22.6, -16.0), P(20.6, -11.0), P(23.0, -5.0), P(22.6, 0.2)], (1.3, 1.1), 2.4, sway=TUG))          # the end it has already won
    back = rib(f"Upper{k}", f"Worm{k}", [P(24.0, 0.8), P(29.0, 3.4), P(33.0, 9.4), P(39.6, 11.6), P(46.0, 8.4), P(50.0, 1.0), P(56.0, -9.0), P(62.0, -22.0), P(66.0, -35.0), P(74.0, -56.0), P(80.0, -72.0)], (1.9, 1.5), 3.0)
    belly = rib(f"Lower{k}", f"WormIn{k}", [P(24.0, -2.0), P(29.6, -1.4), P(33.0, -3.4), P(33.0, -10.0), P(29.4, -20.0), P(30.6, -32.0), P(38.0, -42.0), P(49.0, -46.0), P(58.0, -46.0), P(66.0, -58.0), P(74.0, -75.0)], (1.8, 1.4), 3.0)
    limbs += [back, belly]
    membranes.append(K.web(back, belly, 3, every=3.4))
    limbs.append(rib(f"Fan{k}", f"Upper{k}", [P(80.0, -72.0), P(78.0, -76.0), P(74.0, -75.0)], (1.3, 1.3), 2.6))
    ring = [P(36.6 + 1.6 * math.cos(t * math.pi / 3), 5.0 + 1.6 * math.sin(t * math.pi / 3)) for t in range(7)]
    limbs.append(rib(f"Lamp{k}", f"Upper{k}", [near(back, ring[1])] + ring[1:] + ring[1:2], (1.0, 1.0), 1.4))
    limbs.append(shape(f"Tongs{k}", back, [P(31.6, 6.0), P(26.0, 5.4), P(18.0, 1.6), P(25.0, 1.6), P(31.0, 0.6)], (1.4, 1.2), 2.2))          # the bill, shut on it from above and below
    limbs.append(shape(f"TongsLow{k}", belly, [P(32.4, -2.6), P(26.0, -5.4), P(19.0, -5.2), P(25.0, -2.6), P(30.0, -1.4)], (1.4, 1.2), 2.2))
    limbs.append(shape(f"Sail{k}", back, [P(50.0, 0.4), P(44.0, -8.0), P(42.6, -20.0), P(49.0, -32.0), P(60.0, -43.0), P(68.0, -51.0), P(64.0, -34.0), P(58.0, -16.0)], (1.5, 1.2), 3.0))          # the folded wing
    limbs.append(shape(f"Bib{k}", belly, [P(33.0, -7.0), P(29.4, -20.0), P(31.0, -32.0), P(38.0, -40.0), P(38.4, -24.0), P(37.0, -12.0)], (1.3, 1.2), 2.8))          # the red breast
    for j, (r, r1) in enumerate(((41.0, 30.0), (48.0, 38.0))):          # heels dug in
        limbs.append(shape(f"Stride{k}_{j}", belly, [P(r, -43.0), P(r - 5.0, -56.0), P(r1, -68.0), P(r1 - 11.0, -72.0), P(r1 - 3.0, -71.0), P(r1 - 5.0, -76.0), P(r1 + 2.0, -71.6), P(r1 + 10.0, -73.4), P(r1 + 3.4, -68.4), P(r - 2.0, -56.0), P(r + 3.6, -44.0)], (1.3, 1.2), 2.6))
        K.splay(limbs[-1], a, 6.0 - 12.0 * j)
    prisms += K.plates(back, (0.38, 0.49, 0.60, 0.72, 0.85), (0.6, 2.0, 4.4)) + K.plates(belly, (0.36,), (0.6, 2.0, 4.4))
for k in range(N):
    for part in (f"Tongs{k}", f"TongsLow{k}", f"Sail{k}", f"Bib{k}", f"Curl{k}", f"Stride{k}_0", f"Stride{k}_1"):
        K.fill(part, limbs, membranes, prisms)
for k in range(N):          # a body, not a sheet of paper
    K.round_out(membranes, [f"WebUpper{k}Lower{k}", f"WebWorm{k}WormIn{k}"], 0.7)
    K.round_out(membranes, [f"WebSail{k}Sail{k}In"], 1.6)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Curl{k}", "Fan{k}"] + [f"{w}{{k}}_{j}" for w in ("Ring", "RingIn") for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "slowly, or it breaks.", grow=[("stream", "Upper{k}", 0.92, (0.8, 0.0, -0.6), 20.0)]),
    "Charge": K.form(limbs, N, "run, stop, strike.", grow=[("blade", "Upper{k}", 0.40, (0.4, 0.3, 1.0), 12.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "fourteen feet of worm a day.", grow=[("prop", "Lower{k}", 0.50, (-0.6, 0.0, -1.0), 7.0)]),
    "Space": K.form(limbs, N, "the first song of the morning.", grow=[("thread", "Upper{k}", 0.30, (0.5, 0.0, 1.0), 26.0)]),
}


SPEC = {
    "species": "Turdus",
    "premise": "Two round birds leaning back on their heels, with one worm between them. Neither is going to let go. It is for not letting go.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Turdus migratorius (American robin)", "kept": ["the worm, pulled tight", "heels dug in and leaning back", "a round breast"],
              "changed": ["a pair at the two ends of one worm, the heart in the middle"], "vessel": "Rhino"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 26.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 1.1, "feel": "Run, stop, run. Something always pulls back a little."},
}
