"""The Melolontha: two cockchafers, tail to tail.

THE REAL ANIMAL (Melolontha melolontha): four years underground, and then six weeks of flying into windows. It comes out in May, at dusk, all of it at once, humming like a small engine, with no idea how to stop. Its feelers end in fans that open like a hand of cards, seven leaves on a male, so that it can find a female in the dark by smell. It finds the lamp instead. Children used to tie a thread to one and fly it.

THE HYPERSEA'S: N = 2. Two stout beetles seen from above, tails to the heart, facing out: a sharp tail sticking out past the wing cases, a row of solid triangles down each flank, a solid dark shield, a square lip, and feelers that open in fans of three leaves.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): hum. Hit the window.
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
    P = K.domed(a, -8.0, 23.0, 14.0, droop=0.6, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(9.0, c + 3.0), P(16.0, c + 8.0), P(20.0, c + 17.0), P(32.0, c + 22.0), P(46.0, c + 23.0), P(58.0, c + 21.0), P(64.0, c + 17.6), P(70.0, c + 17.0), P(79.0, c + 11.0), P(83.0, c + 7.0), P(92.0, c + 6.6), P(95.0, c)], (2.8, 1.8), 5.0)          # one edge: a pointed tail, wing case, shield, square lip
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(9.0, c - 3.0), P(16.0, c - 8.0), P(20.0, c - 17.0), P(32.0, c - 22.0), P(46.0, c - 23.0), P(58.0, c - 21.0), P(64.0, c - 17.6), P(70.0, c - 17.0), P(79.0, c - 11.0), P(83.0, c - 7.0), P(92.0, c - 6.6), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(20.0, -9.0, c), V(44.0, -12.0, c), V(68.0, -7.2, c), P(80.0, c)], (1.6, 1.0), 9.0, normal=out))          # the belly line
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", K.across(P, ang, c, K.along(top, 0.635)[0], K.along(low, 0.65)[0]), (1.8, 1.8), 6.0, normal=out))          # where the wing cases end
    u = rib(f"Case{k}", f"Fore{k}", K.across(P, ang, c, K.along(top, 0.66)[0], K.along(low, 0.675)[0]), (1.2, 1.2), 9.0, normal=out)          # a dark shield, solid
    v = rib(f"CaseIn{k}", f"Fore{k}", K.across(P, ang, c, K.along(top, 0.79)[0], K.along(low, 0.80)[0]), (1.2, 1.2), 9.0, normal=out)
    limbs += [u, v]
    membranes.append(K.web(u, v, 3))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        for q, (t0, t1, r0) in enumerate(((0.225, 0.285, 27.0), (0.325, 0.385, 37.0), (0.425, 0.485, 47.0))):          # solid white triangles down the flank
            x = rib(f"Bar{k}_{i}_{q}", f"{name}{k}", [K.along(side, t0)[0], P(r0 + 1.0, c + s * 13.0)], (1.2, 1.2), 9.0, normal=out)
            y = rib(f"BarIn{k}_{i}_{q}", f"{name}{k}", [K.along(side, t1)[0], P(r0 + 2.4, c + s * 13.0)], (1.2, 1.2), 9.0, normal=out)
            limbs += [x, y]
            membranes.append(K.web(x, y, 2))
        stalk = rib(f"Mask{k}_{i}", f"{name}{k}", [K.along(side, 0.93)[0], P(95.0, c + s * 12.0), P(98.0, c + s * 17.0)], (1.8, 1.4), 5.0, normal=out, sway=WAG)          # a feeler
        limbs.append(stalk)
        for q, (dr, dz) in enumerate(((14.0, 5.0), (11.0, 13.0), (3.0, 17.0))):
            limbs.append(rib(f"Fan{k}_{i}_{q}", f"Mask{k}_{i}", [K.along(stalk, 0.97)[0], P(98.0 + dr, c + s * (17.0 + dz))], (1.0, 3.4), 5.0, normal=out, sway=WAG))          # opening in a fan of leaves
        for q, (t, r0, z0, dr) in enumerate(((0.34, 34.0, 22.4, -9.0), (0.55, 55.0, 21.4, -1.0), (0.74, 76.0, 13.6, 7.0))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [K.along(side, t)[0], P(r0 + 0.7 * dr, c + s * (z0 + 9.0)), P(r0 + 1.6 * dr, c + s * (z0 + 14.0)), P(r0 + 3.0 * dr, c + s * min(42.4, z0 + 23.0))], (2.8, 1.0), 6.0, sway=WALK))          # a leg
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=5.0))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "CaseIn{k}"] + [f"{w}{{k}}_{i}_{q}" for w in ("Bar", "BarIn", "Fan") for i in range(2) for q in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "a hand of cards.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "hits the window.", grow=[("blade", "Stride{k}_0_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "four years underground.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "hums at dusk.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Melolontha",
    "premise": "Two cockchafers, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Cockchafers (Melolontha melolontha)", "kept": ["two stout beetles from above, tails to the heart, facing out, a sharp tail past the wing cases", "a row of solid triangles down each flank, a dark solid shield", "feelers that open in fans of three leaves"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Hum. Hit the window."},
}
