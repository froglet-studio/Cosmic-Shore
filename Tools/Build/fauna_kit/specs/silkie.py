"""The Silkie: somebody has knitted a hen.

THE REAL ANIMAL (Gallus domesticus, the Silkie): its feathers lack the little hooks that hold a feather flat, so it feels like silk
and cannot fly at all. Marco Polo wrote of hens in China with hair like cats. Under the fluff its skin and bones are blue-black, and
it has five toes where other hens have four. It will hatch anything: ducks, quails, a doorknob.

THE HYPERSEA'S: N = 2, one hen from in front: a great round puff of down on the head with a small dark face and a short beak under
it, a beard of fluff below, a body like a ball of wool, and feet lost in feathers.

PRISMS: 2 on each side of the puff (4) + 4 down each side of the body (8) + 1 sting = 13.
MOTION (science): it fluffs up.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 88.0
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

import math as m
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def lumps(name, cz, rx, rz, a0, a1, n, first, last, parent, step=2.6):
        out = rib(name, parent, first + [P(max(0.5, rx * (1.0 if j % 2 else 0.86) * m.sin(m.radians(a0 + (a1 - a0) * j / n))), cz + rz * (1.0 if j % 2 else 0.86) * m.cos(m.radians(a0 + (a1 - a0) * j / n))) for j in range(n + 1)] + last, (1.8, 1.4), step, sway=BOB)
        inn = rib(name + "Rim", parent, first + [P(max(0.5, max(0.5, rx * 0.03) * m.sin(m.radians(a0 + (a1 - a0) * j / 5))), cz + rz * 0.5 * m.cos(m.radians(a0 + (a1 - a0) * j / 5))) for j in range(6)] + last, (1.4, 1.1), step, sway=BOB)
        limbs.extend([out, inn])
        membranes.append(K.web(out, inn, 2, every=2.4))
        return out
    puff = lumps(f"Pad{k}", -7.0, 23.0, 12.4, 10, 126, 9, [P(0.4, 2.6)], [], None)
    eye_ = shape(f"Bead{k}", core, [P(5.4, -21.6), P(8.0, -20.0), P(11.0, -21.6), P(11.0, -25.0), P(8.0, -26.6), P(5.4, -25.0)], (2.2, 1.8), 1.5, sway=BOB)
    limbs.append(eye_)
    limbs.append(ring(f"Lamp{k}", eye_, 8.2, -23.3, 1.4, a, (1.7, 1.7), step=0.9))
    beak = shape(f"Dome{k}", core, [P(0.4, -21.0), P(2.8, -22.0), P(3.4, -26.0), P(1.8, -30.0), P(0.4, -32.4)], (2.6, 2.0), 1.7, sway=BOB)
    limbs.append(beak)
    muff = shape(f"Lip{k}", core, [P(0.4, -35.4), P(4.0, -33.4), P(9.0, -30.4), P(15.0, -28.6), P(18.6, -31.6), P(16.6, -34.6), P(17.0, -38.4), P(12.0, -38.4), P(9.0, -42.4), P(5.0, -40.4), P(0.4, -43.4)], (2.0, 1.6), 2.2, sway=BOB)
    limbs.append(muff)
    body = lumps(f"Side{k}", -62.0, 33.0, 18.0, 14, 172, 11, [P(0.4, -46.0)], [P(0.4, -79.0)], core["name"], 3.0)
    foot = shape(f"Fore{k}", core, [P(4.0, -78.0), P(9.0, -78.4), P(17.0, -79.6), P(22.0, -84.6), P(18.0, -84.6), P(17.0, -88.4), P(12.6, -86.0), P(9.6, -89.4), P(6.6, -86.0), P(3.0, -87.0)], (2.0, 1.6), 2.2)
    limbs.append(foot)
    prisms += K.plates(puff, (0.68, 0.86), (0.6, 1.8, 3.6)) + K.plates(body, (0.34, 0.50, 0.66, 0.80), (0.6, 2.0, 4.0))
for k in range(N):
    for part in (f"Bead{k}", f"Dome{k}", f"Lip{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Bead{k}", "Lamp{k}", "Dome{k}", "Lip{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it fluffs up.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "it pecks.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "still only a hen.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "all of it fluff.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Silkie",
    "premise": "A hen that has come out as a cushion. It cannot fly and does not seem to mind. If you leave anything round lying about, it will sit on it.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 10.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Gallus domesticus (Silkie)", "kept": ["a round puff on the head", "a body like a ball of wool", "feathered feet"],
              "changed": ["the heart on its brow", "one hen made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 40.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.2, "feel": "Bustles. All fluff and no hurry."},
}
