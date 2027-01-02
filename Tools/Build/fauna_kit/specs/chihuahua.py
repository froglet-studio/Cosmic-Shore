"""The Chihuahua: it is not shaking because it is afraid. You should be.

THE REAL ANIMAL (Canis familiaris, the Chihuahua): the smallest dog there is, named after the Mexican state where travellers
bought it. Its line really does go back to the dogs that were here before Columbus. It has a skull like an apple, sometimes with a
soft place in the top of it that never closes, eyes nearly as big as a person's, and ears it has not grown into and never will.

THE HYPERSEA'S: N = 2, one dog from in front, standing its ground: two huge ears leaning outward, a round apple of a head, great
wide-set eyes, a tiny sharp muzzle, a thin neck, a narrow chest and legs like twigs.

PRISMS: 2 on each cheek (4) + 1 on each side of the chest (2) + 2 down each leg (4) + 1 on each foot (2) + 1 sting = 13.
MOTION (science): it trembles, at about eight times a second.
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(6.0, 1.4), P(12.0, -1.0), P(17.6, -6.4), P(20.0, -14.0), P(18.0, -22.0), P(12.0, -27.4), P(7.6, -31.0), P(5.6, -36.0), P(0.5, -38.4)], (2.0, 1.7), 2.4, sway=BOB)
    limbs.append(head)
    ear = shape(f"Horn{k}", head, [near(head, P(10.4, -0.4)), P(14.0, 7.0), P(21.0, 14.0), P(30.0, 19.0), P(36.0, 19.6), P(35.0, 11.0), P(31.0, 2.0), P(25.6, -6.0), near(head, P(19.4, -11.4))], (2.0, 1.6), 2.6, sway=BOB)
    limbs.append(ear)
    limbs.append(ring(f"Lamp{k}", head, 11.4, -14.0, 3.5, a, (2.2, 2.2), step=1.0))
    nose = shape(f"Nose{k}", core, [P(0.4, -29.4), P(2.8, -29.6), P(2.2, -32.0), P(0.4, -33.2)], (3.4, 2.8), 1.5, sway=BOB)
    limbs.append(nose)
    cut = rib(f"Lip{k}", "Core", [near(core, P(0.0, -34.4)), P(2.4, -35.4), P(4.6, -33.8), P(6.4, -30.4)], (2.4, 2.0), 1.8, sway=BOB)
    limbs.append(cut)
    chest = shape(f"Side{k}", core, [P(0.5, -43.0), P(5.4, -42.0), P(7.6, -46.0), P(13.0, -51.0), P(15.0, -58.0), P(12.4, -64.0), P(6.0, -68.0), P(0.5, -69.0)], (2.0, 1.6), 2.6)
    limbs.append(chest)
    leg = shape(f"Fore{k}", chest, [near(chest, P(14.4, -59.6)), P(14.6, -68.0), P(13.0, -78.0), P(16.6, -86.0), P(10.6, -88.0), P(7.0, -85.6), P(9.0, -77.0), P(9.4, -70.0), near(chest, P(9.6, -66.0))], (2.0, 1.6), 2.6)
    limbs.append(leg)
    prisms += K.plates(head, (0.46, 0.60), (0.6, 1.8, 3.4)) + K.plates(chest, (0.36,), (0.6, 1.8, 3.4)) + K.plates(leg, (0.14, 0.27, 0.40), (0.6, 1.8, 3.2))
membranes.append(K.web("Pad0", "Pad1", 5, every=2.8))
for k in range(N):
    for part in (f"Horn{k}", f"Nose{k}", f"Side{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebPad0Pad1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}", "Lip{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it trembles.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "teeth, very small.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a larger opinion.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "it is behind you.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Chihuahua",
    "premise": "A very small dog with ears like sails and eyes like lamps. It is trembling. It has never once in its life thought of itself as a small dog.",
    "role": "predator",
    "symmetry": N,
    "lead": 20.0,
    "sway_hz": 2.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Canis familiaris (Chihuahua)", "kept": ["huge ears", "an apple skull", "enormous eyes", "twig legs"],
              "changed": ["the heart on its brow", "one dog made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 56.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 8.0, "speed_ease": 0.6, "feel": "Fast, high-pitched, sudden."},
}
