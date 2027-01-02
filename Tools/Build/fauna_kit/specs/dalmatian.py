"""The Dalmatian: two Dalmatians, tail to tail.

THE REAL ANIMAL (Canis familiaris, the Dalmatian): born plain white, and the spots come up later like a photograph in a tray. It was bred to run beside carriages all day, under the axle, and then beside fire engines, because it got on with the horses. One in ten or so is deaf. It grins when it is sorry.

THE HYPERSEA'S: N = 2. Two lean dogs side on, tails to the heart, facing out: solid round spots all over a pale body, a deep chest and a tucked waist, a long neck, a square muzzle, a dark hanging ear and four long running legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): run under the carriage.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(8.0, 2.0), P(20.0, -7.0), P(36.0, -10.0), P(48.0, -4.0), P(56.0, -8.0), P(62.0, -22.0), P(70.0, -30.0), P(80.0, -31.0), P(90.0, -32.0), P(94.0, -37.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5.0, -10.0), P(10.0, -24.0), P(20.0, -29.0), P(38.0, -28.0), P(50.0, -33.0), P(57.0, -45.0), P(64.0, -54.0), P(73.0, -53.0), P(78.0, -45.0), P(91.0, -42.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    hub = min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(13.0, -26.0)))
    x = rib(f"Spot{k}_0", f"Hind{k}", [hub, P(14.5, -23.4), P(11.6, -20.0), P(15.0, -16.6)], (1.0, 1.2), 5.0, normal=out)          # a solid spot
    y = rib(f"SpotIn{k}_0", f"Hind{k}", [hub, P(15.5, -23.4), P(18.4, -20.0), P(15.0, -16.6)], (1.0, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    hub = min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(23.0, -9.0)))
    x = rib(f"Spot{k}_1", f"Fore{k}", [hub, P(22.5, -11.6), P(20.6, -14.0), P(23.0, -16.4)], (1.0, 1.2), 5.0, normal=out)          # a solid spot
    y = rib(f"SpotIn{k}_1", f"Fore{k}", [hub, P(23.5, -11.6), P(25.4, -14.0), P(23.0, -16.4)], (1.0, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    hub = min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(31.0, -29.0)))
    x = rib(f"Spot{k}_2", f"Hind{k}", [hub, P(30.5, -26.0), P(28.0, -23.0), P(31.0, -20.0)], (1.0, 1.2), 5.0, normal=out)          # a solid spot
    y = rib(f"SpotIn{k}_2", f"Hind{k}", [hub, P(31.5, -26.0), P(34.0, -23.0), P(31.0, -20.0)], (1.0, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    hub = min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(41.0, -9.0)))
    x = rib(f"Spot{k}_3", f"Fore{k}", [hub, P(39.5, -11.8), P(36.8, -15.0), P(40.0, -18.2)], (1.0, 1.2), 5.0, normal=out)          # a solid spot
    y = rib(f"SpotIn{k}_3", f"Fore{k}", [hub, P(40.5, -11.8), P(43.2, -15.0), P(40.0, -18.2)], (1.0, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    hub = min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(48.0, -31.0)))
    x = rib(f"Spot{k}_4", f"Hind{k}", [hub, P(48.5, -27.6), P(46.4, -25.0), P(49.0, -22.4)], (1.0, 1.2), 5.0, normal=out)          # a solid spot
    y = rib(f"SpotIn{k}_4", f"Hind{k}", [hub, P(49.5, -27.6), P(51.6, -25.0), P(49.0, -22.4)], (1.0, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    hub = min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(55.0, -7.0)))
    x = rib(f"Spot{k}_5", f"Fore{k}", [hub, P(53.5, -12.6), P(51.6, -15.0), P(54.0, -17.4)], (1.0, 1.2), 5.0, normal=out)          # a solid spot
    y = rib(f"SpotIn{k}_5", f"Fore{k}", [hub, P(54.5, -12.6), P(56.4, -15.0), P(54.0, -17.4)], (1.0, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    hub = min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(58.0, -46.0)))
    x = rib(f"Spot{k}_6", f"Hind{k}", [hub, P(56.5, -35.8), P(54.2, -33.0), P(57.0, -30.2)], (1.0, 1.2), 5.0, normal=out)          # a solid spot
    y = rib(f"SpotIn{k}_6", f"Hind{k}", [hub, P(57.5, -35.8), P(59.8, -33.0), P(57.0, -30.2)], (1.0, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    x = rib(f"Band{k}_9", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(60.0, -49.0))), P(62.0, -44.0), P(61.0, -37.0), P(64.0, -33.0)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_9", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(68.0, -54.0))), P(70.0, -47.0), P(70.0, -39.0), P(66.0, -33.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(75.0, -50.0))), P(75.7, -45.7), P(77.5, -45.1), P(78.2, -43.3), P(77.2, -41.7), P(75.4, -41.4), P(74.0, -42.7), P(74.1, -44.6), P(75.7, -45.7)], (1.4, 1.4), 3.0, normal=out))
    limbs.append(rib(f"Stride{k}_0", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(9.0, -2.0))), P(13.0, 14.0), P(5.0, 32.0)], (2.8, 2.0), 6.0, normal=out, sway=WALK))
    limbs.append(rib(f"Stride{k}_1", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(14.0, -2.0))), P(22.0, 13.0), P(15.0, 32.0)], (2.8, 2.0), 6.0, normal=out, sway=WALK))
    limbs.append(rib(f"Stride{k}_2", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(46.0, -2.0))), P(45.0, 14.0), P(42.0, 32.0)], (2.8, 2.0), 6.0, normal=out, sway=WALK))
    limbs.append(rib(f"Stride{k}_3", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(52.0, -2.0))), P(60.0, 10.0), P(58.0, 31.0)], (2.8, 2.0), 6.0, normal=out, sway=WALK))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0", "Band{k}_9", "BandIn{k}_9"] + [f"{w}{{k}}_{q}" for w in ("Spot", "SpotIn") for q in range(7)]

K.stout_all(["Stride#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "beside the fire engine.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "under the axle.", grow=[("blade", "Stride{k}_3", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "born plain white.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "grins when it is sorry.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Dalmatian",
    "premise": "Two Dalmatians, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Dalmatians (Canis familiaris)", "kept": ["two lean dogs side on, tails to the heart, facing out", "solid round spots all over a pale body", "a deep chest and a tucked waist, a square muzzle, a dark hanging ear, four long legs"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Run under the carriage."},
}
