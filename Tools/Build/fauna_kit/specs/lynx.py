"""The Lynx: two lynxes, rump to rump.

THE REAL ANIMAL (Lynx lynx): a cat on snowshoes. Its feet are as wide as a wolf's, though it weighs half as much. It has a tail that somebody seems to have cut short, side whiskers like a Victorian grandfather, and a black brush on the point of each ear that nobody can explain. It can see a mouse from seventy metres.

THE HYPERSEA'S: N = 2. Two tall cats side on, rumps to the heart, facing out: long legs on great broad feet, a short thick tail with a solid black tip, scattered solid spots, a round flat face with a deep pointed ruff under it, and sharp ears with a long black brush on each.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): listen.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(8.0, 3.0), P(20.0, -4.0), P(36.0, -5.0), P(50.0, 1.0), P(61.0, -5.0), P(69.0, -17.0), P(80.0, -20.0), P(89.0, -20.0), P(95.0, -25.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5.0, -12.0), P(9.0, -29.0), P(20.0, -33.0), P(38.0, -29.0), P(52.0, -32.0), P(60.0, -43.0), P(70.0, -49.0), P(79.0, -45.0), P(85.0, -36.0), P(93.0, -31.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    hub = min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(13.0, -29.0)))
    x = rib(f"Spot{k}_0", f"Hind{k}", [hub, P(13.5, -25.0), P(11.0, -22.0), P(14.0, -19.0)], (1.0, 1.2), 5.0, normal=out)          # a solid spot
    y = rib(f"SpotIn{k}_0", f"Hind{k}", [hub, P(14.5, -25.0), P(17.0, -22.0), P(14.0, -19.0)], (1.0, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    hub = min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(23.0, -6.0)))
    x = rib(f"Spot{k}_1", f"Fore{k}", [hub, P(22.5, -9.6), P(20.6, -12.0), P(23.0, -14.4)], (1.0, 1.2), 5.0, normal=out)          # a solid spot
    y = rib(f"SpotIn{k}_1", f"Fore{k}", [hub, P(23.5, -9.6), P(25.4, -12.0), P(23.0, -14.4)], (1.0, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    hub = min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(30.0, -31.0)))
    x = rib(f"Spot{k}_2", f"Hind{k}", [hub, P(29.5, -26.6), P(27.4, -24.0), P(30.0, -21.4)], (1.0, 1.2), 5.0, normal=out)          # a solid spot
    y = rib(f"SpotIn{k}_2", f"Hind{k}", [hub, P(30.5, -26.6), P(32.6, -24.0), P(30.0, -21.4)], (1.0, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    hub = min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(40.0, -6.0)))
    x = rib(f"Spot{k}_3", f"Fore{k}", [hub, P(39.5, -10.4), P(37.4, -13.0), P(40.0, -15.6)], (1.0, 1.2), 5.0, normal=out)          # a solid spot
    y = rib(f"SpotIn{k}_3", f"Fore{k}", [hub, P(40.5, -10.4), P(42.6, -13.0), P(40.0, -15.6)], (1.0, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    hub = min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(48.0, -31.0)))
    x = rib(f"Spot{k}_4", f"Hind{k}", [hub, P(47.5, -26.6), P(45.4, -24.0), P(48.0, -21.4)], (1.0, 1.2), 5.0, normal=out)          # a solid spot
    y = rib(f"SpotIn{k}_4", f"Hind{k}", [hub, P(48.5, -26.6), P(50.6, -24.0), P(48.0, -21.4)], (1.0, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    x = rib(f"Band{k}_9", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(58.0, -6.0))), P(65.0, -3.0), P(70.0, 2.0), P(73.0, 8.0)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_9", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(68.0, -19.0))), P(74.0, -10.0), P(76.0, -2.0), P(74.6, 7.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(78.0, -46.0))), P(76.5, -39.3), P(78.2, -38.1), P(78.2, -36.0), P(76.5, -34.7), P(74.5, -35.1), P(73.6, -37.0), P(74.5, -38.9), P(76.5, -39.3)], (1.4, 1.4), 3.0, normal=out))
    for q, (r0, f) in enumerate(((12.0, -4.0), (21.0, -1.0), (48.0, -1.0), (56.0, 1.0))):          # long legs on great broad feet
        a0, a1 = (min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0 + d, -2.0))) for d in (-3.0, 3.0))
        limbs.append(rib(f"Stride{k}_{q}", f"Fore{k}", [a0, P(r0 - 2.4 + f, 14.0), P(r0 - 3.0 + f, 30.0), P(r0 + 5.6 + f, 32.0), P(r0 + 6.0 + f, 26.0), P(r0 + 2.2 + f, 22.0), P(r0 + 2.0 + f, 12.0), a1], (1.8, 1.8), 7.0, normal=out, sway=WALK))
    for i, (r0, z0) in enumerate(((60.5, -43.0), (71.0, -49.0))):          # a sharp solid ear, and the brush on it
        x = rib(f"Peak{k}_{i}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0 - 5.0, z0 + 2.0))), P(r0 - 1.0, z0 - 11.0)], (1.4, 1.2), 4.0, normal=out, sway=WAG)
        y = rib(f"PeakIn{k}_{i}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0 + 4.0, z0))), P(r0 - 0.2, z0 - 11.0)], (1.4, 1.2), 4.0, normal=out, sway=WAG)
        limbs += [x, y, rib(f"Mask{k}_{i}", f"Peak{k}_{i}", [K.along(x, 0.96)[0], P(r0 - 2.0, z0 - 20.0)], (0.8, 0.5), 6.0, normal=out, sway=WAG)]
        membranes.append(K.web(x, y, 2))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Stride{k}_0", f"Stride{k}_1", f"Stride{k}_2", f"Stride{k}_3",):
        K.fill(outline, limbs, membranes, prisms)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0", "Band{k}_9", "BandIn{k}_9"] + [f"{w}{{k}}_{i}" for w in ("Peak", "PeakIn") for i in range(2)] + [f"{w}{{k}}_{q}" for w in ("Spot", "SpotIn") for q in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "listens.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "a mouse, seventy metres.", grow=[("blade", "Mask{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "on snowshoes.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "nobody can explain it.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Lynx",
    "premise": "Two lynxes, rump to rump.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Lynxes (Lynx lynx)", "kept": ["two tall cats side on, rumps to the heart, facing out", "long legs on great broad feet, scattered solid spots", "a round flat face with a pointed ruff under it, sharp ears with a long black brush on each"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Listen."},
}
