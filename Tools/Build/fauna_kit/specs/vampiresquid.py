"""The VampireSquid: a soft dark bell with two ears for fins and two great round eyes, and in front eight arms joined almost to their tips by one wide cloak, with a row of soft spikes down each.

THE REAL ANIMAL (Vampyroteuthis infernalis): neither squid nor octopus. When it is frightened it turns the cloak inside out over itself.
THE HYPERSEA'S: N = 2, with the cloak spread behind and the bell leading. The Dumbo is a round lantern; this is a cape.

PRISMS: 3 on the outer arm and 1 on the bell a side, + 1 sting = 9.
MOTION (science): the ears flap; the cloak opens and closes slowly behind.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 30.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

CLOAK = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.3, "pow": 1.6}
EAR = {"dir": [0.3, 1, 0], "amp": 5.0, "waves": 0.2, "pow": 1.2}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 24.0], [0, 0, -LONG - 47.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 8.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    dome = rib(f"Dome{k}", None, [P(2.0, 6.8), P(8.8, 6.6), P(8.4, 10.4), P(6.4, 14.0), P(3.4, 16.4), P(0.3, 17.2)], (1.8, 1.4), 1.7)
    side = rib(f"Side{k}", None, [P(2.0, 6.8), P(8.8, 6.6), P(10.2, 2.0), P(10.6, -4.0), P(9.8, -10.0), P(9.0, -14.0)], (1.8, 1.4), 1.8)
    limbs += [dome, side]
    ear = rib(f"Flap{k}", f"Side{k}", [K.along(side, 0.24)[0], P(12.6, 9.6), P(17.0, 11.4), P(20.0, 9.0), P(18.4, 5.0), P(13.6, 2.6), K.along(side, 0.44)[0]], (1.5, 0.9), 1.8, sway=EAR)
    vein = rib(f"Vein{k}", f"Side{k}", [K.along(side, 0.32)[0], P(14.0, 6.4), P(19.0, 8.4)], (0.8, 0.6), 2.2, sway=EAR)
    lamp = rib(f"Lamp{k}", f"Side{k}", [K.along(side, 0.72)[0]] + [P(*q) for q in loop(5.6, -5.0, 3.7, 4.0, 12)], (2.0, 1.9), 1.4)
    pupil = rib(f"Pupil{k}", f"Lamp{k}", [K.along(lamp, 0.10)[0], P(6.8, -5.4), P(4.0, -5.4)], (1.6, 2.6), 1.6)
    limbs += [ear, vein, lamp, pupil]
    membranes.append(K.web(ear, vein, 2))
    ends = ((4.6, -61.0), (14.6, -59.0), (24.0, -53.0), (31.0, -43.0))
    arms = []
    for j, (r, z) in enumerate(ends):          # four arms a side
        r0 = (1.4, 3.8, 6.0, 8.0)[j]
        root = K.along(side, 0.985)[0] if j == 3 else P(r0, -14.0)
        bow = (0.0, 1.0, 2.4, 4.0)[j]
        arm = rib(f"Arm{k}_{j}", f"Side{k}" if j == 3 else "Core", [root if j == 3 else [0, 0, -13.0 - S], root if j < 3 else P(9.6, -17.0), P(r0 + 0.40 * (r - r0) + bow, -14.0 + 0.36 * (z + 14.0)), P(r0 + 0.76 * (r - r0) + bow, -14.0 + 0.72 * (z + 14.0)), P(r, z)], (1.6, 0.8), 2.2, sway=dict(CLOAK, phase=0.2 * j))
        arms.append(arm)
        for i in range(3):          # the soft spikes
            s = 0.38 + 0.17 * i
            c, d = K.along(arm, s)[0], K.along(arm, s + 0.14)[0]
            q, e = K.rz(c), K.rz(d)
            l = math.hypot(e[0] - q[0], e[1] - q[1])
            m = 1 if i % 2 else -1
            limbs.append(rib(f"Spike{k}_{j}_{i}", f"Arm{k}_{j}", [c, P(q[0] - m * (e[1] - q[1]) / l * 2.1, q[1] + S + m * (e[0] - q[0]) / l * 2.1)], (0.5, 0.3), 1.6, sway=STILL))
    limbs += arms
    for j in range(3):          # the hem of the cloak, hung from arm to arm
        p, q = K.along(arms[j], 0.84)[0], K.along(arms[j + 1], 0.84)[0]
        c = MID(p, q)
        up = MID(K.along(arms[j], 0.66)[0], K.along(arms[j + 1], 0.66)[0])
        limbs.append(rib(f"Hem{k}_{j}", f"Arm{k}_{j}", [p, up, q], (1.1, 0.8), 2.2, sway=STILL))
    membranes += [K.web(arms[j], arms[j + 1], 2) for j in range(3)]
    prisms += K.plates(arms[3], (0.30, 0.50, 0.70), (0.5, 1.6, 3.6)) + K.plates(side, (0.55,), (0.5, 1.6, 3.2))
membranes += [K.web("Side0", "Side1", 2), K.web("Dome0", "Dome1", 2), K.web("Arm0_0", "Arm1_0", 2)]
prisms.append(K.sting(tail, -LONG - 46.6, 5.0))
SKIN = ["Pupil{k}", "Lamp{k}"] + [f"Spike{{k}}_{j}_{i}" for j in range(4) for i in range(3)] + [f"Hem{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "the ears do the work. The cloak just comes along.", grow=[("stream", "Arm{k}_2", 0.9, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "inside out, it is all teeth. They're soft.", grow=[("blade", "Side{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Flap{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a heavy curtain, and somebody behind it.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "dark on dark, with two blue eyes in it.", grow=[("thread", "Arm{k}_1", 0.9, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "VampireSquid",
    "premise": "It is not a vampire and it is not a squid. It has the cloak because it likes the cloak.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.8,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Vampire squid (Vampyroteuthis infernalis)", "kept": ["one cloak joining all its arms", "two ears for fins", "great round eyes", "soft spikes"],
              "changed": ["no up: two faces the same", "a sting below the hem"], "vessel": "no hull wears a cape"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 3.6, "speed_ease": 1.4, "feel": "It floats more than it swims. Open the cloak, and close it over what you want."},
}


K.solid(SPEC, hoops=3, line=False)          # drawn flat, then given its thickness
