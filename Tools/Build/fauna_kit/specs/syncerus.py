"""The Syncerus: owed money.

THE REAL ANIMAL (Syncerus caffer): the African buffalo. In an old bull the two horns grow together over the skull into a solid
boss, a helmet, and sweep down and out and up again. It looks at everyone, wrote one hunter, as though they owed it money. When
a herd is about to move the cows stand up one at a time and face the way they want to go, and the herd takes the majority.

THE HYPERSEA'S: N = 2, one bull from in front, only the head and the great shoulders: the boss across the brow, the horns
down and out and up, the ears hanging under them.

PRISMS: 3 on each horn (6) + 1 on each ear (2) + 1 on each cheek (2) + 1 sting = 11.
MOTION (science): it chews. It goes on looking at you.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 72.0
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
    horn = shape(f"Reach{k}", core, [P(0.7, -9.0), P(0.7, 1.0), P(7.0, 3.0), P(15.0, 0.6), P(24.0, -7.6), P(33.0, -10.6), P(41.0, -7.0), P(44.6, 1.0), P(42.0, 10.0), P(36.0, 14.6), P(43.0, 11.6), P(49.6, 2.0), P(48.0, -10.0), P(39.0, -18.6), P(27.0, -19.0), P(15.0, -12.6), P(8.0, -9.4)], (2.0, 1.6), 3.0, sway=BOB)          # the boss, then down, out and up
    limbs.append(horn)
    head = rib(f"Pad{k}", "Core", [near(core, P(0.0, -11.0)), P(7.0, -11.4), P(13.0, -15.0), P(14.0, -23.0), P(11.0, -33.0), P(9.6, -43.0), P(12.0, -50.0), P(10.0, -57.0), P(0.5, -59.0)], (2.0, 1.7), 3.0, sway=BOB)          # a long face
    limbs.append(head)
    limbs.append(ring(f"Lamp{k}", head, 9.0, -21.0, 1.8, a, (1.6, 1.6)))
    muzzle = rib(f"Mask{k}", "Core", [near(core, P(0.0, -46.4)), P(4.0, -46.0), P(8.4, -47.4), P(9.4, -51.6), P(6.0, -55.0), P(0.5, -55.8)], (2.0, 1.5), 2.2)
    limbs.append(muzzle)
    limbs.append(ring(f"Nose{k}", muzzle, 5.0, -50.0, 1.7, a, (1.8, 1.8)))
    ear = shape(f"Ear{k}", head, [P(13.0, -17.4), P(21.0, -21.4), P(32.0, -24.0), P(36.6, -30.0), P(29.0, -34.0), P(19.0, -30.0), P(13.4, -23.6)], (1.7, 1.4), 2.6)          # hanging, with a fringe
    limbs.append(ear)
    K.splay(ear, a, -5.0)
    for j, (r, z) in enumerate(((21.0, -36.6), (26.0, -39.6), (31.0, -39.0))):
        limbs.append(rib(f"Fringe{k}_{j}", f"Ear{k}", [near(ear, P(r, z + 6.0)), P(r - 0.6, z + 3.0), P(r - 1.6, z)], (1.9, 1.1), 2.6))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -60.0)), P(12.0, -50.0), P(18.0, -44.0), P(29.0, -43.0), P(36.0, -52.0), P(37.0, -66.0), P(33.0, -80.0)], (2.0, 1.6), 3.6)          # the shoulders behind it
    fore = rib(f"Fore{k}", "Core", [near(core, P(0.0, -66.0)), P(8.0, -69.0), P(16.0, -72.0), P(20.0, -82.0)], (1.8, 1.4), 3.4)
    limbs += [side, fore]
    membranes.append(K.web(side, fore, 4, every=3.8))
    prisms += K.plates(horn, (0.70, 0.78, 0.86), (0.6, 2.2, 4.4)) + K.plates(ear, (0.36,), (0.6, 2.0, 4.0)) + K.plates(head, (0.62,), (0.6, 2.0, 4.0))
membranes += [K.web("Pad0", "Pad1", 5, every=3.2)]
for k in range(N):
    for part in (f"Reach{k}", f"Ear{k}"):
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebPad0Pad1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}", "Reach{k}"]
FORMS = {
    "Time": K.form(limbs, N, "chewing.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "both points.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the boss.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "wider still.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Syncerus",
    "premise": "A very large dark animal with its horns grown together across its brow like a helmet. It looks at you as though you owed it money.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 15.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Syncerus caffer (African buffalo)", "kept": ["horns grown together into a boss", "they sweep down, out and up", "ears hanging under the horns"],
              "changed": ["the heart set in the boss", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 46.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 2.8, "feel": "Slow to start, and then nothing stops it."},
}
