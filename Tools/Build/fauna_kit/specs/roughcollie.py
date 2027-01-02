"""The RoughCollie: somebody is in the well.

THE REAL ANIMAL (Canis familiaris, the rough collie): a Scottish sheepdog that Queen Victoria took home, after which everybody wanted one. The coat is in two layers and sheds rain. It has the longest nose for its head of any
herding dog, ears that fold only at the tips, and a white collar that goes all the way round.

THE HYPERSEA'S: N = 2, one from in front, sitting: a long narrow wedge of a face of pale gold, small almond eyes, high ears tipped over at the ends, an enormous white
ruff in points, a long coat hanging at the sides, and white forelegs.

PRISMS: 4 on each side of the ruff (8) + 2 on each side of the coat (4) + 1 sting = 13.
MOTION (science): it runs off, stops, and looks back at you.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 96.0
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.4), P(5.0, 0.6), P(9.6, -2.0), P(11.4, -7.0), P(10.4, -13.0), P(6.6, -19.0), P(4.6, -26.0), P(4.2, -32.0), P(3.0, -35.6)], (2.0, 1.7), 1.9, sway=BOB)
    limbs.append(head)
    ear = shape(f"Horn{k}", head, [near(head, P(4.0, 0.4)), P(5.6, 7.0), P(9.0, 11.0), P(12.0, 8.0), P(16.0, 4.0), P(11.6, 4.6), near(head, P(9.4, -1.8))], (1.8, 1.5), 1.7, sway=BOB)
    limbs.append(ear)
    limbs.append(ring(f"Lamp{k}", head, 5.6, -10.4, 1.3, a, (1.7, 1.7), step=0.6))
    blaze = rib(f"Mask{k}", core["name"], [P(0.5, -0.8), P(0.8, -5.0), P(0.8, -10.0), P(0.8, -15.0), P(0.8, -20.0), P(0.8, -25.0), P(0.9, -28.0)], (1.3, 1.1), 1.8, sway=BOB)
    limbs.append(blaze)
    membranes.append(K.web(head, blaze, 2, every=1.4))
    nose = shape(f"Nose{k}", core, [P(0.4, -32.4), P(2.0, -33.0), P(1.4, -35.4), P(0.4, -36.0)], (1.3, 1.0), 1.1, sway=BOB)
    limbs.append(nose)
    ruff = rib(f"Dome{k}", f"Pad{k}", [near(head, P(9.6, -14.6)), P(15.0, -13.0), P(22.0, -18.0), P(24.6, -26.0), P(22.0, -30.0), P(24.6, -36.0), P(20.0, -41.0), P(20.6, -48.0), P(14.0, -51.0), P(11.0, -58.0), P(5.0, -58.0), P(0.6, -65.0)], (1.7, 1.4), 1.7)
    neck = rib(f"Rim{k}", f"Pad{k}", [near(head, P(9.0, -16.6)), P(10.0, -20.0), P(8.4, -26.0), P(7.6, -33.0), P(5.6, -38.6), P(0.9, -40.6), P(0.8, -44.0), P(0.8, -48.0), P(0.8, -55.0), P(0.5, -64.0)], (1.3, 1.1), 1.7)
    limbs += [ruff, neck]
    membranes.append(K.web(ruff, neck, 2, every=1.3))
    coat = shape(f"Side{k}", ruff, [near(ruff, P(24.0, -30.0)), P(30.0, -38.0), P(33.0, -52.0), P(31.0, -66.0), P(33.0, -80.0), P(26.0, -74.0), P(22.0, -84.0), P(16.6, -72.0), P(18.0, -60.0), P(25.0, -50.0), P(27.0, -41.0)], (1.8, 1.5), 2.2)
    limbs.append(coat)
    leg = shape(f"Fore{k}", ruff, [near(ruff, P(5.4, -58.6)), P(4.0, -70.0), P(3.0, -82.0), P(11.6, -82.0), P(11.0, -70.0), near(ruff, P(11.0, -58.0))], (1.7, 1.4), 1.8)
    limbs.append(leg)
    prisms += K.plates(ruff, (0.34, 0.48, 0.62, 0.74), (0.5, 1.5, 2.8)) + K.plates(coat, (0.18, 0.30), (0.6, 1.6, 3.0))
for k in range(N):
    for part in (f"Horn{k}", f"Nose{k}", f"Fore{k}", f"Side{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it runs off, stops, and looks back at you.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a bark, with meaning.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "more ruff.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "both ears up.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "RoughCollie",
    "premise": "A dog with a very long nose and a very large white collar of fur. It wants you to follow it. It is not going to explain.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 11.6,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canis familiaris (rough collie)", "kept": ["a very long, narrow pale face", "high ears tipped over at the ends", "an enormous white ruff"],
              "changed": ["the heart on its brow", "one dog made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 64.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 11.0, "speed_ease": 0.3, "feel": "Run. Stop. Look back. Run."},
}
