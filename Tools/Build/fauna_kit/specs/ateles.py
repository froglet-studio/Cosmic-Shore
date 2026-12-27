"""The Ateles: five of everything.

THE REAL ANIMAL (Ateles): the spider monkey of the American tropics, a small body with very long arms, very long legs, almost
no thumbs, and a tail with a bare palm at the end of it that will take the whole weight. Hung up by the tail it has four
hands free, which is one more than it needs for a fruit.

THE HYPERSEA'S: N = 2, one spider monkey hanging head down from a bough by its tail alone, arms and legs flung out like the
legs of a spider, the heart on its brow.

PRISMS: 2 on each arm (4) + 2 on each leg (4) + 2 down each side (4) + 1 sting = 13.
MOTION (science): it swings, all of it, a little.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 112.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(5.0, 1.8), P(9.4, -0.6), P(12.0, -5.0), P(12.4, -11.0), P(10.0, -17.0), P(5.0, -20.6), P(0.5, -21.4)], (2.0, 1.7), 2.4, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -2.4), P(3.6, -3.8), P(7.4, -4.6), P(8.8, -9.0), P(7.0, -13.0), P(4.6, -17.0), P(0.5, -18.0)], (1.6, 1.4), 2.2, sway=BOB)
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 3, every=3.0))
    limbs.append(ring(f"Lamp{k}", mask, 4.6, -7.6, 2.1, a, (1.5, 1.5)))
    limbs.append(ring(f"Iris{k}", mask, 4.6, -7.6, 0.8, a, (1.2, 1.2), step=0.8))
    limbs.append(rib(f"Blaze{k}", "Core", [near(core, P(0.0, -10.0)), P(1.4, -11.0), P(2.6, -14.0), P(1.8, -16.4), P(0.5, -17.0)], (1.6, 1.3), 1.6))
    limbs.append(shape(f"Ear{k}", head, [P(11.4, -4.0), P(14.4, -3.0), P(15.8, -7.0), P(14.4, -10.6), P(12.2, -10.6)], (1.5, 1.3), 1.6))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -20.0)), P(8.0, -20.0), P(12.0, -24.0), P(12.6, -33.0), P(10.0, -42.0), P(10.6, -51.0), P(8.0, -58.0), P(0.5, -60.0)], (2.0, 1.6), 3.0)
    limbs.append(side)
    arm = shape(f"Reach{k}", side, [P(9.0, -21.0), P(20.0, -18.0), P(32.0, -20.0), P(42.0, -14.0), P(49.0, -2.0), P(54.0, 5.0), P(55.6, 3.0), P(52.6, -6.0), P(46.6, -18.0), P(34.0, -25.6), P(22.0, -24.0), P(12.0, -29.0)], (1.7, 1.3), 3.4)
    limbs.append(arm)
    K.splay(arm, a, 6.0)
    leg = shape(f"Stride{k}", side, [P(9.0, -48.0), P(20.0, -44.0), P(33.0, -40.0), P(43.0, -44.0), P(50.0, -56.0), P(54.0, -68.0), P(57.0, -76.0), P(54.0, -76.6), P(49.0, -69.0), P(45.0, -58.0), P(39.0, -49.0), P(32.0, -46.6), P(21.0, -51.0), P(9.0, -57.0)], (1.7, 1.3), 3.4)
    limbs.append(leg)
    K.splay(leg, a, -6.0)
    for j, (r, z) in enumerate(((51.0, 10.6), (55.0, 11.6), (59.0, 8.6))):          # no thumb
        limbs.append(shape(f"Digit{k}_{j}", arm, [P(52.6, 3.0), P(r - 0.7, z - 1.0), P(r + 0.2, z), P(r + 0.8, z - 1.4), P(54.6, 2.4)], (1.3, 1.0), 2.6))
        K.splay(limbs[-1], a, 6.0)
    for j, (r, z) in enumerate(((53.4, -84.0), (58.0, -84.6), (62.0, -81.0))):
        limbs.append(shape(f"Toe{k}_{j}", leg, [near(leg, P(56.0, -73.4)), P(r - 0.8, z + 1.0), P(r, z), P(r + 0.8, z + 1.2), near(leg, P(57.0, -76.0))], (1.3, 1.0), 2.6))
        K.splay(limbs[-1], a, -6.0)
    limbs.append(rib(f"Tail{k}", "Core", [near(core, P(0.0, -58.0)), P(2.8, -62.0), P(2.4, -74.0), P(2.2, -86.0), P(2.6, -96.0), P(3.6, -101.0), P(0.5, -103.0)], (1.8, 1.4), 2.8))          # the fifth hand

    limbs.append(rib(f"Bough{k}", "Core", [near(core, P(0.0, -99.0)), P(13.0, -99.4), P(26.0, -100.4), P(39.0, -100.2), P(50.0, -104.0)], (2.0, 1.4), 3.6))
    limbs.append(rib(f"Under{k}", "Core", [near(core, P(0.0, -107.0)), P(13.0, -107.0), P(26.0, -106.8), P(39.0, -102.6), P(50.0, -104.4)], (1.8, 1.3), 3.6))
    membranes.append(K.web(f"Bough{k}", f"Under{k}", 2, every=3.4))
    limbs.append(shape(f"Curl{k}", core, [P(0.5, -97.6), P(4.6, -97.0), P(6.4, -102.0), P(5.4, -108.6), P(0.5, -109.4)], (1.9, 1.5), 1.8))          # round the bough
    prisms += K.plates(arm, (0.14, 0.26), (0.6, 2.0, 4.0)) + K.plates(leg, (0.14, 0.26), (0.6, 2.0, 4.0)) + K.plates(side, (0.40, 0.58), (0.6, 2.0, 4.0))
membranes += [K.web("Side0", "Side1", 5, every=3.8), K.web("Blaze0", "Blaze1", 3, every=2.0), K.web("Tail0", "Tail1", 3, every=2.8)]
for k in range(N):
    for part in [f"Ear{k}", f"Reach{k}", f"Stride{k}", f"Curl{k}"] + [f"Digit{k}_{j}" for j in range(3)] + [f"Toe{k}_{j}" for j in range(3)]:
        K.fill(part, limbs, membranes, prisms)
    membranes.append(K.web(f"Lamp{k}", f"Iris{k}", 2, every=1.6))
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 0.9)
K.round_out(membranes, ["WebSide0Side1"], 0.8)
K.round_out(membranes, ["WebBlaze0Blaze1", "WebTail0Tail1"], 1.4)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Iris{k}", "Blaze{k}", "Ear{k}"] + [f"Digit{{k}}_{j}" for j in range(3)] + [f"Toe{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "a swing, and back.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "it lets go.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a fruit in each hand.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "longer arms.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Ateles",
    "premise": "A thin black monkey hanging head down from a bough by its tail, with two very long arms and two very long legs left over. It is choosing.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 13.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ateles (spider monkey)", "kept": ["it hangs by its tail", "very long arms and legs flung out", "a small round head"],
              "changed": ["the heart on its brow, lowest of all", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 44.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 5.8, "speed_ease": 1.6, "feel": "Swings through, one hand at a time."},
}
