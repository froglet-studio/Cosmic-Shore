"""The Asinus: two donkeys, tail to tail.

THE REAL ANIMAL (Equus asinus): it comes from the desert, where the grass is thin and the neighbours are far apart, so it has ears like sails to lose the heat and a voice that carries three kilometres. What is called stubborn is a donkey thinking: a horse runs first, and a donkey stops and looks. It carries a dark cross on its back and shoulders, and it never forgets another donkey.

THE HYPERSEA'S: N = 2. Two small neat horses side on, tails to the heart, facing out: two very long solid ears standing up, a stiff short mane, a dark cross of one solid stripe down the shoulder, a pale blunt nose with a solid ring behind it, and thin straight legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): stop and look.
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
    P = K.domed(a, -8.0, 30.0, 14.0, droop=0.3, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(10.0, 0.0), P(22.0, 8.0), P(40.0, 11.0), P(56.0, 9.0), P(66.0, -2.0), P(74.0, -16.0), P(84.0, -22.0), P(95.0, -14.0), P(105.0, -7.0), P(111.0, -11.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(10.0, -13.0), P(22.0, -22.0), P(40.0, -21.0), P(54.0, -25.0), P(64.0, -38.0), P(74.0, -50.0), P(84.0, -49.0), P(96.0, -35.0), P(108.0, -20.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Edge{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(53.0, -25.0))), P(53.0, -12.0), P(55.0, 0.0)], (3.4, 1.6), 4.0, normal=out))          # the stripe down the shoulder
    limbs.append(rib(f"Turn{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(99.0, -31.0))), P(97.0, -22.0), min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(95.0, -14.0)))], (2.6, 2.6), 4.0, normal=out))          # where the pale nose begins
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(84.0, -40.0))), P(84.8, -33.0), P(86.4, -32.4), P(87.0, -30.8), P(86.1, -29.3), P(84.3, -29.1), P(83.1, -30.3), P(83.3, -32.1), P(84.8, -33.0)], (1.4, 1.4), 3.0, normal=out))
    x = rib(f"Peak{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(69.0, -45.0))), P(56.6, -79.0)], (1.4, 1.2), 4.0, normal=out, sway=WAG)          # a solid ear
    y = rib(f"PeakIn{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(74.0, -50.0))), P(57.4, -79.0)], (1.4, 1.2), 4.0, normal=out, sway=WAG)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    x = rib(f"Peak{k}_1", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(84.0, -49.0))), P(79.6, -84.0)], (1.4, 1.2), 4.0, normal=out, sway=WAG)          # a solid ear
    y = rib(f"PeakIn{k}_1", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(78.0, -50.8))), P(80.4, -84.0)], (1.4, 1.2), 4.0, normal=out, sway=WAG)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    limbs.append(rib(f"Hair{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(58.0, -31.0))), P(53.0, -36.0)], (1.6, 0.6), 5.0, normal=out, sway=WALK))
    limbs.append(rib(f"Hair{k}_1", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(62.0, -36.0))), P(57.0, -41.0)], (1.6, 0.6), 5.0, normal=out, sway=WALK))
    limbs.append(rib(f"Hair{k}_2", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(66.0, -41.0))), P(61.0, -46.0)], (1.6, 0.6), 5.0, normal=out, sway=WALK))
    for q, (r0, f) in enumerate(((22.0, 0.0), (31.0, 1.0), (54.0, 0.0), (62.0, 2.0))):          # four legs, each a post with a foot
        a0, a1 = (min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0 + d, 0.0))) for d in (-2.2, 2.2))
        limbs.append(rib(f"Stride{k}_{q}", f"Fore{k}", [a0, P(r0 - 1.5 + f, 16.0), P(r0 - 1.5 + f, 32.0), P(r0 + 3.3 + f, 32.0), P(r0 + 1.3 + f, 25.6), P(r0 + 1.3 + f, 13.4), a1], (1.8, 1.8), 7.0, normal=out, sway=WALK))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Stride{k}_0", f"Stride{k}_1", f"Stride{k}_2", f"Stride{k}_3",):
        K.fill(outline, limbs, membranes, prisms)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0", "Turn{k}", "Edge{k}", "Peak{k}_0", "PeakIn{k}_0", "Peak{k}_1", "PeakIn{k}_1"] + [f"Hair{{k}}_{q}" for q in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "walks the hill.", grow=[("stream", "Stride{k}_0", 0.28, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "turns an ear.", grow=[("blade", "Peak{k}_1", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "stops and looks.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "is heard in the next valley.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Asinus",
    "premise": "Two donkeys, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Donkeys (Equus asinus)", "kept": ["two small neat horses side on, tails to the heart, facing out", "two very long solid ears standing up, a stiff short mane, one solid stripe down the shoulder", "a blunt nose with a solid ring behind it, thin straight legs"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Stop and look."},
}
