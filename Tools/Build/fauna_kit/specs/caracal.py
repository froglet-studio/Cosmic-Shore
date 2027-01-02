"""The Caracal: what did you say?

THE REAL ANIMAL (Caracal caracal): a sand coloured cat of Africa and western Asia with black ears, and on the point of each ear
a black tassel as long again as the ear. Twenty muscles turn them. It can go straight up three metres from a standing
start, into a flock of birds, and come down with more than one.

THE HYPERSEA'S: N = 2, one caracal from in front, sitting very straight: tall ears with long tassels bent over at the tips,
two dark lines down the face to the nose, a slim neck, tidy feet.

PRISMS: 1 on each ear (2) + 3 down each side (6) + 1 on each foreleg (2) + 1 on each haunch (2) + 1 sting = 13.
MOTION (science): one ear turns round; then the other one does, to check.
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(6.0, 1.8), P(11.0, -1.0), P(14.0, -7.0), P(14.4, -13.0), P(11.0, -19.0), P(6.0, -24.0), P(0.5, -25.6)], (2.0, 1.7), 2.4, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -1.8), P(0.5, -7.0), P(1.6, -13.0), P(3.6, -14.0), P(1.6, -17.0), P(1.0, -18.6), P(3.6, -20.4), P(7.0, -19.4), P(4.0, -22.0), P(0.5, -21.4)], (1.6, 1.3), 1.8, sway=BOB)
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 4, every=2.4))
    limbs.append(ring(f"Lamp{k}", head, 6.8, -8.6, 1.8, a, (1.5, 1.5)))
    ear = shape(f"Ear{k}", head, [P(4.6, 1.6), P(7.6, 10.0), P(12.6, 19.0), P(16.0, 10.0), P(16.0, 0.0), P(13.0, -6.0)], (1.9, 1.5), 2.4)
    limbs.append(ear)
    K.splay(ear, a, 3.0)
    limbs.append(shape(f"Tuft{k}", ear, [P(12.0, 17.0), P(13.6, 23.0), P(18.0, 26.6), P(24.0, 24.0), P(27.0, 18.6), P(21.6, 21.6), P(17.6, 22.0), P(14.0, 16.6)], (1.7, 1.2), 1.8))          # the tassel, bent over
    K.splay(limbs[-1], a, 3.0)
    for j, z in enumerate((-17.6, -20.0)):
        limbs.append(rib(f"Whisk{k}_{j}", f"Mask{k}", [near(mask, P(7.0, -19.4)), P(14.0, z), P(26.0, z - 1.0 - 2 * j)], (1.5, 0.8), 2.4))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -24.0)), P(8.6, -23.0), P(11.0, -29.0), P(14.0, -38.0), P(16.4, -50.0), P(18.0, -62.0), P(21.0, -74.0), P(19.0, -83.0), P(0.5, -84.0)], (2.0, 1.6), 3.0)
    limbs.append(side)
    leg = shape(f"Stride{k}", side, [P(2.4, -54.0), P(10.0, -53.0), P(10.6, -66.0), P(9.6, -79.0), P(12.0, -87.0), P(11.0, -90.0), P(2.6, -90.0), P(3.0, -79.0), P(2.0, -66.0)], (1.7, 1.4), 2.4)
    limbs.append(leg)
    K.splay(leg, a, 7.0)
    haunch = shape(f"Haunch{k}", side, [P(18.0, -64.0), P(25.0, -68.0), P(28.0, -78.0), P(26.0, -90.0), P(14.6, -90.0), P(16.0, -80.0)], (1.7, 1.4), 2.4)
    limbs.append(haunch)
    K.splay(haunch, a, 5.0)
    prisms += K.plates(ear, (0.86,), (0.6, 2.0, 3.8)) + K.plates(side, (0.24, 0.38, 0.52), (0.6, 2.0, 4.2)) + K.plates(leg, (0.40,), (0.6, 2.0, 4.0)) + K.plates(haunch, (0.30,), (0.6, 2.0, 4.0))
membranes += [K.web("Side0", "Side1", 5, every=3.4)]
for k in range(N):
    for part in (f"Ear{k}", f"Tuft{k}", f"Stride{k}", f"Haunch{k}"):
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 0.9)
K.round_out(membranes, ["WebSide0Side1"], 0.8)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Ear{k}", "Tuft{k}", "Whisk{k}_0", "Whisk{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "one ear, then the other.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "straight up.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "more than one bird.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "three metres.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Caracal",
    "premise": "A slim cat sitting very straight, with a long tassel on the point of each ear. It heard that.",
    "role": "predator",
    "symmetry": N,
    "lead": 26.9,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Caracal caracal (caracal)", "kept": ["long tassels on tall ears", "a slim upright cat", "whiskers"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 50.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 5.8, "speed_ease": 1.4, "feel": "Sits, sits, and is suddenly in the air."},
}
