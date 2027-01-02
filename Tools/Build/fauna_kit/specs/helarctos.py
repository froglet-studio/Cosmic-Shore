"""The Helarctos: the length of the tongue.

THE REAL ANIMAL (Helarctos malayanus): the sun bear of the forests of South East Asia, the smallest bear there is. It has a
pale muzzle, very small ears, a crescent on its chest like a rising sun, no two alike, and a tongue as long as your hand for
getting honey out of trees. It stands up like a person, so well that people have complained to zoos about the man in the suit.

THE HYPERSEA'S: N = 2, one sun bear from in front, standing: arms hanging, long claws, the crescent open on its chest, and
the tongue all the way out.

PRISMS: 1 on each cheek (2) + 2 on each arm (4) + 2 down each side (4) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): the tongue, down and up. The bear does not move for this.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 108.0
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


LICK = {"dir": [1, 0, 0], "amp": 2.4, "waves": 0.3, "pow": 1.4}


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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(7.0, 2.0), P(13.0, -1.0), P(16.6, -7.0), P(17.0, -14.0), P(14.0, -21.0), P(9.0, -24.6), P(0.5, -23.0)], (2.0, 1.7), 2.6, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -1.8), P(0.5, -6.0), P(0.6, -11.0), P(5.0, -10.6), P(8.0, -14.0), P(8.0, -18.0), P(5.0, -20.6), P(0.5, -20.6)], (1.6, 1.4), 2.2, sway=BOB)
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 4, every=2.6))
    limbs.append(rib(f"Blaze{k}", "Core", [near(core, P(0.0, -12.0)), P(2.6, -12.4), P(3.4, -14.4), P(1.6, -16.4), P(0.5, -16.8)], (1.8, 1.5), 1.4))          # the nose
    limbs.append(shape(f"Ear{k}", head, [P(13.6, -2.0), P(15.0, 0.4), P(17.6, 0.0), P(18.0, -3.4), P(16.6, -6.4)], (1.6, 1.4), 1.8))
    limbs.append(ring(f"Lamp{k}", head, 9.6, -7.4, 1.4, a, (1.4, 1.4)))
    limbs.append(rib(f"Lick{k}", "Core", [near(core, P(0.0, -19.0)), P(3.0, -20.0), P(3.0, -27.0), P(3.4, -34.0), P(4.4, -40.0), P(3.4, -45.0), P(0.5, -46.6)], (1.8, 1.4), 2.2, sway=LICK))          # all of it
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -24.6)), P(11.0, -25.0), P(18.0, -31.0), P(20.0, -42.0), P(20.6, -54.0), P(22.0, -66.0), P(17.0, -75.0), P(0.5, -76.0)], (2.0, 1.6), 3.0)
    vest = rib(f"Vest{k}", "Core", [near(core, P(0.0, -29.0)), P(6.4, -28.6), P(8.0, -33.0), P(11.4, -28.6), P(15.4, -31.0), P(14.6, -40.0), P(9.0, -48.0), P(0.5, -50.6)], (1.7, 1.4), 2.2)          # the crescent
    limbs += [side, vest]
    arm = shape(f"Reach{k}", side, [P(15.0, -28.0), P(23.0, -31.0), P(29.0, -42.0), P(31.0, -55.0), P(31.6, -65.0), P(24.0, -66.0), P(24.0, -55.0), P(21.6, -45.0), P(17.6, -39.0)], (1.7, 1.4), 2.6)
    limbs.append(arm)
    K.splay(arm, a, 6.0)
    for j, r in enumerate((24.6, 27.4, 30.2)):
        limbs.append(shape(f"Claw{k}_{j}", arm, [P(r - 1.0, -65.4), P(r - 0.4, -72.0), P(r + 0.4, -78.0), P(r + 1.0, -72.0), P(r + 1.2, -65.4)], (1.3, 1.0), 1.8))
        K.splay(limbs[-1], a, 6.0)
    leg = shape(f"Stride{k}", side, [P(6.0, -68.0), P(20.0, -68.0), P(21.0, -80.0), P(18.0, -92.0), P(24.0, -100.0), P(23.0, -104.0), P(8.0, -104.0), P(8.0, -92.0), P(5.6, -80.0)], (1.8, 1.4), 2.6)
    limbs.append(leg)
    K.splay(leg, a, 6.0)
    prisms += K.plates(head, (0.56,), (0.6, 2.0, 4.0)) + K.plates(arm, (0.18, 0.36), (0.6, 2.0, 4.0)) + K.plates(side, (0.52, 0.68), (0.6, 2.0, 4.2)) + K.plates(leg, (0.34,), (0.6, 2.0, 4.2))
membranes += [K.web("Blaze0", "Blaze1", 3, every=1.8), K.web("Lick0", "Lick1", 3, every=2.2)]
for k in range(N):
    membranes.append(K.web(f"Side{k}", f"Vest{k}", 4, every=3.0))
    for part in [f"Ear{k}", f"Reach{k}", f"Stride{k}"] + [f"Claw{k}_{j}" for j in range(3)]:
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebPad{k}Mask{k}", f"WebSide{k}Vest{k}"], 0.8)
K.round_out(membranes, ["WebBlaze0Blaze1", "WebLick0Lick1"], 1.4)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Blaze{k}", "Ear{k}", "Lick{k}", "Vest{k}"] + [f"Claw{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "one lick, and then another.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "claws for opening trees.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "mostly honey.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a longer reach.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Helarctos",
    "premise": "A small bear standing up like a person, with a crescent on its chest and its tongue all the way out. There was honey. There is still a little.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 9.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Helarctos malayanus (sun bear)", "kept": ["a crescent on the chest", "a very long tongue", "it stands like a person"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 4.4, "speed_ease": 2.2, "feel": "Ambles upright, tongue first."},
}
