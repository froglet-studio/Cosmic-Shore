"""The Longhorn: a slim square-shouldered beetle under two feelers more than twice as long as it is, swept out and back in two great curves.

THE REAL ANIMAL (Monochamus sartor): it cuts a pit in the bark for each egg, and the feelers of a male reach far past its own end.
THE HYPERSEA'S: N = 2, seen from above.

PRISMS: 4 down the case a side, + 1 sting = 9.
MOTION (science): an even walk; the feelers sweep slowly, out of step.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 32.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -21.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)

FEEL = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.6, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 9.6]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Face{k}", None, [P(0.3, -1.8), P(0.3, 5.4), P(1.8, 5.0), P(3.2, 2.6), P(3.4, -0.4), P(2.6, -3.0), P(0.4, -3.6)], (1.2, 1.0), 1.4)
    jaw = rib(f"Jaw{k}", f"Face{k}", [K.along(face, 0.46)[0], P(2.6, 6.6), P(1.4, 8.2), P(0.5, 8.2), P(1.3, 6.4), P(1.0, 5.4)], (1.0, 0.8), 1.1)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.66)[0]] + [P(*q) for q in loop(2.4, 0.8, 0.7, 1.2, 7)], (1.2, 1.2), 0.8)
    limbs += [face, jaw, lamp]
    at = K.along(face, 0.56)[0]
    sweep = [(5.6, 5.8), (11.0, 8.7), (18.0, 9.0), (25.0, 6.4), (30.0, 0.0), (32.4, -8.0), (32.2, -19.0), (29.6, -30.0), (25.0, -40.0)]
    feel = rib(f"Feel{k}", f"Face{k}", [at] + [P(*q) for q in sweep], (1.4, 0.6), 1.9, sway=FEEL)
    limbs.append(feel)
    for j in range(9):          # a swollen joint between one length and the next
        q, d = K.along(feel, 0.10 + 0.10 * j)
        r, z = K.rz(q)
        s = 1.15 - 0.07 * j
        limbs.append(rib(f"Joint{k}_{j}", f"Feel{k}", [q] + [P(*w) for w in loop(r, z, s, s, 6)], (0.9, 0.9), 1.4, sway=FEEL))
    neck = rib(f"Neck{k}", "Core", [P(0.4, -4.0), P(3.0, -4.2), P(3.8, -6.0), P(5.8, -7.2), P(3.9, -8.6), P(3.2, -10.6), P(0.4, -10.8)], (1.2, 1.0), 1.4)
    case = rib(f"Case{k}", "Core", [P(0.4, -11.4), P(4.6, -11.2), P(6.2, -13.0), P(6.0, -20.0), P(5.2, -28.0), P(3.6, -33.6), P(0.4, -35.4)], (1.4, 1.1), 1.8)
    limbs += [neck, case]
    for j, (r, z) in enumerate([(3.0, -15.6), (3.2, -21.6), (2.8, -27.6)]):          # pale patches on the case
        q = K.along(case, (0.36, 0.56, 0.74)[j])[0]
        limbs.append(rib(f"Patch{k}_{j}", f"Case{k}", [q, P(r + 1.0, z + 1.4), P(r - 1.4, z + 1.2), P(r - 1.8, z - 0.6), P(r, z - 1.6), P(r + 1.6, z - 0.8)], (0.9, 0.9), 1.5))
    limbs += leg(f"Fore{k}", neck, 0.50, [(10.0, -4.6), (14.0, 0.4), (17.0, 3.0)], a, wide=1.0, sway=FORE)
    limbs += leg(f"Mid{k}", case, 0.30, [(11.4, -13.6), (16.4, -14.0), (20.4, -16.4)], a, wide=1.0, sway=HIND)
    limbs += leg(f"Hind{k}", case, 0.50, [(10.6, -20.6), (15.4, -27.0), (18.6, -34.0)], a, wide=1.0, sway=FORE)
    prisms += K.plates(case, (0.24, 0.42, 0.60, 0.78), (0.5, 1.5, 3.2))
membranes += [K.web("Face0", "Face1", 3), K.web("Neck0", "Neck1", 3), K.web("Case0", "Case1", 3)]
prisms.append(K.sting(tail, -LONG - 10.0, 5.0))
SKIN = ["Face{k}", "Jaw{k}", "Lamp{k}", "Feel{k}", "Neck{k}", "Case{k}"] + [f"Joint{{k}}_{j}" for j in range(9)] + [f"Patch{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "three years in the wood, and one week out of it.", grow=[("stream", "Case{k}", 0.7, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "it creaks when you pick it up, and then it bites.", grow=[("blade", "Case{k}", 0.4, (1.0, 0.0, -0.3), 7.0)], thorns=["Neck{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a pit in the bark for every egg.", grow=[("prop", "Case{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "it has touched both sides of the clearing without taking a step.", grow=[("thread", "Feel{k}", 0.5, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Longhorn",
    "premise": "A slim square-shouldered beetle under two feelers more than twice as long as it is, swept out and back in two great curves.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 10.4,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sawyer beetle (Monochamus sartor)", "kept": ["the great swept feelers", "the spined neck shield", "pale patches on the case"],
              "changed": ["no up: two faces the same", "a sting behind"], "vessel": "no hull feels its way"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "An even walk under two slow sweeping curves: it knows you are there long before you are."},
}
