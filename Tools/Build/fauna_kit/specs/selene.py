"""The Selene: two lookdowns, face to face.

THE REAL ANIMAL (Selene vomer): the eye is at the top of the head and the mouth is at the bottom, and between them is a great deal of nothing, which gives it the look of someone reading a poor report. From the side it is a silver plate; from the front it is a line. In open water it hangs at an angle that turns the light away, and a whole shoal of them can be gone while you are looking at it.
THE HYPERSEA'S: N = 2. Two silver plates of fish facing, small mouths touching at the heart, a face that goes straight up from the mouth to a corner, a high eye, two long threads of fin trailing back above and below, and a thin forked tail.

PRISMS: 4 along the belly of each (8) + 1 at the tail of each (2) + 1 sting = 11.
MOTION (science): tilt. Vanish. Tilt back.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, 5.0), P(10.0, 14.0), P(14.0, 23.0), P(21.0, 28.0), P(31.0, 26.0), P(46.0, 17.0), P(62.0, 6.0), P(78.0, -5.0), P(90.0, -11.0), P(100.0, -13.0)], (2.4, 1.6), 5.0)          # a face straight up to a corner, a back falling away
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(3.6, -6.0), P(8.0, -12.0), P(13.0, -22.0), P(21.0, -30.0), P(33.0, -34.0), P(47.0, -33.0), P(62.0, -28.0), P(77.0, -21.0), P(89.0, -16.6), K.along(top, 0.985)[0]], (2.4, 1.6), 5.0)          # a small chin, a belly like the edge of a plate
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.27, 0.40, 0.53, 0.66), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.90,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.16)[0]] + [P(20.0 - 3.0 * math.cos(q * 2 * math.pi / 7), 13.0 + 3.0 * math.sin(q * 2 * math.pi / 7)) for q in range(8)], (2.4, 2.4), 2.6, normal=out))
    for w, par, t, u, pts, back in (("Crest", "Fore", 0.45, 0.62, ((60.0, 24.0), (82.0, 23.0), (108.0, 14.0)), (74.0, 10.0)), ("Case", "Hind", 0.42, 0.62, ((60.0, -46.0), (82.0, -50.0), (108.0, -48.0)), (72.0, -34.0))):          # a thread of fin, above and below
        side = top if par == "Fore" else low
        lead = rib(f"{w}{k}", f"{par}{k}", [K.along(side, t)[0]] + [P(r, z) for r, z in pts], (2.8, 0.6), 6.0, normal=out, sway=WAG)
        trail = rib(f"{w}In{k}", f"{par}{k}", [K.along(side, u)[0], P(*back), P(pts[1][0] + 2.0, pts[1][1] * 0.9 - 1.0)], (1.8, 0.8), 6.0, normal=out, sway=WAG)
        limbs += [lead, trail]
        membranes.append(K.web(lead, trail, 2))
    TZ = -13.0
    for w, z0, z1 in (("Wake", -4.0, 10.0), ("Barb", -22.0, -37.0)):          # a forked tail
        edge = rib(f"{w}{k}", f"Fore{k}", [K.along(top, 0.94)[0], P(107.0, z0), P(122.0, z1)], (2.6, 1.0), 5.0, normal=out, sway=WAG)
        notch = rib(f"{w}In{k}", f"Fore{k}", [K.along(top, 0.985)[0], P(109.0, z0 * 0.6 + TZ * 0.4), P(120.0, z1 * 0.95 + TZ * 0.05)], (1.8, 0.8), 5.0, normal=out, sway=WAG)
        limbs += [edge, notch]
        membranes.append(K.web(edge, notch, 2))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Hind{k}", [K.along(low, 0.16)[0], V(24.0, 7.0 * up, -8.0), V(38.0, 15.0 * up, -10.0), V(52.0, 20.0 * up, -18.0)], (2.8, 0.8), 5.0, sway=WALK))          # a side fin
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "CrestIn{k}", "CaseIn{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask",) for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "tilt, and vanish.", grow=[("stream", "Crest{k}", 0.6, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "a thread to spare.", grow=[("blade", "Mask{k}_1", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "the edge of a plate.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a poor report.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Selene",
    "premise": "Two lookdowns, face to face.",
    "role": "predator",
    "symmetry": N,
    "lead": 28.5,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Lookdowns (Selene vomer)", "kept": ["two silver plates of fish facing, small mouths touching", "a face straight up from the mouth to a corner, a high eye", "two long threads of fin trailing back above and below, a thin forked tail"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Tilt. Vanish. Tilt back."},
}
