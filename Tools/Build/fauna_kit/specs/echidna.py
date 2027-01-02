"""The Echidna: a round cushion of thick spines with a thin straight pipe of a nose at one end and four digging feet that point the wrong way.

THE REAL ANIMAL (Tachyglossus aculeatus): it lays an egg, carries it in a pocket, and pushes that nose into ant hills all day.
THE HYPERSEA'S: N = 2, seen from above. The Hedgehog has a face and the Porcupine has quills to trail; this one has a pipe and short thick spikes all over.

PRISMS: 4 round the cushion a side, + 1 sting = 9.
MOTION (science): a rolling waddle; the spines lift and settle in a wave.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 44.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -29.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

WADDLE = {"dir": [0.4, 0, 1], "amp": 4.0, "waves": 0.1, "pow": 1.2}
LIFT = {"dir": [0.6, 0, 0.8], "amp": 1.2, "waves": 0.4, "pow": 1.2}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 3.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    pipe = rib(f"Prow{k}", None, [P(2.2, 1.0), P(1.2, 5.0), P(1.0, 11.0), P(0.9, 16.6), P(0.3, 17.4)], (1.5, 1.1), 1.6)
    cap = rib(f"Cap{k}", None, [P(2.2, 1.0), P(5.0, -2.0), P(7.0, -6.6), P(8.4, -10.0)], (1.8, 1.6), 1.7)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.34)[0]] + [P(*q) for q in loop(4.6, -3.4, 0.9, 1.0, 7)], (1.6, 1.5), 0.9)
    edge = rib(f"Edge{k}", f"Cap{k}", [P(8.4, -10.0), P(12.6, -15.0), P(14.6, -23.0), P(14.6, -32.0), P(11.6, -40.0), P(7.6, -45.0), P(0.4, -46.6)], (1.9, 1.5), 2.0)
    limbs += [pipe, cap, lamp, edge]
    for j in range(13):          # the outer spines, short and thick, all leaning back
        s = 0.03 + 0.073 * j
        c = K.along(edge, s)[0]
        q, w = K.rz(c), K.rz(K.along(edge, min(1.0, s + 0.03))[0])
        l = math.hypot(w[0] - q[0], w[1] - q[1])
        t, n = ((w[0] - q[0]) / l, (w[1] - q[1]) / l), (-(w[1] - q[1]) / l, (w[0] - q[0]) / l)
        h = 12.0 if j % 2 else 9.0
        limbs.append(rib(f"Spike{k}_{j}", f"Edge{k}", [c, P(q[0] + n[0] * h * 0.5 + t[0] * h * 0.25, q[1] + S + n[1] * h * 0.5 + t[1] * h * 0.25), P(q[0] + n[0] * h * 0.86 + t[0] * h * 0.6, q[1] + S + n[1] * h * 0.86 + t[1] * h * 0.6)], (1.7, 0.4), 1.9, sway=LIFT))
    for j in range(5):          # rows of spines on the back, chevrons one behind the other
        z = -14.0 - 6.0 * j
        w = (7.4, 10.4, 11.4, 10.4, 6.8)[j]
        pts = [P(0.2, z)]
        for i in range(1, 4):
            r = w * i / 3
            pts += [P(r - w / 6, z - 5.4), P(r, z - 0.6 * i)]
        limbs.append(rib(f"Row{k}_{j}", "Core", pts, (1.2, 0.8), 2.1, sway=LIFT))
    for n, s, knee, sole, ph in (("Fore", 0.10, (17.4, -9.6), (20.6, -5.6), 0.0), ("Hind", 0.66, (20.0, -41.0), (23.0, -45.6), 3.1)):
        stub = rib(f"{n}Stub{k}", f"Edge{k}", [K.along(edge, s)[0], P(*knee), P(*sole)], (3.0, 2.4), 1.8, sway=dict(WADDLE, phase=ph + math.pi * k))
        limbs.append(stub)
        for j in range(4):          # long digging nails
            u = (1.5, 1.0, 0.5, 0.0)[j] if n == "Fore" else (0.1, -0.5, -1.1, -1.6)[j]
            limbs.append(rib(f"{n}Nail{k}_{j}", f"{n}Stub{k}", [P(*sole), P(sole[0] + 2.6 * math.cos(u), sole[1] + 2.6 * math.sin(u)), P(sole[0] + 5.6 * math.cos(u), sole[1] + 5.6 * math.sin(u))], (1.3, 0.5), 1.5, sway=STILL))
    prisms += K.plates(edge, (0.22, 0.38, 0.54, 0.76), (0.5, 1.8, 3.8))
membranes += [K.web("Edge0", "Edge1", 3), K.web("Cap0", "Cap1", 2), K.web("Prow0", "Prow1", 2)]
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Row{{k}}_{j}" for j in range(5)] + [f"ForeNail{{k}}_{j}" for j in range(4)] + [f"HindNail{{k}}_{j}" for j in range(4)]

K.stout_all(["ForeStub#", "HindStub#", "ForeNail#_#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "nose down, spines up, no hurry.", grow=[("stream", "Edge{k}", 0.6, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "every one of them is a very firm no.", grow=[("blade", "Edge{k}", 0.4, (1.0, 0.0, -0.3), 4.0)], thorns=["Cap{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a cushion nobody will sit on.", grow=[("prop", "Edge{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the nose arrives first and stays longest.", grow=[("thread", "ForeStub{k}", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Echidna",
    "premise": "It lays eggs, it wears knives, and it eats through a straw. Nobody asked and nobody will.",
    "role": "predator",
    "symmetry": N,
    "lead": 14.6,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Short-beaked echidna (Tachyglossus aculeatus)", "kept": ["a thin pipe of a nose", "short thick spines all over", "long digging nails"],
              "changed": ["no up: two faces the same", "a sting for a tail"], "vessel": "no hull is this well defended"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 4.4, "speed_ease": 1.4, "feel": "Nose first into everything. Nothing follows you in."},
}

K.solid(SPEC, hoops=2, line=False)          # drawn flat, then given its thickness
