"""The Nycticorax: two night herons, back to back.

THE REAL ANIMAL (Nycticorax nycticorax): its name means night raven, for the croak it makes going over in the dark. It sleeps the day away hunched in a tree and works the shift the other herons leave. It has been seen putting bread on the water and waiting for a fish. The two white plumes at the back of the head are raised for one purpose only, a greeting.

THE HYPERSEA'S: N = 2. Two stocky hunched birds standing with their tails to the heart, facing out, a solid dark cap and a solid dark back on a body otherwise pale and open, no neck to speak of, a heavy bill, short legs, and two long thin plumes lying down the back.

PRISMS: 4 along the breast of each (8) + 1 at the root of each tail (2) + 1 sting = 11.
MOTION (science): wait. Wait. Croak.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(14.0, 2.0), P(30.0, 9.0), P(46.0, 14.0), P(59.0, 15.0), P(68.0, 19.0), P(76.0, 26.0), P(87.0, 28.0), P(97.0, 23.0), P(102.0, 16.0)], (2.8, 1.8), 5.0)          # a short tail, a humped back, a big head sunk in the shoulders
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(14.0, -8.0), P(30.0, -19.0), P(46.0, -25.0), P(62.0, -22.0), P(75.0, -11.0), P(83.0, 1.0), P(91.0, 8.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # a round breast, a throat
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.97)[0]] + [P(93.0 + 2.8 * math.cos(q * 2 * math.pi / 7), 15.0 + 2.8 * math.sin(q * 2 * math.pi / 7)) for q in range(8)], (2.4, 2.4), 2.4, normal=out))
    a = rib(f"Claw{k}", f"Fore{k}", [K.along(top, 0.965)[0], P(112.0, 15.0), P(124.0, 9.0), P(132.0, 2.0)], (2.6, 0.9), 5.0, normal=out)          # a heavy bill
    b = rib(f"ClawIn{k}", f"Hind{k}", [K.along(low, 0.95)[0], P(110.0, 7.6), P(121.0, 4.0), P(131.4, 1.4)], (2.4, 0.9), 5.0, normal=out)
    limbs += [a, b]
    membranes.append(K.web(a, b, 2))
    for q, (r, z) in enumerate(((22.0, 27.0), (30.0, 33.0))):
        limbs.append(rib(f"Crest{k}_{q}", f"Fore{k}", [K.along(top, 0.70)[0], P(62.0, 23.0 + 2.0 * q), P(46.0, 23.0 + 4.0 * q), P(r, z)], (1.8, 0.6), 6.0, normal=out, sway=WAG))          # two thin plumes
    a = rib(f"CrestIn{k}", f"Fore{k}", [K.along(top, t)[0] for t in (0.58, 0.46, 0.34, 0.22)], (1.2, 1.2), 9.0, normal=out)          # a dark back, solid
    b = rib(f"Wisp{k}", f"Fore{k}", [K.along(top, 0.59)[0], P(58.0, 3.0), P(43.0, 0.0), P(27.0, 1.0)], (2.0, 1.4), 6.0, normal=out)
    c = rib(f"Case{k}", f"Fore{k}", [K.along(top, t)[0] for t in (0.69, 0.80, 0.90, 0.985)], (1.2, 1.2), 9.0, normal=out)          # a dark cap, solid
    d = rib(f"CaseIn{k}", f"Fore{k}", [K.along(top, 0.68)[0], P(80.0, 17.0), P(89.0, 19.4), P(100.0, 16.0)], (1.8, 1.4), 6.0, normal=out)
    limbs += [a, b, c, d]
    membranes += [K.web(a, b, 2), K.web(c, d, 2)]
    limbs.append(rib(f"Tab{k}", f"Hind{k}", [K.along(low, 0.55)[0], P(56.0, -10.0), P(40.0, -13.0), P(22.0, -8.0), P(9.0, -3.4)], (2.0, 1.4), 6.0, normal=out))          # the edge of a pale folded wing
    for i, up in enumerate((1.0, -1.0)):
        shift = 5.0 * up
        limbs.append(rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.38)[0], V(48.0 + shift, 5.0 * up, -36.0), V(44.0 + shift, 6.0 * up, -46.0), V(47.0 + shift, 6.0 * up, -64.0), V(59.0 + shift, 7.0 * up, -67.0)], (3.2, 1.6), 6.0, sway=WALK))          # a short leg
        limbs.append(rib(f"Mask{k}_{i}", f"Stride{k}_{i}", [K.along(limbs[-1], 0.80)[0], V(54.0 + shift, 13.0 * up, -67.0), V(60.0 + shift, 17.0 * up, -67.0)], (1.8, 1.0), 4.0, sway=WALK))          # a toe
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "CrestIn{k}", "Case{k}", "CaseIn{k}"]

K.stout_all(["Stride#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "croak.", grow=[("stream", "Claw{k}", 0.5, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "the late shift.", grow=[("blade", "Stride{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "bread, on the water.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "wait.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Nycticorax",
    "premise": "Two night herons in dark caps, back to back.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.6,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Black-crowned night herons (Nycticorax nycticorax)", "kept": ["two stocky hunched birds standing, tails to the heart, facing out", "a solid dark cap and a solid dark back, the rest open", "a heavy bill, short legs, two long thin plumes down the back"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Wait. Wait. Croak."},
}
