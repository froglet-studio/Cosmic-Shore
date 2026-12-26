"""The Chauliodus: a viperfish, which cannot shut its mouth because its teeth do not fit in its head.

THE REAL ANIMAL (Chauliodus sloani): thin as a ribbon, black, a kilometre down. The front fangs are so long that they slide up outside the skull, past the eyes. A single ray bends forward off the back with a light on the end. Two rows of small lamps run the length of the belly. It hangs still in the dark, being interesting.
THE HYPERSEA'S: N = 2. In one plane, the jaws thrown wide and hooked fangs crossing the gap, one long ray arched forward over the head with a lamp at its tip, a thin tapering body with a row of lights, a small forked tail. In the other, two thin side fins, and hardly any fish.

PRISMS: 4 along the body a side (8) + 1 on each tail fork (2) + 1 sting = 11.
MOTION (science): it hangs. Then the whole body is one whip, and the mouth has moved.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
FORE = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -30.0], [0, 0, -84.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

LURE = {"dir": [0, 1, 0], "amp": 6.0, "waves": 0.5, "pow": 1.6}
FIN = {"dir": [0, 1, 0], "amp": 5.0, "waves": 0.4, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 30.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 20.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: thin side fins
    jaw = rib(f"Face{k}", None, [P(1.8, 18.4), P(6.0, 21.0), P(13.0, 30.0), P(19.0, 41.0), P(23.0, 50.0)], (2.8, 1.5), 2.6)          # the inside of the open jaw
    brow = rib(f"Brow{k}", f"Face{k}", [K.along(jaw, 1.0)[0], P(26.0, 45.0), P(23.0, 32.0), P(17.0, 18.0), P(11.0, 4.0)], (2.4, 1.5), 2.8)          # and the outside of it
    limbs += [jaw, brow]
    membranes.append(K.web(jaw, brow, 2))
    for j, (t, m, e) in enumerate(((0.95, (15.0, 51.0), (7.0, 45.0)), (0.76, (11.0, 43.0), (4.0, 37.0)), (0.56, (8.0, 34.0), (3.0, 29.0)), (0.38, (5.6, 27.0), (2.0, 24.0)))):          # the fangs, long and hooked back
        limbs.append(rib(f"Fang{k}_{j}", f"Face{k}", [K.along(jaw, t)[0], P(*m), P(*e)], (2.2 - 0.3 * j, 0.3), 2.0))
    limbs.append(rib(f"Lamp{k}", f"Brow{k}", [K.along(brow, 0.62)[0]] + [P(*q) for q in loop(15.0, 23.0, 2.4, 2.6, 9)], (1.7, 1.7), 1.4))
    side = rib(f"Side{k}", f"Brow{k}", [K.along(brow, 0.98)[0], P(11.0, -8.0), P(9.6, -30.0), P(7.6, -56.0), P(5.0, -84.0), P(2.4, -110.0), P(1.8, -122.0)], (2.4, 1.3), 3.4)
    limbs.append(side)
    lure = rib(f"Lure{k}", f"Side{k}", [K.along(side, 0.10)[0], P(26.0, -10.0), P(39.0, -2.0), P(47.0, 12.0), P(46.0, 26.0), P(40.0, 34.0)], (1.8, 0.7), 3.2, sway=LURE)          # one ray, bent forward
    limbs.append(lure)
    limbs.append(rib(f"Light{k}", f"Lure{k}", [K.along(lure, 0.99)[0]] + [P(*q) for q in loop(37.0, 37.0, 2.8, 2.8, 9)], (1.8, 1.8), 1.5, sway=LURE))
    for j in range(6):          # the belly lights: small rings hung inside the outline
        t = 0.12 + 0.13 * j
        q = K.along(side, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        w = 2.1 - 0.2 * j
        limbs.append(rib(f"Bead{k}_{j}", f"Side{k}", [q] + [P(*p) for p in loop(r0 - w - 0.8, z0, w, w, 6)], (1.2, 1.2), 1.8))
    soft = [rib(f"Trim{k}_{i}", f"Side{k}", [K.along(side, t)[0], P(r, z)], (1.5, 0.7), 3.0) for i, (t, r, z) in enumerate(((0.80, 13.0, -98.0), (0.90, 9.0, -110.0)))]          # a small fin near the tail
    limbs += soft
    membranes.append(K.web(soft[0], soft[1], 2))
    fork = rib(f"Fluke{k}", f"Side{k}", [K.along(side, 0.98)[0], P(8.0, -130.0), P(17.0, -142.0)], (2.4, 0.7), 3.0)
    nook = rib(f"Curve{k}", f"Side{k}", [K.along(side, 0.99)[0], P(4.0, -131.0), P(17.0, -142.0)], (1.3, 0.6), 3.4)
    limbs += [fork, nook]
    membranes.append(K.web(fork, nook, 2))
    flank = rib(f"Case{k}", None, [Q(1.8, 18.4), Q(5.0, 6.0), Q(5.4, -14.0), Q(4.0, -50.0), Q(1.6, -100.0)], (1.6, 1.2), 5.0)
    limbs.append(flank)
    oars = [rib(f"Oar{k}_{i}", f"Case{k}", [K.along(flank, 0.14 + 0.03 * i)[0], Q(15.0 - 2.0 * i, -8.0 - 5.0 * i), Q(24.0 - 6.0 * i, -20.0 - 7.0 * i)], (1.5, 0.6), 3.0, sway=FIN) for i in range(2)]
    limbs += oars
    membranes.append(K.web(oars[0], oars[1], 2))
    prisms += K.plates(side, (0.14, 0.34, 0.54, 0.72), (0.5, 2.0, 4.8)) + K.plates(fork, (0.56,), (0.5, 1.8, 4.0))
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 29.6, 5.0))
SKIN = ["Lamp{k}", "Light{k}", "Case{k}", "Curve{k}", "Trim{k}_0", "Trim{k}_1"] + [f"Bead{{k}}_{j}" for j in range(6)]
FORMS = {
    "Time": K.form(limbs, N, "the mouth has moved. The rest will hear about it.", grow=[("stream", "Fluke{k}", 0.9, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "the teeth do not fit in the head. That is your problem.", grow=[("blade", "Side{k}", 0.3, (1.0, 0.0, -0.3), 8.0)], thorns=["Lure{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it has eaten something longer than itself.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the light is over there. The fish is not.", grow=[("thread", "Lure{k}", 0.95, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Chauliodus",
    "premise": "It cannot shut its mouth. The teeth do not fit in the head.",
    "role": "predator",
    "symmetry": N,
    "lead": 32.6,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sloane's viperfish (Chauliodus sloani)", "kept": ["hooked fangs too long for the head", "one long ray bent forward with a light on it", "rows of small lamps along a thin body"],
              "changed": ["a lure on both sides, because there is no up", "a sting between the tail forks"], "vessel": "no hull leaves its mouth open"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 2.4, "speed_ease": 1.4, "feel": "Hang. Glow. Be a whip."},
}
