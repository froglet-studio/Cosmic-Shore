"""The Lycaon: no two coats alike, and everybody votes.

THE REAL ANIMAL (Lycaon pictus): the African wild dog, painted in black, white and yellow, every one differently. It has four
toes, a black muzzle, a black line up its forehead and ears like two round dishes. The pack runs its prey for miles and feeds its
pups and its sick first. Before a hunt they vote by sneezing.

THE HYPERSEA'S: N = 2, one of them from in front, standing: enormous round ears, the dark muzzle and the dark line running up
between the eyes, and dark blotches all over the coat.

PRISMS: 1 on each ear (2) + 1 on each cheek (2) + 3 down each side (6) + 1 on each foreleg (2) + 1 sting = 13.
MOTION (science): it sneezes. That is one.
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
    brow = shape(f"Pad{k}", core, [near(core, P(0.0, 1.0)), P(6.0, 0.8), P(11.0, -2.0), P(14.0, -8.6), P(12.6, -16.0), P(8.4, -21.0), P(6.0, -18.0), P(3.6, -11.0), P(1.8, -4.0)], (1.9, 1.6), 2.2)          # the dark line runs up between them
    limbs.append(brow)
    limbs.append(ring(f"Lamp{k}", brow, 7.4, -9.6, 1.5, a, (1.7, 1.7), step=1.0))
    muzzle = shape(f"Muzzle{k}", core, [P(0.4, -13.0), P(2.4, -14.0), P(4.6, -21.0), P(5.4, -28.0), P(5.6, -33.0), P(3.6, -37.0), P(0.4, -37.6)], (1.9, 1.6), 2.0)          # long
    limbs.append(muzzle)
    limbs.append(shape(f"Nose{k}", core, [P(0.4, -29.0), P(3.6, -29.2), P(3.0, -32.4), P(0.4, -33.6)], (3.0, 2.6), 1.4))
    ear = shape(f"Ear{k}", brow, [near(brow, P(5.6, 0.6)), P(6.0, 8.0), P(9.6, 16.0), P(16.0, 20.0), P(22.6, 17.0), P(25.0, 8.0), P(22.0, -1.0), P(17.0, -6.4), near(brow, P(14.0, -8.6))], (2.0, 1.6), 2.4)          # a dish
    limbs.append(ear)
    K.splay(ear, a, 4.0)
    for j, r in enumerate((11.6, 15.6)):          # the hair inside it
        limbs.append(rib(f"Hair{k}_{j}", f"Pad{k}", [near(brow, P(10.0, -1.4)), P(r + 0.4, 4.0), P(r + 1.6, 12.0 - 1.6 * j)], (3.0, 1.6), 3.0))
    # the painted coat: no patch touches the next
    patches = {
        "Side": [P(6.0, -40.0), P(12.0, -41.0), P(17.4, -46.0), P(18.6, -55.0), P(14.0, -58.0), P(10.6, -52.0), P(6.4, -47.0)],
        "Bib": [P(0.4, -40.0), P(4.0, -40.6), P(4.6, -48.0), P(8.6, -54.0), P(6.6, -61.0), P(0.4, -64.0)],
        "Flank": [P(10.6, -57.0), P(14.0, -60.6), P(18.6, -58.0), P(18.4, -68.0), P(16.0, -72.0), P(9.4, -70.0), P(8.6, -62.0)],
        "Stride": [P(9.4, -72.6), P(16.4, -74.6), P(15.6, -83.0), P(12.0, -85.6), P(9.4, -82.0)],
        "Sock": [P(9.4, -85.0), P(12.0, -88.4), P(15.4, -86.0), P(15.0, -95.0), P(18.0, -101.0), P(7.0, -101.0), P(9.0, -95.0)],
    }
    made = {}
    for name, parent in (("Bib", None), ("Side", "Bib"), ("Flank", "Side"), ("Stride", "Flank"), ("Sock", "Stride")):
        host = made[parent] if parent else core
        pts = patches[name] if not parent else [near(host, patches[name][0])] + patches[name]
        made[name] = shape(f"{name}{k}", host, pts, (1.8, 1.5), 2.2)
        limbs.append(made[name])
    side, leg = made["Side"], made["Stride"]
    prisms += K.plates(ear, (0.80,), (0.6, 2.0, 3.8)) + K.plates(brow, (0.44,), (0.5, 1.8, 3.4)) + K.plates(side, (0.34, 0.52), (0.6, 2.0, 4.0)) + K.plates(made["Flank"], (0.40,), (0.6, 2.0, 3.8)) + K.plates(leg, (0.30,), (0.6, 2.0, 3.8))
for k in range(N):
    for part in (f"Pad{k}", f"Muzzle{k}", f"Nose{k}", f"Ear{k}", f"Bib{k}", f"Side{k}", f"Flank{k}", f"Stride{k}", f"Sock{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}", "Bib{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it sneezes. That is one.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "all of them at once.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the pups eat first.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "longer legs.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Lycaon",
    "premise": "A painted dog with two enormous round ears, a dark muzzle and a dark line up its forehead. The pack votes by sneezing. Bless you. That was a yes.",
    "role": "predator",
    "symmetry": N,
    "lead": 20.4,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Lycaon pictus (African wild dog)", "kept": ["enormous round ears", "a dark muzzle and a line up the brow", "it hunts in a pack"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 56.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 5.6, "speed_ease": 1.4, "feel": "Runs. Goes on running."},
}
