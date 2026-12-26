"""The Gallus: a cockerel, a saw for a hat, a fountain for a tail, and an opinion about the time.

THE REAL ANIMAL (Gallus gallus): the red junglefowl, from the edge of the forest, and every farmyard since. The comb is for cooling off and showing off. The long curved tail plumes are called sickles. He crows a little before dawn, so that he can say he caused it.
THE HYPERSEA'S: N = 2. In one plane, a comb with four tall points, an arched neck, and a tail of five long sickles that rise and curl over. In the other, two short round wings and two legs with spurs.

PRISMS: 2 along the first sickle and 1 on the second a side (6) + 1 on the breast a side (2) + 1 on each wing (2) + 1 sting = 11.
MOTION (science): a strut, a stop, and a shake that runs down the sickles to the tips.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 62.0
FORE = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -40.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

SHAKE = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.6, "pow": 1.4}
STRUT = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.3}
BEAT = {"dir": [0, 1, 0], "amp": 7.0, "waves": 0.2, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 28.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 10.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the wings, the legs and the width of the body
    face = rib(f"Face{k}", None, [P(1.8, 8.4), P(6.4, 7.0), P(7.4, 12.0), P(5.6, 17.0), P(2.6, 20.0), P(0.2, 26.0)], (2.0, 1.3), 1.9)
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.44)[0]] + [P(*q) for q in loop(4.0, 13.4, 1.4, 1.6, 8)], (1.4, 1.4), 1.2))
    comb = rib(f"Crest{k}", f"Face{k}", [K.along(face, 0.60)[0], P(12.4, 20.4), P(10.0, 15.6), P(17.0, 15.6), P(12.0, 10.4), P(19.0, 8.0), P(12.4, 5.0), P(18.0, 0.0), P(10.0, 0.6), K.along(face, 0.08)[0]], (2.0, 1.5), 2.6)          # the comb: four points
    limbs.append(comb)
    membranes.append(K.web(f"Crest{k}", f"Face{k}", 2))
    side = rib(f"Side{k}", None, [P(1.8, 8.4), P(6.6, 2.0), P(9.4, -8.0), P(14.0, -20.0), P(14.6, -32.0), P(10.4, -42.0), P(5.0, -50.0)], (2.4, 1.8), 2.2)
    flank = rib(f"Case{k}", None, [Q(1.8, 8.4), Q(5.4, 0.0), Q(8.0, -12.0), Q(11.0, -24.0), Q(9.6, -38.0), Q(2.0, -51.0)], (2.0, 1.6), 3.0)
    limbs += [side, flank]
    for j in range(2):          # the cape of long neck feathers
        q = K.along(side, 0.14 + 0.15 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        limbs.append(rib(f"Hem{k}_{j}", f"Side{k}", [q, P(r0 * 0.70, z0 - 7.0), P(r0 * 0.44, z0 - 14.0)], (1.6, 0.6), 3.0))
    plumes = (((0.94, 1.6), ((14.0, -50.0), (28.0, -50.0), (41.0, -56.0), (48.0, -68.0), (47.0, -84.0), (41.0, -96.0))),
              ((0.95, 1.4), ((13.0, -54.0), (24.0, -57.0), (34.0, -65.0), (38.0, -78.0), (36.0, -92.0), (30.0, -102.0))),
              ((0.96, 1.3), ((11.0, -57.0), (19.0, -63.0), (26.0, -74.0), (27.0, -88.0), (22.0, -103.0))),
              ((0.97, 1.2), ((8.0, -60.0), (13.0, -70.0), (16.0, -84.0), (13.0, -98.0))))
    wide = []
    for j, ((t, g), pts) in enumerate(plumes):          # the sickles: each a long curved leaf
        out = rib(f"Plume{k}_{j}_0", f"Side{k}", [K.along(side, t)[0]] + [P(*q) for q in pts], (g, 0.7), 4.0, sway=dict(SHAKE, phase=0.7 * j))
        wide.append(out)
        limbs.append(out)
        if j < 3:
            back = [P(q[0] - 3.4 * math.sin(math.pi * (i + 1) / (len(pts))) - 0.2, q[1] - 2.6 * math.sin(math.pi * (i + 1) / (len(pts)))) for i, q in enumerate(pts[:-1])]
            limbs.append(rib(f"Plume{k}_{j}_1", f"Side{k}", [K.along(side, t)[0]] + back + [P(*pts[-1])], (0.9, 0.6), 5.4, sway=dict(SHAKE, phase=0.7 * j)))
            membranes.append(K.web(f"Plume{k}_{j}_0", f"Plume{k}_{j}_1", 2))
    lead = rib(f"Fore{k}", f"Case{k}", [K.along(flank, 0.28)[0], Q(18.0, -2.0), Q(27.0, -8.0), Q(31.0, -18.0)], (2.2, 1.0), 2.6, sway=BEAT)          # short round wings
    trail = rib(f"Fan{k}", f"Case{k}", [K.along(flank, 0.60)[0], Q(18.0, -34.0), Q(27.0, -32.0), Q(31.0, -18.0)], (1.6, 0.9), 2.8, sway=BEAT)
    limbs += [lead, trail]
    membranes.append(K.web(lead, trail, 4))
    leg = rib(f"Stride{k}", f"Case{k}", [K.along(flank, 0.80)[0], Q(15.0, -47.0), Q(17.0, -58.0), Q(19.0, -68.0)], (2.8, 1.2), 2.4, sway=dict(STRUT, phase=3.1 * k))
    limbs.append(leg)
    limbs.append(rib(f"Spike{k}", f"Stride{k}", [K.along(leg, 0.76)[0], Q(12.0, -66.0)], (1.4, 0.4), 2.4, sway=dict(STRUT, phase=3.1 * k)))          # the spur
    for i, d in enumerate((-4.0, 4.6)):
        limbs.append(rib(f"Toe{k}_{i}", f"Stride{k}", [K.along(leg, 0.98)[0], Q(20.0 + d, -77.0 + 0.4 * abs(d))], (1.4, 0.5), 2.8, sway=dict(STRUT, phase=3.1 * k)))
    prisms += K.plates(wide[0], (0.50, 0.72), (0.5, 1.8, 4.4)) + K.plates(wide[1], (0.62,), (0.5, 1.8, 4.2)) + K.plates(side, (0.56,), (0.5, 2.0, 4.4)) + K.plates(lead, (0.66,), (0.5, 1.8, 4.0))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 27.6, 5.0))
SKIN = ["Lamp{k}", "Fan{k}"] + [f"Hem{{k}}_{j}" for j in range(2)] + [f"Toe{{k}}_{i}" for i in range(2)] + [f"Plume{{k}}_{j}_1" for j in range(3)] + ["Crest{k}", "Stride{k}", "Case{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it was his idea, the morning.", grow=[("stream", "Plume{k}_0_0", 0.9, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "there is a spur on it. He is showing you.", grow=[("blade", "Plume{k}_0_0", 0.5, (1.0, 0.0, -0.3), 7.0)], thorns=["Spike{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the whole yard is his. Ask him.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the sickles have left the ground without him.", grow=[("thread", "Plume{k}_0_0", 0.95, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Gallus",
    "premise": "He crows a little before dawn, so that he can say he caused it.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 16.6,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Red junglefowl cockerel (Gallus gallus)", "kept": ["a comb with tall points", "a tail of long curved sickles", "spurs, and short round wings"],
              "changed": ["a comb and a tail on both sides, because there is no up", "a sting inside the sickles"], "vessel": "no hull wears a comb"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 1.4, "feel": "Strut. Stop. Announce it."},
}
