"""The Dynastes: a beetle that is half pincer, and the pincer is made of two horns that belong to different parts of it.

THE REAL ANIMAL (Dynastes hercules): the Hercules beetle of the American rainforests, as long as a hand. One horn grows out of its shoulders, one out of its head, and he closes them by nodding. He picks his rival up in them, holds it in the air, and then throws it off the branch. All of this is about a rotten log.
THE HYPERSEA'S: N = 2. In one plane, the two great horns, one above and one below, curving toward each other past the head, toothed on the inside. In the other, a broad pair of smooth wing cases split down the middle and six hooked legs.

PRISMS: 2 along each horn (4) + 2 on each wing case (4) + 1 on each hind leg (2) + 1 sting = 11.
MOTION (science): a tripod walk, three legs and then the other three. The horns nod.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 84.0
FORE = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -26.0], [0, 0, -54.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

WALK = {"dir": [0, 0, 1], "amp": 6.0, "waves": 0.2, "pow": 1.2}
NOD = {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 18.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the wing cases and the legs
    hump = rib(f"Hump{k}", None, [P(1.8, 16.4), P(9.0, 14.0), P(15.0, 6.0), P(15.0, -6.0), P(13.0, -16.0)], (2.4, 2.0), 2.4)          # the shoulder shield
    limbs.append(hump)
    horn = rib(f"Horn{k}", f"Hump{k}", [K.along(hump, 0.52)[0], P(19.0, 10.0), P(20.0, 24.0), P(15.6, 36.0), P(7.6, 45.0)], (4.2, 1.0), 2.8, sway=NOD)
    inner = rib(f"Curve{k}", f"Hump{k}", [K.along(hump, 0.30)[0], P(13.6, 14.0), P(15.0, 24.0), P(12.0, 34.0), P(7.6, 45.0)], (2.4, 0.9), 3.2, sway=NOD)
    limbs += [horn, inner]
    membranes.append(K.web(horn, inner, 3))
    for j, (t, r, z) in enumerate(((0.46, 9.4, 22.0), (0.66, 7.8, 32.0))):          # the teeth inside the grip
        limbs.append(rib(f"Fang{k}_{j}", f"Curve{k}", [K.along(inner, t)[0], P(r, z)], (2.6, 0.5), 2.4, sway=NOD))
    limbs.append(rib(f"Lamp{k}", f"Hump{k}", [K.along(hump, 0.10)[0]] + [P(*q) for q in loop(4.6, 18.6, 1.5, 1.5, 8)], (1.6, 1.6), 1.1))
    prisms += K.plates(horn, (0.08, 0.20), (0.5, 2.0, 4.0))
    dome = rib(f"Side{k}", f"Hump{k}", [K.along(hump, 0.98)[0], P(16.0, -26.0), P(16.0, -42.0), P(12.0, -60.0), P(3.0, -74.0)], (2.2, 1.6), 3.2)
    limbs.append(dome)
    plate = rib(f"Shield{k}", None, [Q(1.8, 16.4), Q(12.0, 12.0), Q(18.0, 2.0), Q(18.6, -10.0), Q(14.0, -18.0)], (2.8, 2.0), 3.0)
    limbs.append(plate)
    rim = rib(f"Case{k}", f"Shield{k}", [K.along(plate, 0.97)[0], Q(23.0, -24.0), Q(26.0, -38.0), Q(23.0, -56.0), Q(13.0, -70.0), Q(2.0, -77.0)], (2.8, 2.0), 3.0)          # shield, waist, then the wing case
    limbs.append(rim)
    seam = rib(f"Seam{k}", f"Case{k}", [K.along(rim, 0.03)[0], Q(7.0, -20.0), Q(2.0, -23.0), Q(1.6, -40.0), Q(1.6, -60.0), K.along(rim, 0.98)[0]], (1.5, 1.2), 3.6)          # the split down the middle
    limbs.append(seam)
    mid = rib(f"Groove{k}", f"Seam{k}", [K.along(seam, 0.12)[0], Q(14.0, -30.0), Q(15.0, -46.0), Q(9.0, -66.0)], (1.0, 0.9), 4.0)
    limbs.append(mid)
    membranes += [K.web(rim, seam, 4)]
    prisms += K.plates(rim, (0.24, 0.52), (0.5, 2.1, 4.8))
    for j, (t, p1, p2, p3) in enumerate(((0.50, (30.0, 10.0), (36.0, 21.0), (43.0, 26.0)), (0.10, (34.0, -18.0), (45.0, -14.0), (53.0, -20.0)), (0.42, (36.0, -46.0), (44.0, -60.0), (42.0, -76.0)))):
        ph = math.pi * ((j + k) % 2)
        leg = rib(f"Stride{k}_{j}", f"{'Shield' if j == 0 else 'Case'}{k}", [K.along(plate if j == 0 else rim, t)[0], Q(*p1), Q(*p2), Q(*p3)], (2.6, 0.9), 3.0, sway=dict(WALK, phase=ph))
        limbs.append(leg)
        q = K.along(leg, 0.66)[0]
        limbs.append(rib(f"Spur{k}_{j}", f"Stride{k}_{j}", [q, Q(K.rz(q)[0] + 4.6, q[2] + S - 1.0 + 3.0 * (1 - j))], (1.2, 0.4), 2.6, sway=dict(WALK, phase=ph)))
        if j == 2:
            prisms += K.plates(leg, (0.30,), (0.5, 1.8, 4.0))
membranes += [K.web("Side0", "Side1", 2), K.web("Shield0", "Shield1", 2)]
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Lamp{k}", "Seam{k}", "Groove{k}", "Curve{k}", "Side{k}"] + [f"Spur{{k}}_{j}" for j in range(3)]

K.stout_all(["Stride#_#"], limbs, membranes, N, (2.0, 1.3))          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "he has thrown you off the branch already.", grow=[("stream", "Stride{k}_2", 0.9, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "the teeth are on the inside.", grow=[("blade", "Horn{k}", 0.12, (1.0, 0.0, -0.3), 7.0)], thorns=["Stride{k}_2"], bare=SKIN),
    "Mass": K.form(limbs, N, "he is holding the log up.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "three legs here, and three a good way off.", grow=[("thread", "Stride{k}_1", 0.95, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Dynastes",
    "premise": "He closes the horns by nodding. Do not ask him a yes or no question.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 27.4,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Hercules beetle (Dynastes hercules)", "kept": ["two great horns that close on each other", "smooth wing cases split down the middle", "six hooked legs"],
              "changed": ["both horns alike, because there is no up", "a sting behind the wing cases"], "vessel": "no hull picks its rival up"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 2.4, "speed_ease": 1.4, "feel": "Walk. Nod. Throw."},
}
