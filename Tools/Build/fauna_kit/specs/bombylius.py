"""The Bombylius: two bee flies, tail to tail.

THE REAL ANIMAL (Bombylius major): a fly in a bee's coat. It is as round and as furry as a small bear, it hovers in front of the first primroses of the year, and out of the front of it sticks a tongue as long as its body, which it cannot fold away. It has no sting. It has worse manners than that: it hovers over a mining bee's front door and flicks its eggs in, one at a time, covered in dust so that they fly straight.

THE HYPERSEA'S: N = 2. Two round furry flies seen from above, tails to the heart, facing out: tufts all round the belly, two broad wings held straight out with the front half solid dark, a small round head of two eyes, and a straight tongue as long as the body.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): hover. Flick.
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
    P = K.domed(a, -20.0, 24.0, 14.0, droop=0.2, vane=0.25)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -20.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, c + 8.0), P(12.0, c + 14.0), P(24.0, c + 17.0), P(34.0, c + 15.0), P(40.0, c + 11.0), P(46.0, c + 13.0), P(56.0, c + 13.0), P(62.0, c + 7.6), P(66.0, c + 10.4), P(73.0, c + 8.4), P(77.0, c)], (2.8, 1.8), 5.0)          # one edge: a round furry body, a shield, a round head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, c - 8.0), P(12.0, c - 14.0), P(24.0, c - 17.0), P(34.0, c - 15.0), P(40.0, c - 11.0), P(46.0, c - 13.0), P(56.0, c - 13.0), P(62.0, c - 7.6), P(66.0, c - 10.4), P(73.0, c - 8.4), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(14.5, -6.8, c), V(31.9, -9.0, c), V(49.3, -5.4, c), P(58.0, c)], (1.6, 1.0), 9.0, normal=out))          # the belly line
    limbs.append(rib(f"Horn{k}", f"Fore{k}", [K.along(top, 0.985)[0], P(96.0, c + 0.6), P(122.0, c)], (1.2, 0.5), 7.0, normal=out, sway=WAG))          # the tongue it cannot fold
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        near = lambda side, r: min((K.along(side, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - r))
        x = rib(f"Vane{k}_{i}", f"{name}{k}", [near(side, 57.0), P(64.0, c + s * 26.0), P(62.0, c + s * 40.0), P(52.0, c + s * 54.0)], (2.0, 1.4), 6.0, normal=out, sway=WAG)          # a wing, its front half dark
        y = rib(f"VaneIn{k}_{i}", f"{name}{k}", [near(side, 52.0), P(56.0, c + s * 25.0), P(51.0, c + s * 39.0), P(45.0, c + s * 51.0)], (1.4, 1.2), 6.0, normal=out, sway=WAG)
        z = rib(f"Frill{k}_{i}", f"{name}{k}", [near(side, 45.0), P(37.0, c + s * 23.0), P(29.0, c + s * 36.0), P(29.0, c + s * 47.0), P(38.0, c + s * 53.0), P(48.0, c + s * 54.0)], (1.8, 1.4), 7.0, normal=out, sway=WAG)          # and its clear hind edge
        limbs += [x, y, z]
        limbs.append(rib(f"Vein{k}_{i}", f"{name}{k}", [near(side, 48.0), P(47.0, c + s * 24.0), P(41.0, c + s * 38.0), P(37.0, c + s * 49.0)], (1.0, 0.6), 8.0, normal=out, sway=WAG))          # a vein in the clear half
        membranes.append(K.web(x, y, 4))
        for q, (r0, dr, dz) in enumerate(((7.0, -3.0, 6.0), (13.0, -2.0, 7.0), (19.0, 0.0, 7.0), (26.0, 3.0, 6.0))):          # tufts of fur
            p = near(side, r0)
            limbs.append(rib(f"Tuft{k}_{i}_{q}", f"{name}{k}", [p, P(max(2.0, r0 + dr), c + s * (abs(K.along(side, 0.0)[0][2]) * 0 + (11.0, 14.0, 16.4, 17.0)[q] + dz))], (2.2, 0.5), 5.0, normal=out))
        limbs.append(rib(f"Lamp{k}_{i}", f"{name}{k}", [near(side, 63.0), P(66.0, c + s * 3.0), P(74.0, c + s * 3.0), near(side, 74.0)], (1.6, 1.6), 5.0, normal=out))          # an eye, half the head
        limbs.append(rib(f"Stride{k}_{i}", f"{name}{k}", [near(side, 59.0), P(74.0, c + s * 17.0), P(86.0, c + s * 21.0), P(95.0, c + s * 17.0)], (1.2, 0.6), 7.0, sway=WALK))          # a long thin leg in front
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
K.stout_all(["Stride#_#"], limbs, membranes, N, (1.6, 1.1), every=6.0)          # wide enough to see in the game
SKIN = ["Keel{k}"] + [f"{w}{{k}}_{i}" for w in ("VaneIn", "Vein", "Frill", "Lamp") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "cannot fold it away.", grow=[("stream", "Horn{k}", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "hovers.", grow=[("blade", "Vane{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Vane{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "a fly in a coat.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "flicks.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Bombylius",
    "premise": "Two bee flies, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bee flies (Bombylius major)", "kept": ["two round furry flies from above, tails to the heart, facing out", "two broad wings held straight out with the front half solid dark", "a small round head and a straight tongue as long as the body"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Hover. Flick."},
}
