"""The Eolophus: it is hanging upside down on purpose.

THE REAL ANIMAL (Eolophus roseicapilla, the galah): a pink and grey cockatoo that flocks in thousands across Australia. It slides down wet roofs, swings round wires, and plays in the rain. A pair bonds for life, and the young
are left together in a creche in one tree while the parents go for food.

THE HYPERSEA'S: N = 2, one from in front, perched: a pale low crest like a cap pushed back, a dark ring round each eye, a small round hooked beak, a full bright breast, dark grey wings folded at the
sides, and feet on a wire.

PRISMS: 4 on each side of the breast (8) + 2 on each wing (4) + 1 sting = 13.
MOTION (science): it goes round the wire once more.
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

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    for j, (r0, r1, z1) in enumerate(((2.4, 2.6, 10.6), (6.4, 8.6, 9.0), (10.0, 14.6, 5.6))):
        limbs.append(shape(f"Horn{j}{k}", core, [P(max(0.5, r0 - 1.8), 0.4 - j * 1.4), P(r1 - 2.6, z1 * 0.6), P(r1, z1), P(r1 + 1.0, z1 * 0.5), P(r0 + 1.8, -0.4 - j * 1.6)], (1.6, 1.3), 1.6, sway=BOB))
    head = rib(f"Pad{k}", None, [P(0.4, -1.0), P(7.0, -2.0), P(13.0, -5.0), P(16.6, -11.0), P(17.6, -19.0), P(18.6, -27.0)], (1.9, 1.6), 1.8, sway=BOB)
    inner = rib(f"Mask{k}", None, [P(0.4, -2.0), P(0.8, -5.0), P(0.9, -8.0), P(4.6, -10.0), P(6.6, -15.0), P(5.0, -21.0), P(0.9, -26.6)], (1.4, 1.2), 1.8, sway=BOB)
    limbs += [head, inner]
    membranes.append(K.web(head, inner, 2, every=1.3))
    limbs.append(ring(f"Lamp{k}", head, 10.8, -11.4, 1.7, a, (1.8, 1.8), step=0.7))
    beak = shape(f"Nose{k}", core, [P(0.4, -9.6), P(2.6, -10.6), P(4.4, -14.0), P(3.6, -18.0), P(1.6, -21.0), P(0.4, -23.0)], (1.7, 1.4), 1.4, sway=BOB)
    limbs.append(beak)
    breast = rib(f"Dome{k}", core["name"], [P(0.5, -30.0), P(9.0, -30.0), P(18.0, -30.6), P(20.6, -38.0), P(20.0, -48.0), P(15.0, -57.0), P(7.0, -62.0), P(0.5, -63.0)], (1.8, 1.5), 2.2)
    mid = rib(f"Rim{k}", core["name"], [P(0.5, -30.0), P(0.8, -34.0), P(0.8, -39.0), P(0.8, -44.0), P(0.8, -50.0), P(0.8, -56.0), P(0.5, -62.6)], (1.4, 1.2), 2.2)
    limbs += [breast, mid]
    membranes.append(K.web(breast, mid, 2, every=1.7))
    wing = rib(f"Side{k}", f"Dome{k}", [near(breast, P(19.4, -33.0)), P(26.0, -36.0), P(28.6, -46.0), P(26.0, -58.0), P(20.0, -70.0), P(14.0, -79.0)], (2.4, 2.0), 2.2)
    limbs.append(wing)
    for j, u in enumerate((5.0, 9.4)):
        limbs.append(shape(f"Fore{j}{k}", core, [P(u - 1.6, -63.6), P(u + 1.6, -63.6), P(u + 1.6, -71.6), P(u, -73.0), P(u - 1.6, -71.6)], (1.3, 1.0), 1.4))
    wire = shape(f"Cheek{k}", core, [P(0.6, -66.4), P(16.0, -66.4), P(38.0, -66.0), P(38.0, -68.4), P(16.0, -69.0), P(0.6, -69.0)], (1.5, 1.2), 2.2)
    limbs.append(wire)
    prisms += K.plates(breast, (0.42, 0.54, 0.66, 0.78), (0.5, 1.5, 2.8)) + K.plates(wing, (0.40, 0.62), (0.6, 1.6, 3.0))
for k in range(N):
    for part in [f"Nose{k}", f"Cheek{k}"] + [f"Horn{j}{k}" for j in range(3)] + [f"Fore{j}{k}" for j in range(2)]:
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}"]

K.stout_all(["Side#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it goes round the wire once more.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a nip, for fun.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the whole flock, on one wire.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the crest goes up.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Eolophus",
    "premise": "A pink and grey cockatoo that plays. It slides down things that slope and swings on things that do not. There is no reason. That is the reason.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 11.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Eolophus roseicapilla (galah)", "kept": ["a low pale crest", "a dark ring round each eye", "a small round hooked beak"],
              "changed": ["the heart at the root of its crest", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 60.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 12.0, "speed_ease": 0.3, "feel": "Round, round, let go."},
}
