"""The Husky: an opinion.

THE REAL ANIMAL (Canis familiaris, the Siberian Husky): a sled dog bred by the Chukchi, light, quick and able to run a hundred
miles a day for days on end on very little food. It wears a dark cap that comes down in a point between the eyes, over a
white face, and one eye may be blue. It does not bark much. It talks, at length, and it does not agree with you.

THE HYPERSEA'S: N = 2, one husky from in front, sitting: a dark cap over a bright mask, two spots over the eyes, sharp ears,
a bright chest, and its mouth open to say something.

PRISMS: 1 on each ear (2) + 1 on each cheek (2) + 4 down each side (8) + 1 sting = 13.
MOTION (science): it is telling you about its day.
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
    P = lambda r, z, a=a: K.polar(r, a, z)
    rim = rib(f"Pad{k}", None, [P(0.3, 1.8), P(6.0, 1.6), P(12.0, -1.0), P(16.4, -8.0), P(18.0, -16.0), P(16.6, -22.0), P(13.0, -29.0), P(9.4, -33.0), P(8.0, -34.0)], (2.0, 1.7), 2.6, sway=BOB)
    # the bright mask: up over each eye in a round arch, down to a point between them
    mask = rib(f"Mask{k}", "Core", [near(core, P(0.0, -18.0)), P(2.2, -15.4), P(4.4, -9.4), P(7.6, -7.0), P(10.6, -9.0), P(12.0, -13.6), P(13.0, -17.6), P(10.0, -22.4), P(6.6, -25.0)], (1.8, 1.5), 2.4, sway=BOB)
    cap = rib(f"Cap{k}", None, [P(0.4, -1.8), P(0.5, -6.0), P(0.6, -14.0), P(2.6, -8.6), P(4.6, -5.0), P(8.4, -4.0), P(12.4, -6.6), P(14.4, -12.0), P(15.8, -17.0), P(13.0, -22.0), P(9.0, -26.4)], (1.8, 1.5), 2.4, sway=BOB)          # the cap ends in a point between the eyes
    limbs += [rim, cap, mask]
    membranes.append(K.web(rim, cap, 3, every=2.6))
    jaw = rib(f"Jaw{k}", "Core", [near(core, P(0.0, -18.0)), P(2.6, -18.6), P(4.4, -21.0), P(5.4, -24.6), P(6.6, -25.0)], (1.4, 1.1), 2.0, sway=BOB)
    limbs.append(jaw)
    membranes.append(K.web(mask, jaw, 3, every=2.4))
    limbs.append(ring(f"Lamp{k}", mask, 7.4, -12.6, 1.2, a, (1.6, 1.6)))
    limbs.append(shape(f"Muzzle{k}", core, [P(0.5, -19.6), P(2.6, -20.6), P(5.6, -25.4), P(6.6, -29.0), P(4.0, -30.0), P(0.5, -28.0)], (1.8, 1.4), 1.8))          # a long snout, coming at you
    limbs.append(shape(f"Tongue{k}", core, [P(0.5, -30.0), P(2.6, -31.4), P(2.8, -36.4), P(0.5, -38.4)], (1.8, 1.4), 1.8))
    limbs.append(shape(f"Nose{k}", core, [P(0.4, -21.0), P(2.8, -21.2), P(2.2, -23.6), P(0.4, -24.6)], (2.4, 1.8), 1.2))
    limbs.append(shape(f"Ear{k}", rim, [P(4.6, 0.8), P(7.0, 8.0), P(10.6, 13.4), P(14.6, 6.0), P(16.4, -4.0), P(13.4, -5.0)], (1.8, 1.4), 2.2))
    cape = rib(f"Side{k}", "Core", [near(core, P(0.0, -33.4)), P(9.0, -31.0), P(17.0, -34.0), P(21.0, -44.0), P(22.0, -58.0), P(24.0, -68.0), P(23.0, -78.0)], (2.0, 1.6), 3.2)
    bib = rib(f"Fore{k}", "Core", [near(core, P(0.0, -36.0)), P(7.0, -36.0), P(12.0, -40.0), P(12.6, -50.0), P(9.0, -60.0), P(10.0, -78.0)], (1.8, 1.5), 3.2)
    leg = rib(f"Stride{k}", "Core", [near(core, P(0.0, -58.0)), P(1.4, -62.0), P(2.6, -68.0), P(2.0, -78.6)], (1.7, 1.4), 3.0)
    seam = rib(f"Seam{k}", "Core", [near(core, P(0.0, -34.6)), P(8.0, -33.6), P(14.0, -37.6), P(15.0, -50.0), P(13.0, -62.0), P(13.6, -78.0)], (1.7, 1.4), 3.4)
    limbs += [cape, seam, bib, leg]
    membranes.append(K.web(cape, seam, 3, every=3.4))
    membranes.append(K.web(bib, leg, 4, every=3.2))
    tail_ = shape(f"Vane{k}", cape, [P(22.0, -60.0), P(30.0, -58.0), P(36.0, -64.0), P(37.0, -73.0), P(31.0, -79.0), P(24.0, -78.0)], (1.7, 1.3), 2.8)          # haunch
    limbs.append(tail_)
    K.splay(tail_, a, -5.0)
    prisms += K.plates(K.find(limbs, f"Ear{k}"), (0.80,), (0.6, 2.0, 4.0)) + K.plates(rim, (0.52,), (0.6, 2.0, 3.8)) + K.plates(cape, (0.24, 0.38, 0.52), (0.6, 2.0, 4.2)) + K.plates(tail_, (0.40,), (0.6, 2.0, 4.0))
for k in range(N):
    for part in (f"Muzzle{k}", f"Tongue{k}", f"Nose{k}", f"Ear{k}", f"Vane{k}"):
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebFore0Stride0", "WebFore1Stride1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}", "Ear{k}"]
FORMS = {
    "Time": K.form(limbs, N, "about its day.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "sharp ears.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a hundred miles.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "at length.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Husky",
    "premise": "A dog in a dark cap with a bright mask that comes to a point between the eyes. It has something to say, and it is going to say all of it.",
    "role": "predator",
    "symmetry": N,
    "lead": 16.6,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canis familiaris (Siberian Husky)", "kept": ["a dark cap over a bright mask", "sharp ears standing up", "a bright chest"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 54.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 1.6, "feel": "Straight on, for ever, talking."},
}
