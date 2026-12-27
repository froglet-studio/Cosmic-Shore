"""The Allosaurus: two great hunters, jaws open, face to face.

THE REAL ANIMAL (Allosaurus fragilis): the commonest big hunter of the Jurassic, nine metres long. Its bite was no stronger than a leopard's; it seems to have opened its mouth absurdly wide and swung the top jaw down like an axe. One of them, called Big Al, had nineteen broken or infected bones and had gone on hunting with nearly all of them.
THE HYPERSEA'S: N = 2. Two heavy hunters facing, long deep heads with the jaws open and touching at the heart, a low ridge over each eye, a thick curved neck, arms with three hooked fingers, two great legs, and a long thick tail held level.

PRISMS: 4 along the back and tail of each (8) + 1 under the chest of each (2) + 1 sting = 11.
MOTION (science): circle. Circle. Swing the axe.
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
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(3.0, 5.0), P(10.0, 8.6), P(20.0, 9.6), P(27.0, 11.0), P(31.0, 13.0), P(37.0, 10.6), P(43.0, 8.0), P(47.0, 0.0), P(50.0, -13.0), P(58.0, -22.0), P(71.0, -25.0), P(86.0, -25.0), P(104.0, -24.0), P(124.0, -20.0), P(148.0, -12.0)], (2.6, 1.8), 5.0)          # a long skull, a ridge over the eye, a thick neck, a back, a long tail
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(12.0, 0.6), P(26.0, -1.0), P(17.0, -9.0), P(9.0, -14.0), P(12.0, -18.0), P(24.0, -15.0), P(33.0, -13.0), P(37.0, -23.0), P(42.0, -37.0), P(52.0, -46.0), P(64.0, -49.0), P(77.0, -47.0), P(91.0, -42.0), P(108.0, -35.0), P(128.0, -26.0), K.along(top, 0.985)[0]], (2.6, 1.8), 5.0)          # an open mouth, a lower jaw, a throat, a chest, a thick root to the tail
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.44, 0.54, 0.64, 0.80), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.44,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.10)[0]] + [P(28.0 - 1.8 * math.cos(q * 2 * math.pi / 6), 6.0 + 1.8 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    for i, up in enumerate((1.0, -1.0)):
        arm = rib(f"Crest{k}_{i}", f"Hind{k}", [K.along(low, 0.53)[0], V(40.0, 10.0 * up, -52.0), V(48.0, 14.0 * up, -61.0), V(33.0, 17.0 * up, -66.0)], (4.4, 2.2), 5.0)          # an arm held out over the nest
        limbs.append(arm)
        for q, (dr, dz) in enumerate(((-13.0, 5.0), (-14.0, -2.0), (-11.0, -9.0))):
            limbs.append(rib(f"Claw{k}_{i}_{q}", arm["name"], [K.along(arm, 0.98)[0], V(33.0 + dr * 0.6, 18.0 * up, -66.0 + dz * 0.9), V(33.0 + dr, 18.0 * up, -69.0 + dz)], (2.0, 1.0), 4.0))          # three long hooked fingers
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.42)[0], V(50.0, 8.0 * up, -33.0), V(62.0, 10.0 * up, -37.0), V(80.0, 9.0 * up, -34.0), V(94.0, 5.0 * up, -31.0), K.along(top, 0.74)[0]], (2.0, 2.0), 7.0))
        s = 5.0 * up
        for w, c, t, pts, toe in (("Stride", "ClawB", 0.60, ((72.0, -66.0), (90.0, -84.0), (78.0, -110.0)), 10.0),):          # a running leg
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0]] + [V(r - s * q / 2.0, 9.0 * up, z) for q, (r, z) in enumerate(pts)], (6.0 if w == "Stride" else 3.6, 2.2), 5.0, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.98)[0], V(pts[2][0] - s - toe, 10.0 * up, pts[2][1] - 3.0)], (3.4, 1.6), 3.8))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1"], limbs, membranes, a, (6.4, 4.4))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{i}" for w in ("Flank", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "nine metres, at a run.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "three hooks to a hand.", grow=[("blade", "Crest{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "nineteen broken bones.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "swing it like an axe.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Allosaurus",
    "premise": "Two great hunters, jaws open, face to face.",
    "role": "predator",
    "symmetry": N,
    "lead": 20.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Allosaurus (Allosaurus fragilis)", "kept": ["two heavy hunters facing, long deep heads with open jaws touching", "a low ridge over each eye, a thick curved neck", "arms with three hooked fingers, two great legs, a long thick level tail"],
              "changed": ["the heart is between their jaws", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Circle. Circle. Swing the axe."},
}
