"""The Archosargus: it would like you to see its teeth.

THE REAL ANIMAL (Archosargus probatocephalus): the sheepshead, a striped fish of piers and wrecks from New York to Brazil. It has
teeth like a person's: a row of square incisors in front, rows of molars behind them, and it uses them on barnacles, oysters and
crabs. Fishermen photograph the mouth, and then other people do not believe the photograph.

THE HYPERSEA'S: N = 2, one fish face on: a tall body, round eyes set wide, thick lips held open, and
two rows of perfectly square teeth. The fins are spread on both sides and the spines stand up on top.

PRISMS: 3 down each side (6) + 2 on each fin (4) + 1 on each lower fin (2) + 1 sting = 13.
MOTION (science): it holds still in the current, and smiles.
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
    side = rib(f"Side{k}", None, [P(0.3, 1.8), P(6.0, 0.6), P(13.0, -7.0), P(20.0, -18.0), P(26.0, -32.0), P(26.6, -47.0), P(22.0, -62.0), P(12.0, -72.0), P(0.5, -75.0)], (2.0, 1.7), 3.0, sway=BOB)
    lip = rib(f"Lip{k}", "Core", [near(core, P(0.0, -28.4)), P(8.0, -28.0), P(14.6, -31.0), P(18.0, -39.0), P(17.4, -49.0), P(12.0, -57.6), P(0.5, -60.0)], (2.2, 1.8), 2.4)
    gum = rib(f"Gum{k}", "Core", [near(core, P(0.0, -31.6)), P(7.4, -31.4), P(12.4, -33.6), P(14.8, -40.0), P(14.2, -48.0), P(10.2, -54.4), P(0.5, -56.4)], (1.8, 1.5), 2.4)
    limbs += [side, lip, gum]
    membranes.append(K.web(lip, gum, 2, every=2.2))
    for j, (z0, z1, w) in enumerate(((-33.4, -42.0, 0.0), (-33.8, -41.4, 5.2), (-46.4, -54.6, 0.0), (-46.8, -53.0, 5.2))):          # square teeth
        g = -32.0 if j < 2 else -55.6; g -= (0.6 if j < 2 else -1.6) * (w > 0)
        far = z1 if j < 2 else z0
        limbs.append(shape(f"Tooth{k}_{j}", gum, [near(gum, P(w + 0.9, g)), P(w + 0.9, far), P(w + 4.2, far), near(gum, P(w + 4.2, g - (0.5 if j < 2 else -0.8)))], (1.5, 1.2), 1.6))
    cheek = rib(f"Mask{k}", "Core", [near(core, P(0.0, -25.0)), P(9.0, -24.8), P(17.0, -28.4), P(21.0, -38.0), P(20.4, -50.0), P(14.4, -60.4), P(0.5, -63.4)], (1.5, 1.2), 2.8)
    limbs.append(cheek)
    membranes.append(K.web(side, cheek, 3, every=2.8))
    lids = shape(f"Lid{k}", side, [near(side, P(16.0, -10.6)), P(22.0, -9.4), P(27.0, -13.6), P(28.0, -20.0), near(side, P(24.0, -26.4)), P(17.0, -24.0), P(13.6, -19.0), P(13.4, -14.0)], (1.9, 1.5), 2.2, sway=BOB)
    limbs.append(lids)
    limbs.append(ring(f"Lamp{k}", lids, 20.4, -17.2, 2.7, a, (2.0, 2.0), step=1.0))
    spine = shape(f"Crown{k}", core, [P(0.5, -2.6), P(4.0, -4.0), P(3.0, -9.0), P(5.0, -14.0), P(3.0, -19.0), P(0.5, -21.0)], (2.6, 2.0), 2.2, sway=BOB)
    limbs.append(spine)
    fin = shape(f"Vane{k}", side, [near(side, P(26.4, -36.0)), P(33.0, -30.0), P(42.0, -30.0), P(47.0, -37.0), P(44.0, -46.0), P(36.0, -52.0), P(28.0, -52.0), near(side, P(26.6, -47.6))], (1.8, 1.4), 3.0, sway=SWING)
    limbs.append(fin)
    K.splay(fin, a, -6.0)
    low = shape(f"Hind{k}", side, [near(side, P(15.0, -69.6)), P(18.0, -74.0), P(20.0, -85.0), P(12.0, -82.0), P(8.0, -78.0), near(side, P(9.0, -73.2))], (1.8, 1.4), 2.8, sway=SWING)
    limbs.append(low)
    prisms += K.plates(side, (0.30, 0.42, 0.72), (0.6, 2.0, 3.8)) + K.plates(fin, (0.36, 0.50), (0.6, 2.0, 4.0)) + K.plates(low, (0.40,), (0.6, 1.8, 3.4))
for k in range(N):
    for part in [f"Lid{k}", f"Crown{k}", f"Vane{k}", f"Hind{k}"] + [f"Tooth{k}_{j}" for j in range(4)]:
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Tooth{k}_0", "Tooth{k}_1", "Tooth{k}_2", "Tooth{k}_3", "Crown{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it holds still.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "an oyster.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Vane{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a heavier jaw.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a wider smile.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Archosargus",
    "premise": "A striped fish that has come straight up to you to show you its teeth. They are square and even and white, and they are exactly like yours.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 5.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Archosargus probatocephalus (sheepshead)", "kept": ["square human teeth", "round eyes set wide", "thick lips"],
              "changed": ["the heart on its brow", "one fish made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 46.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 5.6, "speed_ease": 1.4, "feel": "Holds still. Smiles. Bites a rock."},
}
