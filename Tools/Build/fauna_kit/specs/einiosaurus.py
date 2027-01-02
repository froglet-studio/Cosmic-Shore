"""The Einiosaurus: two buffalo lizards, tail to tail.

THE REAL ANIMAL (Einiosaurus procurvicornis): a cousin of Triceratops whose nose horn went the wrong way. In the young ones it stands up straight; as they grew it bent over forward and down, until an old one carried a great hook on its nose like a tin opener. It had almost no horns over the eyes, and two long straight spikes on the back of its frill. The Blackfeet, on whose land it was found, gave it its name: buffalo lizard.

THE HYPERSEA'S: N = 2. Two thickset plant eaters side on and on all fours, short tails to the heart, facing out: one huge solid horn on the nose hooked forward and down, a frill with two long solid spikes standing back from it, a parrot's beak.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): open the tin.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(10.0, -1.0), P(22.0, 6.0), P(40.0, 14.0), P(56.0, 14.0), P(68.0, 6.0), P(78.0, -1.0), P(92.0, -3.0), P(104.0, -1.0), P(110.0, 2.0), P(114.0, -3.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(8.0, -10.0), P(20.0, -20.0), P(38.0, -29.0), P(54.0, -29.0), P(62.0, -36.0), P(66.0, -48.0), P(74.0, -49.0), P(80.0, -36.0), P(92.0, -30.0), P(104.0, -24.0), P(112.0, -13.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    x = rib(f"Horn{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(90.0, -30.0))), P(94.0, -46.0), P(105.0, -55.0), P(118.0, -51.0), P(125.0, -38.0)], (1.8, 1.2), 5.0, normal=out)          # the nose horn, hooked forward and down
    y = rib(f"HornIn{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(105.0, -23.0))), P(105.0, -34.0), P(110.0, -41.0), P(117.0, -42.0), P(125.0, -37.0)], (1.8, 1.2), 5.0, normal=out)
    m = rib(f"Edge{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(80.0, -37.0))), P(80.0, -24.0), P(74.0, -10.0), min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(70.0, 5.0)))], (1.6, 1.4), 5.0, normal=out)          # the edge of the frill
    limbs += [x, y, m]
    membranes.append(K.web(x, y, 3))
    limbs.append(rib(f"Turn{k}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(109.0, 1.0))), P(102.0, -8.0), P(92.0, -11.0)], (1.0, 1.0), 4.0, normal=out))          # the mouth
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(88.0, -31.0))), P(88.0, -23.0), P(89.6, -22.2), P(89.9, -20.6), P(88.9, -19.2), P(87.1, -19.2), P(86.1, -20.6), P(86.4, -22.2), P(88.0, -23.0)], (1.4, 1.4), 3.0, normal=out))
    x = rib(f"Peak{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(62.0, -38.0))), P(41.6, -66.0)], (1.4, 1.2), 4.0, normal=out, sway=WAG)          # a solid ear
    y = rib(f"PeakIn{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(68.0, -48.0))), P(42.4, -66.0)], (1.4, 1.2), 4.0, normal=out, sway=WAG)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    x = rib(f"Peak{k}_1", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(68.0, -48.0))), P(57.6, -78.0)], (1.4, 1.2), 4.0, normal=out, sway=WAG)          # a solid ear
    y = rib(f"PeakIn{k}_1", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(75.0, -48.0))), P(58.4, -78.0)], (1.4, 1.2), 4.0, normal=out, sway=WAG)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    for q, (r0, f) in enumerate(((26.0, 3.0), (35.0, 4.0), (59.0, 2.0), (67.0, 4.0))):          # four legs, each a post with a foot
        a0, a1 = (min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0 + d, 0.0))) for d in (-3.0, 3.0))
        limbs.append(rib(f"Stride{k}_{q}", f"Fore{k}", [a0, P(r0 - 2.1 + f, 15.0), P(r0 - 2.1 + f, 30.0), P(r0 + 4.5 + f, 30.0), P(r0 + 1.8 + f, 24.0), P(r0 + 1.8 + f, 12.6), a1], (1.8, 1.8), 7.0, normal=out, sway=WALK))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Stride{k}_0", f"Stride{k}_1", f"Stride{k}_2", f"Stride{k}_3",):
        K.fill(outline, limbs, membranes, prisms)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0", "Turn{k}", "Horn{k}_0", "HornIn{k}_0", "Edge{k}", "Peak{k}_0", "PeakIn{k}_0", "Peak{k}_1", "PeakIn{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "walks with the herd.", grow=[("stream", "Stride{k}_0", 0.28, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "opens the tin.", grow=[("blade", "Horn{k}_0", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "buffalo lizard.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the wrong way.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Einiosaurus",
    "premise": "Two Einiosaurus, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Einiosaurus (Einiosaurus procurvicornis)", "kept": ["two thickset plant eaters side on and on all fours, short tails to the heart, facing out", "one huge solid horn on the nose hooked forward and down", "a frill with two long solid spikes standing back from it, a parrot beak"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Open the tin."},
}
