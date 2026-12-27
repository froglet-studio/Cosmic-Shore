"""The Brachypelma: a tarantula, eight furry legs and no hurry at all.

THE REAL ANIMAL (Brachypelma hamorii): she may live thirty years, most of it in one hole. She makes no web to catch things in. She lays a few threads by the door, feels them with her feet, and walks out and picks up whatever it was. Her knees are orange. If something bothers her she turns round and kicks a cloud of fine hairs off her own back into its face.
THE HYPERSEA'S: N = 2. Eight thick legs in bands, furred all the way down, with a bright knee, and a pad at the end of each; a round flat front with two heavy jaws; a waist; and a great round furry sack behind.

PRISMS: 2 on each back leg (8) + 1 on each side of the sack (2) + 1 sting = 11.
MOTION (science): four feet down and four feet up. She is in no hurry. You are.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 106.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -74.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

RUN = {"dir": [0, 0, 1], "amp": 9.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 24.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.10 * r)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)
    fang = rib(f"Fang{k}", None, [P(1.8, 22.4), P(6.0, 25.0), P(7.6, 33.0), P(4.6, 41.0), P(2.4, 45.0)], (5.4, 1.6), 4.0)          # two heavy jaws
    limbs.append(fang)
    front = rib(f"Side{k}", None, [P(1.8, 22.4), P(12.0, 19.0), P(17.0, 9.0), P(17.0, -4.0), P(11.0, -14.0), P(4.0, -19.0)], (3.0, 2.4), 3.6)
    limbs.append(front)
    sack = rib(f"Sack{k}", f"Side{k}", [K.along(front, 0.97)[0], P(12.0, -27.0), P(21.0, -39.0), P(22.0, -55.0), P(15.0, -70.0), P(1.0, -79.0)], (3.2, 2.4), 3.8)          # a great round sack
    limbs.append(sack)
    prisms += K.plates(sack, (0.56,), (0.5, 2.2, 5.0))
    for i, x in enumerate((0.40, 0.74)):          # fur on it
        e = K.along(sack, x)[0]
        r0, z0 = K.rz(e)
        limbs.append(rib(f"Tuft{k}_{i}", f"Sack{k}", [e, K.polar(r0 + 6.4 - 0.6 * i, a, z0 - 1.4 - 1.4 * i)], (1.6, 0.4), 4.0))
    legs = ((0.20, (25.0, 31.0), (40.0, 44.0), (54.0, 50.0), (64.0, 51.0)), (0.40, (35.0, 14.0), (56.0, 18.0), (74.0, 14.0), (84.0, 5.0)), (0.62, (35.0, -4.0), (55.0, -14.0), (71.0, -26.0), (79.0, -36.0)), (0.80, (30.0, -18.0), (46.0, -44.0), (57.0, -66.0), (61.0, -80.0)))
    for i, (t, knee, shin, ankle, pad) in enumerate(legs):
        sw = dict(RUN, phase=math.pi * ((i + k) % 2))
        line = [K.rz(K.along(front, t)[0]), knee, shin, ankle, pad]
        edge = {1: [], -1: []}
        for q in range(1, 5):          # as thick at the knee as at the hip, and a round pad at the end
            dr, dz = line[min(q + 1, 4)][0] - line[q - 1][0], line[min(q + 1, 4)][1] - line[q - 1][1]
            m = math.hypot(dr, dz)
            w = (3.6, 4.0, 3.2, 2.6)[q - 1]
            for s in (1, -1):
                edge[s].append(U(line[q][0] - s * w * dz / m, line[q][1] + s * w * dr / m))
        tip = U(line[4][0] + 3.0 * (line[4][0] - line[3][0]) / 10, line[4][1] + 3.0 * (line[4][1] - line[3][1]) / 10)
        leg = rib(f"Stride{k}_{i}", f"Side{k}", [K.along(front, t + 0.02)[0]] + edge[1 if i < 2 else -1] + [tip], (2.2, 1.8), 12.0, sway=sw)
        under = rib(f"Under{k}_{i}", f"Side{k}", [K.along(front, t - 0.03)[0]] + edge[-1 if i < 2 else 1] + [tip], (2.2, 1.8), 12.0, sway=sw)
        limbs += [leg, under]
        membranes.append(K.web(leg, under, 2))
        if i > 1:
            prisms += K.plates(leg, (0.38, 0.66), (0.5, 2.0, 4.4))
        for j, x in enumerate((0.60,)):          # furred all the way down
            for nm, host in ((("Hair", leg),) if i in (0, 2) else (("Down", under),)):
                e = K.along(host, x)[0]
                c = K.along(leg if nm == "Down" else under, x)[0]
                d = [e[h] - c[h] for h in range(3)]
                m = math.sqrt(sum(v * v for v in d))
                limbs.append(rib(f"{nm}{k}_{i}{j}", host["name"], [e, [e[h] + (3.6 if i == 0 else 5.0) * d[h] / m for h in range(3)]], (1.8, 0.4), 5.0, sway=sw))
    limbs.append(rib(f"Case{k}", None, [Q(1.8, 22.4), Q(7.0, 8.0), Q(4.0, -18.0), Q(12.0, -36.0), Q(15.0, -54.0), Q(1.0, -79.0)], (2.0, 1.6), 12.0))
membranes += [K.web("Side0", "Side1", 2), K.web("Sack0", "Sack1", 2), K.web("Fang0", "Fang1", 2)]
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = ["Case{k}"] + [f"Under{{k}}_{i}" for i in range(4)] + [f"Tuft{{k}}_{i}" for i in range(2)] + [f"{n}{{k}}_{i}{j}" for i, n in enumerate(("Hair", "Down", "Hair", "Down")) for j in range(1)]
FORMS = {
    "Time": K.form(limbs, N, "four feet down and four feet up.", grow=[("stream", "Stride{k}_1", 0.95, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "two threads by the door, and she felt that.", grow=[("blade", "Stride{k}_0", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Stride{k}_2"], bare=SKIN),
    "Mass": K.form(limbs, N, "thirty years in one hole. She is not worried.", grow=[("prop", "Sack{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "no web. She walks out and picks it up.", grow=[("thread", "Stride{k}_3", 0.95, (1.0, 0.0, 0.3), 16.0)]),
}


SPEC = {
    "species": "Brachypelma",
    "premise": "Eight furry legs and no hurry at all.",
    "role": "predator",
    "symmetry": N,
    "lead": 32.0,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Mexican red-knee tarantula (Brachypelma hamorii)", "kept": ["eight thick furred legs with a pad at the end", "a round flat front with two heavy jaws", "a great round furry sack behind a waist"],
              "changed": ["no top and no underside, because there is no up", "a sting beyond the sack"], "vessel": "no hull walks"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 1.4, "feel": "Four down, four up. There is no hurry."},
}
