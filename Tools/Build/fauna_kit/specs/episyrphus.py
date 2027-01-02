"""The Episyrphus: two hoverflies, tail to tail.

THE REAL ANIMAL (Episyrphus balteatus): the marmalade fly. It is dressed as a wasp and is not one, and cannot do anything to you at all. It hangs in the air in a patch of sun exactly as if it had been pinned there, and defends the patch. Thousands of millions of them cross the sea every spring and go back in autumn, at night-flying height, by day, using the sun, and hardly anybody has ever looked up and noticed.

THE HYPERSEA'S: N = 2. Two slim flies seen from above, tails to the heart, facing out, with solid double bands across a flat waisted tail, a plain round back, a wide head that is nearly all two solid eyes, one pair of long clear wings held out, and six thin legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): hang. Vanish. Hang.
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
    P = K.domed(a, -16.0, 15.0, 13.0, droop=0, vane=0.35)          # drawn from above, then lifted: a domed back, wings held in a V
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -16.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(8.0, c + 9.0), P(18.0, c + 14.0), P(32.0, c + 15.6), P(46.0, c + 12.6), P(55.0, c + 7.0), P(59.0, c + 8.0), P(66.0, c + 14.6), P(76.0, c + 14.6), P(84.0, c + 9.0), P(87.0, c + 5.0), P(90.0, c + 14.0), P(97.0, c + 15.0), P(104.0, c + 9.0), P(107.0, c)], (2.8, 1.8), 5.0)          # one edge: tail, waist, back, a wide head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(8.0, c - 9.0), P(18.0, c - 14.0), P(32.0, c - 15.6), P(46.0, c - 12.6), P(55.0, c - 7.0), P(59.0, c - 8.0), P(66.0, c - 14.6), P(76.0, c - 14.6), P(84.0, c - 9.0), P(87.0, c - 5.0), P(90.0, c - 14.0), P(97.0, c - 15.0), P(104.0, c - 9.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(17.5, -9.8, -16.0), V(38.5, -13.0, -16.0), V(59.5, -7.8, -16.0), P(70.0, -16.0)], (1.6, 1.0), 9.0, normal=out))          # the belly: what is under the back when it is seen from the side
    limbs.append(rib(f"Belt{k}", f"Fore{k}", [min((K.along(top, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 38.5)), V(38.5, -13.0, -16.0), min((K.along(low, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 38.5))], (1.4, 1.4), 9.0, normal=out))          # and a hoop under it, so the belly hangs from both sides
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", K.across(P, ang, c, K.along(top, 0.735)[0], K.along(low, 0.75)[0]), (1.8, 1.8), 6.0, normal=out))          # the neck
    for q, (t0, t1) in enumerate(((0.145, 0.205), (0.24, 0.265), (0.31, 0.37), (0.405, 0.43))):          # double bands: a broad and a fine, twice
        a = rib(f"Bar{k}_{q}", f"Fore{k}", K.across(P, ang, c, K.along(top, t0)[0], K.along(low, t0 + 0.035)[0]), (1.2, 1.2), 14.0, normal=out)
        b = rib(f"BarIn{k}_{q}", f"Fore{k}", K.across(P, ang, c, K.along(top, t1)[0], K.along(low, t1 + 0.035)[0]), (1.2, 1.2), 14.0, normal=out)
        limbs += [a, b]
        membranes.append(K.web(a, b, 2))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        e = rib(f"Case{k}_{i}", f"{name}{k}", [K.along(side, t)[0] for t in (0.79, 0.835, 0.88, 0.93)], (1.2, 1.2), 6.0, normal=out)          # an eye, half the head
        f = rib(f"CaseIn{k}_{i}", f"{name}{k}", [K.along(side, 0.785)[0], P(91.0, c + s * 5.0), P(97.0, c + s * 3.4), P(102.6, c + s * 4.0)], (1.2, 1.2), 6.0, normal=out)
        limbs += [e, f]
        membranes.append(K.web(e, f, 3))
        t = 0.60 if i == 0 else 0.62
        limbs.append(rib(f"Vane{k}_{i}", f"{name}{k}", [K.along(side, t)[0], P(65.0, c + s * 30.0), P(56.0, c + s * 44.0), P(43.0, c + s * 50.6), P(32.0, c + s * 48.0), P(32.0, c + s * 40.0), P(42.0, c + s * 30.0), P(53.0, c + s * 18.0), K.along(side, t - 0.05)[0]], (2.2, 1.2), 7.0, normal=out, sway=WAG))          # one long clear wing a side
        limbs.append(rib(f"VaneIn{k}_{i}", f"Vane{k}_{i}", [K.along(limbs[-1], 0.05)[0], P(56.0, c + s * 30.0), P(42.0, c + s * 41.0), P(35.0, c + s * 44.0)], (1.4, 0.8), 9.0, normal=out, sway=WAG))          # its vein
        limbs.append(rib(f"Stride{k}_{i}", f"{name}{k}", [K.along(side, 0.69)[0], P(82.0, c + s * 22.0), P(92.0, c + s * 28.0), P(102.0, c + s * 27.0)], (2.2, 1.0), 6.0, sway=WALK))          # a front leg
        limbs.append(rib(f"Step{k}_{i}", f"{name}{k}", [K.along(side, 0.40)[0], P(28.0, c + s * 24.0), P(14.0, c + s * 30.0), P(6.0, c + s * 27.0)], (2.2, 1.0), 6.0, sway=WALK))          # a hind leg, trailing
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(4)] + [f"{w}{{k}}_{i}" for w in ("Case", "CaseIn", "Vane", "VaneIn") for i in range(2)]

K.stout_all(["Stride#_#", "Step#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "a wasp. honest.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "hang.", grow=[("blade", "Step{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Step{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "over the sea.", grow=[("prop", "Hind{k}", 0.25, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "vanish.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Episyrphus",
    "premise": "Two hoverflies, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Marmalade hoverflies (Episyrphus balteatus)", "kept": ["two slim flies from above, tails to the heart, facing out", "solid double bands across a flat waisted tail, a plain round back", "a wide head nearly all eyes, one pair of long clear wings held out"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Hang. Vanish. Hang."},
}
