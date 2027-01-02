"""The Cyclopes: do not make it come over there.

THE REAL ANIMAL (Cyclopes didactylus): the silky anteater of the American tropics, the smallest anteater, golden, soft as a seed
head and the length of a hand. It sleeps all day in a ball. Woken up, it takes hold of its branch with both hind feet and its
tail, stands up straight, and raises both fists beside its face, two hooked claws on each. It stays like that for some time.

THE HYPERSEA'S: N = 2, one silky anteater from in front, standing on its bough with both fists up: a small soft face with a
pink tube of a nose, two hooks on each hand, and the tail wound round the wood.

PRISMS: 1 on each cheek (2) + 2 on each arm (4) + 3 down each side (6) + 1 sting = 13.
MOTION (science): it stays like that for some time.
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(6.0, 2.0), P(11.4, -1.0), P(14.8, -7.0), P(15.0, -14.0), P(12.0, -21.0), P(6.0, -25.0), P(0.5, -26.0)], (2.0, 1.7), 2.4, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -1.8), P(0.5, -6.0), P(0.6, -11.0), P(3.6, -11.6), P(5.0, -15.0), P(4.6, -20.0), P(3.0, -22.6), P(0.5, -23.0)], (1.6, 1.4), 2.0, sway=BOB)          # the shadow round the tube of its nose
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 4, every=2.4))
    limbs.append(ring(f"Lamp{k}", head, 9.0, -9.6, 1.6, a, (1.5, 1.5)))
    limbs.append(rib(f"Nose{k}", "Core", [near(core, P(0.0, -10.0)), P(2.0, -11.0), P(2.6, -15.0), P(2.2, -20.0), P(0.5, -21.4)], (2.0, 1.5), 1.8))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -30.0)), P(9.0, -29.0), P(16.0, -29.0), P(20.0, -36.0), P(22.0, -47.0), P(23.0, -58.0), P(20.0, -68.0), P(11.0, -73.0), P(0.5, -74.0)], (2.0, 1.6), 3.0)
    limbs.append(side)
    arm = shape(f"Reach{k}", side, [P(17.0, -30.0), P(27.0, -32.0), P(35.0, -26.0), P(36.6, -15.0), P(34.0, -5.0), P(28.0, -3.0), P(23.6, -7.0), P(24.6, -13.0), P(28.6, -17.0), P(27.4, -22.0), P(21.0, -24.0)], (1.8, 1.4), 2.4)          # a fist, beside the face
    limbs.append(arm)
    K.splay(arm, a, 6.0)
    limbs.append(shape(f"Claw{k}_0", arm, [P(33.6, -4.6), P(33.0, 3.0), P(28.0, 8.6), P(21.0, 8.0), P(26.0, 5.4), P(28.6, 1.4), P(29.0, -3.4)], (1.7, 1.2), 2.0))          # the big hook
    K.splay(limbs[-1], a, 6.0)
    limbs.append(shape(f"Claw{k}_1", arm, [P(27.6, -3.2), P(25.0, 1.8), P(19.4, 3.0), P(16.6, -0.4), P(20.4, -0.8), P(23.8, -6.6)], (1.6, 1.2), 1.8))
    K.splay(limbs[-1], a, 6.0)
    leg = shape(f"Stride{k}", side, [P(10.0, -60.0), P(21.0, -60.0), P(26.0, -68.0), P(22.0, -76.0), P(25.0, -84.0), P(12.0, -84.6), P(12.6, -76.0), P(14.0, -70.0)], (1.7, 1.4), 2.4)
    limbs.append(leg)
    K.splay(leg, a, 6.0)

    limbs.append(rib(f"Bough{k}", "Core", [near(core, P(0.0, -80.0)), P(14.0, -80.4), P(28.1, -81.4), P(42.1, -78.5), P(54.0, -74.0)], (2.0, 1.4), 3.6))
    limbs.append(rib(f"Under{k}", "Core", [near(core, P(0.0, -88.0)), P(14.0, -88.0), P(28.1, -87.8), P(42.1, -83.6), P(54.0, -74.4)], (1.8, 1.3), 3.6))
    membranes.append(K.web(f"Bough{k}", f"Under{k}", 2, every=3.4))
    limbs.append(shape(f"Curl{k}", core, [P(0.5, -75.0), P(4.6, -76.0), P(5.4, -84.0), P(4.6, -91.0), P(0.5, -91.6)], (1.9, 1.5), 2.0))          # the tail, wound round the wood
    prisms += K.plates(head, (0.44,), (0.6, 2.0, 4.0)) + K.plates(arm, (0.16, 0.30), (0.6, 2.0, 4.0)) + K.plates(side, (0.38, 0.52, 0.66), (0.6, 2.0, 4.2))
membranes += [K.web("Nose0", "Nose1", 3, every=1.8), K.web("Side0", "Side1", 5, every=3.4)]
for k in range(N):
    for part in (f"Reach{k}", f"Claw{k}_0", f"Claw{k}_1", f"Stride{k}", f"Curl{k}"):
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 0.9)
K.round_out(membranes, ["WebSide0Side1"], 0.8)
K.round_out(membranes, ["WebNose0Nose1"], 1.6)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}", "Claw{k}_0", "Claw{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "for some time.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "two hooks on each hand.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "soft.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a longer branch.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Cyclopes",
    "premise": "A very small soft animal standing up on a branch with both fists raised and two great hooks on each. It means it.",
    "role": "predator",
    "symmetry": N,
    "lead": 13.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Cyclopes didactylus (silky anteater)", "kept": ["both fists raised", "two hooked claws on each hand", "a tail wound round the branch"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 4.2, "speed_ease": 2.6, "feel": "Slow, soft, and prepared to fight."},
}
