"""The Pyrrhocoris: two firebugs, tail to tail.

THE REAL ANIMAL (Pyrrhocoris apterus): it comes out on the first warm day and sits with two hundred others at the foot of a lime tree, in the sun, doing nothing, on purpose. Pairs walk about joined at the tail for up to a week, one of them going backwards. In the nineteen-sixties some taken to America would not grow up. It was the paper towels in the jar, which were made from a tree that had thought of that.

THE HYPERSEA'S: N = 2. Two flat shield-shaped bugs seen from above, joined at the tail as firebugs are, facing out, with two great solid round spots on the back, a small spot above each, a solid triangle between the shoulders, a solid bar across the collar, a solid little head, long feelers and six thin legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): sit in the sun. One of them walks backwards.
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
    P = K.domed(a, -8.0, 24.0, 13.0, droop=0.8, vane=0)          # drawn from above, then lifted: a domed back, legs bent down
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(8.0, c + 11.0), P(18.0, c + 19.0), P(32.0, c + 24.0), P(46.0, c + 24.4), P(58.0, c + 21.0), P(66.0, c + 17.4), P(76.0, c + 13.0), P(83.0, c + 7.6), P(88.0, c + 8.0), P(94.0, c + 4.0), P(98.0, c)], (2.8, 1.8), 5.0)          # one edge: back, collar, head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(8.0, c - 11.0), P(18.0, c - 19.0), P(32.0, c - 24.0), P(46.0, c - 24.4), P(58.0, c - 21.0), P(66.0, c - 17.4), P(76.0, c - 13.0), P(83.0, c - 7.6), P(88.0, c - 8.0), P(94.0, c - 4.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(21.0, -8.3, -8.0), V(46.2, -11.0, -8.0), V(71.4, -6.6, -8.0), P(84.0, -8.0)], (1.6, 1.0), 9.0, normal=out))          # the belly: what is under the back when it is seen from the side
    limbs.append(rib(f"Belt{k}", f"Fore{k}", [min((K.along(top, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 46.2)), V(46.2, -11.0, -8.0), min((K.along(low, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 46.2))], (1.4, 1.4), 9.0, normal=out))          # and a hoop under it, so the belly hangs from both sides
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.665)[0], K.along(low, 0.685)[0]], (1.6, 1.6), 6.0, normal=out))          # the back edge of the collar
    lamp = limbs[-1]
    a = rib(f"Bar{k}", f"Fore{k}", [K.along(top, 0.72)[0], P(70.0, c), K.along(low, 0.74)[0]], (1.2, 1.2), 9.0, normal=out)          # a solid bar across the collar
    b = rib(f"BarIn{k}", f"Fore{k}", [K.along(top, 0.785)[0], P(77.0, c), K.along(low, 0.80)[0]], (1.2, 1.2), 9.0, normal=out)
    g = rib(f"Case{k}", f"Lamp{k}", [K.along(lamp, 0.22)[0], P(57.0, c + 5.4), P(49.0, c)], (1.2, 1.2), 7.0, normal=out)          # a solid triangle
    h = rib(f"CaseIn{k}", f"Lamp{k}", [K.along(lamp, 0.78)[0], P(57.0, c - 5.4), P(49.0, c)], (1.2, 1.2), 7.0, normal=out)
    m = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.87)[0], P(90.0, c + 4.4), P(96.0, c + 1.0)], (1.2, 1.2), 5.0, normal=out)          # a solid head
    n = rib(f"CrestIn{k}", f"Hind{k}", [K.along(low, 0.88)[0], P(90.0, c - 4.4), P(96.0, c - 1.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [a, b, g, h, m, n]
    membranes += [K.web(a, b, 2, every=4.0), K.web(g, h, 2, every=4.0), K.web(m, n, 2, every=4.0)]
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        for q, (r0, z0, w, t) in enumerate(((31.0, 11.4, 8.0, 0.40), (52.0, 13.0, 2.8, 0.60))):          # a great round spot, and a small one above it
            u = K.along(side, t)[0]
            run = [math.pi * j / 4 for j in range(5)]
            x = rib(f"Spot{k}_{i}_{q}", f"{name}{k}", [u] + [P(r0 + w * math.sin(v), c + s * (z0 + w * math.cos(v))) for v in run], (1.2, 1.2), 5.0 if q == 0 else 3.0, normal=out)
            y = rib(f"SpotIn{k}_{i}_{q}", f"{name}{k}", [u] + [P(r0 - w * math.sin(v), c + s * (z0 + w * math.cos(v))) for v in run], (1.2, 1.2), 5.0 if q == 0 else 3.0, normal=out)
            limbs += [x, y]
            membranes.append(K.web(x, y, 5 if q == 0 else 3))
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [K.along(side, 0.95)[0], P(103.0, c + s * 9.0), P(114.0, c + s * 13.0), P(121.0, c + s * 21.0)], (1.8, 1.8), 6.0, normal=out, sway=WAG))          # a long feeler
        for q, (t, r0, z0, dr) in enumerate(((0.44, 44.0, 24.4, -8.0), (0.62, 61.0, 20.0, 0.0), (0.79, 77.0, 12.4, 7.0))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [K.along(side, t)[0], P(r0 + 0.7 * dr, c + s * (z0 + 8.0)), P(r0 + 2.0 * dr, c + s * (z0 + 13.0)), P(r0 + 3.4 * dr + (3.0 if q == 1 else 0.0), c + s * (z0 + 18.0))], (2.6, 1.0), 6.0, sway=WALK))          # a thin leg
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=4.0))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Bar{k}", "BarIn{k}", "Case{k}", "CaseIn{k}", "Crest{k}", "CrestIn{k}"] + [f"{w}{{k}}_{i}_{q}" for w in ("Spot", "SpotIn") for i in range(2) for q in range(2)]

K.stout_all(["Stride#_#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "sit in the sun.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "one walks backwards.", grow=[("blade", "Stride{k}_0_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "two hundred of us.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "nothing, on purpose.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Pyrrhocoris",
    "premise": "Two firebugs, joined at the tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Firebugs (Pyrrhocoris apterus)", "kept": ["two flat shield-shaped bugs from above, joined at the tail, facing out", "two great solid round spots with a small one above each", "a solid triangle, a solid bar across the collar, long feelers"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Sit in the sun. One walks backwards."},
}
