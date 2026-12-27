"""The Acinonyx: three seconds.

THE REAL ANIMAL (Acinonyx jubatus): the cheetah. From standing it is at sixty miles an hour in three seconds, and it has about
half a minute before it must stop or cook. It cannot roar. It chirps, like a bird, and it purrs. A black line runs from each
eye to the corner of the mouth, which keeps the sun out of it.

THE HYPERSEA'S: N = 2, one cheetah from in front, sitting on a termite mound to look: a small round head, the two dark
lines, a deep narrow chest, spots.

PRISMS: 1 on each cheek (2) + 4 down each side (8) + 1 on each haunch (2) + 1 sting = 13.
MOTION (science): it is looking at something three miles away.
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(6.0, 1.6), P(11.0, -1.0), P(14.0, -7.0), P(13.6, -14.0), P(9.6, -20.0), P(6.4, -24.0), P(0.5, -25.6)], (2.0, 1.7), 2.4, sway=BOB)
    limbs.append(head)
    # the line from the eye to the mouth is a gap: the head is two sheets with the dark between them
    tear = rib(f"Tear{k}", None, [P(0.4, -1.8), P(3.0, -5.0), P(9.4, -6.0), P(10.4, -9.6), P(6.6, -12.4), P(6.4, -17.0), P(8.0, -21.6)], (1.6, 1.3), 2.0, sway=BOB)
    nose = rib(f"Bridge{k}", "Core", [near(core, P(0.0, -4.6)), P(2.4, -7.0), P(3.8, -11.0), P(4.4, -15.0), P(5.2, -20.0), P(3.6, -23.4)], (1.6, 1.3), 2.0, sway=BOB)
    limbs += [tear, nose]
    membranes.append(K.web(head, tear, 3, every=2.2))
    c = near(tear, P(6.0, -5.6))
    limbs.append(rib(f"Lamp{k}", f"Tear{k}", [c] + [P(6.8 + 1.8 * math.sin(q * math.pi / 3), -9.0 + 1.8 * math.cos(q * math.pi / 3)) for q in range(7)], (1.8, 1.5), 1.4))
    limbs.append(shape(f"Nose{k}", core, [P(0.4, -14.0), P(2.6, -14.2), P(0.4, -17.4)], (2.2, 1.6), 1.2))
    limbs.append(shape(f"Ear{k}", head, [P(9.0, 0.2), P(11.4, 5.0), P(16.0, 5.0), P(18.0, 0.0), P(14.4, -5.4)], (1.8, 1.4), 2.0))          # small and round
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -27.0)), P(8.0, -25.0), P(13.0, -31.0), P(15.6, -42.0), P(14.0, -54.0), P(12.0, -64.0), P(12.0, -76.0), P(15.0, -82.0)], (2.0, 1.6), 3.4)
    fore = rib(f"Fore{k}", "Core", [near(core, P(0.0, -50.0)), P(1.4, -56.0), P(3.4, -64.0), P(3.6, -76.0), P(2.4, -83.0)], (1.8, 1.5), 3.4)          # thin legs, close together
    limbs += [side, fore]
    membranes.append(K.web(side, fore, 4, every=3.2))
    leg = shape(f"Stride{k}", side, [P(13.0, -52.0), P(21.0, -57.0), P(26.0, -68.0), P(24.6, -78.0), P(28.0, -83.0), P(16.6, -84.0), P(16.0, -76.0), P(13.0, -66.0)], (1.8, 1.4), 2.8)
    limbs.append(leg)
    K.splay(leg, a, -6.0)
    mound = rib(f"Bough{k}", "Core", [near(core, P(0.0, -85.0)), P(12.0, -86.0), P(26.0, -86.6), P(34.0, -91.0), P(40.0, -99.0)], (2.0, 1.4), 4.0)
    limbs.append(mound)
    for j, (r, z) in enumerate(((6.0, -33.0), (11.0, -38.0), (4.6, -42.0), (9.8, -47.0), (5.4, -52.0), (10.4, -57.6))):          # spots
        c = near(core if r < 6.5 else side, P(r, z))
        limbs.append(rib(f"Spot{k}_{j}", "Core" if r < 6.5 else f"Side{k}", [c] + [P(r + 1.4 * math.cos(q * math.pi / 2 + 0.6), z + 1.4 * math.sin(q * math.pi / 2 + 0.6)) for q in range(5)], (2.4, 2.0), 2.0))
    prisms += K.plates(head, (0.62,), (0.6, 2.0, 3.8)) + K.plates(side, (0.22, 0.34, 0.46, 0.92), (0.6, 2.0, 4.2)) + K.plates(leg, (0.24,), (0.6, 2.0, 4.0))
membranes += [K.web("Bridge0", "Bridge1", 4, every=2.4)]
for k in range(N):
    for part in (f"Lamp{k}", f"Nose{k}", f"Ear{k}", f"Stride{k}"):
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebSide0Fore0", "WebSide1Fore1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}", "Ear{k}"]
FORMS = {
    "Time": K.form(limbs, N, "three seconds.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "the two dark lines.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "half a minute.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "further than that.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Acinonyx",
    "premise": "A tall thin cat sitting on a mound with a dark line running down from each eye. It is looking past you, at something three miles away.",
    "role": "predator",
    "symmetry": N,
    "lead": 6.6,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Acinonyx jubatus (cheetah)", "kept": ["a dark line from each eye to the mouth", "a small round head", "spots, and a deep narrow chest"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 64.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.4, "speed_ease": 1.0, "feel": "Nothing, nothing, and then all of it at once."},
}
