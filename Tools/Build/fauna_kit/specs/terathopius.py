"""The Terathopius: an eagle that left its tail at home.

THE REAL ANIMAL (Terathopius ecaudatus, the bateleur): the name is French for a tumbler or a tightrope walker, for the way it tips its wings from side to side as if to keep its balance. The tail is so short that the feet stick out behind.
It flies all day, three hundred kilometres of it, looking down.

THE HYPERSEA'S: N = 2, one seen from below, soaring: a dark head and a dark body, huge long wings solid white beneath, bulging in the middle and nipped in at the body, with a dark trailing edge and dark fingers at the
tips, and hardly any tail at all, with two bright feet beyond it.

PRISMS: 5 along each wing (10) + 1 on each foot (2) + 1 sting = 13.
MOTION (science): it tips one way, and then the other.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 76.0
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
    P = K.aloft(a)
    body = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(4.6, -2.6), P(6.6, -8.0), P(6.4, -13.0), P(8.6, -20.0), P(9.6, -30.0), P(8.0, -40.0), P(6.4, -47.0), P(0.6, -49.0)], (2.6, 2.2), 1.7, sway=BOB)
    limbs.append(body)
    front = rib(f"Side{k}", f"Pad{k}", [near(body, P(7.6, -17.0)), P(17.0, -10.0), P(30.0, -7.0), P(43.0, -11.0), P(55.0, -19.0)], (2.0, 1.7), 2.0)
    mid = rib(f"Rim{k}", f"Pad{k}", [near(body, P(9.4, -27.0)), P(18.0, -32.0), P(30.0, -34.0), P(42.0, -30.0), P(54.4, -20.6)], (1.4, 1.1), 2.0)
    limbs += [front, mid]
    membranes.append(K.web(front, mid, 2, every=1.8))
    limbs.append(rib(f"Fan{k}", f"Pad{k}", [near(body, P(9.4, -33.0)), P(18.0, -40.0), P(31.0, -43.0), P(45.0, -37.0), P(57.0, -26.0)], (2.4, 1.8), 2.1))
    for j, (u, v) in enumerate(((66.0, -20.0), (68.0, -27.0), (67.0, -34.0), (62.0, -39.0))):
        r, z = (53.0, 53.6, 51.4, 47.6)[j], (-17.8, -21.4, -23.6, -26.2)[j]
        limbs.append(rib(f"Claw{j}{k}", f"Side{k}" if j < 2 else f"Rim{k}", [near(front if j < 2 else mid, P(r, z)), P((r + u) / 2, (z + v) / 2 + 0.6), P(u, v)], (2.0, 1.1), 1.8))
    foot = shape(f"Hind{k}", core, [P(1.6, -47.4), P(4.6, -47.4), P(5.0, -53.0), P(7.0, -58.0), P(3.6, -57.0), P(1.6, -59.0), P(1.8, -53.0)], (1.4, 1.1), 1.5)
    limbs.append(foot)
    K.stout([f"Fan{k}"], limbs, membranes, a, (0.9, 0.6), every=2.6)
    prisms += K.plates(front, (0.30, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(foot, (0.3,), (0.5, 1.4, 2.6))
for k in range(N):
    for part in (f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Fan{k}"]

K.stout_all(["Pad#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it tips one way, and then the other.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "down, all at once.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder in the rising air.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "fingers wide.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Terathopius",
    "premise": "An eagle with almost no tail. It wobbles. It says it is meant to. It has wobbled three hundred kilometres today and not fallen off once.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Terathopius ecaudatus (bateleur)", "kept": ["hardly any tail", "white under the wing with a dark trailing edge", "dark fingers and a dark body"],
              "changed": ["the heart at its bill", "one eagle made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 84.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 9.0, "speed_ease": 0.55, "feel": "Tip. Tip. Tip."},
}
