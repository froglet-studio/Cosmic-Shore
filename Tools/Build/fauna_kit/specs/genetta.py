"""The Genetta: two genets, rump to rump.

THE REAL ANIMAL (Genetta genetta): it looks like a cat drawn by somebody in a hurry: too long, too low, with too much tail. It is not a cat, it is older than cats. It will stand on its hind legs to look, and pour itself through any hole its head goes into. In Africa they have been photographed night after night riding about on the backs of buffalo and rhinos, for no reason anyone has proved.

THE HYPERSEA'S: N = 2. Two long low animals side on, rumps to the heart, facing out: three rows of solid spots along the side, a very long thick tail in solid rings carried up over the back, a pointed face, a big ear and short legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): ride the rhino.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(9.0, 2.0), P(20.0, 0.0), P(40.0, 2.0), P(58.0, 3.0), P(70.0, 0.0), P(80.0, -6.0), P(90.0, -11.0), P(101.0, -15.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(7.0, -10.0), P(16.0, -20.0), P(38.0, -22.0), P(56.0, -23.0), P(68.0, -31.0), P(76.0, -37.0), P(84.0, -31.0), P(92.0, -23.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    up = rib(f"Mask{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(8.0, -12.0))), P(3.5, -24.0), P(5.0, -40.0), P(14.0, -52.0), P(28.0, -57.0), P(42.0, -54.0), P(50.0, -46.0)], (1.6, 1.4), 5.0, normal=out, sway=WAG)          # the tail, two lines
    dn = rib(f"MaskIn{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(13.0, -18.0))), P(11.0, -27.0), P(13.0, -38.0), P(20.0, -45.0), P(29.0, -48.0), P(39.0, -47.0), P(49.0, -45.0)], (1.6, 1.4), 5.0, normal=out, sway=WAG)
    limbs += [up, dn]
    for q, t in enumerate((0.16, 0.36, 0.56, 0.76)):          # solid rings round it
        x = rib(f"Turn{k}_{q}", f"Mask{k}", [K.along(up, t)[0], K.along(dn, t)[0]], (1.0, 1.0), 4.0, normal=out, sway=WAG)
        y = rib(f"TurnIn{k}_{q}", f"Mask{k}", [K.along(up, t + 0.09)[0], K.along(dn, t + 0.09)[0]], (1.0, 1.0), 4.0, normal=out, sway=WAG)
        limbs += [x, y]
        membranes.append(K.web(x, y, 2))
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(84.0, -31.0))), P(84.8, -24.8), P(86.3, -24.3), P(86.8, -22.8), P(86.0, -21.5), P(84.4, -21.3), P(83.3, -22.4), P(83.5, -23.9), P(84.8, -24.8)], (1.4, 1.4), 3.0, normal=out))
    for q, (r0, d) in enumerate(((24.0, 7.0), (35.0, 7.0), (46.0, 7.0), (57.0, 7.0))):          # spots in rows, each a short thick dash
        for i, (nm, fr, z0) in enumerate((("Hind", low, -17.0), ("Fore", top, -4.0))):
            a0 = min((K.along(fr, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, z0)))
            limbs.append(rib(f"Bar{k}_{q}_{i}", f"{nm}{k}", [a0, P(r0 + 3.0, z0 + (1.0 if i == 0 else -1.0)), P(r0 + 7.0, z0 + (1.5 if i == 0 else -1.5))], (0.8, 3.4), 4.0, normal=out))
    for q, (r0, f) in enumerate(((15.0, -2.0), (22.0, 0.0), (62.0, 0.0), (69.0, 2.0))):          # four legs, each a post with a foot
        a0, a1 = (min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0 + d, 0.0))) for d in (-2.2, 2.2))
        limbs.append(rib(f"Stride{k}_{q}", f"Fore{k}", [a0, P(r0 - 1.5 + f, 12.0), P(r0 - 1.5 + f, 24.0), P(r0 + 3.3 + f, 24.0), P(r0 + 1.3 + f, 19.2), P(r0 + 1.3 + f, 10.1), a1], (1.8, 1.8), 7.0, normal=out, sway=WALK))
    x = rib(f"Peak{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(71.0, -33.0))), P(73.6, -46.0)], (1.4, 1.2), 4.0, normal=out, sway=WAG)          # a solid ear
    y = rib(f"PeakIn{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(78.0, -36.0))), P(74.4, -46.0)], (1.4, 1.2), 4.0, normal=out, sway=WAG)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Stride{k}_0", f"Stride{k}_1", f"Stride{k}_2", f"Stride{k}_3",):
        K.fill(outline, limbs, membranes, prisms)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0", "Peak{k}_0", "PeakIn{k}_0"] + [f"{w}{{k}}_{q}" for w in ("Turn", "TurnIn") for q in range(4)] + [f"Bar{{k}}_{q}_{i}" for q in range(4) for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "rides the rhino.", grow=[("stream", "Mask{k}", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "too much tail.", grow=[("blade", "Stride{k}_2", 0.28, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "older than cats.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "for no reason.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Genetta",
    "premise": "Two genets, rump to rump.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Genets (Genetta genetta)", "kept": ["two long low animals side on, rumps to the heart, facing out", "rows of solid spots along the side, a pointed face and a big ear", "a very long thick tail in solid rings carried up over the back"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Ride the rhino."},
}
