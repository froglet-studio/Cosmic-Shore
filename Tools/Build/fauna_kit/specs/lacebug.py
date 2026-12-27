"""The Lace Bug: a speck of an insect dressed entirely in lace, a round hood over its face, a frill down each side, and wide clear panels behind.

THE REAL ANIMAL (Corythucha ciliata): four millimetres long. It lives under the leaves of plane trees, and nobody notices the best tailoring in the city.
THE HYPERSEA'S: N = 2, seen from above. The Lacewing has lace for wings; this one has lace for everything.

PRISMS: 4 round the hem a side, + 1 sting = 9.
MOTION (science): it holds the panels flat and shivers them.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 60.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -39.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

SHIVER = {"dir": [0, 1, 0], "amp": 2.4, "waves": 0.6, "pow": 1.4}
STILL = {"dir": [0, 1, 0], "amp": 0.4, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 30.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 6.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    hood = rib(f"Hood{k}", None, [P(2.0, 4.6), P(4.2, 3.0), P(5.6, 5.6), P(5.2, 9.6), P(3.2, 12.8), P(0.3, 14.0)], (1.5, 1.4), 1.6)          # a bubble over the head
    limbs.append(hood)
    for j in range(2):          # its cells
        limbs.append(rib(f"HoodVein{k}_{j}", f"Hood{k}", [K.along(hood, (0.44, 0.70)[j])[0], P((2.8, 2.0)[j], (6.6, 10.0)[j]), P(0.2, (6.0, 11.0)[j])], (0.8, 0.7), 1.7))
    limbs.append(rib(f"HoodRib{k}", f"Hood{k}", [P(2.0, 4.6), P(2.9, 6.6), P(2.0, 10.0), P(1.2, 13.4)], (0.8, 0.7), 1.7))
    feel = rib(f"Feeler{k}", f"Hood{k}", [K.along(hood, 0.40)[0], P(10.0, 12.0), P(12.0, 17.0), P(16.0, 21.4)], (0.8, 1.5), 1.8, sway=FORE)          # thickest at the end
    limbs.append(feel)
    frill = rib(f"Frill{k}", None, [P(2.0, 4.6), P(7.0, 0.4), P(12.6, 1.4), P(16.4, -4.0), P(16.6, -10.0), P(12.0, -14.0), P(5.0, -15.0)], (1.5, 1.3), 1.8, sway=STILL)          # the lobe at the side
    limbs.append(frill)
    for j in range(4):
        q = ((11.0, 0.0), (15.0, -2.4), (16.6, -7.4), (14.6, -12.0))[j]
        p = min((K.along(frill, i / 80)[0] for i in range(81)), key=lambda e: math.dist(e, P(*q)))
        limbs.append(rib(f"FrillVein{k}_{j}", f"Frill{k}", [p, P(6.4 + 0.4 * j, -4.0 - 2.2 * j)], (0.8, 0.7), 1.8, sway=STILL))
    spine_ = rib(f"Shield{k}", "Core", [[0, 0, -2.0 - S], P(5.0, -3.0), P(6.4, -9.0), P(4.4, -15.0), P(1.6, -24.0), P(0.2, -27.0)], (1.4, 1.2), 1.8)
    limbs.append(spine_)
    hem = rib(f"Edge{k}", f"Frill{k}", [K.along(frill, 0.92)[0], P(12.0, -16.4), P(20.4, -16.0), P(24.0, -20.0), P(23.0, -31.0), P(22.6, -44.0), P(23.4, -56.0), P(20.0, -62.4), P(11.0, -64.0), P(1.0, -59.0)], (1.6, 1.4), 2.1, sway=SHIVER)          # the wing case
    limbs.append(hem)
    vein = rib(f"Main{k}", f"Frill{k}", [P(5.0, -15.0), P(9.6, -24.0), P(11.4, -35.0), P(11.0, -48.0), P(9.6, -63.0)], (1.2, 1.0), 2.1, sway=dict(SHIVER, amp=1.2))
    inner = rib(f"Inner{k}", "Core", [[0, 0, -27.0 - S], P(2.8, -34.0), P(3.0, -46.0), P(1.2, -56.0)], (1.0, 0.9), 2.1, sway=dict(SHIVER, amp=0.6))
    limbs += [vein, inner]
    near = lambda limb, q: min((K.along(limb, i / 100)[0] for i in range(101)), key=lambda e: math.dist(e, P(*q)))
    for j in range(9):          # the outer row of cells
        z = -19.0 - 4.7 * j
        w = (23.0, 23.6, 23.2, 22.8, 22.6, 22.6, 22.8, 23.2, 22.6)[j]
        m = near(vein, (10.4, z - 3.0))
        e0, e1 = near(hem, (w, z)), near(hem, (w, z - 2.0))
        limbs.append(rib(f"Net{k}_{j}", f"Edge{k}", [e0, [(m[c] + e0[c]) / 2 for c in range(3)], m], (0.8, 0.7), 2.3, sway=dict(SHIVER, amp=1.2)))
    for j in range(4):          # and the inner
        z = -26.0 - 8.0 * j
        m = near(vein, (10.0, z))
        limbs.append(rib(f"Cell{k}_{j}", f"Main{k}", [m, P(5.6, z - 3.4), near(inner, (2.6, z - 5.0))], (0.8, 0.7), 2.3, sway=dict(SHIVER, amp=0.8)))
    mid = rib(f"Row{k}", f"Net{k}_0", [K.along(limbs[[l["name"] for l in limbs].index(f"Net{k}_0")], 0.5)[0]] + [K.along(limbs[[l["name"] for l in limbs].index(f"Net{k}_{j}")], 0.5)[0] for j in range(1, 9)], (0.7, 0.6), 2.3, sway=dict(SHIVER, amp=1.0))
    limbs.append(mid)
    prisms += K.plates(hem, (0.22, 0.38, 0.54, 0.70), (0.5, 1.6, 3.8))
membranes += [K.web("Shield0", "Shield1", 2)]
prisms.append(K.sting(tail, -LONG - 29.6, 5.0))
SKIN = ["HoodRib{k}", "HoodVein{k}_0", "HoodVein{k}_1", "Row{k}"] + [f"Net{{k}}_{j}" for j in range(9)] + [f"Cell{{k}}_{j}" for j in range(4)]

K.stout_all(["Edge#", "Main#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the hem shivers and the rest goes with it.", grow=[("stream", "Edge{k}", 0.5, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "starched. Mind the edges.", grow=[("blade", "Edge{k}", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Frill{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "every pane of it was cut by hand.", grow=[("prop", "Edge{k}", 0.4, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "lace to here, and lace to there.", grow=[("thread", "Edge{k}", 0.5, (1.0, 0.0, 0.3), 16.0)]),
}


SPEC = {
    "species": "LaceBug",
    "premise": "It dressed for a much better party than this one.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 16.4,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Lace bug (Corythucha ciliata)", "kept": ["a round lace hood over the face", "a frill at each side", "wide panels of clear cells"],
              "changed": ["no up: two faces the same", "a sting past the hem"], "vessel": "no hull is made of windows"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 12.0, "attack": "whip", "turn_rate": 3.6, "speed_ease": 1.4, "feel": "Drift flat. A shiver is as good as a stroke."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
