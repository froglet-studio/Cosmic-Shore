"""The Polyphylla: two ten-lined June beetles, tail to tail.

THE REAL ANIMAL (Polyphylla decemlineata): somebody has painted white stripes down its back with a ruler. The male carries a pair of enormous fans on his face, seven leaves each, and opens them at dusk like a man looking for a signal; with them he can smell her from the other side of the orchard. If you pick one up it hisses, by squeezing air out from under its wing cases. It is not angry. It is a beetle being squeezed.

THE HYPERSEA'S: N = 2. Two long beetles seen from above, tails to the heart, facing out: solid stripes running lengthwise down the wing cases and on over the shield, a square head, a great open fan of leaves on each side of it, and six stout legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): open the fans. Hiss.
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
    P = K.domed(a, -8.0, 22.0, 14.0, droop=0.4, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, c + 8.0), P(14.0, c + 17.0), P(28.0, c + 21.0), P(44.0, c + 21.0), P(58.0, c + 17.0), P(61.0, c + 17.0), P(72.0, c + 14.0), P(78.0, c + 10.0), P(82.0, c + 10.4), P(92.0, c + 9.4), P(95.0, c)], (2.8, 1.8), 5.0)          # one edge: long wing cases, a shield, a square head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, c - 8.0), P(14.0, c - 17.0), P(28.0, c - 21.0), P(44.0, c - 21.0), P(58.0, c - 17.0), P(61.0, c - 17.0), P(72.0, c - 14.0), P(78.0, c - 10.0), P(82.0, c - 10.4), P(92.0, c - 9.4), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(17.5, -10.5, c), V(38.5, -14.0, c), V(59.5, -8.4, c), P(70.0, c)], (1.6, 1.0), 9.0, normal=out))          # the belly line
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        near = lambda side, r: min((K.along(side, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - r))
        for q, (z0, z1, w) in enumerate(((5.0, 5.0, 1.6), (12.6, 11.0, 1.8))):          # two white stripes a side, solid, ruled
            x = rib(f"Bar{k}_{i}_{q}", f"{name}{k}", [near(side, 5.0 + 5.0 * q), P(16.0, c + s * (z0 + w)), P(34.0, c + s * (z0 + w)), P(58.0, c + s * (z1 + w * 0.6))], (1.3, 1.3), 14.0, normal=out)
            y = rib(f"BarIn{k}_{i}_{q}", f"{name}{k}", [near(side, 5.0 + 5.0 * q), P(16.0, c + s * (z0 - w)), P(34.0, c + s * (z0 - w)), P(58.0, c + s * (z1 - w * 0.6))], (1.3, 1.3), 14.0, normal=out)
            limbs += [x, y]
            membranes.append(K.web(x, y, 2))
        stem = rib(f"Mask{k}_{i}", f"{name}{k}", [near(side, 88.0), P(92.0, c + s * 17.0), P(98.0, c + s * 21.0)], (1.8, 1.4), 5.0, normal=out, sway=WAG)          # the stalk of a fan
        limbs.append(stem)
        for q, (r, z) in enumerate(((121.0, 14.0), (122.0, 24.0), (117.0, 33.0), (106.0, 40.0))):          # and its leaves
            limbs.append(rib(f"Fan{k}_{i}_{q}", f"Mask{k}_{i}", [K.along(stem, 0.97)[0], P((98.0 + r) / 2, c + s * (21.0 + z) / 2), P(r, c + s * z)], (1.0, 3.0), 7.0, normal=out, sway=WAG))
        for q, (t, r0, z0, dr) in enumerate(((0.34, 30.0, 21.0, -10.0), (0.56, 52.0, 20.0, 2.0), (0.72, 68.0, 16.0, 8.0))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [K.along(side, t)[0], P(r0 + 0.7 * dr, c + s * (z0 + 9.0)), P(r0 + 1.6 * dr, c + s * (z0 + 14.0)), P(r0 + 3.0 * dr, c + s * min(42.4, z0 + 23.0))], (2.8, 1.0), 6.0, sway=WALK))          # a leg
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=5.0))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Keel{k}"] + [f"{w}{{k}}_{i}_{q}" for w in ("Bar", "BarIn") for i in range(2) for q in range(2)] + [f"Fan{{k}}_{i}_{q}" for i in range(2) for q in (0, 1, 3)] + ["Stride{k}_0_0", "Stride{k}_1_0"]

K.stout_all(["Stride#_#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "opens the fans.", grow=[("stream", "Fan{k}_0_2", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "smells her from here.", grow=[("blade", "Mask{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "a beetle, squeezed.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "hiss.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Polyphylla",
    "premise": "Two ten-lined June beetles, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ten-lined June beetles (Polyphylla decemlineata)", "kept": ["two long beetles from above, tails to the heart, facing out", "solid stripes running lengthwise down the wing cases and over the shield", "a great open fan of leaves on each side of the head, six stout legs"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Open the fans. Hiss."},
}
