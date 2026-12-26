"""The Dytiscus: a great diving beetle, a polished stone with two oars, carrying its own air.

THE REAL ANIMAL (Dytiscus marginalis): it comes to the surface tail first, tucks a bubble of air under its wing cases and takes it down. The back legs are oars, wide and fringed with long hair, and it pulls on both at once, which no other beetle of its size does. All round the edge of it runs a yellow line. The male's front feet end in round suckers. It eats tadpoles and small fish, and at night it flies from pond to pond and sometimes lands on a greenhouse, taking it for water.
THE HYPERSEA'S: N = 2. In one plane, a smooth broad oval with a second line just inside its edge all the way round, a wide shield and a small sunk head with two feelers, short front legs that end in round discs, and far back two great fringed oars. In the other, a low smooth dome.

PRISMS: 3 on each edge (6) + 1 on each middle leg (2) + 1 on each oar (2) + 1 sting = 11.
MOTION (science): both oars at once. Glide. Both oars at once.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 116.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -26.0], [0, 0, -86.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

ROW = {"dir": [0, 0, 1], "amp": 16.0, "waves": 0.15, "pow": 1.1}
CREEP = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 22.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 30.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: a low dome
    face = rib(f"Face{k}", None, [P(1.8, 28.4), P(13.0, 29.0), P(14.0, 36.0), P(9.0, 42.0), P(0.8, 44.0)], (2.4, 1.8), 2.8)          # a small sunk head
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.50)[0]] + [P(*q) for q in loop(12.0, 36.0, 2.2, 2.6, 8)], (1.7, 1.7), 1.4))
    limbs.append(rib(f"Feeler{k}", f"Face{k}", [K.along(face, 0.70)[0], P(20.0, 47.0), P(34.0, 53.0)], (1.0, 0.3), 4.6))
    rim = [(24.0, 24.0), (33.0, 8.0), (35.0, 2.0), (41.0, -14.0), (43.0, -34.0), (38.0, -56.0), (25.0, -74.0), (10.0, -84.0), (0.8, -86.0)]          # a polished stone
    side = rib(f"Side{k}", f"Face{k}", [K.along(face, 0.14)[0]] + [P(*q) for q in rim], (2.8, 2.0), 3.4)
    limbs.append(side)
    prisms += K.plates(side, (0.34, 0.50, 0.66), (0.5, 2.1, 5.0))
    line = rib(f"Line{k}", f"Side{k}", [K.along(side, 0.04)[0], P(20.0, 20.0), P(28.0, 5.0), P(35.0, -14.0), P(37.0, -34.0), P(32.0, -53.0), P(20.0, -70.0), P(0.8, -80.0)], (1.7, 1.5), 4.2)          # the yellow line
    limbs.append(line)
    membranes.append(K.web(side, line, 2))
    seam = rib(f"Seam{k}", f"Side{k}", [K.along(side, 0.255)[0], P(18.0, 0.0), P(1.0, -3.0)], (1.8, 1.4), 4.6)          # where the shield ends and the cases begin
    limbs.append(seam)
    fore = rib(f"Fore{k}", f"Side{k}", [K.along(side, 0.10)[0], P(37.0, 30.0), P(46.0, 41.0)], (2.8, 1.8), 3.4, sway=CREEP)
    limbs.append(fore)
    limbs.append(rib(f"Disc{k}", f"Fore{k}", [K.along(fore, 0.97)[0]] + [P(*q) for q in loop(48.6, 45.0, 4.0, 4.0, 10)], (2.0, 2.0), 2.0, sway=CREEP))          # a round sucker
    prop = rib(f"Prop{k}", f"Side{k}", [K.along(side, 0.27)[0], P(52.0, 10.0), P(62.0, -2.0), P(66.0, -16.0)], (2.6, 0.6), 4.0, sway=CREEP)
    limbs.append(prop)
    prisms += K.plates(prop, (0.36,), (0.5, 1.8, 4.0))
    haft = rib(f"Haft{k}", f"Side{k}", [K.along(side, 0.52)[0], P(56.0, -34.0), P(66.0, -36.0)], (4.6, 3.4), 3.4, sway=dict(ROW, amp=6.0))          # an oar
    limbs.append(haft)
    prisms += K.plates(haft, (0.52,), (0.6, 2.1, 4.4))
    oar = rib(f"Oar{k}", f"Haft{k}", [K.along(haft, 0.98)[0], P(80.0, -42.0), P(92.0, -56.0), P(98.0, -76.0)], (4.0, 0.7), 3.6, sway=ROW)
    limbs.append(oar)
    for j in range(6):          # and its fringe
        e = K.along(oar, 0.14 + 0.14 * j)[0]
        r0, z0 = K.rz(e)[0], e[2] + S
        limbs.append(rib(f"Hair{k}_{j}", f"Oar{k}", [e, P(r0 - 9.0 + 0.8 * j, z0 - 11.0)], (0.9, 0.2), 9.0, sway=ROW))
    dome = rib(f"Case{k}", None, [Q(1.8, 28.4), Q(9.0, 18.0), Q(14.0, -8.0), Q(14.0, -36.0), Q(8.0, -66.0), Q(1.0, -84.0)], (2.0, 1.5), 5.0)
    limbs.append(dome)
membranes += [K.web("Line0", "Line1", 2)]
prisms.append(K.sting(tail, -LONG - 21.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "Line{k}", "Disc{k}", "Feeler{k}"] + [f"Hair{{k}}_{j}" for j in range(6)]
FORMS = {
    "Time": K.form(limbs, N, "both oars at once.", grow=[("stream", "Oar{k}", 0.95, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "a polished stone, and it has seen the tadpole.", grow=[("blade", "Fore{k}", 0.7, (1.0, 0.0, -0.3), 8.0)], thorns=["Prop{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it carries its own air. It will not be sharing.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "glide. The oars are a long way out.", grow=[("thread", "Oar{k}", 0.95, (1.0, 0.0, 0.3), 28.0)]),
}


SPEC = {
    "species": "Dytiscus",
    "premise": "A polished stone with two oars, carrying its own air.",
    "role": "predator",
    "symmetry": N,
    "lead": 28.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Great diving beetle (Dytiscus marginalis)", "kept": ["a smooth broad oval with a line all round its edge", "two great fringed oars far back", "front legs that end in round suckers"],
              "changed": ["domed on both sides, because there is no up", "a sting where the bubble goes in"], "vessel": "no hull carries its own air"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 1.4, "feel": "Both oars. Glide. Both oars."},
}
K.solid(SPEC, hoops=3)          # drawn flat, then given its thickness
