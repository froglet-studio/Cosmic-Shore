"""The Eupoecila: two fiddler beetles, tail to tail.

THE REAL ANIMAL (Eupoecila australasiae): an Australian beetle with a violin on its back, in lime green on brown, scroll, waist and all. It turns up in gardens round Sydney in November, when the gum trees flower, and drinks nectar like a tired person drinking tea. The larva eats rotten logs. Nobody has ever found out what the violin is for, but nobody who has seen one has suggested taking it away.

THE HYPERSEA'S: N = 2. Two broad square-shouldered beetles seen from above, tails to the heart, facing out: a violin in solid pale lines on the wing cases, wide below, narrow at the waist, wide again, with its neck running up over the shield; six stout legs and short clubbed feelers.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): tune up.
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
    P = K.domed(a, -8.0, 27.0, 16.0, droop=0.4, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, c + 9.0), P(12.0, c + 18.0), P(26.0, c + 24.0), P(44.0, c + 26.0), P(56.0, c + 24.0), P(60.0, c + 20.0), P(68.0, c + 19.0), P(78.0, c + 12.0), P(82.0, c + 9.0), P(90.0, c + 8.0), P(94.0, c)], (2.8, 1.8), 5.0)          # one edge: square wing cases, a tapering shield, a small square head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, c - 9.0), P(12.0, c - 18.0), P(26.0, c - 24.0), P(44.0, c - 26.0), P(56.0, c - 24.0), P(60.0, c - 20.0), P(68.0, c - 19.0), P(78.0, c - 12.0), P(82.0, c - 9.0), P(90.0, c - 8.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(14.0, -10.5, c), V(30.8, -14.0, c), V(47.6, -8.4, c), P(56.0, c)], (1.6, 1.0), 9.0, normal=out))          # the belly line
    mast = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.03)[0], P(8.0, c), P(30.0, c + 0.6), P(54.0, c)], (1.2, 1.2), 7.0, normal=out)          # the seam between the wing cases
    limbs.append(mast)
    on = lambda r: min((K.along(mast, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - r))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        near = lambda side, r: min((K.along(side, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - r))
        x = rib(f"Bar{k}_{i}", f"Crest{k}", [on(9.0), P(13.0, c + s * 15.0), P(22.0, c + s * 17.0), P(31.0, c + s * 8.6), P(40.0, c + s * 14.0), P(48.0, c + s * 13.0), on(53.0)], (1.4, 1.4), 5.0, normal=out)          # half the outline of a violin
        y = rib(f"BarIn{k}_{i}", f"Crest{k}", [on(14.0), P(17.0, c + s * 9.0), P(23.0, c + s * 11.0), P(31.0, c + s * 4.0), P(40.0, c + s * 8.6), P(45.0, c + s * 8.0), on(48.0)], (1.4, 1.4), 5.0, normal=out)
        limbs += [x, y]
        membranes.append(K.web(x, y, 3))
        u = rib(f"Case{k}_{i}", f"{name}{k}", [near(side, 60.0), P(66.0, c + s * 12.6), P(76.0, c + s * 8.0)], (1.3, 1.3), 6.0, normal=out)          # a pale edge down the shield
        v = rib(f"CaseIn{k}_{i}", f"{name}{k}", [near(side, 60.0), P(66.0, c + s * 7.0), P(76.0, c + s * 4.0)], (1.3, 1.3), 6.0, normal=out)
        limbs += [u, v]
        membranes.append(K.web(u, v, 2))
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [near(side, 90.0), P(97.0, c + s * 11.0), P(102.0, c + s * 16.0)], (1.4, 3.0), 4.0, normal=out, sway=WAG))          # a short clubbed feeler
        for q, (t, r0, z0, dr) in enumerate(((0.36, 32.0, 24.6, -9.0), (0.56, 52.0, 24.6, 0.0), (0.74, 72.0, 18.0, 8.0))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [K.along(side, t)[0], P(r0 + 0.7 * dr, c + s * (z0 + 9.0)), P(r0 + 1.6 * dr, c + s * (z0 + 14.0)), P(r0 + 3.0 * dr, c + s * min(42.4, z0 + 23.0))], (2.8, 1.0), 6.0, sway=WALK))          # a leg
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Keel{k}", "Crest{k}"] + [f"{w}{{k}}_{i}" for w in ("Bar", "BarIn", "Case", "CaseIn") for i in range(2)]

K.stout_all(["Stride#_#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "a violin on its back.", grow=[("stream", "Stride{k}_0_2", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "tunes up.", grow=[("blade", "Stride{k}_1_2", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0_2"], bare=SKIN),
    "Mass": K.form(limbs, N, "scroll, waist and all.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "do not take it away.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Eupoecila",
    "premise": "Two fiddler beetles, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Fiddler beetles (Eupoecila australasiae)", "kept": ["two broad square-shouldered beetles from above, tails to the heart, facing out", "a violin in solid pale lines on the wing cases", "solid edges down the shield, six stout legs, short clubbed feelers"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Tune up."},
}
