"""Dumbo: the small deep octopus that flies with its ears: a soft bell, two broad round flaps, and eight short arms joined by one skirt.

THE REAL ANIMAL (Grimpoteuthis): a domed mantle with a round flap out at each side like an elephant's ear, two big dark lamps, and eight arms webbed together nearly to the tips into
an umbrella that it opens and closes.
THE HYPERSEA'S: N = 2, seen from the front of the bell, skirt trailing: the flaps lead and row, the arms fan out behind. The Octopus already in the game is all arms; this one is all skirt.

PRISMS: 2 on each flap (4) + 1 on each outer arm and each second arm (4) + 1 sting = 9.
MOTION (science): the flaps beat slowly up and down; the skirt opens and shuts half as often.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 26.0
ROW = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.25, "pow": 1.4}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -18.0], [0, 0, -LONG]], girth=(1.4, 0.7), design="core", step=2.4)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 29.0]], girth=(0.6, 0.15), design="spar", section=2, step=2.8)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.16, a=a: K.lifted(r, a, z, h * r)
    bell = K.grown(f"Bell{k}", None, [P(0.4, 2.9), P(0.3, 9.0), P(5.6, 8.2), P(9.8, 3.0), P(10.8, -5.0), P(9.8, -12.0), P(8.6, -19.0), P(5.6, -24.0), P(0.6, -26.0)], girth=(1.2, 0.8), design="rib", section=2, step=2.2)
    lamp = K.grown(f"Lamp{k}", f"Bell{k}", [K.along(bell, 0.72)[0]] + [P(7.0 + 3.0 * math.cos(th), -16.0 + 3.0 * math.sin(th)) for th in (2 * math.pi * i / 14 for i in range(15))], girth=(0.8, 0.8), design="rib", section=2, step=1.1)
    lead = K.grown(f"Flap{k}", f"Bell{k}", [K.along(bell, 0.46)[0], U(15.0, -3.6), U(22.0, -3.2), U(28.0, -6.4), U(30.0, -12.0)], girth=(1.2, 0.7), design="rib", section=2, step=2.4, sway=ROW)
    rear = K.grown(f"Hem{k}", f"Bell{k}", [K.along(bell, 0.60)[0], U(14.0, -13.0), U(20.0, -18.0), U(26.0, -18.0), U(30.0, -12.0)], girth=(0.9, 0.6), design="rib", section=2, step=2.4, sway=ROW)
    limbs += [bell, lamp, lead, rear]
    membranes.append(K.web(lead, rear, 5))
    prisms += K.plates(lead, (0.62,), (0.6, 2.2, 4.4)) + K.plates(rear, (0.60,), (0.6, 2.2, 4.4))
    fan = []
    for j, (r0, r1, z1) in enumerate(((0.9, 4.0, -46.0), (3.0, 12.0, -45.0), (5.4, 20.0, -42.0), (7.8, 26.0, -36.0))):      # four arms a side, one skirt
        puls = {"dir": [1, 0, 0], "amp": 1.0 + 0.9 * j, "waves": 0.35, "phase": 0.5 * j}
        fan.append(K.grown(f"Skirt{k}_{j}", "Core", [P(0.6, -20.0 - 0.6 * j), P(r0 + 0.8, -26.0 + 1.1 * j), P(0.5 * (r0 + r1) + 1.6, 0.5 * (-26.0 + z1) + 1.6 * j - 1.0), P(r1, z1), P(r1 + 1.0 + 1.2 * j, z1 - 4.6 + 1.2 * j)], girth=(1.3, 0.3), design="spar", section=2, step=2.8, sway=puls))
    limbs += fan
    for j, p in enumerate(fan):                                                                      # the tips run free of the skirt and curl
        r, z = (math.hypot(p["path"][-1][0], p["path"][-1][1]), p["path"][-1][2])
        out = 0.35 + 0.28 * j
        limbs.append(K.grown(f"Curl{k}_{j}", f"Skirt{k}_{j}", [K.along(p, 0.98)[0], P(r + 3.0 * out, z - 3.0), P(r + 5.6 * out + 0.6, z - 3.4 + 0.5 * j), P(r + 6.0 * out + 1.6, z - 0.8 + 0.5 * j), P(r + 4.4 * out + 0.6, z - 0.4 + 0.3 * j)], girth=(0.8, 0.2), design="spar", section=2, step=1.6))
    membranes += [K.web(p, q, 3) for p, q in zip(fan, fan[1:])]
    prisms += K.plates(fan[3], (0.62,), (0.5, 1.6, 3.6)) + K.plates(fan[1], (0.62,), (0.5, 1.6, 3.6))
membranes += [K.web("Bell0", "Bell1", 4), K.web("Skirt0_0", "Skirt1_0", 2)]
prisms.append(K.sting(tail, -LONG - 28.6, 6.0))
SKIN = ["Hem{k}", "Bell{k}", "Skirt{k}_0", "Skirt{k}_2"]
FORMS = {
    "Time": K.form(limbs, N, "one slow beat, and the floor falls away.", grow=[("stream", "Skirt{k}_3", 0.97, (0.6, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "even this one has a beak.", grow=[("blade", "Flap{k}", 0.70, (0.7, 0.0, 0.8), 7.0)], thorns=["Flap{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "settled on the floor, skirt out.", grow=[("prop", "Bell{k}", 0.80, (1.0, 0.0, -0.4), 8.0)]),
    "Space": K.form(limbs, N, "the last soft thing before the bottom.", grow=[("thread", "Skirt{k}_2", 0.97, (0.4, 0.0, -1.0), 26.0)]),
}
SPEC = {
    "species": "Dumbo",
    "premise": "A soft bell with two great round flaps and a skirt instead of arms. It is for tenderness, a long way down, where nobody expected any.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 10.0,
    "sway_hz": 0.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "dumbo octopuses (Grimpoteuthis)", "kept": ["the round side flaps", "the domed bell", "two big lamps", "arms joined into one skirt"],
              "changed": ["the skirt lies flat to the flaps, so both faces are the same", "a sting under the skirt"], "vessel": "no hull is an octopus"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 0.8,
                   "feel": "Weightless and slow: the flaps row, the skirt opens, and it hangs where you leave it."},
}
