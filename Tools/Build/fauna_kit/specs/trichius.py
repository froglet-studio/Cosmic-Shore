"""The Trichius: two bee beetles, tail to tail.

THE REAL ANIMAL (Trichius fasciatus): a beetle that has gone to a great deal of trouble to be a bumblebee. It is furry all over, it has the stripes, it buzzes, it bumbles, and it sits in the middle of a thistle with its face in it for hours. It spends two years as a grub in a rotten birch for the sake of a few weeks of this. The one thing it has not managed is the wings, which stick out from under the cases when it lands, and have to be tucked in.

THE HYPERSEA'S: N = 2. Two broad square-shouldered beetles seen from above, tails to the heart, facing out, three solid bands reaching in from the edge of each wing case and stopping short of an open seam, a round furred solid collar, a small square head, short feelers ending in fans, and long hairy legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): bumble. Face in a thistle.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -94.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

WALK = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.2, "pow": 1.4}
WAG = {"dir": [0, 1, 0], "amp": 8.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = K.domed(a, -8.0, 23.0, 16.0, droop=0.8, vane=0)          # drawn from above, then lifted: a domed back, legs bent down
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5.0, c + 10.0), P(12.0, c + 13.0), P(15.0, c + 19.0), P(30.0, c + 23.0), P(46.0, c + 23.6), P(58.0, c + 20.0), P(62.0, c + 13.0), P(70.0, c + 16.0), P(79.0, c + 11.0), P(84.0, c + 6.0), P(94.0, c + 5.6), P(96.0, c)], (2.8, 1.8), 5.0)          # one edge: tail, wing case, collar, head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5.0, c - 10.0), P(12.0, c - 13.0), P(15.0, c - 19.0), P(30.0, c - 23.0), P(46.0, c - 23.6), P(58.0, c - 20.0), P(62.0, c - 13.0), P(70.0, c - 16.0), P(79.0, c - 11.0), P(84.0, c - 6.0), P(94.0, c - 5.6), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(21.0, -9.7, -8.0), V(46.2, -13.0, -8.0), V(71.4, -7.8, -8.0), P(84.0, -8.0)], (1.6, 1.0), 9.0, normal=out))          # the belly: what is under the back when it is seen from the side
    limbs.append(rib(f"Belt{k}", f"Fore{k}", [min((K.along(top, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 46.2)), V(46.2, -13.0, -8.0), min((K.along(low, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 46.2))], (1.4, 1.4), 9.0, normal=out))          # and a hoop under it, so the belly hangs from both sides
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.62)[0], P(59.0, c), P(36.0, c), P(14.0, c)], (1.8, 1.8), 14.0, normal=out))          # the back of the collar and the open seam
    a = rib(f"Case{k}", f"Fore{k}", [K.along(top, t)[0] for t in (0.635, 0.70, 0.77, 0.83)], (1.4, 1.4), 7.0, normal=out)          # a round furred collar, solid
    b = rib(f"CaseIn{k}", f"Hind{k}", [K.along(low, t)[0] for t in (0.655, 0.715, 0.78, 0.84)], (1.4, 1.4), 7.0, normal=out)
    limbs += [a, b]
    membranes.append(K.web(a, b, 3))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        for q, (t0, t1, r0, r1) in enumerate(((0.215, 0.265, 17.0, 22.0), (0.325, 0.385, 31.0, 37.0), (0.455, 0.53, 45.0, 53.0))):          # three solid bands from the edge, stopping short of the seam
            x = rib(f"Bar{k}_{i}_{q}", f"{name}{k}", [K.along(side, t0)[0], P(r0, c + s * 5.0)], (1.3, 1.3), 9.0, normal=out)
            y = rib(f"BarIn{k}_{i}_{q}", f"{name}{k}", [K.along(side, t1)[0], P(r1, c + s * 4.0)], (1.3, 1.3), 9.0, normal=out)
            limbs += [x, y]
            membranes.append(K.web(x, y, 2))
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [K.along(side, 0.95)[0], P(99.0, c + s * 9.0), P(107.0, c + s * 13.0)], (1.4, 4.0), 4.0, normal=out, sway=WAG))          # a short feeler ending in a fan
        for q, (t, r0, z0, dr) in enumerate(((0.36, 34.0, 23.0, -10.0), (0.55, 55.0, 21.0, 0.0), (0.72, 74.0, 13.6, 8.0))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [K.along(side, t)[0], P(r0 + 0.6 * dr, c + s * (z0 + 8.0)), P(r0 + 1.8 * dr, c + s * (z0 + 13.0)), P(r0 + 3.2 * dr + (4.0 if q == 1 else 0.0), c + s * (z0 + 19.0))], (4.0, 1.2), 6.0, sway=WALK))          # a long hairy leg
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "CaseIn{k}"] + [f"{w}{{k}}_{i}_{q}" for w in ("Bar", "BarIn") for i in range(2) for q in range(3)]

K.stout_all(["Mask#_#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "face in a thistle.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "bumble.", grow=[("blade", "Stride{k}_0_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "two years in a birch.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a bee. honest.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Trichius",
    "premise": "Two bee beetles, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bee beetles (Trichius fasciatus)", "kept": ["two broad square-shouldered beetles from above, tails to the heart, facing out", "three solid bands reaching in from the edge of each wing case to an open seam", "a round furred solid collar, short feelers ending in fans, long hairy legs"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Bumble. Face in a thistle."},
}
