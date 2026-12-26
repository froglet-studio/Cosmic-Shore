"""The Helicoprion: a shark that kept every tooth it ever had, in a spiral, in its lower jaw, spinning into its mouth.

THE REAL ANIMAL (Helicoprion bessonowi): for a hundred years only the spiral was known, and it was drawn on the nose, on the tail and on the back. A scan of one stone settled it: the whorl filled the lower jaw, and there were no upper teeth at all. Old teeth went in to the middle. New ones came up behind.
THE HYPERSEA'S: N = 2. In one plane, a long snout, a great toothed whorl held in a jaw at each side of it, a tall back fin and a wide crescent of a tail. In the other, two long pointed side fins and a slim body.

PRISMS: 2 on the back fin a side (4) + 2 on each side fin (4) + 1 on each tail lobe (2) + 1 sting = 11.
MOTION (science): a slow heavy sweep from the middle back. The whorl does not turn. It does not need to.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 112.0
FORE = {"dir": [0, 0, 1], "amp": 3.8, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -32.0], [0, 0, -72.0], [0, 0, -LONG]], girth=(2.4, 0.9), design="core", step=2.8)

SWEEP = {"dir": [0, 1, 0], "amp": 6.0, "waves": 0.4, "pow": 1.6}
LIFT = {"dir": [0, 1, 0], "amp": 4.0, "waves": 0.3, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 30.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 20.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the side fins and the width of the body
    face = rib(f"Face{k}", None, [P(1.8, 18.4), P(6.0, 22.0), P(5.0, 34.0), P(0.3, 47.0)], (2.4, 1.5), 3.2)          # the long snout
    limbs.append(face)
    jaw = rib(f"Jaw{k}", f"Face{k}", [K.along(face, 0.12)[0], P(13.0, 12.0), P(24.0, 13.0), P(31.0, 22.0), P(30.0, 32.0), P(24.0, 39.0)], (2.4, 1.6), 2.8)          # the jaw that cups the whorl
    limbs.append(jaw)
    c, whorl = (18.0, 27.0), []
    for i in range(23):          # the whorl: two turns, tighter to the middle
        t = i / 22.0
        u = 0.4 - 2 * math.tau * 0.92 * t
        whorl.append((c[0] + (10.0 - 6.6 * t) * math.sin(u), c[1] + (10.0 - 6.6 * t) * math.cos(u)))
    disc = rib(f"Whorl{k}", f"Jaw{k}", [K.along(jaw, 0.98)[0]] + [P(*q) for q in whorl], (2.0, 1.4), 2.0)
    limbs.append(disc)
    for i in range(10):          # the teeth on the outer turn
        u = 0.1 - i * math.tau / 10.8
        q = [c[0] + 9.6 * math.sin(u), c[1] + 9.6 * math.cos(u)]
        near = min((K.along(disc, 0.02 + 0.5 * m / 40.0)[0] for m in range(41)), key=lambda p: math.dist(p, P(*q)))
        limbs.append(rib(f"Fang{k}_{i}", f"Whorl{k}", [near, P(c[0] + 14.6 * math.sin(u - 0.12), c[1] + 14.6 * math.cos(u - 0.12))], (2.6, 0.3), 5.0))
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.22)[0]] + [P(*q) for q in loop(3.4, 25.0, 1.3, 1.5, 7)], (1.3, 1.3), 1.4))
    side = rib(f"Side{k}", None, [P(1.8, 18.4), P(9.0, 6.0), P(12.0, -10.0), P(11.0, -32.0), P(7.0, -58.0), P(3.4, -82.0), P(2.6, -96.0)], (2.5, 1.7), 3.6)
    flank = rib(f"Case{k}", None, [Q(1.8, 18.4), Q(8.0, 4.0), Q(10.0, -14.0), Q(8.0, -40.0), Q(4.0, -70.0), Q(1.6, -98.0)], (2.1, 1.6), 6.0)
    limbs += [side, flank]
    for j in range(2):          # the gill slits
        q = K.along(side, 0.10 + 0.05 * j)[0]
        limbs.append(rib(f"Slit{k}_{j}", f"Side{k}", [q, P(3.6, 2.6 - 6.0 * j)], (1.0, 0.8), 4.0))
    fin = rib(f"Sail{k}", f"Side{k}", [K.along(side, 0.24)[0], P(26.0, -20.0), P(38.0, -34.0), P(41.0, -42.0)], (2.6, 0.9), 3.2)
    rear = rib(f"Trim{k}", f"Side{k}", [K.along(side, 0.42)[0], P(22.0, -36.0), P(41.0, -42.0)], (1.6, 0.8), 3.8)
    limbs += [fin, rear]
    membranes.append(K.web(fin, rear, 3))
    prisms += K.plates(fin, (0.40, 0.66), (0.5, 2.0, 4.8))
    lead = rib(f"Fore{k}", f"Case{k}", [K.along(flank, 0.18)[0], Q(24.0, -14.0), Q(40.0, -28.0), Q(52.0, -46.0)], (2.8, 0.9), 3.2, sway=LIFT)
    trail = rib(f"Fan{k}", f"Case{k}", [K.along(flank, 0.38)[0], Q(24.0, -34.0), Q(52.0, -46.0)], (1.7, 0.8), 4.0, sway=LIFT)
    limbs += [lead, trail]
    membranes.append(K.web(lead, trail, 3))
    prisms += K.plates(lead, (0.42, 0.68), (0.5, 2.0, 4.8))
    fluke = rib(f"Fluke{k}", f"Side{k}", [K.along(side, 0.97)[0], P(14.0, -106.0), P(28.0, -118.0), P(38.0, -134.0)], (2.8, 0.8), 3.4, sway=SWEEP)
    inner = rib(f"Curve{k}", f"Side{k}", [K.along(side, 0.99)[0], P(8.0, -112.0), P(18.0, -119.0), P(38.0, -134.0)], (1.5, 0.8), 3.8, sway=SWEEP)
    limbs += [fluke, inner]
    membranes.append(K.web(fluke, inner, 2))
    prisms += K.plates(fluke, (0.52,), (0.5, 2.0, 4.6))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 29.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "Trim{k}", "Fan{k}", "Curve{k}", "Whorl{k}"] + [f"Fang{{k}}_{i}" for i in range(10)] + [f"Slit{{k}}_{j}" for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "the body has gone past. The saw is still arriving.", grow=[("stream", "Fluke{k}", 0.9, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "it kept every tooth. Here they are.", grow=[("blade", "Sail{k}", 0.9, (1.0, 0.0, -0.3), 7.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "nobody could say where the saw went. It went in you.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the tail is a hundred years behind the jaw.", grow=[("thread", "Fluke{k}", 0.95, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Helicoprion",
    "premise": "It kept every tooth it ever had. Mind the oldest ones.",
    "role": "predator",
    "symmetry": N,
    "lead": 27.4,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Helicoprion (Helicoprion bessonowi)", "kept": ["a spiral saw of teeth in the lower jaw", "a long snout, a tall back fin", "a wide crescent tail"],
              "changed": ["a jaw and a whorl on both sides, because there is no up", "a sting behind the tail"], "vessel": "no hull carries its saw in its mouth"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 2.0, "speed_ease": 1.4, "feel": "Sweep. Close. Keep the tooth."},
}
