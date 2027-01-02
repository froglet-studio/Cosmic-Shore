"""The Porcellana: two porcelain crabs, tail to tail.

THE REAL ANIMAL (Porcellana platycheles): it is called porcelain because it comes to pieces. Lift a stone on the shore and there it is, flat as a coin, the colour of mud and hairy round the edges, holding on with everything it has. If you take it by a claw it will leave you the claw and go. The claws are as big as the rest of it and are not for fighting; it eats by sweeping the water with two feathery fans, like somebody brushing crumbs.

THE HYPERSEA'S: N = 2. Two round flat shells seen from above, tails to the heart, facing out: two enormous broad claws drawn solid, held in front and wider than the shell, a fringe of hair along their outer edges, three pairs of short legs, two small eyes and very long feelers.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): brush the crumbs. Hold on.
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
    P = K.domed(a, -8.0, 26.0, 12.0, droop=0.5, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, c + 13.0), P(10.0, c + 20.0), P(22.0, c + 25.0), P(36.0, c + 26.0), P(48.0, c + 23.0), P(57.0, c + 16.0), P(62.0, c + 10.0), P(66.0, c + 5.0), P(70.0, c)], (2.8, 1.8), 5.0)          # one edge of a round shell
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, c - 13.0), P(10.0, c - 20.0), P(22.0, c - 25.0), P(36.0, c - 26.0), P(48.0, c - 23.0), P(57.0, c - 16.0), P(62.0, c - 10.0), P(66.0, c - 5.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(16.0, -6.8, c), V(35.2, -9.0, c), V(54.4, -5.4, c), P(64.0, c)], (1.6, 1.0), 9.0, normal=out))          # the belly line
    limbs.append(rib(f"Belt{k}", f"Fore{k}", [min((K.along(top, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 35.2)), V(35.2, -9.0, c), min((K.along(low, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 35.2))], (1.4, 1.4), 9.0, normal=out))          # and a hoop under it
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", K.across(P, ang, c, K.along(top, 0.60)[0], K.along(low, 0.615)[0]), (1.6, 1.6), 9.0, normal=out))          # a line over the shell
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        arm = rib(f"Claw{k}_{i}", f"{name}{k}", [K.along(side, 0.74)[0], P(66.0, c + s * 26.0), P(72.0, c + s * 34.0), P(86.0, c + s * 40.0), P(104.0, c + s * 34.0), P(118.0, c + s * 20.0), P(124.0, c + s * 9.0)], (3.0, 1.4), 6.0, normal=out, sway=WAG)          # the outer edge of a claw as big as the crab
        palm = rib(f"ClawIn{k}_{i}", f"Claw{k}_{i}", [K.along(arm, 0.32)[0], P(78.0, c + s * 21.0), P(90.0, c + s * 14.0), P(103.0, c + s * 14.0)], (2.0, 1.4), 7.0, normal=out, sway=WAG)          # and its inner edge
        hand = rib(f"Hand{k}_{i}", f"Claw{k}_{i}", [K.along(arm, t)[0] for t in (0.33, 0.45, 0.58, 0.72)], (1.2, 1.2), 8.0, normal=out, sway=WAG)
        thumb = rib(f"Thumb{k}_{i}", f"ClawIn{k}_{i}", [K.along(palm, 0.97)[0], P(112.0, c + s * 9.0), P(119.0, c + s * 3.4)], (2.6, 1.0), 6.0, normal=out, sway=WAG)          # the thumb
        limbs += [arm, palm, hand, thumb]
        membranes.append(K.web(hand, palm, 4))          # a solid hand
        limbs.append(rib(f"Whip{k}_{i}", f"{name}{k}", [K.along(side, 0.80)[0], P(74.0, c + s * 17.0), P(84.0, c + s * 5.0), P(108.0, c + s * 2.6), P(140.0, c + s * 12.0)], (1.4, 0.7), 9.0, normal=out, sway=WAG))          # a feeler longer than the crab
        for q, t in enumerate((0.44, 0.58)):
            at = K.along(arm, t)[0]
            r0, z0 = at[0] * math.cos(ang) + at[1] * math.sin(ang), at[2]
            limbs.append(rib(f"Wisp{k}_{i}_{q}", f"Claw{k}_{i}", [at, P(r0 + 8.0 + 1.0 * q, z0 + s * 2.4 * q)], (0.9, 0.5), 7.0, normal=out, sway=WAG))          # hair along the edge
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [K.along(side, 0.90)[0], P(71.0, c + s * 11.0), P(74.0, c + s * 7.0)], (3.0, 3.0), 3.0, normal=out))          # an eye
        for q, (t, r0, z0, dr) in enumerate(((0.35, 28.0, 25.4, -3.0), (0.48, 40.0, 25.4, 0.0), (0.60, 51.0, 21.6, 3.0))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [K.along(side, t)[0], P(r0 + 0.7 * dr, c + s * (z0 + 9.0)), P(r0 + 1.6 * dr, c + s * (z0 + 14.0)), P(r0 + 3.0 * dr, c + s * min(42.4, z0 + 23.0))], (2.8, 1.0), 6.0, sway=WALK))          # a leg
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Keel{k}", "Belt{k}"] + [f"{w}{{k}}_{i}" for w in ("Hand", "ClawIn", "Mask") for i in range(2)] + [f"Wisp{{k}}_{i}_{q}" for i in range(2) for q in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "brush the crumbs.", grow=[("stream", "Thumb{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "hold on.", grow=[("blade", "Stride{k}_0_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Thumb{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "keep the claw.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "under a stone.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Porcellana",
    "premise": "Two porcelain crabs, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Broad-clawed porcelain crabs (Porcellana platycheles)", "kept": ["two round flat shells from above, tails to the heart, facing out", "two enormous broad solid claws held in front, wider than the shell, hair along the edge", "three pairs of short legs, two small eyes"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Brush the crumbs. Hold on."},
}
