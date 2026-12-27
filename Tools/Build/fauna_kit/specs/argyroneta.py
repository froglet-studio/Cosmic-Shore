"""The Argyroneta: a spider that took its own air down with it.

THE REAL ANIMAL (Argyroneta aquatica, the diving bell spider): it is an ordinary spider. It breathes air and it would drown. It weaves a flat sheet between the weeds in a pond, goes up, comes back with a bubble held in its back legs, lets it go under the sheet, and does that until the sheet is a bell. Then it lives there. It eats there and brings up its young there, and when it wants something it puts out its front legs.
THE HYPERSEA'S: N = 2. A silver bell woven of threads, wide at the mouth and round at the top, held out by six long straight lines, and in the mouth of it a spider with its front legs out in the water and its round body in the dry.

PRISMS: 3 down each side of the bell (6) + 1 on each of the four back legs (4) + 1 sting = 11.
MOTION (science): the bell sways on its lines. The front legs feel about.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 120.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -88.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

FEEL = {"dir": [0, 1, 0], "amp": 9.0, "waves": 0.4, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 36.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)
    W = lambda r, t, z, a=a: K.polar(r, a + t * math.pi / 2, z - S)
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    body = rib(f"Side{k}", None, [P(1.8, 34.4), P(6.0, 33.0), P(8.6, 24.0), P(6.6, 15.0), P(2.6, 11.0), P(9.0, 4.0), P(13.0, -8.0), P(12.0, -20.0), P(6.0, -30.0), P(0.6, -33.0)], (2.6, 2.2), 4.2)          # an ordinary spider
    limbs.append(body)
    legs = (((15.0, 45.0), (12.0, 60.0)), ((28.0, 40.0), (38.0, 55.0)), ((32.0, 23.0), (50.0, 24.0)), ((19.0, 3.0), (27.0, -20.0)))
    for i, pts in enumerate(legs):
        leg = rib(f"Stride{k}_{i}", f"Side{k}", [K.along(body, 0.14 + 0.06 * i)[0]] + [P(*q) for q in pts], (3.4, 1.0), 4.6, sway=dict(FEEL, phase=i * 1.7))
        limbs.append(leg)
        if i in (2, 3):
            prisms += K.plates(leg, (0.55,), (0.5, 1.7, 4.4))
    bell = rib(f"Bell{k}", f"Side{k}", [K.along(body, 0.43)[0], P(24.0, 9.0), P(38.0, 4.0), P(41.0, -14.0), P(38.0, -36.0), P(27.0, -56.0), P(12.0, -66.0), P(0.6, -69.0)], (2.8, 2.4), 4.6)          # and its air
    limbs.append(bell)
    prisms += K.plates(bell, (0.47, 0.60, 0.75), (0.5, 2.0, 5.0))
    e = K.along(bell, 0.33)[0]
    r0, z0 = K.rz(e)
    rim = rib(f"Rim{k}", f"Bell{k}", [e] + [W(r0, t, z0 + S) for t in (0.4, 0.8, 1.0, 1.2, 1.6, 2.0)], (2.0, 2.0), 6.0)          # the mouth of the bell
    limbs.append(rim)
    limbs.append(rib(f"Rib{k}", f"Rim{k}", [K.along(rim, 0.5)[0], Q(41.0, -14.0), Q(38.0, -36.0), Q(27.0, -56.0), Q(0.6, -69.0)], (2.0, 2.0), 7.0))
    for i, x in enumerate((0.52, 0.70, 0.84)):          # threads round it
        e = K.along(bell, x)[0]
        r0, z0 = K.rz(e)
        limbs.append(rib(f"Ring{k}_{i}", f"Bell{k}", [e] + [W(r0, t, z0 + S) for t in (0.4, 0.8, 1.2, 1.6, 2.0)], (1.0, 1.0), 9.0))
    for i, (x, r1, z1) in enumerate(((0.34, 72.0, 14.0), (0.56, 76.0, -30.0), (0.80, 58.0, -84.0))):          # held out by lines
        limbs.append(rib(f"Line{k}_{i}", f"Bell{k}", [K.along(bell, x)[0], P(r1, z1)], (0.8, 0.5), 12.0))
membranes.append(K.web("Side0", "Side1", 2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
K.stout_all(["Stride#_#"], limbs, membranes, N, (2.0, 1.4), every=6.0)          # wide enough to see in the game
SKIN = ["Rim{k}", "Rib{k}"] + [f"Ring{{k}}_{i}" for i in range(3)] + [f"Line{{k}}_{i}" for i in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "it puts out its front legs.", grow=[("stream", "Stride{k}_1", 0.95, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "come and drown at the door.", grow=[("blade", "Stride{k}_1", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Bell{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "one bubble at a time, until it was a house.", grow=[("prop", "Bell{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "up for more air, and home again.", grow=[("thread", "Stride{k}_1", 0.95, (1.0, 0.0, 0.3), 12.0)]),
}


SPEC = {
    "species": "Argyroneta",
    "premise": "A spider that took its own air down with it.",
    "role": "predator",
    "symmetry": N,
    "lead": 24.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Diving bell spider (Argyroneta aquatica)", "kept": ["a round bell of threads full of air, held out by long lines", "a spider in the mouth of it with its front legs out"],
              "changed": ["the bell goes where the spider goes", "a sting behind the bell"], "vessel": "no hull carries its own air down"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 11.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 1.4, "feel": "Sway on the lines. Feel about with the front legs."},
}
