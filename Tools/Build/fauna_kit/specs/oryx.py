"""The Oryx: a desert antelope with two straight swords on its head, each as long as its back.

THE REAL ANIMAL (Oryx gazella): it can let its own blood get hot enough to kill most animals and cools only what goes to the brain. Lions have died on those horns.
THE HYPERSEA'S: N = 2, seen from above. Two dead straight ringed horns laid back in a narrow V over the whole body, a black and white face, a deep square chest, a long tail with a brush.

PRISMS: 5 down the flank a side (10) + 1 sting = 11.
MOTION (science): it trots without ever nodding, because of what a nod would do.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 96.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -32.0], [0, 0, -64.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

WALK = {"dir": [0, 0, 1], "amp": 4.5, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 13.0], [0, 0, -LONG - 28.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 10.4), P(6.0, 10.0), P(6.6, 15.0), P(4.6, 22.0), P(3.6, 29.0), P(3.4, 34.0), P(0.3, 35.6)], (2.0, 1.6), 1.6)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.40)[0]] + [P(*q) for q in loop(6.8, 18.0, 1.3, 1.6, 7)], (1.3, 1.3), 0.9)
    mask = [rib(f"Mask{k}_{j}", f"Face{k}", [K.along(face, (0.36, 0.62)[j])[0], P((3.4, 2.6)[j], (15.0, 24.0)[j]), P(0.3, (12.6, 21.6)[j])], (1.3, 1.1), 1.7) for j in range(2)]          # the mask
    ear = [rib(f"Ear{k}_{i}", f"Face{k}", [K.along(face, 0.17 + 0.03 * i)[0], P(12.0 - 1.0 * i, 12.6 - 3.4 * (1 - i)), P(17.4 - 0.4 * i, 11.4 - 1.4 * (1 - i)), P(20.4, 8.0)], (1.2, 0.8), 1.8) for i in range(2)]
    membranes.append(K.web(f"Ear{k}_0", f"Ear{k}_1", 2))
    horn = rib(f"Horn{k}", f"Face{k}", [K.along(face, 0.24)[0], P(10.0, 6.0), P(16.6, -14.0), P(23.0, -36.0), P(29.0, -58.0), P(34.4, -80.0)], (3.8, 0.7), 2.4, normal=[1.0, 0.0, 0.0])          # straight as a rule
    limbs += [face, lamp, horn] + mask + ear
    side = rib(f"Side{k}", None, [P(1.8, 10.4), P(4.6, 3.0), P(5.0, -7.0), P(10.4, -16.0), P(12.0, -28.0), P(10.0, -46.0), P(11.4, -62.0), P(8.6, -74.0), P(2.8, -80.0), P(0.3, -81.0)], (2.1, 1.8), 1.9)
    limbs.append(side)
    for j in range(5):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (-18.0, -30.0, -43.0, -56.0, -69.0)[j] - S, 0.90, (1.3, 1.3), 2.8))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -30.0, -LONG + 12.0, step=3.4))
    for j, (t, pts) in enumerate(((0.30, ((26.0, -12.0), (33.0, -3.0), (34.0, 8.0))), (0.76, ((19.0, -76.0), (24.0, -88.0), (23.0, -101.0))))):
        leg = rib(f"Stride{k}_{j}", f"Side{k}", [K.along(side, t)[0], *(P(*p) for p in pts)], (3.4, 1.4), 2.0, sway=WALK)
        limbs.append(leg)
        s = 1 if j == 0 else -1
        r2, z2 = pts[-1]
        for i, d in enumerate((-1.1, 1.1)):
            limbs.append(rib(f"Toe{k}_{j}_{i}", f"Stride{k}_{j}", [K.along(leg, 0.98)[0], P(r2 + d, z2 + s * 1.8), P(r2 + d * 0.5, z2 + s * 4.6)], (1.6, 0.7), 1.5, sway=WALK))
    prisms += K.plates(side, (0.36, 0.46, 0.56, 0.66, 0.76), (0.5, 1.9, 4.6))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 27.6, 5.0))
K.stout_all(["Horn#", "Stride#_#"], limbs, membranes, N, (2.2, 1.2), every=6.0)          # wide enough to see in the game
SKIN = ["Ridge{k}", "Lamp{k}"] + [f"Mask{{k}}_{j}" for j in range(2)] + [f"Ear{{k}}_{i}" for i in range(2)] + [f"Hoop{{k}}_{j}" for j in range(5)] + [f"Toe{{k}}_{j}_{i}" for j in range(2) for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "it can outwait the water.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "two swords, and very good manners.", grow=[("blade", "Horn{k}", 0.6, (1.0, 0.0, -0.3), 8.0)], thorns=["Ear{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "the heat is somebody else's problem.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it lowered its head and there was no more room.", grow=[("thread", "Horn{k}", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Oryx",
    "premise": "It keeps a cool head. It is the only part that is.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 30.4,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Gemsbok (Oryx gazella)", "kept": ["two dead straight horns as long as its back", "a masked face", "leaf ears"],
              "changed": ["no up: two faces the same", "a sting on the end of the tail"], "vessel": "no hull carries two swords"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Trot. Never nod."},
}
