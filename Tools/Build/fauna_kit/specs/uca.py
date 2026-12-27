"""The Uca: a fiddler crab, one claw to eat with and one claw to be seen with.

THE REAL ANIMAL (the fiddler crabs, Uca): one claw is small and spoons up mud. The other weighs nearly as much as the rest of him. He cannot eat with it. He stands at the door of his burrow and waves it, up and out and back, and every male on the mud flat waves in time. If he loses it in a fight he grows a new one, lighter and cheaper, that looks just the same, and nobody is told.
THE HYPERSEA'S: there is no left and right here, so there are two of him in it: turn it half way over and it is the same crab. A square shell wide at the front, two eyes on long stalks, a vast claw reaching round each side, and three bent walking legs behind each.

PRISMS: 2 on each great claw (4) + 1 on each side of the shell (2) + 1 on each of two legs a side (4) + 1 sting = 11.
MOTION (science): up, and out, and back. All of them, in time.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 116.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -40.0], [0, 0, -76.0], [0, 0, -LONG]], girth=(2.4, 0.9), design="core", step=2.8)

WAVE = {"dir": [0, 0, 1], "amp": 12.0, "waves": 0.12, "pow": 1.0}
RUN = {"dir": [0, 0, 1], "amp": 7.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 40.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.10 * r)
    stalk = rib(f"Horn{k}", None, [P(1.8, 38.4), P(4.6, 44.0), P(6.0, 54.0), P(7.0, 62.0)], (2.0, 2.0), 3.6)          # an eye on a stalk
    limbs.append(stalk)
    limbs.append(rib(f"Lamp{k}", f"Horn{k}", [K.along(stalk, 0.98)[0]] + [P(*q) for q in loop(7.4, 65.0, 2.8, 3.4, 8)], (2.4, 2.4), 1.7))
    side = rib(f"Side{k}", None, [P(1.8, 38.4), P(3.6, 30.0), P(16.0, 23.0), P(36.0, 20.0), P(33.0, 3.0), P(24.0, -16.0), P(12.0, -25.0), P(0.8, -26.0)], (3.0, 2.6), 3.6)          # wide at the front
    limbs.append(side)
    prisms += K.plates(side, (0.62,), (0.5, 2.0, 4.6))
    groove = rib(f"Line{k}", f"Side{k}", [K.along(side, 0.14)[0], P(8.0, 10.0), P(12.0, -3.0), P(5.0, -14.0)], (2.0, 1.6), 5.0)
    limbs.append(groove)
    arm = rib(f"Fore{k}", f"Side{k}", [K.along(side, 0.40)[0], U(50.0, 12.0), U(63.0, 18.0), U(66.0, 30.0)], (6.0, 6.0), 3.6, sway=WAVE)
    limbs.append(arm)
    e = K.along(arm, 0.97)[0]
    top = rib(f"Claw{k}", f"Fore{k}", [e, U(72.0, 40.0), U(68.0, 54.0), U(54.0, 64.0), U(36.0, 69.0), U(18.0, 65.0)], (3.6, 2.2), 4.2)          # and the great claw
    mid = rib(f"Palm{k}", f"Fore{k}", [e, U(54.0, 29.0), U(45.0, 35.0), U(41.0, 46.0), U(32.0, 60.0), U(20.0, 63.0)], (3.0, 2.0), 4.2)
    low = rib(f"Fang{k}", f"Palm{k}", [K.along(mid, 0.36)[0], U(38.0, 40.0), U(25.0, 46.0), U(15.0, 57.0)], (5.0, 2.0), 4.2)
    thumb = rib(f"Thumb{k}", f"Palm{k}", [K.along(mid, 0.50)[0], U(37.0, 46.0), U(27.0, 51.0), U(15.6, 58.0)], (2.4, 1.6), 5.0)
    limbs += [top, mid, low, thumb]
    membranes.append(K.web(low, thumb, 2))
    membranes.append(K.web(top, mid, 2))
    prisms += K.plates(arm, (0.36, 0.66), (0.5, 2.2, 5.0))
    for i, (x, r0, z0) in enumerate(((0.52, 76.0, -46.0), (0.76, 77.0, -50.0))):          # teeth in it
        limbs.append(rib(f"Hair{k}_{i}", f"Fang{k}", [K.along(low, x)[0], [0.7 * K.along(low, x)[0][h] + 0.3 * K.along(top, 0.76 + 0.12 * i)[0][h] for h in range(3)]], (2.2, 0.5), 4.0))
    for i, (x, pts) in enumerate(((0.56, ((52.0, 2.0), (66.0, -16.0), (62.0, -44.0))), (0.68, ((42.0, -20.0), (54.0, -42.0), (46.0, -70.0))), (0.80, ((28.0, -36.0), (36.0, -58.0), (27.0, -84.0))))):
        sw = dict(RUN, phase=math.pi * ((i + k) % 2))
        leg = rib(f"Stride{k}_{i}", f"Side{k}", [K.along(side, x)[0]] + [K.lifted(r, a, z - S, -0.20 * r) for r, z in pts], (4.6, 1.0), 4.0, sway=sw)
        limbs.append(leg)
        if i < 2:
            prisms += K.plates(leg, (0.45,), (0.5, 1.8, 4.0))
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = ["Horn{k}", "Lamp{k}", "Line{k}", "Palm{k}", "Thumb{k}", "Hair{k}_0", "Hair{k}_1"]

K.stout_all(["Fore#", "Stride#_#", "Horn#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "up, and out, and back.", grow=[("stream", "Claw{k}", 0.95, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "it cannot eat with it. That was never what it was for.", grow=[("blade", "Claw{k}", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Fang{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it lost the last one. Nobody was told.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "every one of them, in time.", grow=[("thread", "Claw{k}", 0.6, (1.0, 0.0, 0.3), 14.0)]),
}


SPEC = {
    "species": "Uca",
    "premise": "One claw to eat with and one claw to be seen with.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 34.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Fiddler crab (Uca)", "kept": ["a claw as big as the rest of it", "two eyes on long stalks", "a square shell wide at the front"],
              "changed": ["a great claw on each side, because there is no left and right", "a sting beyond the legs"], "vessel": "no hull waves"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 2.4, "speed_ease": 1.4, "feel": "Up, out, back. All of them, in time."},
}
