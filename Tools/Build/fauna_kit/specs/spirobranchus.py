"""The Spirobranchus: a Christmas tree worm, two small fir trees growing out of a pipe, and they can vanish.

THE REAL ANIMAL (Spirobranchus giganteus): you never see the worm. It is in the pipe, in the coral, and it stays there for thirty years. What it puts out is its gills, two of them, each wound up a spike in a spiral like a fir tree the size of a thumb. It breathes with them and eats with them. A shadow crosses, and both are gone in an instant, and a small door shuts behind them.
THE HYPERSEA'S: N = 2. Two spiral trees side by side, wide at the foot and pointed at the top, each a ribbon wound five times round a spike; between them the round door on its stalk; a frilled collar; and the long ringed pipe behind.

PRISMS: 3 on each tree (6) + 2 down each side of the pipe (4) + 1 sting = 11.
MOTION (science): the trees breathe, slowly. Then they are not there.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 130.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -30.0], [0, 0, -94.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

BREATHE = {"dir": [0, 1, 0], "amp": 5.0, "waves": 0.4, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 30.0
TAU = 2 * math.pi
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    def T(r, turn, z, a=a):          # a point round the tree's own spike
        x, y = 27.0 + r * math.cos(turn * TAU), r * math.sin(turn * TAU)
        return [x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z - S]
    collar = rib(f"Side{k}", None, [P(1.8, 28.4), P(4.0, 10.0), P(5.0, -14.0), P(9.0, -30.0), P(11.0, -36.0), P(9.0, -46.0), P(8.6, -70.0), P(8.0, -96.0), P(1.0, -112.0)], (3.0, 2.2), 5.0)          # the pipe
    limbs.append(collar)
    prisms += K.plates(collar, (0.62, 0.82), (0.5, 2.0, 5.0))
    spike = rib(f"Prop{k}", f"Side{k}", [K.along(collar, 0.34)[0], P(17.0, -30.0), T(0.0, 0.0, -20.0), T(0.0, 0.0, 0.0), T(0.0, 0.0, 24.0), T(0.0, 0.0, 52.0)], (2.6, 1.0), 5.0, sway=BREATHE)          # the spike
    limbs.append(spike)
    tree = rib(f"Fan{k}", f"Prop{k}", [K.along(spike, 0.36)[0]] + [T(20.0 - 18.5 * (q / 60.0), q / 12.0, -20.0 + 70.0 * (q / 60.0)) for q in range(0, 61)], (2.4, 1.4), 5.0, sway=BREATHE)          # and a ribbon wound five times round it
    limbs.append(tree)
    core_ = rib(f"Root{k}", f"Prop{k}", [K.along(spike, x)[0] for x in (0.37, 0.6, 0.8, 0.98)], (0.9, 0.9), 12.0, sway=BREATHE)
    limbs.append(core_)
    membranes.append(K.web(tree, core_, 2))
    prisms += K.plates(tree, (0.08, 0.19, 0.30), (0.5, 1.8, 4.2))
    door = rib(f"Horn{k}", None, [P(1.8, 28.4), P(2.6, 34.0), P(3.4, 39.0), P(11.0, 44.0)], (2.0, 1.6), 3.4)          # a small round door on a stalk
    limbs.append(door)
    limbs.append(rib(f"Lid{k}", f"Horn{k}", [K.along(door, 0.98)[0]] + [K.polar(11.0, a + u * math.pi / 6, 44.0 - S) for u in range(1, 7)], (2.0, 2.0), 3.6))
    for i, z in enumerate((-54.0, -66.0, -78.0, -90.0)):          # rings on the pipe
        e = min((K.along(collar, 0.01 * q)[0] for q in range(40, 99)), key=lambda p: abs(p[2] + S - z))
        r0, z0 = K.rz(e)
        limbs.append(rib(f"Ring{k}_{i}", f"Side{k}", [e] + [K.polar(r0, a + u * math.pi, z0) for u in (0.25, 0.5, 0.75, 1.0)], (2.4, 2.4), 4.0))
    e = K.along(collar, 0.42)[0]
    r0, z0 = K.rz(e)
    limbs.append(rib(f"Hem{k}", f"Side{k}", [e] + [K.polar(r0 + (4.0 if q % 2 else 0.6), a + q * math.pi / 8, z0 + (2.0 if q % 2 else 0.0)) for q in range(1, 9)], (2.6, 2.6), 3.0))          # a frilled collar
membranes += [K.web("Side0", "Side1", 2), K.web("Horn0", "Horn1", 2)]
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = ["Root{k}", "Lid{k}", "Horn{k}", "Hem{k}"] + [f"Ring{{k}}_{i}" for i in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "a shadow crossed. They were never here.", grow=[("stream", "Fan{k}", 0.95, (0.5, 0.0, -1.0), 10.0)]),
    "Charge": K.form(limbs, N, "two small trees. There is a mouth between them.", grow=[("blade", "Prop{k}", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Fan{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "thirty years in one pipe.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "wound five times, and all of it is breathing.", grow=[("thread", "Fan{k}", 0.95, (1.0, 0.0, 0.3), 14.0)]),
}


SPEC = {
    "species": "Spirobranchus",
    "premise": "Two small fir trees growing out of a pipe, and they can vanish.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 38.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Christmas tree worm (Spirobranchus giganteus)", "kept": ["two spiral crowns like fir trees", "a small round door between them", "a long ringed pipe"],
              "changed": ["it has come out of the coral, pipe and all", "a sting at the shut end of the pipe"], "vessel": "no hull has a front door"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "The trees breathe. Then they are not there."},
}
