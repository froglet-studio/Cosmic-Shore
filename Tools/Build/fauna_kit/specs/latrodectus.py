"""The Latrodectus: two black widows, tail to tail.

THE REAL ANIMAL (Latrodectus mactans): she hangs upside down in the woodshed so that the red hourglass on her underneath is on top, where it can be read. It means what it says. She is shy, and if you poke her she curls up and pretends to be dead, and only bites if she is squashed. The story about her husband is mostly not true. It happens in small boxes, where he cannot get away, and it was in small boxes that people first looked.

THE HYPERSEA'S: N = 2. Two spiders seen from below, tails to the heart, facing out: a huge round belly with one solid hourglass in the middle of it, a tiny waist, a small head and eight long thin legs, the first and last pairs longest, all bent at the knee.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): hang. Do not be squashed.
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
    P = K.domed(a, -8.0, 28.0, 20.0, droop=0.5, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, c + 6.0), P(10.0, c + 17.0), P(20.0, c + 25.0), P(32.0, c + 27.0), P(44.0, c + 22.0), P(52.0, c + 11.0), P(55.0, c + 5.0), P(59.0, c + 9.0), P(68.0, c + 10.4), P(76.0, c + 7.0), P(80.0, c)], (2.8, 1.8), 5.0)          # one edge: a belly like a black grape, a tiny waist, a small head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, c - 6.0), P(10.0, c - 17.0), P(20.0, c - 25.0), P(32.0, c - 27.0), P(44.0, c - 22.0), P(52.0, c - 11.0), P(55.0, c - 5.0), P(59.0, c - 9.0), P(68.0, c - 10.4), P(76.0, c - 7.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    mast = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.03)[0], P(8.0, c), P(26.0, c + 0.6), P(44.0, c)], (1.2, 1.2), 7.0, normal=out)          # the thread down the middle that the hourglass hangs on
    limbs.append(mast)
    on = lambda r: min((K.along(mast, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - r))
    for q, (r0, ra, rb) in enumerate(((27.0, 35.0, 42.0), (27.0, 19.0, 12.0))):          # the hourglass, solid: two triangles, point to point
        x = rib(f"Bar{k}_{q}", f"Crest{k}", [on(r0), P(ra, c + 5.0), P(rb, c + 10.0)], (1.3, 1.3), 5.0, normal=out)
        y = rib(f"BarIn{k}_{q}", f"Crest{k}", [on(r0), P(ra, c - 5.0), P(rb, c - 10.0)], (1.3, 1.3), 5.0, normal=out)
        limbs += [x, y]
        membranes.append(K.web(x, y, 5))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        near = lambda side, r: min((K.along(side, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - r))
        for q, (r0, pts) in enumerate(((74.0, ((92.0, 26.0), (100.0, 30.0), (124.0, 22.0))), (70.0, ((78.0, 30.0), (82.0, 36.0), (100.0, 41.0))), (64.0, ((60.0, 30.0), (57.0, 36.0), (46.0, 42.0))), (60.0, ((48.0, 32.0), (40.0, 37.0), (12.0, 42.0))))):          # four long legs a side
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [near(side, r0)] + [P(r, c + s * z) for r, z in pts], (3.0, 0.8), 7.0, normal=out, sway=WALK))
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [near(side, 76.0), P(84.0, c + s * 6.0), P(90.0, c + s * 3.0)], (2.0, 1.0), 4.0, normal=out, sway=WAG))          # a feeler at the mouth
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
K.stout_all(["Stride#_#_#"], limbs, membranes, N, (1.8, 1.2), every=6.0)          # wide enough to see in the game
SKIN = ["Crest{k}"] + [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(2)] + [f"Mask{{k}}_{i}" for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "means what it says.", grow=[("stream", "Stride{k}_0_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "only if squashed.", grow=[("blade", "Stride{k}_1_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "mostly not true.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "hangs.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Latrodectus",
    "premise": "Two black widows, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Black widows (Latrodectus mactans)", "kept": ["two spiders from below, tails to the heart, facing out", "a huge round belly with one solid hourglass in the middle", "a tiny waist, a small head, eight long thin legs bent at the knee"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Hang. Do not be squashed."},
}
