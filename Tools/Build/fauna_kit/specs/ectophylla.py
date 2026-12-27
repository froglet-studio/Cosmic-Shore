"""The Ectophylla: white bats, asleep in a tent they made.

THE REAL ANIMAL (Ectophylla alba): the Honduran white bat, a ball of cotton with a yellow nose, two inches long. It bites
along both sides of the middle rib of a great leaf until the two halves fold down, and a family hangs under the ridge in a
row, pressed together. The sun through the leaf turns them green, and nothing sees them.

THE HYPERSEA'S: N = 2, the tent from its open end: the ridge at the heart, a great ribbed leaf sloping down to each side,
and under it two white bats to a side, head down, ears down, wings folded.

PRISMS: 5 along each side of the leaf (10) + 1 on each large bat (2) + 1 sting = 13.
MOTION (science): the leaf breathes; one of them shuffles and they all shuffle.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 76.0
TENT = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
ROCK = {"dir": [1, 0, 0], "amp": 2.4, "waves": 0.2, "pow": 1.2}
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
    ridge = rib(f"Leaf{k}", None, [P(0.3, 1.9), P(14.0, 0.0), P(30.0, -5.0), P(46.0, -14.0), P(60.0, -28.0), P(70.0, -46.0), P(74.0, -68.0)], (2.2, 1.6), 3.4, sway=TENT)
    eave = rib(f"LeafIn{k}", None, [P(0.3, -1.9), P(8.0, -9.0), P(14.0, -8.0), P(22.0, -16.0), P(29.0, -15.6), P(36.0, -26.0), P(42.0, -27.0), P(45.6, -40.0), P(51.6, -42.4), P(54.0, -56.0), P(61.0, -58.0), P(74.0, -68.0)], (1.8, 1.4), 3.4, sway=TENT)
    limbs += [ridge, eave]
    membranes.append(K.web(ridge, eave, 3, every=3.0))
    for j, share in enumerate((0.16, 0.29, 0.42, 0.55, 0.68, 0.81)):          # the ribs of the leaf
        limbs.append(rib(f"Vein{k}_{j}", f"Leaf{k}", [K.along(ridge, share)[0], K.along(eave, share + 0.03)[0]], (1.3, 1.1), 3.4, sway=TENT))
    for j, (r, z, s) in enumerate(((13.6, -8.4, 1.0), (36.0, -25.0, 0.8))):          # a bat, hanging by its toes
        Q = lambda x, y, r=r, z=z, s=s: P(r + s * x, z + s * y)
        body = shape(f"Bat{k}_{j}", eave, [Q(-1.6, 0.0), Q(-3.0, -6.0), Q(-8.6, -10.0), Q(-11.0, -19.0), Q(-9.0, -28.0), Q(-6.0, -31.4), Q(-7.6, -36.0), Q(-7.4, -40.0), Q(-10.0, -46.0), Q(-8.6, -53.0), Q(-4.4, -48.0), Q(-3.0, -43.0), Q(0.0, -44.6), Q(3.0, -43.0), Q(4.4, -48.0), Q(8.6, -53.0), Q(10.0, -46.0), Q(7.4, -40.0), Q(7.6, -36.0), Q(6.0, -31.4), Q(9.0, -28.0), Q(11.0, -19.0), Q(8.6, -10.0), Q(3.0, -6.0), Q(1.6, 0.0)], (1.6, 1.4), 2.6, sway=ROCK)
        limbs.append(body)
        limbs.append(shape(f"Cloak{k}_{j}", body, [Q(-10.6, -17.0), Q(-9.0, -27.6), Q(-1.0, -30.0), Q(-2.6, -18.0), Q(-5.0, -10.0)], (1.2, 1.1), 2.6, sway=ROCK))          # a folded wing
        limbs.append(shape(f"CloakIn{k}_{j}", body, [Q(10.6, -17.0), Q(9.0, -27.6), Q(1.0, -30.0), Q(2.6, -18.0), Q(5.0, -10.0)], (1.2, 1.1), 2.6, sway=ROCK))
        for q, side in enumerate((-1, 1)):
            ring = [Q(side * 3.6 + 1.0 * math.cos(t * math.pi / 3), -36.0 + 1.0 * math.sin(t * math.pi / 3)) for t in range(7)]
            limbs.append(rib(f"Lamp{k}_{2 * j + q}", f"Bat{k}_{j}", [near(body, ring[1])] + ring[1:] + ring[1:2], (0.9, 0.9), 1.3, sway=ROCK))
        prisms += K.plates(body, (0.22,), (0.6, 1.8, 3.6)) if j == 0 else []
    prisms += K.plates(ridge, (0.30, 0.44, 0.58, 0.72, 0.86), (0.6, 2.0, 4.6))
for k in range(N):
    for j in range(2):
        for part in ("Bat", "Cloak", "CloakIn"):
            K.fill(f"{part}{k}_{j}", limbs, membranes, prisms)
for k in range(N):          # a body, not a sheet of paper
    K.round_out(membranes, [f"WebBat{k}_{j}Bat{k}_{j}In" for j in range(2)], 0.8)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = [f"Lamp{{k}}_{j}" for j in range(4)] + [f"{w}{{k}}_{j}" for w in ("Cloak", "CloakIn") for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "asleep until the sun goes.", grow=[("stream", "Leaf{k}", 0.80, (0.8, 0.0, -0.8), 22.0)]),
    "Charge": K.form(limbs, N, "someone shook the leaf.", grow=[("blade", "Leaf{k}", 0.46, (0.5, 0.3, 1.0), 13.0)], thorns=["LeafIn{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "room for one more.", grow=[("prop", "Bat{k}_1", 0.50, (0.3, 0.0, -1.0), 7.0)]),
    "Space": K.form(limbs, N, "another leaf, another night.", grow=[("thread", "Leaf{k}", 0.62, (1.0, 0.0, 0.5), 28.0)]),
}


SPEC = {
    "species": "Ectophylla",
    "premise": "A great leaf folded into a tent, and under it, head down in a row, small white bats. It is for sleeping in.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 0.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ectophylla alba (Honduran white bat)", "kept": ["the leaf, bitten and folded into a tent", "round white bats hanging in a row", "ears down"],
              "changed": ["the ridge of the tent is the heart"], "vessel": "Dolphin"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 1.8, "feel": "A leaf on the wind, with a family holding on."},
}
