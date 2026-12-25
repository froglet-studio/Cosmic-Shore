"""The Weevil: a pear of ribbed wing cases, a small round neck shield, and a snout as long as its head, with two elbowed feelers half way down it.

THE REAL ANIMAL (Curculio glandium): it drills a hole in an acorn with the end of its own nose, turning round and round, and lays one egg at the bottom.
THE HYPERSEA'S: N = 2, seen from above.

PRISMS: 4 round the case a side, + 1 sting = 9.
MOTION (science): a slow careful walk, the snout feeling ahead.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 31.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def leg(name, parent, share, joints, a, wide=0.8, hook=1.8, lift=0.12, **own):
    """An insect's limb: one closed thin outline out along `joints` (r, z) and back, with two hooks at the foot."""
    q = K.rz(K.along(parent, share)[0])
    line = [q] + joints
    left, right = [], []
    for i in range(1, len(line)):
        (r0, z0), (r1, z1) = line[i - 1], line[min(i + 1, len(line) - 1)]
        d = math.hypot(r1 - r0, z1 - z0) or 1.0
        w = wide * (1.0 - 0.6 * i / (len(line) - 1))
        left.append((line[i][0] - (z1 - z0) / d * w, line[i][1] + (r1 - r0) / d * w))
        right.append((line[i][0] + (z1 - z0) / d * w, line[i][1] - (r1 - r0) / d * w))
    U = lambda p: K.lifted(p[0], a, p[1], lift * p[0])
    limb = rib(name, parent["name"], [K.along(parent, share)[0]] + [U(p) for p in left + right[::-1]] + [K.along(parent, min(1.0, share + 0.05))[0]], (1.0, 0.8), 1.9, **own)
    (r0, z0), (r1, z1) = line[-2], line[-1]
    d = math.hypot(r1 - r0, z1 - z0)
    ur, uz = (r1 - r0) / d, (z1 - z0) / d
    at = min((K.along(limb, s / 100)[0] for s in range(101)), key=lambda p: math.dist(p, U(line[-1])))
    tip = K.rz(at)
    foot = rib(name + "Hook", name, [at, U((r1 + ur * hook - uz * 1.1, z1 + uz * hook + ur * 1.1)), U((r1 + ur * 0.4, z1 + uz * 0.4)), U((r1 + ur * hook + uz * 1.1, z1 + uz * hook - ur * 1.1))], (0.6, 0.4), 1.6, **own)
    return [limb, foot]


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

FEEL = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.5, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 10.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    snout = rib(f"Snout{k}", None, [P(0.3, -1.8), P(0.2, 9.8), P(0.6, 9.8), P(0.7, 7.0), P(0.7, 3.0), P(0.9, -1.6), P(2.8, -4.4), P(3.6, -6.8), P(2.6, -9.2)], (1.1, 0.9), 1.5)
    lamp = rib(f"Lamp{k}", f"Snout{k}", [K.along(snout, 0.86)[0]] + [P(*q) for q in loop(2.7, -5.8, 0.8, 1.0, 7)], (1.3, 1.3), 0.8)
    feel = rib(f"Feel{k}", f"Snout{k}", [K.along(snout, 0.62)[0], P(4.0, 1.4), P(7.6, 0.6), P(9.4, 2.6), P(11.0, 5.0)], (0.9, 0.7), 1.5, sway=FEEL)
    club = rib(f"Club{k}", f"Feel{k}", [K.along(feel, 0.97)[0], P(12.6, 6.0), P(14.0, 8.2), P(13.2, 9.2), P(11.4, 7.8), P(10.6, 5.8)], (1.0, 0.9), 1.2, sway=FEEL)
    limbs += [snout, lamp, feel, club]
    neck = rib(f"Neck{k}", "Core", [P(0.4, -9.6), P(3.0, -10.0), P(4.8, -12.4), P(4.9, -15.0), P(3.4, -16.8), P(0.4, -17.0)], (1.2, 1.0), 1.6)
    case = rib(f"Case{k}", "Core", [P(0.4, -17.6), P(4.8, -17.4), P(8.2, -19.4), P(9.0, -23.4), P(8.0, -28.0), P(5.4, -32.4), P(2.6, -35.6), P(0.4, -36.8)], (1.4, 1.1), 1.8)
    limbs += [neck, case]
    for j, s in enumerate((0.25, 0.50, 0.75)):          # the ribs of the case, nose to tail
        limbs.append(rib(f"Row{k}_{j}", f"Case{k}", [K.along(case, 0.02 + 0.10 * (j + 1))[0], P(8.9 * s, -21.6), P(8.8 * s, -26.0), P(6.6 * s, -31.0), P(3.4 * s, -34.6)], (0.8, 0.5), 2.2))
    limbs += leg(f"Fore{k}", neck, 0.44, [(9.0, -10.8), (12.4, -6.0), (15.0, -4.4)], a, wide=1.2, sway=FORE)
    limbs += leg(f"Mid{k}", case, 0.34, [(13.0, -19.4), (17.0, -19.8), (20.0, -22.4)], a, wide=1.2, sway=HIND)
    limbs += leg(f"Hind{k}", case, 0.56, [(12.6, -27.0), (16.4, -32.4), (19.0, -37.6)], a, wide=1.2, sway=FORE)
    prisms += K.plates(case, (0.22, 0.40, 0.58, 0.76), (0.5, 1.6, 3.2))
membranes += [K.web("Neck0", "Neck1", 3), K.web("Case0", "Case1", 3)]
prisms.append(K.sting(tail, -LONG - 10.4, 5.0))
SKIN = ["Snout{k}", "Lamp{k}", "Feel{k}", "Club{k}", "Neck{k}", "Case{k}"] + [f"Row{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "round and round and round, and the hole is through.", grow=[("stream", "Case{k}", 0.7, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "a drill with six feet, and it has picked its spot.", grow=[("blade", "Case{k}", 0.4, (1.0, 0.0, -0.3), 7.0)], thorns=["Feel{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "one egg at the bottom of one acorn, and supper all round it.", grow=[("prop", "Case{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "a tapping inside the wood, very small, all night.", grow=[("thread", "Feel{k}", 0.5, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Weevil",
    "premise": "A pear of ribbed wing cases, a round neck shield, and a snout as long as its head with two elbowed feelers half way down it.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 9.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Acorn weevil (Curculio glandium)", "kept": ["the long drilling snout", "elbowed feelers with clubs", "ribbed wing cases"],
              "changed": ["no up: two faces the same", "a sting behind, as the drill is only for acorns"], "vessel": "no hull has a drill"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Slow and careful: it walks, it stops, it leans on its nose."},
}
