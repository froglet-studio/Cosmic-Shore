"""The Nycticebus: arms up.

THE REAL ANIMAL (Nycticebus): the slow loris, a small night primate of the forests of South East Asia. Two dark patches
round enormous eyes, a pale stripe between them, almost no ears, and hands that never let go of a branch. It is the only
venomous primate: when it is frightened it lifts its arms over its head, which looks like a wish to be picked up, and is
the opposite. The venom is in its elbows.

THE HYPERSEA'S: N = 2, one loris from in front, sitting on a branch with both arms up: the heart on its brow, two dark
patches with a lamp in each, the stripe down the nose, two feet round the branch.

PRISMS: 2 on each cheek (4) + 2 on each arm (4) + 2 down each side (4) + 1 sting = 13.
MOTION (science): nothing, slowly; then the arms sway, one and then the other.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 92.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(7.0, 2.6), P(13.0, 0.6), P(18.6, -4.0), P(22.0, -11.0), P(22.0, -18.0), P(18.0, -25.0), P(10.0, -29.6), P(0.5, -31.0)], (2.0, 1.7), 2.6, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -1.8), P(3.6, -4.0), P(9.6, -2.4), P(14.6, -5.0), P(17.6, -11.0), P(16.6, -17.4), P(11.0, -20.6), P(6.0, -19.0), P(8.6, -23.0), P(5.0, -25.4), P(0.5, -26.0)], (1.6, 1.4), 2.4, sway=BOB)          # round the outside of the patch
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 3, every=2.8))
    limbs.append(rib(f"Blaze{k}", "Core", [near(core, P(0.0, -2.0)), P(2.0, -5.0), P(2.2, -9.0), P(2.4, -14.0), P(3.4, -18.0), P(3.4, -20.6), P(1.8, -22.6), P(0.5, -23.0)], (1.7, 1.4), 2.4))          # the stripe, and the muzzle under it
    limbs.append(ring(f"Lamp{k}", mask, 9.8, -11.4, 4.4, a, (1.7, 1.7)))
    limbs.append(ring(f"Iris{k}", mask, 9.8, -11.4, 1.7, a, (1.3, 1.3)))
    limbs.append(shape(f"Ear{k}", head, [P(18.0, -4.6), P(20.4, -0.4), P(24.6, -0.6), P(26.0, -5.4), P(22.4, -9.6)], (1.6, 1.4), 2.0))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -29.0)), P(10.0, -30.0), P(16.0, -35.0), P(19.0, -44.0), P(22.0, -55.0), P(21.0, -66.0), P(13.0, -74.0), P(0.5, -76.0)], (2.0, 1.6), 3.0)
    limbs.append(side)
    arm = shape(f"Reach{k}", side, [P(14.0, -33.0), P(24.0, -31.0), P(33.0, -23.0), P(35.0, -11.0), P(32.0, 1.0), P(36.0, 3.0), P(39.6, -9.0), P(39.0, -25.0), P(30.0, -37.0), P(18.0, -42.0)], (1.7, 1.4), 2.6)          # up, elbow out
    limbs.append(arm)
    K.splay(arm, a, 4.0)
    for j, (r, z) in enumerate(((26.6, 7.6), (31.6, 11.4), (37.0, 11.6), (41.6, 7.4))):          # an open hand
        limbs.append(shape(f"Digit{k}_{j}", arm, [P(32.4 + j, 0.6), P(r - 0.6, z - 1.0), P(r + 0.2, z + 1.2), P(r + 1.8, z + 0.4), P(34.6 + j * 0.7, 0.2)], (1.3, 1.1), 1.8))
        K.splay(limbs[-1], a, 4.0)
    leg = shape(f"Stride{k}", side, [P(19.0, -58.0), P(28.0, -60.0), P(34.0, -68.0), P(32.0, -77.0), P(26.0, -83.0), P(20.0, -82.0), P(24.0, -76.0), P(26.0, -70.0), P(20.0, -68.0)], (1.7, 1.4), 2.6)          # a knee out, the foot back under it
    limbs.append(leg)
    K.splay(leg, a, 5.0)
    limbs.append(rib(f"Bough{k}", "Core", [near(core, P(0.0, -81.0)), P(14.0, -80.6), P(30.0, -81.6), P(46.0, -79.6), P(60.0, -77.0)], (2.0, 1.4), 3.6))
    limbs.append(rib(f"Under{k}", "Core", [near(core, P(0.0, -87.0)), P(14.0, -87.0), P(30.0, -87.4), P(46.0, -84.6), P(60.0, -77.4)], (1.8, 1.3), 3.6))
    membranes.append(K.web(f"Bough{k}", f"Under{k}", 2, every=3.0))
    prisms += K.plates(head, (0.46, 0.64), (0.6, 2.0, 4.0)) + K.plates(arm, (0.20, 0.74), (0.6, 2.0, 4.0)) + K.plates(side, (0.46, 0.62), (0.6, 2.0, 4.2))
membranes += [K.web("Side0", "Side1", 5, every=3.6), K.web("Blaze0", "Blaze1", 3, every=2.6)]
for k in range(N):
    for part in [f"Ear{k}", f"Reach{k}", f"Stride{k}"] + [f"Digit{k}_{j}" for j in range(4)]:
        K.fill(part, limbs, membranes, prisms)
    membranes.append(K.web(f"Lamp{k}", f"Iris{k}", 2, every=2.0))
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 0.9)
K.round_out(membranes, ["WebSide0Side1"], 0.8)
K.round_out(membranes, ["WebBlaze0Blaze1"], 1.4)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Iris{k}", "Blaze{k}", "Ear{k}"] + [f"Digit{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "slowly.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "the venom is in the elbows.", grow=[("blade", "Reach{k}", 0.70, (1.0, 0.3, -0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a good night.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "arms wider.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Nycticebus",
    "premise": "A small animal on a branch with both arms in the air and a dark patch round each enormous eye. It does not want to be picked up.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 14.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Nycticebus (slow loris)", "kept": ["a dark patch round each eye", "a pale stripe between them", "both arms up"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 2.6, "feel": "Very slow, and then a bite you remember."},
}
