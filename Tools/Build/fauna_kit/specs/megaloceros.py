"""The Megaloceros: the giant deer, who grew a new pair of doors every spring and wore them until winter.

THE REAL ANIMAL (Megaloceros giganteus): as tall at the shoulder as a tall person, with antlers three and a half metres across and forty kilos in weight. It shed them each year and grew them again out of its own bones. Many lie in the lake mud under the bogs of Ireland. It lasted in Siberia until less than eight thousand years ago.
THE HYPERSEA'S: N = 2. In one plane, two immense antlers, each a broad palm with long tines along its far edge, over a narrow head, a humped shoulder and a deep back. In the other, a slim barrel, two ears and four long fine legs.

PRISMS: 3 down each side of the back (6) + 1 on each leg (4) + 1 sting = 11.
MOTION (science): it carries its head as if somebody had balanced something on it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 150.0
FORE = {"dir": [0, 0, 1], "amp": 3.8, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -30.0], [0, 0, -90.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

BEAR = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.2}
STEP = {"dir": [0, 0, 1], "amp": 11.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 28.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 24.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the barrel, the ears and the legs
    face = rib(f"Face{k}", None, [P(1.8, 22.4), P(5.0, 26.0), P(6.6, 33.0), P(5.4, 42.0), P(3.8, 52.0), P(4.0, 57.0), P(0.3, 60.0)], (2.1, 1.5), 2.4)
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.34)[0]] + [P(*q) for q in loop(3.8, 35.6, 1.3, 1.7, 8)], (1.5, 1.5), 1.2))
    beam = rib(f"Beam{k}", f"Face{k}", [K.along(face, 0.20)[0], P(14.0, 29.0), P(24.0, 26.0), P(38.0, 15.0), P(56.0, 4.0), P(74.0, -8.0), P(88.0, -24.0)], (3.6, 1.0), 3.4, sway=BEAR)          # the far edge of the door
    near = rib(f"Palm{k}", f"Beam{k}", [K.along(beam, 0.24)[0], P(36.0, 28.0), P(52.0, 26.0), P(70.0, 12.0), K.along(beam, 0.94)[0]], (1.8, 1.2), 3.4, sway=BEAR)
    limbs += [beam, near]
    membranes.append(K.web(beam, near, 2))
    for j, (t, r, z) in enumerate(((0.22, 36.0, 44.0), (0.40, 53.0, 45.0), (0.56, 70.0, 38.0), (0.72, 86.0, 24.0), (0.88, 98.0, 6.0))):          # long tines along it
        q = K.along(near, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        limbs.append(rib(f"Tine{k}_{j}", f"Palm{k}", [q, P(r0 + 0.5 * (r - r0) - 1.5, z0 + 0.5 * (z - z0) + 1.0), P(r, z)], (2.6, 0.4), 3.4, sway=BEAR))
    limbs.append(rib(f"Brow{k}", f"Beam{k}", [K.along(beam, 0.07)[0], P(12.0, 37.0), P(16.0, 45.0)], (2.2, 0.4), 3.0, sway=BEAR))
    side = rib(f"Side{k}", f"Face{k}", [K.along(face, 0.10)[0], P(5.4, 12.0), P(9.0, 0.0), P(17.0, -12.0), P(16.4, -30.0), P(15.0, -48.0), P(13.6, -64.0), P(7.0, -76.0), P(1.6, -80.0)], (2.4, 1.5), 3.6)
    limbs.append(side)
    prisms += K.plates(side, (0.34, 0.54, 0.74), (0.5, 2.0, 4.8))
    flank = rib(f"Case{k}", None, [Q(1.8, 22.4), Q(3.4, 8.0), Q(7.0, -8.0), Q(11.0, -26.0), Q(10.0, -48.0), Q(9.0, -66.0), Q(1.8, -80.0)], (2.0, 1.5), 4.4)
    limbs.append(flank)
    ear = [rib(f"Ear{k}_{i}", f"Face{k}", [K.along(face, 0.10)[0], Q(8.0, 27.0 - 4.0 * i), Q(15.0, 21.0)], (1.4, 0.7), 2.8) for i in range(2)]
    limbs += ear
    membranes.append(K.web(ear[0], ear[1], 2))
    for name, t, pts, ph in (("Fore", 0.34, ((23.0, -15.0), (40.0, -14.0), (60.0, -17.0), (66.0, -14.0)), 0.0), ("Hind", 0.74, ((24.0, -58.0), (38.0, -68.0), (60.0, -63.0), (66.0, -60.0)), 3.1)):
        leg = rib(f"{name}{k}", f"Case{k}", [K.along(flank, t)[0]] + [Q(*q) for q in pts], (3.0, 1.3), 3.2, sway=dict(STEP, phase=ph + 3.1 * k))
        back = rib(f"{name}Pillar{k}", f"Case{k}", [K.along(flank, t + 0.12)[0], Q(pts[0][0], pts[0][1] - 8.0), Q(pts[1][0], pts[1][1] - 3.0)], (1.8, 1.2), 3.6, sway=dict(STEP, phase=ph + 3.1 * k))
        limbs += [leg, back]
        prisms += K.plates(leg, (0.30,), (0.5, 1.8, 4.4))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 27.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "ForePillar{k}", "HindPillar{k}", "Ear{k}_0", "Ear{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "it is through the trees. The doors are not.", grow=[("stream", "Beam{k}", 0.95, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "forty kilos, and it did not feel a thing.", grow=[("blade", "Tine{k}_1", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Tine{k}_2"], bare=SKIN),
    "Mass": K.form(limbs, N, "they come out of its own bones, every spring.", grow=[("prop", "Side{k}", 0.45, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "measure the gap. Then measure the deer.", grow=[("thread", "Tine{k}_4", 0.95, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Megaloceros",
    "premise": "It grew a new pair of doors every spring, and wore them.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 36.2,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Giant deer, or Irish elk (Megaloceros giganteus)", "kept": ["two immense palmed antlers with tines along the edge", "a humped shoulder and a narrow head", "four long fine legs"],
              "changed": ["the antlers stand across the legs, because there is no up", "a sting behind the back"], "vessel": "no hull wears its own doors"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 2.4, "speed_ease": 1.4, "feel": "Step. Turn carefully. Stand."},
}
