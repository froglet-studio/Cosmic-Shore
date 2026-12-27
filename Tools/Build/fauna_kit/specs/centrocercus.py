"""The Centrocercus: a sage grouse, which inflates its chest twice, makes a noise like a cork, and waits.

THE REAL ANIMAL (Centrocercus urophasianus): every spring the cocks stand on the same bare ground their grandfathers stood on, put up a fan of tail feathers as sharp as knitting needles, and slap two yellow air sacs together out of a white ruff. It sounds like a bottle being opened under water. The hens look at all of them and mostly choose the same one.
THE HYPERSEA'S: N = 2. In one plane, a wide fan of pointed feathers behind, two round bare sacs bulging out of a deep ruff in front, and a small head with thin plumes. In the other, a plump body and two short wings held stiffly down.

PRISMS: 2 on each half of the ruff (4) + 2 on the fan's feathers a side (4) + 1 on each wing (2) + 1 sting = 11.
MOTION (science): up. Slap. Slap. Look round.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 136.0
FORE = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -28.0], [0, 0, -88.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

SLAP = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.2}
FAN = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 36.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the body's depth and the wings
    face = rib(f"Face{k}", None, [P(1.8, 34.4), P(4.0, 44.0), P(5.6, 52.0), P(3.4, 59.0), P(0.5, 68.0)], (2.4, 1.2), 2.8)          # a small head
    limbs.append(face)
    for j, (r, z) in enumerate(((17.0, 52.0), (20.0, 46.0))):          # thin plumes behind it
        limbs.append(rib(f"Plume{k}_{j}", f"Face{k}", [K.along(face, 0.45)[0], P(r * 0.6, z + 2.0), P(r, z)], (0.9, 0.3), 4.0, sway=FAN))
    ruff = rib(f"Ruff{k}", None, [P(1.8, 34.4), P(12.0, 41.0), P(26.0, 36.0), P(34.0, 22.0), P(32.0, 5.0), P(22.0, -10.0), P(13.0, -26.0), P(8.0, -40.0)], (3.0, 2.0), 3.2)
    limbs.append(ruff)
    prisms += K.plates(ruff, (0.40, 0.54), (0.5, 2.1, 5.0))
    for j in range(5):          # the ruff's fringe
        t = 0.20 + 0.10 * j
        q, e = K.along(ruff, t)[0], K.along(ruff, t + 0.03)[0]
        r0, z0, dr, dz = K.rz(q)[0], q[2] + S, K.rz(e)[0] - K.rz(q)[0], e[2] - q[2]
        n = math.hypot(dr, dz)
        limbs.append(rib(f"Fringe{k}_{j}", f"Ruff{k}", [q, P(r0 - 7.0 * dz / n, z0 + 7.0 * dr / n - 3.0)], (1.8, 0.4), 3.4))
    limbs.append(rib(f"Sac{k}", f"Ruff{k}", [K.along(ruff, 0.12)[0]] + [P(*q) for q in loop(15.0, 21.0, 9.0, 11.0, 16)], (2.4, 2.4), 2.2, sway=SLAP))          # a bare round sac
    tips = []
    for j in range(7):          # the fan: every feather a needle
        b = 0.10 + 0.235 * j
        L = 78.0 - 3.6 * j
        q = K.along(ruff, 0.985 - 0.012 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        u, v = math.sin(b), -math.cos(b)
        f = rib(f"Fan{k}_{j}", f"Ruff{k}", [q, P(0.50 * L * u + r0 * 0.6, z0 + 0.50 * L * v), P(0.80 * L * u + r0 * 0.3, z0 + 0.80 * L * v), P(L * u, z0 + L * v)], (2.0, 0.3), 3.6, sway=dict(FAN, phase=0.2 * j))
        limbs.append(f); tips.append(f)
        if j in (2, 5):
            prisms += K.plates(f, (0.56,), (0.5, 1.7, 4.2))
    flank = rib(f"Case{k}", None, [Q(1.8, 34.4), Q(8.0, 28.0), Q(15.0, 10.0), Q(14.0, -12.0), Q(5.0, -38.0)], (2.4, 1.6), 3.8)
    limbs.append(flank)
    wing = [rib(f"Droop{k}_{j}", f"Case{k}", [K.along(flank, 0.40)[0], Q(r0, z0), Q(r, z)], (2.6, 0.5), 3.4, sway=FAN) for j, (r0, z0, r, z) in enumerate(((27.0, 14.0, 35.0, -8.0), (23.0, 4.0, 27.0, -20.0)))]
    limbs += wing
    membranes.append(K.web(wing[0], wing[1], 2))
    prisms += K.plates(wing[0], (0.55,), (0.5, 1.7, 4.0))
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
K.stout_all(["Fan#_#", "Ruff#"], limbs, membranes, N, (2.4, 2.0), every=6.0)          # wide enough to see in the game
SKIN = ["Case{k}", "Droop{k}_1", "Sac{k}"] + [f"Fringe{{k}}_{j}" for j in range(5)] + ["Plume{k}_0", "Plume{k}_1", "Fan{k}_0", "Fan{k}_1", "Fan{k}_3", "Fan{k}_4"]
FORMS = {
    "Time": K.form(limbs, N, "slap. Slap.", grow=[("stream", "Fan{k}_3", 0.95, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "every feather is a needle, and all of them are up.", grow=[("blade", "Fan{k}_2", 0.95, (1.0, 0.0, -0.3), 8.0)], thorns=["Fan{k}_5"], bare=SKIN),
    "Mass": K.form(limbs, N, "two sacs, one ruff, one cork.", grow=[("prop", "Ruff{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the same ground its grandfather stood on.", grow=[("thread", "Fan{k}_4", 0.95, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Centrocercus",
    "premise": "It inflates its chest twice, makes a noise like a cork, and waits.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 33.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sage grouse (Centrocercus urophasianus)", "kept": ["a fan of feathers as sharp as needles", "two bare round sacs in a deep ruff", "a small head with thin plumes"],
              "changed": ["a sac to each side and no ground to stand on", "a sting under the fan"], "vessel": "no hull inflates"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Up. Slap. Slap. Look round."},
}
