"""The Graphosoma: two striped shield bugs, tail to tail.

THE REAL ANIMAL (Graphosoma italicum): red with black stripes, like a deckchair, sitting on top of a wild carrot in the full sun where everybody can see it. It wants everybody to see it. It smells terrible and tastes worse, and it has found that stripes save explaining this to each bird one at a time. The odd thing is that in autumn it turns brown and pale, because by then the carrot has, and it would rather not discuss it any more.

THE HYPERSEA'S: N = 2. Two broad shield-shaped bugs seen from above, tails to the heart, facing out: two solid stripes down a great tongue-shaped plate, a solid stripe out along each square shoulder, a chequered edge, a small pointed head, straight jointed feelers and six thin legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): sit in the sun. Be seen.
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
    P = K.domed(a, -8.0, 30.0, 16.0, droop=0.4, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, c + 10.0), P(12.0, c + 20.0), P(24.0, c + 27.0), P(38.0, c + 29.0), P(50.0, c + 27.0), P(57.0, c + 36.0), P(62.0, c + 30.0), P(72.0, c + 15.0), P(76.0, c + 9.0), P(86.0, c + 7.0), P(90.0, c)], (2.8, 1.8), 5.0)          # one edge: a shield of a body, a shoulder, a small pointed head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, c - 10.0), P(12.0, c - 20.0), P(24.0, c - 27.0), P(38.0, c - 29.0), P(50.0, c - 27.0), P(57.0, c - 36.0), P(62.0, c - 30.0), P(72.0, c - 15.0), P(76.0, c - 9.0), P(86.0, c - 7.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        near = lambda side, r: min((K.along(side, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - r))
        x = rib(f"Bar{k}_{i}_0", f"{name}{k}", [near(side, 5.0), P(18.0, c + s * 7.0), P(40.0, c + s * 9.4), P(72.0, c + s * 7.0)], (1.3, 1.3), 14.0, normal=out)          # one broad stripe a side
        y = rib(f"BarIn{k}_{i}_0", f"{name}{k}", [near(side, 5.0), P(18.0, c + s * 2.6), P(40.0, c + s * 3.4), P(72.0, c + s * 2.6)], (1.3, 1.3), 14.0, normal=out)
        limbs += [x, y]
        membranes.append(K.web(x, y, 2, every=4.0))
        limbs.append(rib(f"Crest{k}_{i}", f"{name}{k}", [near(side, 52.0), P(47.0, c + s * 17.0), P(34.0, c + s * 13.0), P(16.0, c + s * 9.6)], (1.4, 1.2), 8.0, normal=out))          # the edge of the great tongue-shaped plate down the back
        x = rib(f"Case{k}_{i}", f"{name}{k}", [near(side, 58.0), P(63.0, c + s * 20.0), P(70.0, c + s * 12.0)], (1.3, 1.3), 8.0, normal=out)          # a stripe out along the square shoulder
        y = rib(f"CaseIn{k}_{i}", f"{name}{k}", [near(side, 54.0), P(56.0, c + s * 20.0), P(60.0, c + s * 12.6)], (1.3, 1.3), 8.0, normal=out)
        limbs += [x, y]
        membranes.append(K.web(x, y, 2, every=4.0))
        for q, (r0, r1, z0, z1) in enumerate(((20.0, 27.0, 17.6, 20.6), (36.0, 44.0, 22.0, 21.0))):          # and a chequered edge
            x = rib(f"Plate{k}_{i}_{q}", f"{name}{k}", [near(side, r0), P(r0, c + s * z0)], (1.4, 1.4), 7.0, normal=out)
            y = rib(f"PlateIn{k}_{i}_{q}", f"{name}{k}", [near(side, r1), P(r1, c + s * z1)], (1.4, 1.4), 7.0, normal=out)
            limbs += [x, y]
            membranes.append(K.web(x, y, 2, every=4.0))
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [near(side, 82.0), P(94.0, c + s * 16.0), P(112.0, c + s * 20.0)], (1.4, 1.0), 6.0, normal=out, sway=WAG))          # a straight feeler
        for q, (t, r0, z0, dr) in enumerate(((0.36, 34.0, 27.4, -10.0), (0.76, 74.0, 19.0, 8.0))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [K.along(side, t)[0], P(r0 + 0.7 * dr, c + s * (z0 + 9.0)), P(r0 + 1.6 * dr, c + s * (z0 + 14.0)), P(r0 + 3.0 * dr, c + s * min(42.4, z0 + 23.0))], (2.8, 1.0), 6.0, sway=WALK))          # a leg
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=4.0))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = [f"{w}{{k}}_{i}_0" for w in ("Bar", "BarIn") for i in range(2)] + [f"{w}{{k}}_{i}" for w in ("Crest", "Case", "CaseIn") for i in range(2)] + [f"{w}{{k}}_{i}_{q}" for w in ("Plate", "PlateIn") for i in range(2) for q in range(2)]

K.stout_all(["Stride#_#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "like a deckchair.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "wants to be seen.", grow=[("blade", "Mask{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "tastes worse.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "rather not discuss it.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Graphosoma",
    "premise": "Two striped shield bugs, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Striped shield bugs (Graphosoma italicum)", "kept": ["two broad shield-shaped bugs from above, tails to the heart, facing out", "two solid stripes down the back, square striped shoulders, a chequered edge", "a small pointed head, straight feelers, six thin legs"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Sit in the sun. Be seen."},
}
