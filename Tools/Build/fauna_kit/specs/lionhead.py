"""The Lionhead: a rabbit that heard about lions.

THE REAL ANIMAL (Oryctolagus cuniculus, the lionhead rabbit): from Belgium, where somebody was trying for a long-haired dwarf and got
one with short hair on the body and a mane all round the head. One gene does it. It weighs less than two bags of sugar, thumps the
floor with a hind foot when it is cross, and jumps straight up and twists in the air when it is happy. That jump is called a binky.

THE HYPERSEA'S: N = 2, one rabbit from in front: two short thick upright ears, a great ragged mane standing out right round a small
face, a split lip and two front teeth, whiskers, a small round body and two long hind feet.

PRISMS: 1 on each ear (2) + 4 down each side of the mane (8) + 1 on each foot (2) + 1 sting = 13.
MOTION (science): a binky.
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

import math as m
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    head = shape(f"Pad{k}", core, [P(0.5, 1.8), P(6.0, 1.4), P(11.0, -2.0), P(13.0, -8.0), P(12.0, -14.0), P(6.6, -17.4), P(2.6, -15.0), P(0.5, -15.0)], (2.0, 1.6), 2.2, sway=BOB)
    limbs.append(head)
    ear = shape(f"Horn{k}", head, [near(head, P(3.0, 1.8)), P(3.0, 10.0), P(6.0, 19.0), P(10.0, 21.6), P(13.0, 17.0), P(13.0, 7.0), near(head, P(9.0, -0.4))], (2.0, 1.6), 2.4, sway=BOB)
    limbs.append(ear)
    limbs.append(ring(f"Lamp{k}", head, 8.4, -8.0, 1.9, a, (2.0, 2.0), step=1.0))
    lip = shape(f"Lip{k}", core, [P(0.7, -19.0), P(4.0, -19.6), P(8.0, -21.6), P(8.0, -25.6), P(4.0, -27.0), P(0.9, -24.6)], (2.0, 1.6), 1.8, sway=BOB)
    limbs.append(lip)
    limbs.append(rib(f"Whisk{k}", f"Lip{k}", [near(lip, P(8.0, -23.0)), P(15.0, -22.6), P(22.0, -25.0)], (1.0, 0.6), 1.8, sway=BOB))
    nose = shape(f"Nose{k}", core, [P(0.4, -16.4), P(2.4, -16.6), P(0.4, -18.4)], (2.4, 2.0), 1.2, sway=BOB)
    limbs.append(nose)
    n = 17
    pt = lambda j, big, small: P(max(0.5, (big if j % 2 else small) * m.sin(m.radians(34 + 146.0 * j / n))), -14.0 + (big if j % 2 else small) * m.cos(m.radians(34 + 146.0 * j / n)))
    mane = rib(f"Side{k}", f"Pad{k}", [near(head, P(10.0, -1.0))] + [pt(j, 34.0, 25.0) for j in range(n)] + [P(0.5, -42.0)], (2.0, 1.6), 2.6, sway=BOB)
    rim = rib(f"Rim{k}", f"Pad{k}", [near(head, P(12.4, -5.0)), P(16.0, -8.0), P(17.0, -15.0), P(15.6, -23.0), P(11.0, -29.0), P(5.0, -31.6), P(0.5, -32.0)], (1.6, 1.3), 2.6, sway=BOB)
    limbs += [mane, rim]
    membranes.append(K.web(mane, rim, 2, every=2.2))
    body = shape(f"Neck{k}", core, [P(0.5, -47.0), P(8.0, -46.0), P(16.0, -44.0), P(21.0, -52.0), P(22.0, -62.0), P(17.0, -70.0), P(8.0, -73.0), P(0.5, -73.0)], (2.0, 1.6), 2.6)
    limbs.append(body)
    foot = shape(f"Fore{k}", body, [near(body, P(17.6, -69.2)), P(25.0, -70.0), P(29.0, -76.0), P(25.0, -81.6), P(12.0, -82.0), P(6.0, -78.6), near(body, P(8.6, -72.8))], (2.0, 1.6), 2.2)
    limbs.append(foot)
    prisms += K.plates(mane, (0.36, 0.50, 0.64, 0.78), (0.6, 1.6, 3.2)) + K.plates(body, (0.46,), (0.6, 1.8, 3.4)) + K.plates(foot, (0.36,), (0.6, 1.6, 3.2))
for k in range(N):
    for part in (f"Pad{k}", f"Horn{k}", f"Lip{k}", f"Nose{k}", f"Neck{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}", "Lip{k}", "Whisk{k}"]
FORMS = {
    "Time": K.form(limbs, N, "a binky.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "it thumps.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "two bags of sugar.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "more mane.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Lionhead",
    "premise": "A very small rabbit with the mane of a lion. It thumps the floor when it is cross and leaps straight up when it is not. Nobody has told it.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 22.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Oryctolagus cuniculus (lionhead rabbit)", "kept": ["a mane right round the face", "upright ears", "a split lip"],
              "changed": ["the heart on its brow", "one rabbit made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 58.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 7.6, "speed_ease": 0.4, "feel": "Hop, hop, then straight up with a twist."},
}
