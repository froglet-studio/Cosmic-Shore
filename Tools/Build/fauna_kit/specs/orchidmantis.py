"""The Orchid Mantis: a pale mantis whose four walking limbs each carry one wide round petal, so that sitting still it is a flower.

THE REAL ANIMAL (Hymenopus coronatus): bees visit her more often than they visit the real flowers next to her.
THE HYPERSEA'S: N = 2, seen from above. The Mantid is a stick that prays; this one is a blossom that does.

PRISMS: 1 on each petal and 2 on the drum a side, + 1 sting = 9.
MOTION (science): it rocks as if there were wind. The two folded arms do not rock.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 46.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -30.0], [0, 0, -LONG]], girth=(1.7, 0.9), design="core", step=2.8)

ROCK = {"dir": [0.6, 0.6, 0.5], "amp": 4.0, "waves": 0.2, "pow": 1.3}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 4.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(1.8, 2.0), P(5.0, 3.4), P(8.4, 6.6), P(5.6, 7.6), P(2.6, 7.4), P(0.3, 9.4)], (1.6, 1.3), 1.5)          # a wide three-cornered face
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.42)[0], P(9.0, 8.4), P(8.6, 11.6), P(7.2, 9.0), K.along(cap, 0.50)[0]], (1.7, 1.6), 1.2)          # the eyes run up to points
    feel = rib(f"Feeler{k}", f"Cap{k}", [K.along(cap, 0.76)[0], P(3.6, 12.0), P(6.0, 16.6)], (0.8, 0.5), 1.7, sway=FORE)
    neck = rib(f"Neck{k}", None, [P(1.8, 2.0), P(2.6, -2.0), P(4.6, -5.6), P(4.0, -11.0), P(3.0, -15.0)], (1.7, 1.5), 1.8)
    drum = rib(f"Drum{k}", f"Neck{k}", [P(3.0, -15.0), P(5.8, -21.0), P(8.6, -29.0), P(9.0, -37.0), P(6.0, -45.0), P(0.5, -49.6)], (1.8, 1.4), 2.0)
    limbs += [cap, lamp, feel, neck, drum]
    arm = rib(f"Reach{k}", f"Neck{k}", [K.along(neck, 0.30)[0], P(10.0, -4.4), P(15.0, 1.6), P(17.0, 7.0)], (2.2, 1.9), 1.9, sway=STILL)          # the folded arm: out, then back on itself
    fold = rib(f"Fold{k}", f"Reach{k}", [P(17.0, 7.0), P(13.4, 8.4), P(11.6, 4.0), P(11.4, -0.6)], (1.7, 0.5), 1.8, sway=STILL)
    limbs += [arm, fold]
    for j in range(4):          # teeth of the fold
        c = K.along(fold, 0.26 + 0.17 * j)[0]
        q = K.rz(c)
        limbs.append(rib(f"Tooth{k}_{j}", f"Fold{k}", [c, P(q[0] + 1.6, q[1] + S - 0.8)], (0.7, 0.3), 1.2, sway=STILL))
    for n, root, s, stem, u, L, w in (("Mid", neck, 0.74, ((9.0, -13.0), (14.0, -13.6)), 0.12, 17.0, 7.4), ("Rear", neck, 0.96, ((8.6, -21.0), (12.6, -27.6)), -0.72, 18.0, 7.8)):
        hip = rib(f"{n}Stem{k}", f"Neck{k}", [K.along(root, s)[0]] + [P(*q) for q in stem], (1.6, 1.4), 1.8, sway=ROCK)
        limbs.append(hip)
        (x, z), c, d = stem[-1], math.cos(u), math.sin(u)
        Q = lambda t, y: P(x + c * t - d * y, z + d * t + c * y)
        top = rib(f"{n}Petal{k}", f"{n}Stem{k}", [Q(0, 0), Q(L * 0.22, w * 0.72), Q(L * 0.52, w), Q(L * 0.82, w * 0.70), Q(L, 0.0)], (1.4, 1.1), 1.9, sway=ROCK)          # one round petal
        low = rib(f"{n}Hem{k}", f"{n}Stem{k}", [Q(0, 0), Q(L * 0.22, -w * 0.72), Q(L * 0.52, -w), Q(L * 0.82, -w * 0.70), Q(L, 0.0)], (1.4, 1.1), 1.9, sway=ROCK)
        vein = rib(f"{n}Vein{k}", f"{n}Stem{k}", [Q(0, 0), Q(L * 0.5, 0.0), Q(L, 0.0)], (1.3, 0.9), 2.2, sway=ROCK)
        shin = rib(f"{n}Shin{k}", f"{n}Vein{k}", [Q(L, 0.0), Q(L + 5.0, -3.4), Q(L + 9.0, -8.6)], (1.3, 0.5), 1.8, sway=ROCK)
        limbs += [top, low, vein, shin]
        membranes += [K.web(top, vein, 3), K.web(low, vein, 3)]
        prisms += K.plates(top, (0.62,), (0.5, 1.6, 3.6))
    for j in range(5):          # bands of the drum
        z = -20.0 - 5.6 * j
        limbs.append(rib(f"Hoop{k}_{j}", "Core", [P(0.2, z), P((5.0, 7.4, 8.6, 8.0, 5.6)[j] * 0.6, z - 0.4), P((5.0, 7.4, 8.6, 8.0, 5.6)[j], z + 1.0)], (1.2, 0.9), 1.9))
    prisms += K.plates(drum, (0.40, 0.66), (0.5, 1.7, 3.8))
membranes += [K.web("Drum0", "Drum1", 3), K.web("Cap0", "Cap1", 2), K.web("Neck0", "Neck1", 2)]
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Tooth{{k}}_{j}" for j in range(4)] + [f"Hoop{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "it sways, and there is no wind.", grow=[("stream", "RearPetal{k}", 0.7, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "the flower has elbows.", grow=[("blade", "Drum{k}", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Reach{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "in full bloom, and holding very still.", grow=[("prop", "Drum{k}", 0.4, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "four petals and nobody home. Come closer.", grow=[("thread", "MidPetal{k}", 0.7, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "OrchidMantis",
    "premise": "She is the prettiest flower in the bed and the only one with a plan.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.8,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Orchid mantis (Hymenopus coronatus)", "kept": ["a petal on every walking limb", "folded catching arms", "eyes that run up to points"],
              "changed": ["no up: two faces the same", "a sting behind the drum"], "vessel": "no hull pretends to be a flower"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 1.4, "feel": "Hang still and rock a little. They come to you."},
}
