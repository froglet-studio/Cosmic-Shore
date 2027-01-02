"""The Sharpei: made for somebody larger.

THE REAL ANIMAL (Canis familiaris): the shar pei, a Chinese farm and guard dog. The name means sand skin. One gene that makes too
much of the stuff that plumps skin has left it with folds enough for two dogs, a padded muzzle like a hippopotamus, tiny folded
ears and a blue-black tongue. A dog that bites it gets a mouthful of skin, and the shar pei turns round inside and bites back.

THE HYPERSEA'S: N = 2, one dog from in front, sitting: fold over fold across the brow and down the neck, small eyes sunk between
two of them, and a great soft muzzle.

PRISMS: 1 on each ear (2) + 1 on each muzzle (2) + 4 down each side (8) + 1 sting = 13.
MOTION (science): it shakes, and goes on shaking for a while after it has stopped.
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
    def fold(name, up, dn, parent="Core", every=3.6, across=2):          # one roll of skin, thick, with the dark under it
        u = rib(f"{name}{k}", parent, ([near(core, P(0.0, up[0][1]))] if parent == "Core" else [near(brow, P(*up[0]))]) + [P(*p) for p in up], (1.9, 1.5), 3.0, sway=BOB)
        d = rib(f"{name}Under{k}", parent, ([near(core, P(0.0, dn[0][1]))] if parent == "Core" else [near(brow, P(*dn[0]))]) + [P(*p) for p in dn], (1.7, 1.3), 3.0, sway=BOB)
        limbs.extend([u, d]); membranes.append(K.web(u, d, across, every=every))
        return u
    brow = fold("Brow", [(1.0, 1.0), (9.0, 0.6), (16.0, -4.0), (21.0, -11.0), (22.6, -19.0)], [(1.0, -4.0), (8.0, -4.6), (13.6, -8.4), (17.6, -14.0), (19.0, -19.6)])
    fold("Crease", [(1.0, -5.8), (7.0, -6.4), (12.0, -10.0), (15.6, -15.0)], [(1.0, -10.6), (5.0, -11.0), (9.4, -13.0), (13.4, -16.4)])
    fold("Frown", [(1.0, -12.4), (4.6, -13.0), (7.0, -15.4)], [(1.0, -16.0), (3.0, -16.4), (4.6, -17.6)])
    fold("Bridge", [(1.0, -17.6), (3.4, -18.0), (5.4, -20.6)], [(1.0, -21.6), (2.6, -21.6), (4.0, -22.0)])
    limbs.append(shape(f"Lid{k}", brow, [P(18.6, -17.6), P(14.0, -15.6), P(9.0, -16.6), P(6.4, -19.4), P(9.0, -21.6), P(14.0, -21.8), P(18.8, -20.4)], (1.6, 1.3), 2.4))          # sunk between two folds
    limbs.append(ring(f"Lamp{k}", limbs[-1], 11.8, -18.8, 1.4, a, (1.6, 1.6)))
    muzzle = shape(f"Muzzle{k}", core, [P(0.4, -23.6), P(6.0, -23.4), P(12.0, -25.4), P(15.6, -30.0), P(15.6, -35.6), P(11.0, -39.6), P(0.4, -40.4)], (2.0, 1.6), 2.6)          # a hippopotamus's
    limbs.append(muzzle)
    limbs.append(shape(f"Nose{k}", core, [P(0.5, -26.0), P(5.4, -26.0), P(6.4, -28.6), P(3.4, -31.6), P(0.5, -32.4)], (3.2, 2.6), 2.0))
    limbs.append(shape(f"Ear{k}", brow, [P(14.6, -1.0), P(19.0, 0.0), P(24.0, -4.0), P(25.4, -11.0), P(20.0, -8.4)], (1.7, 1.4), 2.2))
    fold("Jowl", [(24.6, -20.0), (25.6, -29.0), (23.0, -38.0), (16.0, -45.0), (8.0, -47.6), (1.0, -47.6)], [(20.6, -21.0), (21.4, -28.4), (20.0, -36.0), (14.0, -42.4), (8.0, -43.6), (1.0, -42.0)], parent=f"Brow{k}")
    fold("Neck", [(1.0, -49.4), (9.0, -49.4), (18.0, -46.6), (26.0, -40.0)], [(1.0, -54.4), (10.0, -54.4), (20.0, -51.6), (28.6, -44.6)])
    fold("Chest", [(1.0, -56.4), (11.0, -56.4), (21.0, -53.6), (29.4, -47.0)], [(1.0, -61.6), (12.0, -61.6), (22.6, -59.0), (31.0, -53.0)])
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -63.6)), P(12.0, -63.6), P(23.0, -61.0), P(30.0, -56.0), P(30.0, -66.0), P(27.0, -73.0)], (2.0, 1.6), 3.4)
    lap = rib(f"Fore{k}", "Core", [near(core, P(0.0, -68.0)), P(6.0, -69.0), P(9.6, -73.0), P(14.0, -74.6), P(20.0, -74.6)], (1.7, 1.3), 3.4)
    limbs += [side, lap]
    membranes.append(K.web(side, lap, 3, every=3.8))
    leg = side
    for j, z0 in enumerate((-75.0, -81.6)):          # stockings that will not stay up
        leg = shape(f"Sock{k}_{j}", leg, [P(11.0, z0), P(26.0, z0 + 0.6), P(27.6, z0 - 3.0), P(24.0, z0 - 5.0), P(13.0, z0 - 5.0), P(10.0, z0 - 2.8)], (1.8, 1.4), 3.2)
        limbs.append(leg)
    limbs.append(shape(f"Stride{k}", leg, [P(12.0, -88.0), P(24.0, -88.0), P(27.0, -98.0), P(11.0, -98.0)], (1.8, 1.4), 3.2))
    prisms += K.plates(muzzle, (0.44,), (0.6, 2.0, 4.0)) + K.plates(limbs[[x["name"] for x in limbs].index(f"Ear{k}")], (0.50,), (0.5, 1.6, 3.2)) + K.plates(side, (0.40, 0.56, 0.72, 0.88), (0.6, 2.0, 4.0))
for k in range(N):
    for part in (f"Muzzle{k}", f"Nose{k}", f"Lid{k}", f"Ear{k}", f"Sock{k}_0", f"Sock{k}_1", f"Stride{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}", "Muzzle{k}", "Lid{k}", "Sock{k}_0", "Sock{k}_1"] + [f"{n}{u}{{k}}" for n in ("Crease", "Frown", "Bridge", "Jowl", "Neck", "Chest") for u in ("", "Under")]
FORMS = {
    "Time": K.form(limbs, N, "it goes on shaking.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "somewhere under there.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Ear{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "more folds.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "one more size up.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Sharpei",
    "premise": "A dog in a skin two sizes too big, fold over fold, with small sunk eyes and a great soft muzzle. It looks worried. It isn't.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 6.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canis familiaris (shar pei)", "kept": ["fold over fold of loose skin", "a padded muzzle", "tiny folded ears"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 38.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 2.0, "feel": "Turns round, and then the skin does."},
}
