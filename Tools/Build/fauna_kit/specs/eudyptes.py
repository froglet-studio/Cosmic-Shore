"""The Eudyptes: eyebrows, and a temper to go with them.

THE REAL ANIMAL (Eudyptes chrysocome): the southern rockhopper, one of the smallest penguins, with red eyes, a stout bill and a
yellow brow that ends in long loose plumes past the side of its head. It does not slide or waddle. It comes up a cliff out of a
storm surf in jumps, both feet together, and fights everybody on the way to its own nest.

THE HYPERSEA'S: N = 2, one rockhopper from in front, on its rock: a black spiked crown, plumes flung out from both brows, a
stout bill, flippers out, a bright belly and two pink feet.

PRISMS: 1 on each plume (2) + 2 on each flipper (4) + 2 down each side (4) + 1 on each foot (2) + 1 sting = 13.
MOTION (science): it shakes its head to show them off, and everybody else has to do it too.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 82.0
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


PLUME = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.4, "pow": 1.5}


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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(4.0, 6.0), P(6.0, 1.2), P(10.0, 4.6), P(11.4, -1.6), P(14.6, -7.0), P(14.8, -15.0), P(12.0, -22.0), P(9.0, -26.0)], (2.0, 1.7), 2.2, sway=BOB)
    mask = rib(f"Mask{k}", None, [P(0.4, -2.0), P(0.6, -8.0), P(3.4, -10.0), P(5.4, -14.0), P(4.4, -19.0), P(6.0, -24.0)], (1.7, 1.4), 2.4, sway=BOB)
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 4, every=2.4))
    limbs.append(ring(f"Lamp{k}", head, 9.4, -11.4, 1.7, a, (1.8, 1.8), step=1.0))
    limbs.append(shape(f"Bill{k}", core, [P(0.4, -10.6), P(2.6, -12.0), P(3.4, -16.0), P(1.8, -21.4), P(0.4, -23.4)], (2.6, 2.0), 1.8))
    for j, pts in enumerate((((7.0, -5.0), (12.0, -5.0), (20.0, -3.0), (32.0, -3.4), (22.0, -6.4), (12.0, -8.0)), ((11.0, -6.4), (19.0, -7.6), (28.0, -11.6), (35.0, -18.6), (25.0, -13.0), (16.0, -9.6)), ((12.0, -8.6), (18.0, -12.0), (24.0, -19.0), (27.0, -28.0), (19.6, -18.0), (14.0, -11.6)))):          # flung out from the brow
        limbs.append(shape(f"Tuft{k}_{j}", head, [near(head, P(*pts[0]))] + [P(*p) for p in pts[1:]], (2.2, 1.6), 2.4, sway=PLUME))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -28.0)), P(9.0, -28.0), P(16.0, -34.0), P(21.0, -46.0), P(22.0, -60.0), P(17.0, -72.0), P(0.5, -76.0)], (2.0, 1.6), 3.0)
    vest = rib(f"Vest{k}", "Core", [near(core, P(0.0, -33.0)), P(7.0, -33.4), P(12.0, -39.0), P(16.0, -49.0), P(16.6, -60.0), P(12.6, -68.6), P(0.5, -71.6)], (1.7, 1.4), 3.0)
    bib = rib(f"Bib{k}", "Core", [near(core, P(0.0, -36.0)), P(5.4, -36.6), P(9.4, -41.4), P(13.0, -50.6), P(13.4, -59.4), P(10.0, -66.0), P(0.5, -68.6)], (1.7, 1.4), 3.0)          # the belly, with the dark line round it
    limbs += [side, vest, bib]
    membranes.append(K.web(side, vest, 2, every=3.0))
    arm = shape(f"Reach{k}", side, [P(15.0, -33.6), P(24.0, -34.0), P(33.0, -42.0), P(40.0, -55.0), P(38.0, -60.0), P(30.0, -53.0), P(20.0, -45.0)], (1.8, 1.4), 2.8)
    limbs.append(arm)
    K.splay(arm, a, 6.0)
    foot = shape(f"Stride{k}", side, [P(5.0, -73.6), P(12.0, -73.0), P(17.0, -80.0), P(19.0, -85.0), P(13.6, -83.6), P(10.0, -87.0), P(7.0, -83.6), P(2.0, -85.0), P(4.0, -79.0)], (1.8, 1.4), 2.2)
    limbs.append(foot)
    prisms += K.plates(K.find(limbs, f"Tuft{k}_1"), (0.36,), (0.5, 1.8, 3.6)) + K.plates(arm, (0.18, 0.36), (0.6, 2.0, 4.0)) + K.plates(side, (0.44, 0.62), (0.6, 2.0, 4.0)) + K.plates(foot, (0.30,), (0.5, 1.6, 3.0))
membranes += [K.web("Bib0", "Bib1", 4, every=3.0)]
for k in range(N):
    for part in [f"Bill{k}", f"Reach{k}", f"Stride{k}"] + [f"Tuft{k}_{j}" for j in range(3)]:
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebBib0Bib1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Bill{k}"] + [f"Tuft{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "it shakes its head.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "the bill.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "another rock.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "longer plumes.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Eudyptes",
    "premise": "A small stout penguin with a spiked crown and long loose eyebrows flung out to both sides. It came up the cliff in jumps. It would like to discuss your being here.",
    "role": "predator",
    "symmetry": N,
    "lead": 7.0,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Eudyptes chrysocome (southern rockhopper penguin)", "kept": ["long loose plumes from the brow", "a stout bill", "it hops with both feet together"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 50.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.4, "feel": "Bounces. Argues."},
}
