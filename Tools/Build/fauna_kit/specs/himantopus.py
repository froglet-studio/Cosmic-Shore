"""The Himantopus: two stilts, bill to bill.

THE REAL ANIMAL (Himantopus himantopus): for its size it has the longest legs of any bird but a flamingo, more than half of its height, pink as a boiled sweet and thinner than a pencil. They let it wade out past every other small bird and pick flies off the water with a bill like a needle. Sitting down is a matter of folding, and on the nest the legs stick out behind like a forgotten umbrella.
THE HYPERSEA'S: N = 2. Two small neat birds facing, long needle bills touching at the heart, small round heads on slim necks, long folded wings that come to a point past the tail, and beneath each a pair of bare legs twice as long as the bird.

PRISMS: 4 along the back of each (8) + 1 under the breast of each (2) + 1 sting = 11.
MOTION (science): step. Lift it high. Step.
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
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(16.0, 2.6), P(31.0, 7.2), P(35.0, 11.0), P(40.0, 11.4), P(43.6, 7.0), P(45.0, -1.0), P(50.0, -9.0), P(58.0, -13.0), P(68.0, -16.0), P(79.0, -20.0), P(91.0, -26.0), P(104.0, -33.0)], (1.8, 1.0), 5.0)          # a needle, a small round head, a slim neck, a small back, wings past the tail
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(16.0, 1.8), P(31.0, 5.6), P(35.0, 2.6), P(39.0, 0.0), P(40.0, -7.0), P(43.0, -16.0), P(50.0, -23.0), P(59.0, -26.0), P(69.0, -27.0), P(80.0, -28.0), P(92.0, -31.0), K.along(top, 0.985)[0]], (1.8, 1.0), 5.0)          # the needle again, a chin, a slim throat, a small neat body
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.52, 0.62, 0.72, 0.84), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.42,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.27)[0]] + [P(37.6 - 1.2 * math.cos(q * 2 * math.pi / 6), 7.4 + 1.2 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.53)[0], V(55.0, 6.0 * up, -17.0), V(63.0, 7.6 * up, -22.0), V(75.0, 6.0 * up, -25.0), V(89.0, 3.0 * up, -29.0), V(105.0, 1.6 * up, -36.0), V(89.0, 4.0 * up, -26.0), V(74.0, 6.0 * up, -20.0), K.along(top, 0.64)[0]], (2.0, 2.0), 7.0))          # a long folded wing
        s = 5.0 * up
        for w, c, t, pts, toe in (("Stride", "ClawB", 0.60, ((65.0, -40.0), (74.0, -80.0), (74.6, -84.0), (60.0, -136.0)), 8.0),):
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0]] + [V(r - s * q / 3.0, 9.0 * up, z) for q, (r, z) in enumerate(pts)], (1.6, 1.0), 5.0, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.98)[0], V(pts[-1][0] - s - toe, 10.0 * up, pts[-1][1] - 3.0)], (3.4, 1.6), 3.8))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1"], limbs, membranes, a, (2.0, 1.4))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{i}" for w in ("Flank", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "lift it high. step.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "pink as a boiled sweet.", grow=[("blade", "Stride{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a small neat bird, well up.", grow=[("prop", "Hind{k}", 0.55, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a needle for flies.", grow=[("thread", "Fore{k}", 0.2, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Himantopus",
    "premise": "Two stilts, bill to bill, twice as much leg as bird.",
    "role": "predator",
    "symmetry": N,
    "lead": 20.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Black-winged stilts (Himantopus himantopus)", "kept": ["two small neat birds facing, needle bills touching", "small round heads on slim necks, wings folded to a point past the tail", "bare legs twice as long as the bird"],
              "changed": ["the heart is between their bills", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Step. Lift it high. Step."},
}
