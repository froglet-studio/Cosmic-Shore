"""The Pogona: the beard.

THE REAL ANIMAL (Pogona vitticeps): the central bearded dragon, a lizard of the Australian desert as long as a forearm. When
something annoys it, it opens its mouth, swells its throat and turns the whole spiny beard black. When something larger annoys
it, it lifts one hand and waves it slowly round in a circle, which means that it is very sorry.

THE HYPERSEA'S: N = 2, one bearded dragon from in front, up on its arms on a rock: a wide flat wedge of a head, a yellow
mouth, and round the throat a great fan of spines.

PRISMS: 1 on each cheek (2) + 3 on each side of the beard (6) + 2 on each arm (4) + 1 sting = 13.
MOTION (science): it bobs its head twice. That was a statement.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 68.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.4), P(6.0, 0.6), P(12.0, -2.0), P(17.0, -7.6), P(23.0, -13.0), P(19.0, -17.4), P(9.0, -20.4), P(0.5, -21.0)], (2.0, 1.7), 2.6, sway=BOB)          # a wide wedge
    mask = rib(f"Mask{k}", None, [P(0.4, -1.8), P(0.5, -6.0), P(0.6, -11.4), P(5.0, -11.6), P(11.0, -13.0), P(15.6, -14.4), P(9.0, -16.6), P(0.5, -17.0)], (1.6, 1.3), 2.2, sway=BOB)          # the mouth
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 4, every=2.4))
    limbs.append(ring(f"Lamp{k}", head, 11.6, -7.0, 1.9, a, (1.6, 1.6)))
    arc = [(24.0 * math.cos(q), -15.0 - 24.0 * math.sin(q)) for q in (0.10, 0.40, 0.70, 1.0, 1.3)]
    beard = shape(f"Beard{k}", head, [P(20.0, -15.6)] + [P(*q) for q in arc] + [P(0.5, -39.0), P(0.5, -22.6), P(9.4, -22.0)], (1.8, 1.4), 3.4)
    limbs.append(beard)
    for j in range(7):          # the beard: spines all round
        q = 0.02 + 0.235 * j
        c, s, w = math.cos(q), math.sin(q), 0.115
        limbs.append(shape(f"Quill{k}_{j}", beard, [P(23.4 * math.cos(q - w), -15.0 - 23.4 * math.sin(q - w)), P(34.0 * c, -15.0 - 34.0 * s), P(max(0.4, 23.4 * math.cos(q + w)), -15.0 - 23.4 * math.sin(q + w))], (1.6, 1.2), 4.4))
    for j, (r, z, u, v) in enumerate(((21.6, -10.4, 31.0, -6.0), (19.0, -8.0, 26.6, -1.0))):          # spines behind the ear
        limbs.append(shape(f"Spine{k}_{j}", head, [P(r, z), P(u, v), P(r + 1.0, z - 3.4)], (1.6, 1.2), 3.0))
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -44.0)), P(14.0, -43.0), P(23.0, -48.0), P(26.0, -57.0), P(19.0, -64.0), P(0.5, -66.0)], (2.0, 1.6), 3.4)
    limbs.append(side)
    arm = shape(f"Reach{k}", side, [P(20.0, -45.6), P(33.0, -44.0), P(43.0, -49.0), P(43.0, -58.0), P(45.0, -65.0), P(52.0, -67.0), P(51.0, -71.0), P(38.0, -71.0), P(37.0, -59.0), P(33.0, -53.6), P(23.0, -55.0)], (1.8, 1.4), 2.8)          # up on its elbows
    limbs.append(arm)
    K.splay(arm, a, 6.0)
    for j, (r, z) in enumerate(((57.0, -64.0), (59.0, -69.0), (56.0, -74.0), (48.0, -76.0))):          # toes
        limbs.append(rib(f"Digit{k}_{j}", f"Reach{k}", [near(arm, P(47.0, -69.0)), P((47.0 + r) / 2, (-68.6 + z) / 2 + 0.6), P(r, z)], (2.2, 1.2), 2.6))
    prisms += K.plates(head, (0.34,), (0.6, 2.0, 4.0)) + K.plates(beard, (0.12, 0.24, 0.36), (0.6, 2.0, 4.0)) + K.plates(arm, (0.18, 0.36), (0.6, 2.0, 4.0))
membranes += [K.web("Side0", "Side1", 5, every=3.6)]
for k in range(N):
    for part in [f"Beard{k}", f"Spine{k}_0", f"Spine{k}_1", f"Reach{k}"] + [f"Quill{k}_{j}" for j in range(7)]:
        K.fill(part, limbs, membranes, prisms)
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 0.9)
K.round_out(membranes, ["WebSide0Side1"], 0.7)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Beard{k}", "Spine{k}_0", "Spine{k}_1"] + [f"Quill{{k}}_{j}" for j in range(7)]
FORMS = {
    "Time": K.form(limbs, N, "two nods. That was a statement.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "the spines, all of them.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the beard, out.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a wave, slowly, round.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Pogona",
    "premise": "A lizard up on its elbows with its mouth open and a great fan of spines round its throat. If you are bigger than it is, it will wave.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 7.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pogona vitticeps (bearded dragon)", "kept": ["a fan of spines round the throat", "a wide wedge of a head", "up on its elbows"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 34.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 2.0, "feel": "Two nods, then a rush."},
}
