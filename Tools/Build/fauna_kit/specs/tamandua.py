"""The Tamandua: come on, then.

THE REAL ANIMAL (Tamandua tetradactyla, the collared anteater): it has no teeth and a tongue forty centimetres long. When something frightens
it, it stands up on its back legs and its tail, throws both arms wide and stays like that. It looks like an offer of a hug. The arms
can tear open a termite nest, and it also smells much worse than a skunk.

THE HYPERSEA'S: N = 2, one anteater from in front, standing up with its arms thrown out: a small pale head with a long narrow snout and two round
ears, pale shoulders and arms, one big hooked claw on each hand, a black waistcoat over a pale belly, and pale back legs.

PRISMS: 1 on each ear (2) + 3 along each arm (6) + 2 down each leg (4) + 1 sting = 13.
MOTION (science): it stands with its arms out.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 100.0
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
    head = shape(f"Pad{k}", core, [P(0.4, 1.8), P(5.4, 1.2), P(9.0, -3.4), P(9.0, -9.0), P(5.6, -15.0), P(3.4, -23.0), P(2.6, -31.0), P(0.4, -33.0)], (2.2, 1.8), 2.0, sway=BOB)
    limbs.append(head)
    ear = shape(f"Horn{k}", head, [near(head, P(6.4, 0.4)), P(9.0, 5.0), P(14.0, 5.6), P(16.4, 0.4), P(14.4, -4.6), near(head, P(9.0, -5.0))], (2.0, 1.6), 1.8, sway=BOB)
    limbs.append(ear)
    limbs.append(ring(f"Lamp{k}", head, 5.4, -8.6, 1.3, a, (1.8, 1.8), step=0.7))
    top = rib(f"Side{k}", core["name"], [P(0.5, -36.0), P(8.0, -30.0), P(15.0, -27.0), P(25.0, -25.0), P(35.0, -19.0), P(43.0, -11.0), P(47.0, -3.0), P(43.0, 4.0), P(35.0, 3.0)], (2.0, 1.7), 2.6, sway=SWING)
    low = rib(f"Rim{k}", core["name"], [P(0.5, -38.4), P(9.0, -39.6), P(17.0, -38.0), P(27.0, -35.0), P(35.0, -28.0), P(40.0, -19.0), P(41.0, -10.0), P(41.6, -4.0), P(35.6, 2.0)], (1.8, 1.5), 2.6, sway=SWING)
    limbs += [top, low]
    membranes.append(K.web(top, low, 2, every=2.0))
    vest = rib(f"Mask{k}", f"Rim{k}", [near(low, P(14.0, -38.8)), P(16.0, -46.0), P(16.6, -55.0), P(17.0, -64.0), P(19.0, -71.0)], (2.0, 1.7), 2.6)
    limbs.append(vest)
    belly = shape(f"Neck{k}", core, [P(0.5, -40.0), P(4.6, -42.0), P(7.6, -50.0), P(8.6, -60.0), P(6.4, -70.0), P(0.5, -74.0)], (2.0, 1.6), 2.4)
    limbs.append(belly)
    leg = shape(f"Fore{k}", vest, [near(vest, P(18.0, -68.0)), P(24.0, -75.0), P(25.0, -85.0), P(23.0, -93.0), P(28.0, -99.0), P(13.0, -99.0), P(13.0, -90.0), P(9.0, -80.0), P(11.0, -73.0), near(vest, P(17.0, -65.0))], (2.0, 1.6), 2.4)
    limbs.append(leg)
    prisms += K.plates(ear, (0.86,), (0.5, 1.4, 2.6)) + K.plates(low, (0.36, 0.52, 0.68), (0.6, 1.8, 3.2)) + K.plates(leg, (0.20, 0.36), (0.6, 1.8, 3.2))
for k in range(N):
    for part in (f"Pad{k}", f"Horn{k}", f"Neck{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}", "Pad{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it stands with its arms out.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "both claws.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it leans back on its tail.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "arms wider.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Tamandua",
    "premise": "A small anteater in a black waistcoat, standing up with its arms wide open. It is not a hug. People keep making that mistake.",
    "role": "predator",
    "symmetry": N,
    "lead": 16.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Tamandua tetradactyla (collared anteater)", "kept": ["a long narrow snout", "arms thrown wide", "a black waistcoat"],
              "changed": ["the heart on its brow", "one anteater made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 50.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 0.6, "feel": "A slow climb, then a sudden stand."},
}
