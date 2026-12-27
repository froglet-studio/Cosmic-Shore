"""The Misumena: two crab spiders, tail to tail.

THE REAL ANIMAL (Misumena vatia): it makes no web. It picks a flower, sits down in it, and over two or three days turns the colour of the flower, white in a daisy and yellow in a dandelion, with one pink stripe down each side as though it had been iced. Then it holds its arms out wide and waits for somebody to come in for a drink. What comes is a bee, quite often, five times its weight. It walks sideways. The male is so small that she does not always notice him.

THE HYPERSEA'S: N = 2. Two round-bellied spiders seen from above, tails to the heart, facing out: a solid stripe curving down each side of a wide belly, a small blunt head, two pairs of very long arms held open and bent forward like a crab's, and two pairs of short legs behind.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): arms out. Wait for somebody to come in.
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
    P = K.domed(a, -8.0, 25.0, 17.0, droop=0.4, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, c + 8.0), P(12.0, c + 18.0), P(24.0, c + 24.0), P(36.0, c + 24.0), P(46.0, c + 17.0), P(51.0, c + 8.0), P(53.0, c + 6.0), P(58.0, c + 12.0), P(68.0, c + 14.0), P(77.0, c + 12.0), P(82.0, c + 7.0), P(84.0, c)], (2.8, 1.8), 5.0)          # one edge: a great round belly, a waist, a blunt head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, c - 8.0), P(12.0, c - 18.0), P(24.0, c - 24.0), P(36.0, c - 24.0), P(46.0, c - 17.0), P(51.0, c - 8.0), P(53.0, c - 6.0), P(58.0, c - 12.0), P(68.0, c - 14.0), P(77.0, c - 12.0), P(82.0, c - 7.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(12.0, -12.0, c), V(26.4, -16.0, c), V(40.8, -9.6, c), P(48.0, c)], (1.6, 1.0), 9.0, normal=out))          # the belly line
    limbs.append(rib(f"Belt{k}", f"Fore{k}", [min((K.along(top, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 26.4)), V(26.4, -16.0, c), min((K.along(low, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 26.4))], (1.4, 1.4), 9.0, normal=out))          # and a hoop under it
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        near = lambda side, r: min((K.along(side, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - r))
        x = rib(f"Bar{k}_{i}", f"{name}{k}", [near(side, r) for r in (10.0, 19.0, 29.0, 38.0)], (1.4, 1.4), 7.0, normal=out)          # one stripe of icing down the side, solid
        y = rib(f"BarIn{k}_{i}", f"{name}{k}", [near(side, 9.0), P(20.0, c + s * 13.0), P(29.0, c + s * 15.0), P(37.0, c + s * 14.0)], (1.4, 1.4), 7.0, normal=out)
        limbs += [x, y]
        membranes.append(K.web(x, y, 4))
        limbs.append(rib(f"Claw{k}_{i}", f"{name}{k}", [near(side, 72.0), P(82.0, c + s * 30.0), P(90.0, c + s * 38.0), P(106.0, c + s * 36.0), P(122.0, c + s * 25.0)], (4.6, 1.4), 6.0, normal=out, sway=WAG))          # the first arm, wide open
        limbs.append(rib(f"Fang{k}_{i}", f"{name}{k}", [near(side, 67.0), P(72.0, c + s * 32.0), P(76.0, c + s * 41.0), P(90.0, c + s * 42.4), P(105.0, c + s * 41.0)], (4.4, 1.4), 6.0, normal=out, sway=WAG))          # the second
        limbs.append(rib(f"Stride{k}_{i}_0", f"{name}{k}", [near(side, 63.0), P(56.0, c + s * 28.0), P(47.0, c + s * 33.0)], (2.6, 1.0), 6.0, sway=WALK))          # two short legs behind
        limbs.append(rib(f"Stride{k}_{i}_1", f"{name}{k}", [near(side, 59.0), P(48.0, c + s * 26.0), P(36.0, c + s * 31.0), P(29.0, c + s * 30.0)], (2.6, 1.0), 6.0, sway=WALK))
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [near(side, 81.5), P(88.0, c + s * 8.0), P(93.0, c + s * 4.0)], (2.8, 1.4), 5.0, normal=out, sway=WAG))          # a feeler at the mouth
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
K.stout_all(["Stride#_#_#", "Claw#_#"], limbs, membranes, N, (2.0, 1.4), every=6.0)          # wide enough to see in the game
SKIN = ["Keel{k}", "Belt{k}"] + [f"{w}{{k}}_{i}" for w in ("Bar", "BarIn", "Mask") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "arms out.", grow=[("stream", "Claw{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "come in.", grow=[("blade", "Fang{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "the colour of the flower.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "wait.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Misumena",
    "premise": "Two crab spiders, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Goldenrod crab spiders (Misumena vatia)", "kept": ["two round-bellied spiders from above, tails to the heart, facing out", "one solid stripe curving down each side of the belly", "two pairs of very long arms held open like a crab's, two pairs of short legs behind"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Arms out. Wait for somebody to come in."},
}
