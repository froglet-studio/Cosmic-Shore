"""The Kelenken: two terror birds, tail to tail.

THE REAL ANIMAL (Kelenken guillermoi): the bird with the biggest skull of all, as long as a man's arm, and most of it beak. It stood three metres tall and could not fly, and it had no need to: for sixty million years, while South America was an island, birds like this one were the lions there. It chopped down with that hook like an axe. It is named for a spirit in a Tehuelche story, a giant bird of prey.

THE HYPERSEA'S: N = 2. Two huge running birds side on, tails to the heart, facing out: a gigantic solid beak as deep as the head, hooked down at the tip like an axe, a thick neck, a tiny useless wing and two long strong legs with claws.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): the lions were birds.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(8.0, -8.0), P(18.0, -1.0), P(32.0, 1.0), P(44.0, -4.0), P(54.0, -15.0), P(64.0, -31.0), P(73.0, -43.0), P(83.0, -46.0), P(87.0, -55.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(3.0, -20.0), P(14.0, -22.0), P(28.0, -24.0), P(40.0, -28.0), P(49.0, -38.0), P(58.0, -54.0), P(68.0, -68.0), P(78.0, -69.0), P(86.0, -64.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    x = rib(f"Vane{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(83.0, -66.0))), P(95.0, -65.0), P(106.0, -61.0), P(115.0, -53.0), P(116.0, -40.0)], (1.8, 1.4), 5.0, normal=out)          # the upper beak, deep, hooked down like an axe
    y = rib(f"VaneIn{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(86.5, -54.0))), P(94.0, -52.5), P(103.0, -51.0), P(109.0, -48.0), P(115.0, -40.0)], (1.4, 1.2), 5.0, normal=out)
    u = rib(f"Mask{k}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(81.0, -45.5))), P(92.0, -45.0), P(105.0, -46.0)], (1.4, 1.2), 5.0, normal=out)          # the lower beak
    v = rib(f"MaskIn{k}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(86.0, -52.0))), P(95.0, -51.0), P(105.0, -47.5)], (1.4, 1.2), 5.0, normal=out)
    limbs += [x, y, u, v]
    membranes += [K.web(x, y, 4), K.web(u, v, 2)]
    x = rib(f"Band{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(24.0, -23.0))), P(22.0, -14.0), P(17.0, -9.0)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(36.0, -26.0))), P(32.0, -13.0), P(18.0, -8.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(75.0, -69.0))), P(76.5, -61.4), P(78.5, -60.8), P(79.4, -58.9), P(78.4, -57.1), P(76.4, -56.7), P(74.8, -58.0), P(74.9, -60.1), P(76.5, -61.4)], (1.4, 1.4), 3.0, normal=out))
    for q, (r0, z0, kn, an, toe) in enumerate(((26.0, 1.0, (38.0, 11.0), (27.0, 22.0), (33.0, 32.0)), (40.0, -2.0, (60.0, 3.0), (60.0, 16.0), (74.0, 26.0)))):          # long strong legs, claws on
        a0 = min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, z0)))
        leg = rib(f"Stride{k}_{q}", f"Fore{k}", [a0, P(*kn), P(*an), P(*toe)], (3.6, 2.0), 5.0, normal=out)
        limbs.append(leg)
        for i in range(3):
            limbs.append(rib(f"Talon{k}_{q}_{i}", f"Stride{k}_{q}", [K.along(leg, 1.0)[0], P(toe[0] + (9.0, 6.0, -4.0)[i], toe[1] + (-2.0, 2.0, 1.5)[i])], (1.4, 0.6), 5.0, normal=out))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0", "Vane{k}", "VaneIn{k}", "Mask{k}", "MaskIn{k}", "Band{k}_0", "BandIn{k}_0"] + [f"Talon{{k}}_{q}_{i}" for q in range(2) for i in range(3)]

K.stout_all(["Stride#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "runs it down.", grow=[("stream", "Stride{k}_0", 0.28, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "chops like an axe.", grow=[("blade", "Stride{k}_1", 0.28, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "no need to fly.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the lions were birds.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Kelenken",
    "premise": "Two terror birds, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Terror birds (Kelenken guillermoi)", "kept": ["two huge running birds side on, tails to the heart, facing out", "a gigantic solid beak as deep as the head, hooked down at the tip like an axe", "a thick neck, a tiny useless wing, two long strong legs with claws"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "The lions were birds."},
}
