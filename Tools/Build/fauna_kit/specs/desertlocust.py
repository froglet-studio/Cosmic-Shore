"""The DesertLocust: a long tube of a body with a blunt face, two narrow stiff vanes held straight out, and behind them two wide pleated fans, wide open.

THE REAL ANIMAL (Schistocerca gregaria): it flies for days with the wind in a swarm the size of a town, and lands on whatever is green.
THE HYPERSEA'S: N = 2, seen from above and in flight. Redrawn 2026-12-25 from the thin Locust sketch, on the same nine
prisms (renamed: a swarm fauna of the game is already called Locust). The Grasshopper sits; this flies.

PRISMS: 2 on each fore vane, 1 on the fan and 1 on the flank a side, + 1 sting = 9.
MOTION (science): the fans beat a little after the vanes.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 44.0
FORE = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -30.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

BEAT = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.25, "pow": 1.4}
LATE = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.3, "pow": 1.4, "phase": 1.0}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 4.0], [0, 0, -LONG - 8.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, a=a: K.lifted(r, a, z, 0.10 * r)
    face = rib(f"Face{k}", None, [P(0.3, -1.8), P(0.3, 5.0), P(2.0, 4.8), P(3.4, 2.6), P(3.6, -0.6), P(3.0, -2.8), P(0.4, -3.0)], (1.2, 1.0), 1.4)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.58)[0]] + [P(*q) for q in loop(2.6, 1.6, 0.8, 1.2, 7)], (1.2, 1.2), 0.8)
    feel = rib(f"Feel{k}", f"Face{k}", [K.along(face, 0.42)[0], P(4.6, 8.4), P(7.4, 11.4)], (1.2, 0.8), 1.6, sway=FORE)
    neck = rib(f"Neck{k}", "Core", [P(0.4, -3.2), P(3.8, -3.4), P(4.6, -6.0), P(4.4, -10.4), P(2.4, -11.8), P(0.4, -12.6)], (1.3, 1.0), 1.7)
    side = rib(f"Side{k}", "Core", [P(0.4, -12.8), P(4.0, -13.4), P(4.4, -20.0), P(3.6, -30.0), P(2.6, -39.0), P(1.4, -45.0), P(0.4, -46.6)], (1.2, 0.9), 2.2)
    limbs += [face, lamp, feel, neck, side]
    for j in range(4):          # rings down the tube
        s = 0.36 + 0.13 * j
        q = K.rz(K.along(side, s)[0])
        limbs.append(rib(f"Ring{k}_{j}", f"Side{k}", [K.along(side, s)[0], P(0.3, q[1] - 0.7)], (1.3, 1.1), 1.8))
    top = rib(f"Vane{k}", f"Neck{k}", [K.along(neck, 0.62)[0], U(13.0, -7.4), U(26.0, -5.0), U(38.0, -6.4), U(45.0, -10.4)], (1.5, 0.9), 2.6, sway=BEAT)
    low = rib(f"Low{k}", f"Neck{k}", [K.along(neck, 0.76)[0], U(13.0, -12.6), U(26.0, -11.4), U(38.0, -12.4), U(45.0, -11.0)], (1.0, 0.7), 2.6, sway=BEAT)
    limbs += [top, low]
    membranes.append(K.web(top, low, 3))
    for j in range(4):          # dark bands across the vane
        s = 0.34 + 0.16 * j
        limbs.append(rib(f"Band{k}_{j}", f"Vane{k}", [K.along(top, s)[0], K.along(low, s)[0]], (2.0, 1.8), 2.2, sway=BEAT))
    rods, ends = [], []          # the fan: six pleats from one root
    root = K.along(side, 0.10)[0]
    for j in range(6):
        th = math.radians(96.0 + 13.6 * j)
        L = 34.0 - 3.2 * j
        mid, end = (3.6 + 0.5 * L * math.sin(th), -14.4 + 0.5 * L * math.cos(th)), (3.6 + L * math.sin(th), -14.4 + L * math.cos(th))
        rods.append(rib(f"Rod{k}_{j}", f"Side{k}", [K.along(side, 0.08 + 0.018 * j)[0], U(*mid), U(*end)], (1.1 if j == 0 else 0.7, 0.5), 3.0, sway=LATE))
        ends.append(K.along(rods[-1], 1.0)[0])
    limbs += rods
    membranes += [K.web(rods[j], rods[j + 1], 2) for j in range(5)]
    limbs.append(rib(f"Hem{k}", f"Rod{k}_0", ends, (0.8, 0.6), 2.4, sway=LATE))
    D = lambda r, z, a=a: K.lifted(r, a, z, -0.16 * r)
    thigh = rib(f"Thigh{k}", f"Side{k}", [K.along(side, 0.28)[0], D(9.4, -21.4), D(14.0, -26.6), D(16.8, -36.0), D(17.2, -45.4), D(15.8, -45.8), D(10.6, -38.6), D(6.0, -31.0), K.along(side, 0.36)[0]], (1.2, 0.9), 1.9, sway=HIND)
    limbs.append(thigh)
    limbs += K.leg(f"Spring{k}", thigh, 0.52, [(12.0, -49.0), (8.6, -55.0), (5.6, -61.0)], a, wide=0.6, hook=1.8, lift=-0.16, sway=HIND)
    limbs += K.leg(f"Fore{k}", neck, 0.30, [(8.0, -1.6), (10.4, 3.0), (12.6, 5.0)], a, wide=0.7, hook=1.4, lift=-0.14, sway=FORE)
    prisms += K.plates(top, (0.46, 0.72), (0.5, 1.5, 3.4)) + K.plates(rods[0], (0.74,), (0.5, 1.5, 3.2)) + K.plates(side, (0.44,), (0.5, 1.4, 3.2))
membranes += [K.web("Face0", "Face1", 3), K.web("Neck0", "Neck1", 3), K.web("Side0", "Side1", 3)]
prisms.append(K.sting(tail, -LONG - 7.6, 5.2))
SKIN = ["Face{k}", "Lamp{k}", "Feel{k}", "Neck{k}", "Low{k}", "Hem{k}"] + [f"Ring{{k}}_{j}" for j in range(4)] + [f"Band{{k}}_{j}" for j in range(4)] + [f"Rod{{k}}_{j}" for j in range(1, 6)]
FORMS = {
    "Time": K.form(limbs, N, "three countries since breakfast.", grow=[("stream", "Vane{k}", 0.97, (0.5, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the sky went brown, and then it landed.", grow=[("blade", "Hem{k}", 0.6, (1.0, 0.0, -0.3), 7.0)], thorns=["Vane{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "its own weight in green, every day.", grow=[("prop", "Hem{k}", 0.4, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "a swarm the size of a town, and room for one more.", grow=[("thread", "Vane{k}", 0.97, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "DesertLocust",
    "premise": "A long tube of a body with two narrow banded vanes held straight out, and behind them two wide pleated fans.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 11.8,
    "sway_hz": 2.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Desert locust (Schistocerca gregaria)", "kept": ["narrow fore vanes over wide pleated fans", "the long ringed tube", "the folded springing limbs"],
              "changed": ["no up: two faces the same", "a sting where the tube ends"], "vessel": "no hull flies on two kinds of wing"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 36.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Straight, level and tireless. It hardly turns; the wind does that."},
}
