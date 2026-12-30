"""The Tridacna: a giant clam, a garden with a door, and it does not shut as fast as they say.

THE REAL ANIMAL (Tridacna gigas): it weighs as much as a horse and is older than anybody watching it. It hatches the size of a dot, swims for a week, picks a place, and never moves again. Inside its lips it grows green algae, millions of them, and keeps them in the sun behind small clear windows; they feed it. It has hundreds of pinhole eyes along the lip and sees a shadow. Then it begins to close, and it takes its time.
THE HYPERSEA'S: N = 2. Two great shells, each folded into deep ridges, joined at the back and gaping in front, with zigzag lips that would fit each other exactly, a frilled soft edge inside them, and where the pearl would be, the heart.

PRISMS: 4 on the ridges of each shell (8) + 1 on each lip (2) + 1 sting = 11.
MOTION (science): it opens. It thinks about closing.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 92.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -62.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 14.0
RIBS = 6
for k, a in enumerate(K.angles(N)):
    def V(h, w, z, a=a):          # h away from the other shell, w along the lip
        return [h * math.cos(a) - w * math.sin(a), h * math.sin(a) + w * math.cos(a), z - S]
    GAPE = {"dir": [math.cos(a), math.sin(a), 0.0], "amp": 7.0, "waves": 0.0, "pow": 1.4}
    hinge = rib(f"Core{k}Root" if False else f"Root{k}", None, [V(1.8, 0.0, 12.4), V(5.0, 0.0, -30.0), V(3.0, 0.0, -70.0)], (2.4, 2.4), 14.0)
    limbs.append(hinge)
    ridges = []
    for i in range(RIBS):
        ph = math.radians(-64.0 + 128.0 * i / (RIBS - 1))
        far = i % 2
        L_ = 98.0 + (4.0 if far else 0.0)
        pts = [V(h, u * L_ * math.sin(ph) * (0.94 if u < 1 else 1.0), -70.0 + u * L_ * math.cos(ph)) for u, h in ((0.22, 20.0), (0.48, 34.0 + 5.0 * far), (0.76, 32.0 + 8.0 * far), (1.0, 7.0 + 17.0 * far))]
        ridge = rib(f"Side{k}_{i}", f"Root{k}", [K.along(hinge, 0.985)[0]] + pts, (2.6, 2.2), 17.0, sway=GAPE)          # a deep ridge
        ridges.append(ridge)
    limbs += ridges
    for m, n in zip(ridges, ridges[1:]):
        membranes.append(K.web(m, n, 2))
    for i in (1, 4):
        prisms += K.plates(ridges[i], (0.40, 0.64), (0.5, 2.2, 5.0))
    tips = [K.along(r, 0.995)[0] for r in ridges]
    lip = rib(f"Lip{k}", f"Side{k}_0", tips, (3.4, 3.4), 5.0, sway=None) if False else rib(f"Lip{k}", f"Side{k}_0", tips, (3.0, 3.0), 12.0)          # a zigzag lip
    limbs.append(lip)
    prisms += K.plates(ridges[0], (0.62,), (0.5, 2.0, 4.6))
    frill = []          # and the soft edge inside it
    for q in range(1, 8):
        w = -66.0 + 132.0 * q / 8.0
        c = math.sqrt(max(0.0, 1.0 - (w / 88.0) ** 2))
        frill.append(V(6.0 + (5.0 if q % 2 else 0.0), w, -74.0 + 84.0 * c))
    e = K.along(ridges[0], 0.90)[0]
    limbs.append(rib(f"Hem{k}", f"Side{k}_0", [e] + frill, (3.6, 3.6), 9.0))
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = ["Root{k}", "Lip{k}", "Hem{k}", "Side{k}_0", "Side{k}_1", "Side{k}_4", "Side{k}_5"]
FORMS = {
    "Time": K.form(limbs, N, "it is thinking about closing.", grow=[("stream", "Side{k}_2", 0.9, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "a shadow. It saw that.", grow=[("blade", "Side{k}_3", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Side{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "as heavy as a horse, and it will not be moved.", grow=[("prop", "Side{k}_1", 0.7, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it keeps a garden behind its lips.", grow=[("thread", "Side{k}_4", 0.9, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Tridacna",
    "premise": "A garden with a door, and it does not shut as fast as they say.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 22.0,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Giant clam (Tridacna gigas)", "kept": ["two great shells folded into deep ridges", "zigzag lips that fit each other", "a frilled soft edge inside them"],
              "changed": ["it has let go of the reef", "a sting behind the hinge"], "vessel": "no hull is a door"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 8.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.4, "feel": "It opens. It thinks about closing."},
}
