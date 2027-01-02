"""The Enhydra: a sea otter, floating on its back with a stone on its chest and all the time in the world.

THE REAL ANIMAL (Enhydra lutris): it has the thickest fur of anything alive, a million hairs to a patch the size of a stamp, and no fat at all, so it must eat a quarter of itself every day. It dives, comes up with an urchin under one arm and a stone it likes under the other, lies back, and hammers. It keeps the same stone. Asleep, it wraps itself in kelp so as not to drift, and sometimes two of them hold hands.
THE HYPERSEA'S: N = 2. A round whiskered face with small ears, a long thick body, two short arms folded in with a shell held between them, two great webbed hind feet like flippers, and a flat thick tail.

PRISMS: 3 down each side (6) + 1 on each arm (2) + 1 on each foot (2) + 1 sting = 11.
MOTION (science): the feet do it all. Everything else is lying down.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 134.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -24.0], [0, 0, -104.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

RUN = {"dir": [0, 1, 0], "amp": 14.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 30.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 28.4), P(11.0, 26.0), P(19.0, 33.0), P(20.0, 44.0), P(12.0, 54.0), P(0.6, 58.0)], (3.0, 2.2), 3.4)          # a round face
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.66)[0]] + [P(*q) for q in loop(8.4, 47.0, 2.0, 2.2, 8)], (1.7, 1.7), 1.6))
    limbs.append(rib(f"Horn{k}", f"Face{k}", [K.along(face, 0.34)[0], P(24.0, 25.0), P(28.0, 30.0), P(26.0, 36.0), K.along(face, 0.46)[0]], (2.2, 2.2), 2.4))          # a small round ear
    for i, (r0, z0) in enumerate(((23.0, 59.0), (27.0, 53.0))):          # whiskers
        limbs.append(rib(f"Hair{k}_{i}", f"Face{k}", [K.along(face, 0.84 - 0.05 * i)[0], P(r0, z0)], (1.2, 0.4), 6.0))
    nose = rib(f"Knob{k}", f"Face{k}", [K.along(face, 0.985)[0], P(4.0, 57.0), P(3.0, 52.6), P(0.4, 51.0)], (2.4, 2.4), 2.0)
    limbs.append(nose)
    side = rib(f"Side{k}", None, [P(1.8, 28.4), P(12.0, 24.0), P(19.0, 14.0), P(21.0, -4.0), P(22.0, -28.0), P(20.0, -50.0), P(12.0, -66.0), P(7.6, -76.0)], (3.0, 2.4), 4.4)          # long and thick
    limbs.append(side)
    prisms += K.plates(side, (0.36, 0.54, 0.72), (0.5, 2.2, 5.0))
    arm = rib(f"Fore{k}", f"Side{k}", [K.along(side, 0.13)[0], P(28.0, 8.0), P(27.0, -8.0), P(12.6, -9.0)], (6.4, 5.0), 3.0)          # a short arm, folded in
    limbs.append(arm)
    cuff = rib(f"ForeHem{k}", f"Side{k}", [K.along(side, 0.30)[0], P(21.0, 0.0), P(19.0, -7.0), P(12.8, -7.0)], (2.0, 2.0), 4.0)
    limbs.append(cuff)
    membranes.append(K.web(arm, cuff, 2))
    prisms += K.plates(arm, (0.45,), (0.5, 1.9, 4.0))
    e = K.along(arm, 0.97)[0]
    limbs.append(rib(f"Shell{k}", f"Fore{k}", [e, P(11.0, -2.0), P(6.0, 3.0), P(0.4, 4.6)], (3.0, 3.0), 3.0))          # and a shell between the two of them
    limbs.append(rib(f"Clasp{k}", f"Fore{k}", [e, P(11.0, -16.0), P(6.0, -21.0), P(0.4, -22.6)], (3.0, 3.0), 3.0))
    leg = rib(f"Hind{k}", f"Side{k}", [K.along(side, 0.78)[0], P(26.0, -58.0), P(37.0, -70.0), P(44.0, -88.0), P(47.0, -106.0)], (5.0, 1.8), 4.0, sway=RUN)          # a foot like a flipper
    limbs.append(leg)
    prisms += K.plates(leg, (0.50,), (0.5, 2.0, 4.6))
    toes = [leg]
    for i, (r0, z0) in enumerate(((39.0, -110.0), (30.0, -110.0), (22.0, -104.0))):
        toes.append(rib(f"HindToe{k}_{i}", f"Hind{k}", [K.along(leg, 0.30 - 0.06 * i)[0], P((r0 + 25.0) / 2, (z0 - 64.0) / 2), P(r0, z0)], (2.0, 1.0), 5.0))
    limbs += toes[1:]
    membranes += [K.web(toes[0], toes[1], 2), K.web(toes[1], toes[2], 2), K.web(toes[2], toes[3], 2)]
    rudder = rib(f"Fluke{k}", f"Side{k}", [K.along(side, 0.97)[0], P(6.0, -86.0), P(5.4, -98.0), P(3.6, -108.0), P(0.6, -112.0)], (2.4, 1.8), 4.4)          # a flat thick tail
    limbs.append(rudder)
    limbs.append(rib(f"Case{k}", None, [Q(1.8, 28.4), Q(12.0, 18.0), Q(15.0, -6.0), Q(15.0, -36.0), Q(8.0, -64.0), Q(3.0, -92.0), Q(0.6, -118.0)], (2.0, 1.6), 7.0))
membranes += [K.web("Face0", "Face1", 2), K.web("Fluke0", "Fluke1", 2), K.web("Shell0", "Clasp0", 2), K.web("Shell1", "Clasp1", 2)]
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = ["Lamp{k}", "Horn{k}", "Knob{k}", "Case{k}", "Shell{k}", "Clasp{k}"] + [f"Hair{{k}}_{i}" for i in range(2)] + ["ForeHem{k}"] + [f"HindToe{{k}}_{i}" for i in range(3)]

K.stout_all(["Side#", "Horn#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it rolled over. That is the whole of its hurry.", grow=[("stream", "Hind{k}", 0.95, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "it has a stone, and it knows how to use it.", grow=[("blade", "Hind{k}", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a million hairs where you have a hundred.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "asleep, two of them hold hands.", grow=[("thread", "Fluke{k}", 0.8, (1.0, 0.0, 0.3), 14.0)]),
}


SPEC = {
    "species": "Enhydra",
    "premise": "On its back with a stone on its chest and all the time in the world.",
    "role": "predator",
    "symmetry": N,
    "lead": 30.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sea otter (Enhydra lutris)", "kept": ["a round whiskered face with small ears", "short arms holding a shell on its chest", "two great webbed hind feet and a flat thick tail"],
              "changed": ["no top and no underside, because there is no up", "a sting beyond the tail"], "vessel": "no hull lies down"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "The feet do it all. The rest is lying down."},
}
