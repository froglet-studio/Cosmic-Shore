"""The Symphalangus: a duet.

THE REAL ANIMAL (Symphalangus syndactylus): the siamang, the largest gibbon, black, of Sumatra and the Malay Peninsula. Under
its chin is a bare grey bag, which it blows up as big as its head. A pair sings together every morning for a quarter of an
hour, he one part and she the other, booming and barking, and it carries two miles. New pairs practise until they have it.

THE HYPERSEA'S: N = 2, one siamang from in front, hanging by two very long arms from its bough, singing, with the great bag
blown up under its chin.

PRISMS: 4 on each arm (8) + 1 on each side of the bag (2) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): the bag fills. You will hear it presently.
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
    bough = rib(f"Bough{k}", "Core", [near(core, P(0.0, -2.0)), P(12.0, 1.0), P(26.0, 2.0), P(40.0, 1.0), P(52.0, 4.0)], (2.0, 1.4), 3.6)
    under = rib(f"Under{k}", "Core", [near(core, P(0.0, -7.0)), P(12.0, -5.0), P(26.0, -4.4), P(40.0, -5.0), P(52.0, 3.0)], (1.8, 1.3), 3.6)
    limbs += [bough, under]
    membranes.append(K.web(bough, under, 2, every=3.4))
    head = rib(f"Pad{k}", "Core", [near(core, P(0.0, -21.0)), P(6.0, -21.4), P(11.4, -25.0), P(12.6, -32.0), P(9.6, -39.0), P(4.0, -42.0), P(0.5, -42.4)], (2.0, 1.7), 2.4, sway=BOB)
    mask = rib(f"Mask{k}", "Core", [near(core, P(0.0, -23.0)), P(0.6, -26.0), P(0.6, -32.4), P(3.4, -32.6), P(4.6, -34.6), P(3.4, -37.4), P(0.5, -38.0)], (1.8, 1.5), 1.8, sway=BOB)          # an open mouth, singing
    limbs += [head, mask]
    membranes.append(K.web(head, mask, 4, every=2.4))
    limbs.append(ring(f"Lamp{k}", head, 6.0, -28.6, 1.4, a, (1.6, 1.6)))
    bag = rib(f"Dish{k}", "Core", [near(core, P(0.0, -40.6)), P(5.0, -40.6), P(12.6, -43.0), P(17.0, -50.0), P(15.4, -58.0), P(9.0, -63.0), P(0.5, -64.0)], (2.2, 1.8), 2.4, sway=BOB)
    limbs.append(bag)
    side = rib(f"Side{k}", "Core", [near(core, P(0.0, -82.0)), P(9.0, -81.0), P(17.0, -74.0), P(22.6, -62.0), P(25.0, -50.0), P(21.0, -41.6), P(13.0, -36.6)], (2.0, 1.6), 3.0)
    hollow = rib(f"Fore{k}", "Core", [near(core, P(0.0, -66.0)), P(9.0, -65.4), P(17.4, -60.4), P(19.4, -51.0), P(17.0, -43.6), P(12.0, -39.4)], (1.8, 1.5), 3.0)          # the body, hollowed round the bag so that the bag shows
    limbs += [side, hollow]
    membranes.append(K.web(side, hollow, 4, every=3.2))
    arm = shape(f"Reach{k}", side, [P(16.0, -52.0), P(26.0, -40.0), P(34.0, -24.0), P(37.0, -6.0), P(35.0, 5.0), P(39.0, 7.4), P(42.6, 4.0), P(42.0, -8.0), P(39.0, -26.0), P(31.0, -44.0), P(21.0, -58.0)], (1.8, 1.4), 3.0)          # very long
    limbs.append(arm)
    leg = shape(f"Stride{k}", side, [P(16.0, -71.0), P(25.0, -68.0), P(31.0, -73.0), P(28.0, -83.0), P(19.0, -91.0), P(14.0, -89.6), P(22.0, -81.0), P(23.0, -75.6), P(12.0, -77.0)], (1.8, 1.4), 2.8)
    limbs.append(leg)
    K.splay(leg, a, 6.0)
    prisms += K.plates(arm, (0.62, 0.70, 0.78, 0.86), (0.6, 2.0, 4.2)) + K.plates(bag, (0.52,), (0.6, 2.0, 4.0)) + K.plates(leg, (0.30,), (0.6, 2.0, 4.0))
membranes += [K.web("Dish0", "Dish1", 5, every=2.8)]
for k in range(N):
    for part in (f"Reach{k}", f"Stride{k}"):
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebDish0Dish1"], 1.8)
for k in range(N):
    K.round_out(membranes, [f"WebPad{k}Mask{k}"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Mask{k}", "Dish{k}"]
FORMS = {
    "Time": K.form(limbs, N, "you will hear it presently.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "the bark.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the bag, as big as its head.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "very long arms.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Symphalangus",
    "premise": "A dark ape hanging by both long arms from a branch, singing, with a great round bag blown up under its chin. It carries two miles.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 8.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Symphalangus syndactylus (siamang)", "kept": ["a bag blown up under the chin", "very long arms, hanging", "a dark face, singing"],
              "changed": ["the heart at the bough, above it", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 46.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 5.4, "speed_ease": 1.4, "feel": "Swing, swing, and a great deal of noise."},
}
