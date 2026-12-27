"""The Hymenocera: the harlequin shrimp, two dinner plates with a small shrimp behind them.

THE REAL ANIMAL (Hymenocera picta): its claws are thin round plates as large as its body and it holds them out in front like a bather with towels. It eats starfish, one arm at a time, over weeks.
THE HYPERSEA'S: N = 2, seen from above. A short thick body in bands, a tail fan, two broad leaf feelers standing up at the brow, and the two enormous oval plates with spots on them.

PRISMS: 3 round each plate (6) + 2 down the back a side (4) + 1 sting = 11.
MOTION (science): it waves the plates slowly, one a little after the other, all day.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 76.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -25.0], [0, 0, -50.0], [0, 0, -LONG]], girth=(1.9, 0.9), design="core", step=2.8)

WAVE = {"dir": [0.4, 0, 1], "amp": 4.5, "waves": 0.2, "pow": 1.4}
WALK = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 32.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 34.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    side = rib(f"Side{k}", None, [P(1.8, 32.4), P(6.0, 27.0), P(10.8, 13.0), P(11.4, -3.0), P(9.4, -15.0), P(6.0, -27.0), P(3.0, -36.0), P(0.3, -38.0)], (2.2, 1.9), 1.8)
    beak = rib(f"Face{k}", None, [P(1.8, 32.4), P(3.0, 35.0), P(1.8, 40.0), P(0.3, 45.0)], (1.6, 0.8), 1.7)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(beak, 0.22)[0]] + [P(*q) for q in loop(7.0, 36.0, 1.5, 1.5, 7)], (1.2, 1.2), 0.9)
    leaf = rib(f"Petal{k}", f"Face{k}", [K.along(beak, 0.42)[0], P(4.0, 43.0), P(3.6, 50.0), P(7.0, 58.6), P(11.8, 54.0), P(10.6, 46.0), P(5.0, 40.6)], (1.5, 1.2), 1.7)          # a leaf feeler
    vein = rib(f"Vein{k}", f"Petal{k}", [K.along(leaf, 0.10)[0], P(7.0, 47.0), P(7.6, 55.0)], (1.0, 0.6), 2.2)
    limbs += [side, beak, lamp, leaf, vein]
    for j in range(5):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (12.0, 2.0, -8.0, -18.0, -27.0)[j] - S, 0.85, (1.3, 1.3), 2.6))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -13.0, -S - 31.0, step=3.2))
    arm = rib(f"Reach{k}", f"Side{k}", [K.along(side, 0.24)[0], P(18.0, 13.0), P(23.0, 16.0)], (2.4, 2.0), 1.9, sway=WAVE)
    R1, Z1, cr, cz, th = 17.0, 12.5, 38.0, 24.0, 0.45          # the plate: a broad oval, tilted out and forward
    E = lambda w, m=1.0: P(cr + m * (R1 * math.cos(w) * math.cos(th) - Z1 * math.sin(w) * math.sin(th)), cz + m * (R1 * math.cos(w) * math.sin(th) + Z1 * math.sin(w) * math.cos(th)))
    root = K.along(arm, 0.96)[0]
    upper = rib(f"Plate{k}_0", f"Reach{k}", [root] + [E(math.pi - u) for u in (0.12, 0.7, 1.3, 1.9, 2.5, 3.0)], (1.9, 1.5), 1.8, sway=WAVE)
    lower = rib(f"Plate{k}_1", f"Reach{k}", [root] + [E(math.pi + u) for u in (0.12, 0.7, 1.3, 1.9, 2.5, 3.0)], (1.9, 1.5), 1.8, sway=WAVE)
    limbs += [arm, upper, lower]
    membranes.append(K.web(f"Plate{k}_0", f"Plate{k}_1", 2))
    for j, (w, m, g) in enumerate(((2.4, 0.50, 3.2), (0.4, 0.52, 3.8), (4.4, 0.46, 2.8))):          # spots on it, big and round
        c = E(w, m)
        r0, z0 = K.rz(c)[0], c[2] + S
        near = K.along((upper, lower, lower)[j] if j else upper, (0.30, 0.80, 0.50)[j])[0]
        limbs.append(rib(f"Spot{k}_{j}", f"Plate{k}_{0 if j == 0 else 1}", [near] + [P(*q) for q in loop(r0, z0, g, g, 8)], (1.2, 1.2), 1.7, sway=WAVE))
    for j, (t, pts) in enumerate(((0.44, ((20.0, -2.0), (28.0, -3.0), (32.0, -10.0))), (0.56, ((19.0, -12.0), (26.0, -17.0), (29.0, -26.0))), (0.68, ((16.0, -21.0), (21.0, -29.0), (22.0, -39.0))))):
        limbs.append(rib(f"Stride{k}_{j}", f"Side{k}", [K.along(side, t)[0], *(P(*p) for p in pts)], (1.6, 0.6), 2.1, sway=WALK))
    for j, (r, z) in enumerate(((4.0, -52.0), (10.6, -49.0))):          # the tail fan
        limbs.append(rib(f"Fan{k}_{j}", f"Side{k}", [K.along(side, 0.95)[0], P(r * 0.5 + 0.4, -42.0), P(r - 1.8, z + 2.0), P(r + 0.6, z - 0.6), P(r + 1.4, z + 4.0), P(r * 0.6 + 1.0, -42.6)], (1.3, 1.0), 1.8))
    prisms += K.plates(side, (0.46, 0.62), (0.5, 1.9, 4.0)) + K.plates(upper, (0.26,), (0.5, 2.0, 4.4)) + K.plates(lower, (0.34, 0.66), (0.5, 2.0, 4.4))
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 31.6, 5.0))
SKIN = ["Ridge{k}", "Lamp{k}", "Vein{k}"] + [f"Spot{{k}}_{j}" for j in range(3)] + [f"Hoop{{k}}_{j}" for j in range(5)] + [f"Stride{{k}}_{j}" for j in range(3)] + [f"Fan{{k}}_{j}" for j in range(2)]

K.stout_all(["Stride#_#", "Reach#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it is in no hurry. Ask the starfish.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "a very polite wave from something with a plan.", grow=[("blade", "Reach{k}", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Plate{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "two plates, one guest.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it waved from much too far away.", grow=[("thread", "Reach{k}", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Hymenocera",
    "premise": "It carries two plates everywhere it goes. It is always about to be served.",
    "role": "predator",
    "symmetry": N,
    "lead": 26.6,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Harlequin shrimp (Hymenocera picta)", "kept": ["claws like broad round plates with spots", "two leaf feelers at the brow", "a banded body and a tail fan"],
              "changed": ["no up: two faces the same", "a sting past the fan"], "vessel": "no hull carries its own plates"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Wave. Wait. Wave."},
}
