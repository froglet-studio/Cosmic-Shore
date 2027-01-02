"""The Giardia: two of them, tail to tail.

THE REAL ANIMAL (Giardia duodenalis): one cell with a face. Under the microscope it stares back: two round nuclei like wide eyes, a moustache across the middle, and eight whips trailing. It is not looking at anything; it is a drop of a thing with a sucker for a belly, and it holds on to the wall of somebody's gut with that. Antonie van Leeuwenhoek saw it in 1681, in himself, and wrote that it moved like a wood-louse running up a wall. It has no mitochondria that breathe.

THE HYPERSEA'S: N = 2. Two kite-shaped cells seen from above, points to the heart, facing out: two great solid eyes side by side with a dark middle in each, a line between them, a solid moustache below, and eight long whips.

PRISMS: 4 along one edge of each (8) + 1 near each point (2) + 1 sting = 11.
MOTION (science): fall like a leaf.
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
    P = K.domed(a, -8.0, 30.0, 12.0, droop=0.6, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5, c + 2), P(16, c + 5), P(30, c + 10), P(46, c + 17), P(62, c + 23), P(78, c + 25), P(92, c + 22), P(102, c + 14), P(107, c + 6), P(109.0, c)], (2.8, 1.8), 5.0)          # one edge: a kite, drawn to a point at the tail and round at the front
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5, c - 2), P(16, c - 5), P(30, c - 10), P(46, c - 17), P(62, c - 23), P(78, c - 25), P(92, c - 22), P(102, c - 14), P(107, c - 6), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    ax = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.06)[0], P(20.0, c), P(50.0, c), P(78.0, c)], (1.4, 1.2), 5.0, normal=out)          # the line down the middle
    limbs.append(ax)
    u = rib(f"Bar{k}", f"Crest{k}", [K.along(ax, 0.52)[0], P(47.0, c + 7.0), P(41.0, c + 13.0)], (1.4, 0.8), 5.0, normal=out)          # the moustache
    v = rib(f"BarIn{k}", f"Crest{k}", [K.along(ax, 0.42)[0], P(39.0, c + 7.0), P(40.0, c + 13.0)], (1.4, 0.8), 5.0, normal=out)
    u2 = rib(f"Flank{k}", f"Crest{k}", [K.along(ax, 0.52)[0], P(47.0, c - 7.0), P(41.0, c - 13.0)], (1.4, 0.8), 5.0, normal=out)
    v2 = rib(f"FlankIn{k}", f"Crest{k}", [K.along(ax, 0.42)[0], P(39.0, c - 7.0), P(40.0, c - 13.0)], (1.4, 0.8), 5.0, normal=out)
    limbs += [u, v, u2, v2]
    membranes += [K.web(u, v, 2), K.web(u2, v2, 2)]
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        a0 = K.along(ax, 0.96)[0]
        g0 = rib(f"Ring{k}_{i}", f"Crest{k}", [a0, P(86.0, c + s * 5.0), P(88.0, c + s * 11.0), P(84.0, c + s * 17.0), P(76.0, c + s * 18.5)], (1.4, 1.2), 5.0, normal=out)          # an eye, solid
        g1 = rib(f"RingIn{k}_{i}", f"Crest{k}", [a0, P(70.0, c + s * 3.5), P(66.0, c + s * 9.0), P(68.0, c + s * 15.0), P(76.0, c + s * 18.5)], (1.4, 1.2), 5.0, normal=out)
        limbs += [g0, g1]
        membranes.append(K.web(g0, g1, 4))
        for q, (t, pts) in enumerate(((0.80, ((96.0, 32.0), (84.0, 38.0), (70.0, 36.0), (60.0, 40.0))), (0.52, ((52.0, 26.0), (42.0, 29.0), (30.0, 27.0), (20.0, 33.0))), (0.22, ((20.0, 14.0), (14.0, 22.0), (8.0, 22.0), (7.0, 32.0))))):          # the whips
            limbs.append(rib(f"Whip{k}_{i}_{q}", f"{name}{k}", [K.along(side, t)[0]] + [P(r, c + s * z) for r, z in pts], (1.8, 0.6), 6.0, normal=out, sway=WALK))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = [f"{w}{{k}}_{i}" for w in ("Ring", "RingIn") for i in range(2)] + ["Bar{k}", "BarIn{k}", "Flank{k}", "FlankIn{k}"]
FORMS = {
    "Time": K.form(limbs, N, "lashes its whips.", grow=[("stream", "Whip{k}_0_0", 0.5, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "holds on.", grow=[("blade", "Whip{k}_1_0", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Whip{k}_0_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "stares back.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "one cell, one face.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Giardia",
    "premise": "Two Giardia, point to point.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Giardia (Giardia duodenalis)", "kept": ["two kite-shaped cells from above, points to the heart, facing out", "two great solid eyes side by side, a line between them, a solid moustache below", "eight long whips trailing"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Fall like a leaf."},
}
