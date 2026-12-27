"""The Heteroconger: eight garden eels, standing in their sand.

THE REAL ANIMAL (Heteroconger hassi): a thousand of them live in one sandbank, each in its own hole, and none has
ever been seen to leave it. They stand up out of the sand like grass and lean into the current with their mouths open,
taking what comes. A shadow goes over, and there is a sandbank with nothing on it.

THE HYPERSEA'S: N = 2. Eight slim bodies in a row, tall and short by turns, each rising out of a low bank of sand and bent
over at the top like a walking stick, with a round lamp and a dark collar. Each half of the colony looks outward.

PRISMS: 1 on each neck (8) + 1 on each stem of the tallest two (2) + 1 on each side of the bank (2) + 1 sting = 13.
MOTION (science): lean into the current, a little after one another.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 92.0
SWAY = {"dir": [1, 0, 0], "amp": 7.0, "waves": 0.35, "pow": 1.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def strip(P, middle, half):
    """The outline of a slim body: down one side of its middle line, round the tip, back up the other."""
    there, back = [], []
    for i, ((r, z), w) in enumerate(zip(middle, half)):
        (r0, z0), (r1, z1) = middle[max(0, i - 1)], middle[min(len(middle) - 1, i + 1)]
        d = math.hypot(r1 - r0, z1 - z0)
        there.append(P(r - w * (z1 - z0) / d, z + w * (r1 - r0) / d))
        back.append(P(r + w * (z1 - z0) / d, z - w * (r1 - r0) / d))
    return there + back[::-1]



def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

EELS = (          # tall and short by turns, or it is one beast with many heads
    ((7.0, -75.0), (8.4, -61.0), (6.4, -46.0), (6.6, -31.0), (9.0, -18.0), (14.0, -10.4), (20.6, -10.0), (25.6, -14.0)),
    ((22.0, -76.0), (23.0, -70.0), (22.0, -63.0), (22.4, -56.0), (25.0, -49.6), (30.0, -46.6), (35.4, -47.8), (39.0, -52.0)),
    ((40.0, -78.6), (41.4, -68.0), (39.6, -57.0), (40.0, -46.0), (43.0, -36.0), (48.6, -30.4), (55.0, -31.4), (59.4, -36.2)),
    ((56.0, -84.0), (57.0, -78.6), (56.0, -73.0), (57.0, -67.4), (60.4, -62.6), (65.6, -61.2), (70.6, -63.6), (73.6, -68.0)),
)
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    bank = rib(f"Bank{k}", "Core", [P(0.6, -74.0), P(16.0, -75.0), P(34.0, -77.4), P(54.0, -82.4), P(74.0, -91.0)], (1.8, 1.0), 4.0)
    under = rib(f"Under{k}", "Core", [P(0.6, -91.0), P(16.0, -92.6), P(34.0, -93.0), P(54.0, -93.0), P(73.6, -91.6)], (1.4, 1.0), 4.0)
    limbs += [bank, under]
    membranes.append(K.web(bank, under, 3, every=3.4))
    prisms += K.plates(bank, (0.72,), (0.6, 1.8, 3.6))
    for j, middle in enumerate(EELS):
        lean = 0.10 * (1 if j % 2 else -1)          # one a little in front of the plane, the next a little behind it
        Q = lambda r, z, a=a, lean=lean: K.lifted(r, a, z, lean * (z + 78.0))
        body = strip(Q, middle, (2.1, 2.0, 2.0, 2.1, 2.2, 2.3, 2.5, 2.1))
        body[0], body[-1] = near(bank, body[0]), near(bank, body[-1])
        eel = rib(f"Eel{k}_{j}", f"Bank{k}", body, (1.2, 1.0), 4.4, sway=dict(SWAY, phase=0.9 * j))
        limbs.append(eel)
        r0, z0 = middle[0]
        z0 = near(bank, P(r0, z0))[2]
        limbs.append(rib(f"Ring{k}_{j}", f"Bank{k}", [near(bank, P(r0 - 5.0, z0)), Q(r0 - 4.6, z0 + 2.6), Q(r0, z0 + 3.8), Q(r0 + 4.6, z0 + 2.4), near(bank, P(r0 + 5.0, z0))], (1.2, 1.0), 2.4))          # the lip of its hole
        (r0, z0), (r1, z1) = middle[-3], middle[-2]
        e = (0.35 * r0 + 0.65 * r1, 0.35 * z0 + 0.65 * z1 + 0.6)
        ring = [Q(e[0] + 1.7 * math.cos(t * math.pi / 4), e[1] + 1.7 * math.sin(t * math.pi / 4)) for t in range(9)]
        limbs.append(rib(f"Lamp{k}_{j}", f"Eel{k}_{j}", [near(eel, ring[2])] + ring[2:] + ring[1:3], (0.9, 0.9), 1.6))
        prisms += K.plates(eel, (0.30, 0.16) if j == 0 else (0.28,), (0.6, 1.8, 3.8))
for k in range(N):
    for j in range(4):
        K.fill(f"Eel{k}_{j}", limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Under{k}", "Bank{k}"] + [f"{w}{{k}}_{j}" for w in ("Lamp", "Ring") for j in range(4)] + ["Eel{k}_1", "Eel{k}_2", "Eel{k}_3"]
FORMS = {
    "Time": K.form(limbs, N, "all leaning the same way, for as long as it blows.", grow=[("stream", "Eel{k}_2", 0.40, (0.6, 0.0, -1.0), 26.0)]),
    "Charge": K.form(limbs, N, "a shadow. They are gone, and then they are not.", grow=[("blade", "Bank{k}", 0.60, (0.2, 0.6, -1.0), 12.0)], thorns=["Eel{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "mostly sand.", grow=[("prop", "Bank{k}", 0.80, (1.0, 0.0, -0.1), 10.0)]),
    "Space": K.form(limbs, N, "one hole, one eel, and a polite distance.", grow=[("thread", "Eel{k}_1", 0.42, (1.0, 0.0, 0.4), 30.0)]),
}


SPEC = {
    "species": "Heteroconger",
    "premise": "Eight garden eels in one low bank of sand, bent over at the top like walking sticks. It is for staying in.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 0.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Heteroconger hassi (spotted garden eel)", "kept": ["slim bodies standing up out of the sand", "the bend at the top", "a round lamp", "the bank they never leave"],
              "changed": ["eight in place of a thousand", "half of them look the other way", "a sting under the sand"], "vessel": "no hull is a colony that stays at home"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 1.6, "feel": "You have brought the whole sandbank with you."},
}
