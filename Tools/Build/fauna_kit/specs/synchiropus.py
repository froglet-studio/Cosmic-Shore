"""The Synchiropus: two mandarinfish, tail to tail.

THE REAL ANIMAL (Synchiropus splendidus): as long as a finger, and painted by somebody who would not stop. It has no scales, only a coat of bitter slime. It is one of two animals known to have a truly blue pigment; every other blue is a trick of the light. A few minutes after sunset a pair rises from the coral cheek to cheek, lets go of some eggs, and falls back.

THE HYPERSEA'S: N = 2. Two small fish side on, tails to the heart, facing out: a tall spiked solid sail on the shoulders, broad open fans below, wide wandering solid bands looped over the side like a maze, a big frog's eye on top of the head and a small pout.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): rise, cheek to cheek.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, 6.0), P(12.0, 11.0), P(18.0, -1.0), P(30.0, 2.0), P(48.0, 9.0), P(64.0, 10.0), P(78.0, 6.0), P(88.0, -2.0), P(95.0, -7.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, -20.0), P(11.0, -26.0), P(18.0, -15.0), P(30.0, -18.0), P(46.0, -24.0), P(62.0, -26.0), P(74.0, -28.0), P(84.0, -23.0), P(92.0, -14.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    x = rib(f"Vane{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(66.0, -27.0))), P(66.0, -40.0), P(58.0, -54.0)], (1.4, 1.0), 5.0, normal=out, sway=WAG)          # the first back fin, a spiked sail
    y = rib(f"VaneIn{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(54.0, -25.0))), P(52.0, -34.0), P(52.0, -42.0)], (1.4, 1.0), 5.0, normal=out, sway=WAG)
    u = rib(f"Crest{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(48.0, -24.0))), P(44.0, -36.0), P(30.0, -36.0)], (1.4, 1.0), 5.0, normal=out, sway=WAG)          # the second
    v = rib(f"CrestIn{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(30.0, -18.0))), P(28.0, -24.0), P(24.0, -28.0)], (1.4, 1.0), 5.0, normal=out, sway=WAG)
    p = rib(f"Mask{k}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(70.0, 9.0))), P(68.0, 20.0), P(58.0, 30.0)], (1.4, 1.0), 5.0, normal=out, sway=WAG)          # the belly fan it walks on
    q0 = rib(f"MaskIn{k}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(58.0, 10.0))), P(52.0, 18.0), P(44.0, 25.0)], (1.4, 1.0), 5.0, normal=out, sway=WAG)
    limbs += [x, y, u, v, p, q0]
    membranes += [K.web(x, y, 3), K.web(u, v, 2), K.web(p, q0, 3)]
    x = rib(f"Band{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(26.0, -17.0))), P(28.0, -9.0), P(36.0, -5.0), P(40.0, -12.0), P(42.0, -19.0)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(30.0, -18.0))), P(31.0, -11.0), P(35.0, -9.0), P(37.0, -13.0), P(38.0, -19.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    x = rib(f"Band{k}_1", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(44.0, 8.0))), P(45.0, -2.0), P(52.0, -9.0), P(58.0, -2.0), P(56.0, 5.0)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_1", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(48.0, 9.0))), P(49.0, -1.0), P(52.0, -5.0), P(54.0, -1.0), P(53.0, 5.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    x = rib(f"Band{k}_2", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(58.0, -26.0))), P(58.0, -16.0), P(66.0, -8.0), P(72.0, -16.0)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_2", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(62.0, -26.0))), P(62.0, -17.0), P(66.0, -13.0), P(68.5, -17.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(82.0, -24.0))), P(82.0, -20.4), P(84.7, -19.1), P(85.3, -16.2), P(83.5, -13.9), P(80.5, -13.9), P(78.7, -16.2), P(79.3, -19.1), P(82.0, -20.4)], (1.4, 1.4), 3.0, normal=out))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0"] + [f"{w}{{k}}" for w in ("Vane", "VaneIn", "Crest", "CrestIn", "Mask", "MaskIn")] + [f"{w}{{k}}_{q}" for w in ("Band", "BandIn") for q in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "cheek to cheek.", grow=[("stream", "Mask{k}", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "truly blue.", grow=[("blade", "Vane{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "bitter.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "would not stop painting.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Synchiropus",
    "premise": "Two mandarinfish, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Mandarinfish (Synchiropus splendidus)", "kept": ["two small fish side on, tails to the heart, facing out", "a tall spiked solid sail on the shoulders and broad fans below", "wide solid bands looped over the side like a maze, a big frog eye on top of the head"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Rise, cheek to cheek."},
}
