"""The Sawfish: a ray that swims like a shark, with a saw as wide as its smile.

THE REAL ANIMAL (Pristidae): the snout is drawn out into a flat blade with teeth down both sides; it feels for a heartbeat in the sand and then swings. Behind
it are the wide joined fins of a ray and the high two-lobed tail of a shark.
THE HYPERSEA'S: N = 2, seen from above. The saw, a flat triangle of fore fins, a smaller pair behind, and a forked tail.

PRISMS: 4 down the back + 2 on each fore fin (4) + 1 on each hind fin (2) + 2 down the tail + 1 on each lobe (2) + 1 sting = 15.
MOTION (science): the tail swims; the saw sweeps a little against it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2

SWIM = {"dir": [0, 1, 0], "amp": 9.0, "waves": 0.6, "pow": 1.5}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -18.0], [0, 0, -36.0], [0, 0, -54.0]], girth=(1.7, 1.0), design="core", step=3.8)
tail = K.grown("Tail", "Core", [[0, 0, -54.0], [0, 0, -76.0], [0, 0, -98.0], [0, 0, -116.0]], girth=(1.0, 0.15), design="spar", step=4.0, sway=SWIM)
tails = [tail]
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    F = lambda r, z, a=a: K.lifted(r, a, z, 0.14 * max(0.0, r - 7.0))
    out = [round(v, 6) for v in K.polar(1.0, a, 0.0)]
    saw = K.grown(f"Saw{k}", None, [P(1.2, -1.0), P(3.6, 1.6), P(3.3, 10.0), P(2.9, 20.0), P(2.3, 26.4), P(0.3, 28.2)], girth=(0.9, 0.6), design="rib", section=2, step=2.4,
                  barbs={"count": 11, "length": [4.2, 3.0], "angle": 84.0, "sides": 1, "dir": out, "from": 0.18, "to": 0.92, "flutter": 0.0})
    line = [(1.2, -2.0), (4.6, -1.0), (7.6, -8.0), (10.0, -18.0), (8.8, -32.0), (5.6, -46.0), (3.4, -60.0), (2.0, -78.0), (1.4, -92.0)]
    flank = K.grown(f"Flank{k}", "Core", [P(*q) for q in line], girth=(0.8, 0.4), design="rib", section=2, step=3.2)
    limbs += [saw, flank, K.keel(k, a, "Core", line[:6] + [(0.8, -54.0)], 0.7)]
    flap = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.2, "pow": 1.3}
    for tag, t, tips, shares in (("Fin", 0.12, ((33.0, -24.0), (31.0, -30.0), (20.0, -33.0)), (0.45, 0.75)), ("Aft", 0.42, ((20.0, -50.0), (17.0, -55.0), (9.0, -54.0)), (0.55,))):
        fan = []
        for j, q in enumerate(tips):
            root = K.along(flank, t + (0.075 if tag == "Fin" else 0.04) * j)[0]
            r0, z0 = K.rz(root)
            fan.append(K.grown(f"{tag}{k}{j}", f"Flank{k}", [root, F(r0 + (q[0] - r0) * 0.5 + 1.0, z0 + (q[1] - z0) * 0.42), F(*q)], girth=(1.2 if j == 0 else 0.7, 0.3), design="spar", section=2, step=3.4, sway=dict(flap, phase=-0.2 * j)))
        limbs += fan
        membranes += [K.web(fan[0], fan[1], 3), K.web(fan[1], fan[2], 3)]
        prisms += K.plates(fan[0], shares, (0.6, 1.9, 4.2))
    lobe = K.grown(f"Lobe{k}", "Core", [P(0.8, -53.0), P(1.2, -74.0), P(3.0, -90.0), P(9.0, -99.0), P(17.0, -110.0)], girth=(0.5, 0.4), design="spar", section=2, step=3.4, sway=SWIM)
    trail = K.grown(f"Trail{k}", "Core", [P(0.6, -53.0), P(0.8, -76.0), P(1.0, -92.0), P(2.6, -98.0), P(6.4, -101.0)], girth=(0.4, 0.3), design="spar", section=2, step=4.4, sway=SWIM)
    limbs += [lobe, trail]
    membranes.append(K.web(lobe, trail, 2))
    prisms += K.plates(lobe, (0.84,), (0.6, 1.8, 4.0))
membranes += [K.web("Saw0", "Saw1", 4), K.web("Keel0", "Flank0", 3), K.web("Flank0", "Keel1", 3), K.web("Keel1", "Flank1", 3), K.web("Flank1", "Keel0", 3)]
prisms += K.plates(core, (0.28, 0.46, 0.64, 0.82), (1.0, 6.4, 4.6)) + K.plates(tail, (0.16, 0.36), (0.8, 3.0, 4.8))
prisms.append(K.sting(tail, -115.6, 6.0))
FORMS = {
    "Time": K.form(limbs, N, "the turn: ribbons off its wide fins.", grow=[("stream", "Fin{k}0", 0.96, (0.9, 0.1, -1.0), 40.0)]),
    "Charge": K.form(limbs, N, "more saw.", grow=[("blade", "Fin{k}0", 0.55, (0.6, 0.6, 1.0), 32.0)], bare=["Fin{k}1", "Fin{k}2", "Aft{k}1", "Aft{k}2", "Trail{k}"]),
    "Mass": K.form(limbs, N, "old and wide: fin braced to fin.", grow=[("prop", "Aft{k}0", 0.9, (1.0, -0.3, 0.0), 18.0)], struts=[("Fin{k}1", 0.8, "Aft{k}0", 0.7)]),
    "Space": K.form(limbs, N, "a heartbeat, a long way off.", grow=[("thread", "Fin{k}0", 0.96, (1.0, 0.2, 0.3), 46.0), ("thread", "Lobe{k}", 0.96, (0.9, 0.0, -0.4), 42.0)]),
}


SPEC = {
    "species": "Sawfish",
    "premise": "A flat blade of a snout with teeth down both sides, a ray's wide fins behind it and a shark's tail behind those. It feels for a heartbeat, and then it swings.",
    "role": "predator",
    "symmetry": N,
    "lead": 28.4,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pristidae (the sawfishes)", "kept": ["a toothed saw", "wide joined fins", "a forked tail that swims"],
              "changed": ["two identical faces", "a sting at the tail's end"], "vessel": "no hull is a sawfish"},
    "spindles": [core] + limbs + tails,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 31.0, "mouth_reach": 56.0, "attack": "whip", "turn_rate": 4.4, "feel": "Long, level and heavy in front. Swing late."},
}
