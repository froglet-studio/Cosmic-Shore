"""The Nasua: two coatis, rump to rump.

THE REAL ANIMAL (Nasua narica): the females go about in bands of thirty with their tails straight up, so that nobody gets lost in the long grass. The nose is a tool: it bends sixty degrees either way and turns over leaves by itself. It can turn its ankles round and come down a tree head first. The males are only asked over once a year.

THE HYPERSEA'S: N = 2. Two long low animals side on, rumps to the heart, facing out: a tail as long as the body held straight up like a flagpole, with solid dark rings, a very long turned-up snout, a small round ear, a masked eye and four short legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): tails up.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(8.0, 5.0), P(20.0, 3.0), P(36.0, 3.0), P(50.0, 6.0), P(58.0, 1.0), P(66.0, -7.0), P(80.0, -8.0), P(92.0, -10.0), P(101.0, -15.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(3.0, -9.0), P(8.0, -20.0), P(20.0, -26.0), P(36.0, -25.0), P(50.0, -24.0), P(60.0, -28.0), P(69.0, -29.0), P(77.0, -22.0), P(89.0, -17.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    tail_ = rib(f"Plume{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(9.0, -21.0))), P(13.0, -34.0), P(13.4, -52.0), P(13.4, -70.0), P(17.0, -82.0), P(22.0, -84.0), P(22.6, -72.0), P(22.6, -52.0), P(22.6, -34.0), P(18.0, -26.6)], (1.6, 1.4), 7.0, normal=out, sway=WAG)          # a tail like a flagpole
    limbs.append(tail_)
    x = rib(f"Band{k}_0", f"Plume{k}", [K.along(tail_, 0.120)[0], P(18.0, -33.0), P(22.4, -32.0)], (1.2, 1.2), 5.0, normal=out, sway=WAG)          # a dark ring round the tail
    y = rib(f"BandIn{k}_0", f"Plume{k}", [K.along(tail_, 0.180)[0], P(18.0, -41.0), P(22.4, -40.0)], (1.2, 1.2), 5.0, normal=out, sway=WAG)
    limbs += [x, y]
    membranes.append(K.web(x, y, 3))
    x = rib(f"Band{k}_1", f"Plume{k}", [K.along(tail_, 0.240)[0], P(18.0, -49.0), P(22.4, -48.0)], (1.2, 1.2), 5.0, normal=out, sway=WAG)          # a dark ring round the tail
    y = rib(f"BandIn{k}_1", f"Plume{k}", [K.along(tail_, 0.300)[0], P(18.0, -57.0), P(22.4, -56.0)], (1.2, 1.2), 5.0, normal=out, sway=WAG)
    limbs += [x, y]
    membranes.append(K.web(x, y, 3))
    x = rib(f"Band{k}_2", f"Plume{k}", [K.along(tail_, 0.360)[0], P(18.0, -65.0), P(22.4, -64.0)], (1.2, 1.2), 5.0, normal=out, sway=WAG)          # a dark ring round the tail
    y = rib(f"BandIn{k}_2", f"Plume{k}", [K.along(tail_, 0.420)[0], P(18.0, -73.0), P(22.4, -72.0)], (1.2, 1.2), 5.0, normal=out, sway=WAG)
    limbs += [x, y]
    membranes.append(K.web(x, y, 3))
    x = rib(f"Band{k}_9", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(68.0, -29.0))), P(66.0, -23.0), P(70.0, -17.0), P(77.0, -14.0)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_9", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(78.0, -21.5))), P(77.0, -20.0), P(80.0, -17.0), P(79.0, -14.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    for q, (r0, f) in enumerate(((13.0, -3.0), (22.0, 0.0), (45.0, 0.0), (53.0, 2.0))):          # four legs, each a post with a foot
        a0, a1 = (min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0 + d, 0.0))) for d in (-3.0, 3.0))
        limbs.append(rib(f"Stride{k}_{q}", f"Fore{k}", [a0, P(r0 - 2.1 + f, 13.0), P(r0 - 2.1 + f, 26.0), P(r0 + 4.5 + f, 26.0), P(r0 + 1.8 + f, 20.8), P(r0 + 1.8 + f, 10.9), a1], (1.8, 1.8), 7.0, normal=out, sway=WALK))
    limbs.append(rib(f"Mask{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(61.0, -28.0))), P(59.0, -36.0), P(65.0, -39.0), P(69.0, -34.0), P(68.0, -29.0)], (1.6, 1.4), 4.0, normal=out, sway=WAG))          # a small round ear
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Stride{k}_0", f"Stride{k}_1", f"Stride{k}_2", f"Stride{k}_3",):
        K.fill(outline, limbs, membranes, prisms)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Plume{k}", "Band{k}_9", "BandIn{k}_9"] + [f"{w}{{k}}_{q}" for w in ("Band", "BandIn") for q in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "tails up.", grow=[("stream", "Stride{k}_2", 0.28, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "a nose that is a tool.", grow=[("blade", "Stride{k}_0", 0.28, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_2"], bare=SKIN),
    "Mass": K.form(limbs, N, "head first down a tree.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "once a year.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Nasua",
    "premise": "Two coatis, rump to rump.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Coatis (Nasua narica)", "kept": ["two long low animals side on, rumps to the heart, facing out", "a tail as long as the body held straight up, with solid dark rings", "a very long turned-up snout, a small round ear, a dark mask"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Tails up."},
}
