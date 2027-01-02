"""The Sapajus: two monkeys and one nut.

THE REAL ANIMAL (Sapajus libidinosus): the bearded capuchin. It carries a nut to a flat rock, taps it to find the way it
wants to lie, picks up a stone half its own weight and brings it down with both hands. Its grandmothers used the same
rocks: the dents are three thousand years old. The young ones watch for years, and get the crumbs.

THE HYPERSEA'S: N = 2, a monkey to each side, side on, sitting on one branch and reaching for the heart as if it were the
nut: a round head with a cap and a short muzzle, a hunched back, knees up, and a long tail hanging down and curled.

PRISMS: 4 down each back (8) + 2 on each tail (4) + 1 sting = 13.
MOTION (science): one pulls, the other pulls; the tails curl and uncurl.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 88.0
CURL = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.4, "pow": 1.4}
PULL = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.2}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}

def shape(name, parent, points, girth=(1.4, 1.1), step=2.8, **own):
    """One closed outline, rooted on its parent where its first point falls. K.fill names it afterwards."""
    root = near(parent, points[0]) if parent else points[0]
    return rib(name, parent["name"] if parent else None, [root] + points[1:] + [root], girth, step, **own)



def tube(points, width):
    """The two sides of a tapering tube along points (r, z), width giving the half width at each: there, and back."""
    there, back = [], []
    for i, (r, z) in enumerate(points):
        (r0, z0), (r1, z1) = points[max(0, i - 1)], points[min(len(points) - 1, i + 1)]
        d = math.hypot(r1 - r0, z1 - z0)
        there.append((r - width[i] * (z1 - z0) / d, z + width[i] * (r1 - r0) / d))
        back.append((r + width[i] * (z1 - z0) / d, z - width[i] * (r1 - r0) / d))
    return there, back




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
    arm = rib(f"Reach{k}", None, [P(0.4, -1.8), P(5.0, -5.6), P(12.0, -15.0), P(20.0, -21.0), P(29.0, -16.0), P(35.0, -14.0)], (1.8, 1.6), 2.8, sway=PULL)          # over the top of the arm
    under = rib(f"ReachIn{k}", None, [P(0.4, -2.2), P(3.0, -8.6), P(10.0, -19.0), P(19.6, -27.0), P(29.0, -24.0), P(36.0, -22.0)], (1.6, 1.4), 2.8, sway=PULL)
    limbs += [arm, under]
    membranes.append(K.web(arm, under, 2, every=2.6))
    back = rib(f"Upper{k}", f"Reach{k}", [P(35.0, -14.0), P(41.0, -8.0), P(48.0, -13.0), P(54.0, -23.0), P(56.6, -36.0), P(54.6, -48.0), P(49.0, -57.0)], (2.0, 1.6), 3.0)
    front = rib(f"Lower{k}", f"Reach{k}", [P(35.0, -14.0), P(33.0, -20.0), P(31.6, -30.0), P(31.4, -40.0), P(34.0, -50.0), P(40.0, -56.0), P(49.0, -57.0)], (1.7, 1.4), 3.0)
    limbs += [back, front]
    membranes.append(K.web(back, front, 3, every=2.6))
    crown = shape(f"Crown{k}", back, [P(40.0, -9.0), P(44.0, -1.0), P(43.0, 6.4), P(37.0, 11.2), P(29.0, 11.2), P(23.6, 7.0), P(22.0, 2.0), P(17.6, -0.6), P(17.0, -5.0), P(21.0, -7.6), P(28.0, -9.0), P(34.0, -12.0)], (1.8, 1.5), 2.6)
    limbs.append(crown)
    limbs.append(shape(f"Brow{k}", crown, [P(43.0, 5.0), P(37.0, 10.4), P(29.0, 10.4), P(24.0, 6.6), P(30.0, 5.6), P(36.0, 3.0)], (1.2, 1.1), 2.6))          # its cap
    for name, r, z, s in (("Lamp", 25.6, 1.8, 1.3), ("Lobe", 37.0, -2.0, 2.6)):
        ring = [P(r + s * math.cos(t * math.pi / 3), z + s * math.sin(t * math.pi / 3)) for t in range(7)]
        limbs.append(rib(f"{name}{k}", f"Crown{k}", [near(crown, ring[1])] + ring[1:] + ring[1:2], (1.2, 1.2), 1.8))
    limbs.append(shape(f"Stride{k}", front, [P(46.0, -56.0), P(36.0, -48.0), P(24.0, -37.0), P(17.0, -36.0), P(15.0, -41.0), P(18.0, -50.0), P(18.0, -58.0), P(9.0, -61.0), P(9.0, -64.6), P(23.0, -64.0), P(24.4, -54.0), P(23.0, -45.0), P(34.0, -56.0), P(42.0, -62.0)], (1.6, 1.4), 2.8))          # a knee drawn up
    there, home = tube([(50.0, -54.0), (57.0, -62.0), (62.0, -74.0), (61.0, -88.0), (52.0, -97.0), (41.0, -95.0), (36.0, -86.0), (41.0, -78.0), (48.0, -81.0)], (3.0, 3.0, 2.8, 2.7, 2.6, 2.4, 2.2, 1.9, 1.2))
    whip = rib(f"Rope{k}", f"Upper{k}", [near(back, P(*there[0]))] + [P(*q) for q in there[1:]], (1.6, 1.0), 3.0, sway=CURL)
    whip2 = rib(f"RopeIn{k}", f"Upper{k}", [near(back, P(*home[0]))] + [P(*q) for q in home[1:]], (1.4, 1.0), 3.0, sway=CURL)
    limbs += [whip, whip2]
    membranes.append(K.web(whip, whip2, 2, every=2.6))
    bough = rib(f"Bough{k}", "Core", [[0, 0, -64.0], P(16.0, -65.0), P(34.0, -63.0), P(54.0, -65.6), P(74.0, -62.0), P(88.0, -58.0)], (2.0, 1.4), 3.4)
    under = rib(f"BoughIn{k}", "Core", [[0, 0, -72.0], P(16.0, -71.6), P(34.0, -70.6), P(54.0, -71.0), P(74.0, -66.0), P(88.0, -58.0)], (1.8, 1.4), 3.4)
    limbs += [bough, under]
    membranes.append(K.web(bough, under, 2, every=3.4))
    limbs.append(shape(f"Leaf{k}", bough, [P(74.0, -62.0), P(80.0, -50.0), P(90.0, -46.0), P(87.0, -55.0)], (1.4, 1.1), 2.8))
    prisms += K.plates(back, (0.24, 0.44, 0.64, 0.84), (0.6, 2.0, 4.4)) + K.plates(whip, (0.24, 0.46), (0.6, 1.7, 3.6))
for k in range(N):
    for part in (f"Crown{k}", f"Brow{k}", f"Stride{k}", f"Leaf{k}"):
        K.fill(part, limbs, membranes, prisms)
for k in range(N):          # a body, not a sheet of paper
    K.round_out(membranes, [f"WebUpper{k}Lower{k}", f"WebCrown{k}Crown{k}In", f"WebReach{k}ReachIn{k}", f"WebStride{k}Stride{k}In", f"WebBough{k}BoughIn{k}"], 0.8)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Lobe{k}", "Brow{k}", "Leaf{k}"]
FORMS = {
    "Time": K.form(limbs, N, "three thousand years of nuts.", grow=[("stream", "Upper{k}", 0.70, (1.0, 0.0, -0.2), 18.0)]),
    "Charge": K.form(limbs, N, "mine.", grow=[("blade", "Upper{k}", 0.36, (0.8, 0.3, 0.6), 11.0)], thorns=["Bough{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a stone, half its own weight.", grow=[("prop", "BoughIn{k}", 0.40, (0.2, 0.0, -1.0), 7.0)]),
    "Space": K.form(limbs, N, "the next tree, and the next.", grow=[("thread", "Rope{k}", 0.50, (1.0, 0.0, -0.3), 26.0)]),
}


SPEC = {
    "species": "Sapajus",
    "premise": "Two hunched climbers on one branch, both with a hand on the same nut and their long tails hanging down. It is for working out.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.6,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sapajus libidinosus (bearded capuchin)", "kept": ["a cap of dark fur", "a long tail, curled at the end", "both hands on the nut"],
              "changed": ["the heart is the nut, and each has hold of it"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 28.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.0, "feel": "Branch, swing, branch. The tail always knows where the next one is."},
}
