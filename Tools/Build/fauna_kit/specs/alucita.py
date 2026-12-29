"""The Alucita: the many-plumed moth, which has no wings, only twenty-four feathers that have agreed to act as if it did.

THE REAL ANIMAL (Alucita hexadactyla): a moth as wide as a thumbnail that sleeps the winter in sheds. Each of its four wings is split to the root into six plumes, and each plume is fringed along both sides with hairs. Spread, it is a fan. The air does not go through: at that size air is thick as syrup, and a comb is as good as a sheet.
THE HYPERSEA'S: N = 2. In one plane, twelve plumes a side spread in two fans, each banded and combed with fine hairs, a small head and two long threads of feelers. In the other, a short plump body and nothing more.

PRISMS: 1 on every other plume (10) + 1 sting = 11.
MOTION (science): it opens like a hand. It closes like one.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 84.0
FORE = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -28.0], [0, 0, -36.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

FAN = {"dir": [0, 0, 1], "amp": 11.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 22.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 8.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the plump body
    face = rib(f"Face{k}", None, [P(1.8, 6.4), P(4.6, 9.0), P(5.0, 13.0), P(3.0, 16.6), P(0.3, 18.0)], (2.0, 1.4), 2.0)
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.42)[0]] + [P(*q) for q in loop(4.4, 11.6, 1.6, 1.8, 8)], (1.6, 1.6), 1.2))
    limbs.append(rib(f"Feeler{k}", f"Face{k}", [K.along(face, 0.76)[0], P(10.0, 21.0), P(24.0, 23.0), P(38.0, 20.0)], (1.2, 0.3), 3.4, sway=FAN))
    side = rib(f"Side{k}", None, [P(1.8, 6.4), P(5.6, 1.0), P(5.4, -10.0), P(4.2, -24.0), P(2.8, -38.0), P(0.6, -46.0)], (2.2, 1.4), 3.0)
    limbs.append(side)
    for w, (t, b0, b1, L0, L1) in enumerate(((0.10, 0.18, -0.44, 78.0, 70.0), (0.22, -0.52, -1.16, 66.0, 56.0))):          # two fans of six plumes a side
        hub = K.along(side, t)[0]
        r0, z0 = K.rz(hub)[0], hub[2] + S
        for i in range(6):
            b, L = b0 + (b1 - b0) * i / 5, L0 + (L1 - L0) * i / 5
            u, v = math.cos(b), math.sin(b)
            name = f"Plume{k}_{w * 6 + i}"
            sw = dict(FAN, phase=0.12 * i + 1.0 * w)
            stem = rib(name, f"Side{k}", [hub, P(r0 + 0.5 * L * u, z0 + 0.5 * L * v + 1.0), P(r0 + L * u, z0 + L * v)], (1.5, 0.5), 9.0, sway=sw)
            limbs.append(stem)
            for j in range(3):          # the comb: hairs in pairs, longest near the end
                q = K.along(stem, 0.50 + 0.20 * j)[0]
                h = 4.4 + 0.5 * j
                rq, zq = K.rz(q)[0], q[2] + S
                x, y = P(rq + 0.55 * h * u - 0.7 * h * v, zq + 0.55 * h * v + 0.7 * h * u), P(rq + 0.55 * h * u + 0.7 * h * v, zq + 0.55 * h * v - 0.7 * h * u)
                if (i + j) % 2 or i in (0, 5):
                    limbs.append(rib(f"Hair{k}_{w * 6 + i}_{j}", name, [q, x if (i + j) % 2 else y], (0.8, 0.3), 9.0, sway=sw))
            if (w, i) in ((0, 2), (0, 4), (0, 5), (1, 2), (1, 4)):
                prisms += K.plates(stem, (0.52,), (0.5, 1.7, 4.0))
    flank = rib(f"Case{k}", None, [Q(1.8, 6.4), Q(6.4, 0.0), Q(6.6, -14.0), Q(4.6, -30.0), Q(0.8, -45.0)], (1.9, 1.4), 4.0)
    limbs.append(flank)
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 21.6, 5.0))
HAIRS = [m["name"].replace("Hair0_", "Hair{k}_") for m in limbs if m["name"].startswith("Hair0_")]
SKIN = ["Lamp{k}", "Case{k}", "Feeler{k}"] + HAIRS + [f"Plume{{k}}_{i}" for i in (0, 1, 3, 6, 7, 9, 11)]
FORMS = {
    "Time": K.form(limbs, N, "a hand has closed. There is one feather left out.", grow=[("stream", "Plume{k}_3", 0.95, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "a comb is as good as a sheet, down here.", grow=[("blade", "Plume{k}_1", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Plume{k}_3"], bare=SKIN),
    "Mass": K.form(limbs, N, "it slept in the shed. It ate well.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "twenty-four of them, and they have agreed.", grow=[("thread", "Plume{k}_5", 0.95, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Alucita",
    "premise": "No wings. Twenty-four feathers that have agreed to act as if it did.",
    "role": "pollinator",
    "symmetry": N,
    "lead": 18.4,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Many-plumed moth (Alucita hexadactyla)", "kept": ["wings split to the root into plumes, six to a wing", "a comb of hairs on every plume", "two long thread feelers"],
              "changed": ["the fans lie in one plane and the body in the other", "a sting behind the plump body"], "vessel": "no hull is held up by an agreement"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 2.4, "speed_ease": 1.4, "feel": "Open. Close. Open."},
}
