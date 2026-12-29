"""The Chlamydoselachus: a frilled shark, an eel's body, a lizard's face and a collar in red silk.

THE REAL ANIMAL (Chlamydoselachus anguineus): a shark two metres long from the deep slopes. Its mouth is at the very front, not underneath, and holds three hundred teeth, each with three points, set in rows like the prongs of a rake. Six pairs of gills stand out in fringes, and the first pair meets under the throat as a ruff. All its fins but the small round front pair are pushed to the back, by the long tail. Its young may take three and a half years to be born.
THE HYPERSEA'S: N = 2. In one plane, a blunt broad snake's head with teeth down its edge, six standing gill frills behind it, and a long body whose fins all crowd at the far end. In the other, two small round paddles.

PRISMS: 3 down each side (6) + 1 on each back fin (2) + 1 on each tail edge (2) + 1 sting = 11.
MOTION (science): it moves like a snake and strikes like one.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 170.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -30.0], [0, 0, -108.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

WIND = {"dir": [0, 1, 0], "amp": 9.0, "waves": 1.2, "pow": 1.5}
FRILL = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.3, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 18.0], [0, 0, -LONG - 32.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 24.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: two small round paddles
    jaw = rib(f"Jaw{k}", None, [P(1.8, 22.4), P(11.0, 24.0), P(14.6, 33.0), P(14.0, 43.0), P(10.4, 51.0), P(4.0, 55.0), P(0.3, 55.6)], (2.4, 1.6), 2.6)
    limbs.append(jaw)
    limbs.append(rib(f"Lamp{k}", f"Jaw{k}", [K.along(jaw, 0.40)[0]] + [P(*q) for q in loop(10.4, 36.0, 2.0, 2.8, 9)], (1.6, 1.6), 1.3))
    for j in range(5):          # teeth with three points each
        q = K.along(jaw, 0.52 + 0.085 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        for i, (dr, dz) in enumerate(((-4.6, -3.2),)):
            limbs.append(rib(f"Fang{k}_{j}_{i}", f"Jaw{k}", [q, P(max(r0 + dr, 0.6), z0 + dz)], (1.1, 0.3), 4.0))
    side = rib(f"Side{k}", f"Jaw{k}", [K.along(jaw, 0.12)[0], P(9.6, 14.0), P(9.0, -10.0), P(9.4, -50.0), P(8.0, -90.0), P(5.0, -120.0), P(1.0, -166.0)], (2.4, 1.2), 4.4, sway=WIND)
    limbs.append(side)
    prisms += K.plates(side, (0.30, 0.44, 0.58), (0.5, 1.9, 4.8))
    for j in range(6):          # the frills: gills that stand out like a ruff
        q = K.along(side, 0.012 + 0.030 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        L = 13.0 - 1.2 * j
        limbs.append(rib(f"Frill{k}_{j}", f"Side{k}", [q, P(r0 + 0.60 * L, z0 + 0.10 * L), P(r0 + L, z0 - 0.40 * L), P(r0 + 0.8 * L, z0 - 0.70 * L)], (2.8, 1.8), 3.0, sway=dict(FRILL, phase=0.7 * j)))
    for name, t, u, pts in (("Vane", 0.60, 0.72, ((17.0, -96.0), (19.0, -112.0))), ("Hem", 0.76, 0.985, ((14.0, -128.0), (14.0, -146.0), (8.0, -164.0)))):          # every fin at the far end
        q, e = K.along(side, t)[0], K.along(side, u)[0]
        fin = rib(f"{name}{k}", f"Side{k}", [q] + [P(*p) for p in pts] + [e], (1.6, 1.0), 4.0, sway=WIND)
        base = rib(f"{name}Root{k}", f"Side{k}", [q, e], (0.8, 0.8), 9.0, sway=WIND)
        limbs += [fin, base]
        membranes.append(K.web(fin, base, 2))
        prisms += K.plates(fin, (0.40,), (0.5, 1.8, 4.4))
    flank = rib(f"Case{k}", None, [Q(1.8, 22.4), Q(6.0, 14.0), Q(6.6, -10.0), Q(6.0, -60.0), Q(1.6, -130.0)], (1.8, 1.2), 10.0, sway=WIND)
    limbs.append(flank)
    oars = [rib(f"Oar{k}_{i}", f"Case{k}", [K.along(flank, 0.17 + 0.05 * i)[0], Q(18.0 - 2.0 * i, -8.0 - 9.0 * i), Q(20.0, -19.0)], (1.7, 0.8), 3.2, sway=FRILL) for i in range(2)]
    limbs += oars
    membranes.append(K.web(oars[0], oars[1], 2))
membranes += [K.web("Side0", "Side1", 2), K.web("Jaw0", "Jaw1", 2)]
prisms.append(K.sting(tail, -LONG - 31.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "VaneRoot{k}", "HemRoot{k}", "Oar{k}_1"] + [f"Fang{{k}}_{j}_{i}" for j in range(5) for i in range(1)] + [f"Frill{{k}}_{j}" for j in (1, 3, 5)]
FORMS = {
    "Time": K.form(limbs, N, "it has been on its way since before you were here.", grow=[("stream", "Side{k}", 0.95, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "three hundred of them, three points each.", grow=[("blade", "Frill{k}_0", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Oar{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "three and a half years, and still not born.", grow=[("prop", "Side{k}", 0.36, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the collar arrives, and then the reason for it.", grow=[("thread", "Frill{k}_0", 0.95, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Chlamydoselachus",
    "premise": "An eel's body, a lizard's face, and a collar in red silk.",
    "role": "predator",
    "symmetry": N,
    "lead": 31.8,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Frilled shark (Chlamydoselachus anguineus)", "kept": ["six standing gill frills", "a blunt head with rows of three-pointed teeth", "every fin crowded at the far end"],
              "changed": ["frills on both sides, because there is no throat", "a sting past the last fin"], "vessel": "no hull wears a collar to dinner"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Wind. Rise. Take it whole."},
}
