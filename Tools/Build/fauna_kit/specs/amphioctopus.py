"""The Amphioctopus: an octopus with a house of two halves.

THE REAL ANIMAL (Amphioctopus marginatus): the coconut octopus. It finds half a shell that people have thrown away, washes
it, tucks it under itself and walks off across the sea bed on the tips of its arms, which is ridiculous and very slow. Then
it finds the other half. When trouble comes it climbs in and pulls the lid shut.

THE HYPERSEA'S: N = 2. The two halves of a shell stand open to left and right, thick in the husk; the octopus sits between,
its round head up and two lamps showing, with three arms on each side curled over the rim.

PRISMS: 4 round the back of each half shell (8) + 1 on the top arm of each side (2) + 1 sting = 11.
MOTION (science): the halves open a little and close a little; the arms feel about.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 66.0
REACH = {"dir": [0, 0, 1], "amp": 6.0, "waves": 0.6, "pow": 1.5}
LID = {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.2, "pow": 1.2}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = K.domed(a, -34.0, 40.0, 12.0, droop=0.0)
    head = rib(f"Crown{k}", None, [P(0.3, -1.8), P(0.4, 7.0), P(5.6, 5.4), P(9.4, 0.0), P(10.0, -7.0), P(7.6, -13.0), P(7.0, -17.0), P(9.6, -22.0), P(12.0, -30.0), P(9.0, -39.0), P(0.5, -44.0)], (1.7, 1.3), 3.0)
    limbs.append(head)
    ring = [P(8.6 + 3.0 * math.cos(t * math.pi / 4), -17.6 + 3.0 * math.sin(t * math.pi / 4)) for t in range(9)]          # a lamp standing out at each side
    limbs.append(rib(f"Lamp{k}", f"Crown{k}", [near(head, ring[4])] + ring[4:] + ring[1:5], (1.3, 1.3), 1.8))
    husk = [(34.0, -1.0), (47.0, -4.0), (57.0, -14.0), (62.0, -28.0), (62.0, -43.0), (56.0, -57.0), (45.0, -67.0), (31.0, -71.0)]
    lip = [(34.0, -7.0), (44.0, -9.0), (51.6, -16.6), (55.4, -28.6), (55.4, -42.6), (50.6, -53.6), (42.4, -61.0), (31.0, -65.0)]
    foot = rib(f"Lead{k}", "Core", [P(0.5, -46.0), P(12.0, -53.0), P(24.0, -64.0), P(31.0, -71.0)], (1.4, 1.4), 3.4)          # the arm it stands the shell on
    limbs.append(foot)
    outer = rib(f"Shell{k}", f"Lead{k}", [P(*q) for q in husk[::-1]], (2.2, 1.8), 4.4, sway=LID)
    inner = rib(f"ShellIn{k}", f"Lead{k}", [P(31.0, -71.0)] + [P(*q) for q in lip[::-1]], (1.6, 1.4), 4.4, sway=LID)
    limbs += [outer, inner]
    membranes.append(K.web(outer, inner, 3, every=3.4))
    rim = rib(f"Rim{k}", f"Lead{k}", [P(31.0, -71.0), P(28.4, -60.0), P(26.4, -46.0), P(26.0, -33.0), P(28.0, -18.0), P(34.0, -7.0)], (1.6, 1.4), 4.4, sway=LID)
    limbs.append(rim)
    membranes.append(K.web(inner, rim, 3, every=4.0))
    prisms += K.plates(outer, (0.22, 0.42, 0.62, 0.82), (0.6, 2.0, 4.4))
    for j, (z0, pts) in enumerate(((-24.0, ((20.0, -14.0), (30.0, -7.0), (38.0, -1.0), (45.0, -12.0), (42.0, -21.0), (36.6, -19.0))),
                                   (-31.0, ((21.0, -28.0), (32.0, -23.0), (42.0, -26.0), (46.0, -34.0), (41.0, -40.0), (36.0, -36.0))),
                                   (-37.0, ((18.0, -43.0), (26.0, -50.0), (36.0, -50.0), (42.0, -46.0))))):          # arms, thick where they leave it and curled at the tip
        line = [(10.4 if j < 2 else 8.6, z0)] + list(pts)
        there, back = [], []
        for i, (r, z) in enumerate(line):
            (r0, z1), (r1, z2) = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
            d, w = math.hypot(r1 - r0, z2 - z1), 3.2 - 2.5 * i / (len(line) - 1)
            there.append(P(r - w * (z2 - z1) / d, z + w * (r1 - r0) / d))
            back.append(P(r + w * (z2 - z1) / d, z - w * (r1 - r0) / d))
        one = rib(f"Arm{k}_{j}", f"Crown{k}", [near(head, there[0])] + there[1:], (1.4, 0.8), 3.4, sway=dict(REACH, phase=1.3 * j))
        two = rib(f"ArmIn{k}_{j}", f"Crown{k}", [near(head, back[0])] + back[1:], (1.4, 0.8), 3.4, sway=dict(REACH, phase=1.3 * j))
        limbs += [one, two]
        membranes.append(K.web(one, two, 2, every=2.6))
        if j == 0:
            prisms += K.plates(one, (0.30,), (0.6, 1.6, 3.4))
membranes.append(K.web("Crown0", "Crown1", 4, every=2.6))
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Rim{k}", "ShellIn{k}", "Lead{k}", "Crown{k}"] + [f"{w}{{k}}_{j}" for w in ("Arm", "ArmIn") for j in range(3) if (w, j) != ("Arm", 0)]
FORMS = {
    "Time": K.form(limbs, N, "on tiptoe, all the way across.", grow=[("stream", "Shell{k}", 0.10, (0.4, 0.0, -1.0), 26.0)]),
    "Charge": K.form(limbs, N, "who is it?", grow=[("blade", "Shell{k}", 0.30, (1.0, 0.3, -0.6), 13.0)], thorns=["Arm{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "shut.", grow=[("prop", "Shell{k}", 0.50, (1.0, 0.0, 0.0), 9.0)]),
    "Space": K.form(limbs, N, "looks for the other half.", grow=[("thread", "Shell{k}", 0.70, (1.0, 0.0, 0.4), 30.0)]),
}


SPEC = {
    "species": "Amphioctopus",
    "premise": "An octopus between the two halves of a shell, its arms over the rims. It is for pulling the lid shut.",
    "role": "predator",
    "symmetry": N,
    "lead": 8.8,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Amphioctopus marginatus (coconut octopus)", "kept": ["the two halves of a shell", "a round head with a lamp at each side", "arms curled over the rim"],
              "changed": ["six arms in place of eight", "the halves stand open to left and right"], "vessel": "no hull brings its own house"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.8, "speed_ease": 1.4, "feel": "You are carrying your house. Everybody can see that."},
}
