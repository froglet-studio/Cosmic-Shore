"""The Cacatua: a cockatoo, a bird with a mood and a crest to show it with.

THE REAL ANIMAL (Cacatua galerita): the crest lies flat until something happens. Then it opens, feather by feather, like a hand of cards. It lives for eighty years, learns to open bins, and screams at sunset for no reason that it will discuss.
THE HYPERSEA'S: N = 2. In one plane, a crest of four long curled feathers fanned up off the brow, a round head, a great hooked bill, and a chest like a small barrel. In the other, two broad round wings with fingered tips and a short square tail.

PRISMS: 3 on the crest feathers a side (6) + 2 along each wing (4) + 1 sting = 11.
MOTION (science): deep slow beats, then a glide, and the crest goes up and down with its opinions.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 62.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -40.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

BEAT = {"dir": [0, 1, 0], "amp": 11.0, "waves": 0.3, "pow": 1.4}
MOOD = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.3, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the wings, the tail and the width of the body
    face = rib(f"Face{k}", None, [P(1.8, 10.4), P(8.0, 5.0), P(10.4, 11.0), P(9.6, 16.0), P(7.4, 20.6)], (2.2, 1.7), 2.2)
    bill = rib(f"Bill{k}", f"Face{k}", [K.along(face, 0.90)[0], P(5.6, 24.6), P(2.6, 27.0), P(0.3, 27.4)], (2.4, 1.2), 1.7)          # the hook
    limbs += [face, bill]
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.60)[0]] + [P(*q) for q in loop(5.6, 15.0, 2.0, 2.1, 8)], (1.5, 1.5), 1.2))
    for j, (t, b, m, e) in enumerate(((0.80, (21.0, 13.0), (30.0, 11.0), (38.0, 16.0)), (0.72, (22.0, 5.0), (32.0, 0.0), (42.0, 2.0)), (0.64, (20.0, -3.0), (30.0, -11.0), (40.0, -13.0)), (0.56, (17.0, -9.0), (24.0, -20.0), (33.0, -26.0)))):
        dr, dz = e[0] - 10.0, e[1] - 14.0          # the crest: four leaves from one spot on the brow, each tip curled forward
        n = math.hypot(dr, dz); wr, wz = 2.6 * dz / n, -2.6 * dr / n
        root = K.along(face, t)[0]
        front = rib(f"Crest{k}_{j}", f"Face{k}", [root, P(b[0] - wr, b[1] - wz), P(m[0] - wr, m[1] - wz), P(*e)], (1.7, 0.8), 3.4, sway=dict(MOOD, phase=0.4 * j))
        back = rib(f"Curl{k}_{j}", f"Face{k}", [root, P(b[0] + wr, b[1] + wz), P(m[0] + wr, m[1] + wz), P(*e)], (0.9, 0.6), 7.0, sway=dict(MOOD, phase=0.4 * j))
        limbs += [front, back]
        membranes.append(K.web(front, back, 2))
        if j:
            prisms += K.plates(front, (0.66,), (0.5, 1.8, 4.2))
    side = rib(f"Side{k}", None, [P(1.8, 10.4), P(9.0, 0.0), P(13.0, -12.0), P(12.0, -26.0), P(7.0, -40.0), P(2.0, -50.0)], (2.2, 1.6), 2.8)
    flank = rib(f"Case{k}", None, [Q(1.8, 10.4), Q(7.0, 0.0), Q(10.0, -12.0), Q(9.0, -28.0), Q(4.0, -46.0)], (2.0, 1.6), 3.0)
    limbs += [side, flank]
    lead = rib(f"Fore{k}", f"Case{k}", [K.along(flank, 0.22)[0], Q(20.0, 5.0), Q(34.0, 4.0), Q(48.0, -4.0), Q(60.0, -16.0)], (2.8, 1.0), 2.8, sway=BEAT)
    inner = rib(f"Fan{k}", f"Case{k}", [K.along(flank, 0.68)[0], Q(20.0, -33.0), Q(32.0, -32.0)], (1.7, 1.1), 3.4, sway=BEAT)
    limbs += [lead, inner]
    fan = [rib(f"Quill{k}_{j}", f"Fore{k}", [K.along(lead, t)[0], Q(*q1), Q(*q2)], (1.7, 0.7), 4.4, sway=BEAT) for j, (t, q1, q2) in enumerate(((0.60, (41.0, -17.0), (44.0, -34.0)), (0.88, (55.0, -20.0), (59.0, -29.0))))]          # round fingered tips
    limbs += fan
    membranes += [K.web(inner, fan[0], 3), K.web(fan[0], fan[1], 3), K.web(inner, lead, 2)]
    prisms += K.plates(lead, (0.34, 0.62), (0.5, 1.9, 4.4))
    rect = [rib(f"Train{k}_{j}", f"Case{k}", [K.along(flank, 0.95)[0], Q(r * 0.62, -56.0), Q(r, -72.0)], (1.8, 1.0), 4.6) for j, r in enumerate((13.0, 4.6))]          # a short square tail
    limbs += rect
    membranes.append(K.web(rect[0], rect[1], 2))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2), K.web("Bill0", "Bill1", 2), K.web("Train0_1", "Train1_1", 2)]
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Lamp{k}", "Fan{k}", "Case{k}", "Bill{k}", "Train{k}_1"] + [f"Curl{{k}}_{j}" for j in range(4)] + [f"Quill{{k}}_{j}" for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "it left before the scream did.", grow=[("stream", "Fore{k}", 0.95, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "the crest is up. That is a decision, not a mood.", grow=[("blade", "Crest{k}_2", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Crest{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "it has eaten the bin.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the crest has reached the next conversation.", grow=[("thread", "Crest{k}_1", 0.95, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Cacatua",
    "premise": "It screams at sunset. It will not say why.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 15.4,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sulphur-crested cockatoo (Cacatua galerita)", "kept": ["a fanned crest of curled feathers", "a great hooked bill", "broad round wings, a short square tail"],
              "changed": ["a crest on both sides, because there is no up", "a sting under the tail"], "vessel": "no hull has a temper it can raise"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Beat. Glide. Raise the crest at it."},
}
