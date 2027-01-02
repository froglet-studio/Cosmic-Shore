"""The Histrionicus: nobody told it that water could be calm.

THE REAL ANIMAL (Histrionicus histrionicus, the harlequin duck): it lives in white water and rides it for fun, and most old ones have several mended bones. It squeaks, so sailors called it the sea mouse. Hens come back to the same stream
all their lives, and the drake follows.

THE HYPERSEA'S: N = 2, one seen from above, wings half open: a dark head with a white crescent by the bill, a white dot behind each eye and a white streak down each side of the neck, a white ring round the
neck, a white bar in front of each wing, two long white stripes down a dark back, and a short pointed tail.

PRISMS: 5 along each wing (10) + 1 on each back stripe (2) + 1 sting = 13.
MOTION (science): it bounces, and bounces.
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
    P = K.aloft(a)
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(3.6, -1.0), P(5.0, -6.0), P(9.0, -11.0), P(11.4, -18.0), P(10.4, -26.0), P(8.0, -32.0)], (2.1, 1.8), 1.7, sway=BOB)
    limbs.append(head)
    bill = shape(f"Nose{k}", core, [P(0.4, -0.8), P(2.6, -1.4), P(3.4, -5.6), P(2.4, -8.0), P(0.4, -8.6)], (1.5, 1.2), 1.4, sway=BOB)
    limbs.append(bill)
    limbs.append(shape(f"Mask{k}", core, [P(1.2, -10.6), P(4.4, -9.8), P(7.8, -13.0), P(8.8, -18.0), P(6.0, -16.4), P(2.6, -14.0)], (1.5, 1.2), 1.4, sway=BOB))
    limbs.append(ring(f"Dome{k}", head, 7.6, -22.4, 1.5, a, (1.7, 1.7), step=0.6))
    collar = shape(f"Rim{k}", core, [P(0.5, -34.6), P(4.6, -33.8), P(9.0, -32.6), P(9.6, -35.4), P(5.0, -37.4), P(0.5, -38.2)], (1.6, 1.3), 1.6)
    limbs.append(collar)
    body = rib(f"Side{k}", f"Pad{k}", [near(head, P(8.4, -31.6)), P(14.0, -40.0), P(17.6, -51.0), P(17.6, -63.0), P(13.0, -75.0), P(6.6, -84.0), P(0.6, -90.0)], (2.0, 1.7), 2.0)
    limbs.append(body)
    bar = shape(f"Band{k}", body, [near(body, P(13.6, -39.4)), P(11.0, -44.0), P(8.0, -50.0), P(10.0, -51.6), P(14.0, -48.0), near(body, P(16.0, -46.4))], (1.5, 1.2), 1.6)
    limbs.append(bar)
    stripe = shape(f"Hind{k}", core, [P(3.0, -46.0), P(6.0, -50.0), P(8.6, -58.0), P(9.0, -67.0), P(6.4, -77.0), P(5.8, -68.0), P(5.0, -59.0), P(3.4, -52.0)], (1.5, 1.2), 1.8)
    limbs.append(stripe)
    wing = rib(f"Fore{k}", f"Side{k}", [near(body, P(16.0, -46.0)), P(24.0, -43.0), P(34.0, -46.0), P(44.0, -54.0), P(52.0, -66.0)], (2.0, 1.7), 2.1)
    limbs.append(wing)
    hem = rib(f"Fan{k}", f"Side{k}", [near(body, P(17.4, -62.0)), P(24.0, -64.0), P(33.0, -65.6), P(42.0, -67.0), P(51.6, -67.0)], (1.4, 1.1), 2.1)
    limbs.append(hem)
    membranes.append(K.web(wing, hem, 2, every=1.8))
    prisms += K.plates(wing, (0.22, 0.38, 0.54, 0.70, 0.86), (0.5, 1.5, 2.8)) + K.plates(stripe, (0.3,), (0.5, 1.4, 2.6))
for k in range(N):
    for part in (f"Nose{k}", f"Mask{k}", f"Dome{k}", f"Rim{k}", f"Band{k}", f"Hind{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Nose{k}", "Fan{k}"]

K.stout_all(["Side#", "Pad#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it bounces, and bounces.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a squeak and a nip.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder and floatier.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "wings wide.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Histrionicus",
    "premise": "A small dark duck with white marks put on by somebody with a ruler and a sense of humour. It is in the rapids. It is having a lovely time.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Histrionicus histrionicus (harlequin duck)", "kept": ["a white crescent at the bill and a white dot behind the eye", "a white ring round the neck", "white stripes down a dark back"],
              "changed": ["the heart at its bill", "one duck made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 78.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 10.0, "speed_ease": 0.35, "feel": "Bounce. Squeak. Bounce."},
}
