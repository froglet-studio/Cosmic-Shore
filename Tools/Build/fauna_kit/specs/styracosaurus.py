"""The Styracosaurus: a horned dinosaur whose collar is a sunrise of spears.

THE REAL ANIMAL (Styracosaurus albertensis): a rhinoceros of a plant-eater with one long horn on its nose and six great spikes round its frill, the middle ones as long as a person's arm.
THE HYPERSEA'S: N = 2, seen from above. A beak, one tall nose horn laid straight ahead, a round frill with four long spears a side sweeping back like rays, a barrel of a body, four short legs, a thick short tail.

PRISMS: 1 on each long spear (6) + 3 down the flank a side (6) + 1 sting = 13.
MOTION (science): the head swings slowly from side to side and the whole sunrise swings with it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 102.0
FORE = {"dir": [0, 0, 1], "amp": 4.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -34.0], [0, 0, -68.0], [0, 0, -LONG]], girth=(1.9, 0.9), design="core", step=2.8)

WALK = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.2, "pow": 1.4}
SHOW = {"dir": [1, 0, 0], "amp": 1.6, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 24.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 22.4), P(8.0, 18.4), P(9.8, 23.0), P(8.4, 28.0), P(6.8, 33.0), P(5.6, 37.0), P(3.0, 40.0), P(0.3, 40.8)], (2.0, 1.6), 1.7)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.40)[0]] + [P(*q) for q in loop(5.6, 24.6, 1.4, 1.5, 7)], (1.2, 1.2), 0.9)
    horn = rib(f"Horn{k}", f"Face{k}", [K.along(face, 0.93)[0], P(2.5, 44.0), P(1.6, 48.0), P(0.3, 52.4)], (1.2, 0.6), 1.6)          # one horn on the nose, two edges of it
    frill = rib(f"Collar{k}", f"Face{k}", [K.along(face, 0.20)[0], P(14.0, 17.0), P(21.0, 11.0), P(23.6, 2.0), P(20.6, -7.0), P(13.0, -13.0), P(5.0, -14.6), P(0.3, -13.0)], (2.4, 2.2), 1.9, sway=SHOW)
    limbs += [face, lamp, horn, frill]
    for j, (t, ang, L, w) in enumerate(((0.30, 0.55, 15.0, 1.7), (0.46, 0.05, 29.0, 2.3), (0.60, -0.48, 38.0, 2.6), (0.74, -0.98, 36.0, 2.5))):          # the spears
        q = K.along(frill, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        c, s = math.cos(ang), math.sin(ang)
        E = lambda u, e: P(r0 + L * u * c - e * w * s, z0 + L * u * s + e * w * c - 3.0 * u * u)
        for i, e in enumerate((1, -1)):
            limbs.append(rib(f"Spear{k}_{j}_{i}", f"Collar{k}", [q, E(0.12, 0.95 * e), E(0.45, 0.72 * e), E(0.78, 0.36 * e), E(1.0, 0.0)], (1.4, 0.7), 2.5, sway=SHOW))
        membranes.append(K.web(f"Spear{k}_{j}_0", f"Spear{k}_{j}_1", 2))
        if j:
            prisms += K.plates(limbs[-1], (0.36,), (0.5, 1.9, 4.8))
    side = rib(f"Side{k}", "Core", [[0, 0, -S - 10.0], P(9.0, -14.0), P(16.6, -26.0), P(19.0, -40.0), P(17.0, -54.0), P(10.0, -66.0), P(4.6, -74.0), P(0.3, -78.0)], (2.4, 1.9), 1.9)
    limbs.append(side)
    for j in range(3):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (-25.0, -42.0, -58.0)[j] - S, 0.92, (1.3, 1.3), 3.0))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -S - 18.0, -S - 66.0, step=3.6))
    for j, (t, pts) in enumerate(((0.30, ((25.0, -22.0), (30.0, -15.0), (30.0, -7.0))), (0.72, ((22.0, -60.0), (28.0, -67.0), (28.0, -77.0))))):
        leg = rib(f"Stride{k}_{j}", f"Side{k}", [K.along(side, t)[0], *(P(*p) for p in pts)], (4.0, 2.8), 2.0, sway=WALK)
        limbs.append(leg)
        s = 1 if j == 0 else -1
        r2, z2 = pts[-1]
        for i in range(3 if j else 0):          # the front toes would be lost among the spears
            d = (i - 1) * 2.3
            limbs.append(rib(f"Toe{k}_{j}_{i}", f"Stride{k}_{j}", [K.along(leg, 0.97)[0], P(r2 + d, z2 + s * 2.0), P(r2 + 1.1 * d, z2 + s * 4.4)], (1.6, 0.8), 1.7, sway=WALK))
    prisms += K.plates(side, (0.42, 0.54, 0.66), (0.5, 2.0, 4.8))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2), K.web("Collar0", "Collar1", 2)]
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Ridge{k}", "Lamp{k}", "Horn{k}"] + [f"Hoop{{k}}_{j}" for j in range(3)] + [f"Spear{{k}}_{j}_0" for j in range(4)] + [f"Toe{{k}}_1_{i}" for i in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "the sun is coming up, and it is grazing.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "every one of those points is about you.", grow=[("blade", "Collar{k}", 0.5, (1.0, 0.0, -0.3), 6.0)], thorns=["Spear{k}_2_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "a barrel behind a sunrise.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it turned its head, and the horizon turned with it.", grow=[("thread", "Spear{k}_2_1", 0.8, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Styracosaurus",
    "premise": "It only wanted something for the neck. It got rather carried away.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 28.6,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Styracosaurus (Styracosaurus albertensis)", "kept": ["a frill edged with long spears like rays", "one long horn on the nose", "a barrel of a body on short legs"],
              "changed": ["no up: two faces the same", "a sting on the tail"], "vessel": "no hull wears a sunrise"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 2.8, "speed_ease": 1.4, "feel": "Graze. Swing. Everybody moves back."},
}
