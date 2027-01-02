"""The Frilled Lizard: a slender lizard inside a great ribbed ruff, open.

THE REAL ANIMAL (Chlamydosaurus kingii): threatened, it gapes and throws open a frill of skin, wider than it is long in the body, held on
rods of cartilage that fan from the jaw. Then it runs away on two feet.
THE HYPERSEA'S: N = 2. The ruff is a whole cone round the neck, a scalloped disc from in front and a blade from above, with the lizard hidden
behind it. It is always at the instant of the threat.

PRISMS: 2 on each half of the ruff (4) + 1 on each flank (2) + 1 on each of four limbs (4) + 3 down the core + 2 on the tail + 1 sting = 16.
MOTION (science): the frill opens and half closes like breath; the tail lashes.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, RAYS, LONG, TAIL = 2, 6, 58.0, 62.0
LASH = {"dir": [1, 0, 0], "amp": 7.0, "waves": 0.7, "pow": 1.4}
FLARE = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.15, "pow": 1.2}
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.3, 0.65, 1.0)], girth=(1.8, 1.2), design="core", step=3.8)
whip = K.grown("Whip", "Core", [[0, 0, -LONG], [0, 0, -LONG - 0.33 * TAIL], [0, 0, -LONG - 0.66 * TAIL], [0, 0, -LONG - TAIL]], girth=(3.0, 0.15), design="spar", step=4.4, sway=LASH)
tails = [whip]
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    L = lambda r, z, a=a: K.lifted(r, a, z, 0.16 * r)
    jaw = K.grown(f"Jaw{k}", None, [P(1.2, -2.6), P(5.6, -5.0), P(6.6, 0.0), P(4.8, 6.4), P(2.4, 12.0), P(0.3, 14.4)], girth=(1.0, 0.6), design="rib", section=2, step=2.8)
    limbs.append(jaw)
    rays, tips = [], []
    for j in range(RAYS):                                                                        # the ruff: a cone round the neck, whole from in front
        th = a + math.pi * ((j + 0.5) / RAYS - 0.5)
        long = 31.0 + 1.5 * math.cos(2 * (th - a))
        at = lambda s, th=th, long=long: K.polar(0.9 + long * s, th, -6.0 - 3.0 * s - 6.0 * s * s)
        ray = K.grown(f"Ray{k}{j}", "Core", [at(0.0), at(0.35), at(0.7), at(1.0)], girth=(1.0, 0.4), design="spar", section=2, step=5.0, sway=dict(FLARE, phase=0.2 * j))
        rays.append(ray)
        tips.append(at(1.0))
    limbs += rays
    edge = [tips[0]]                                                                             # the scalloped hem, ray to ray
    for j in range(RAYS - 1):
        th = a + math.pi * ((j + 1.0) / RAYS - 0.5)
        edge += [K.polar(36.0, th, -15.6), tips[j + 1]]
        membranes.append(K.web(rays[j], rays[j + 1], 3))
    hem = K.grown(f"Hem{k}", f"Ray{k}0", edge, girth=(0.7, 0.7), design="rib", section=2, step=4.0, sway=FLARE)
    hem["to_limb"] = f"Ray{k}{RAYS - 1}"
    limbs.append(hem)
    line = [(0.8, -9.0), (5.6, -15.0), (8.0, -25.0), (7.6, -38.0), (5.4, -49.0), (3.4, -LONG - 3.0), (0.8, -LONG - 18.0)]
    flank = K.grown(f"Flank{k}", "Core", [P(*q) for q in line], girth=(1.0, 0.5), design="rib", section=2, step=4.0)
    ridge = K.grown(f"Ridge{k}", "Core", [Q(0.8, -9.0), Q(5.0, -18.0), Q(6.0, -32.0), Q(3.6, -48.0), Q(0.8, -LONG + 0.5)], girth=(0.8, 0.4), design="rib", section=2, step=4.4)
    limbs += [flank, ridge]
    fore = K.grown(f"Fore{k}", "Core", [P(0.8, -21.0), L(14.0, -24.0), L(24.0, -29.0), L(31.0, -27.0)], girth=(2.0, 0.6), design="spar", section=2, step=3.6, sway={"dir": [0, 0, 1], "amp": 3.0, "waves": 0.3, "phase": math.pi * (k + 1)})
    hind = K.grown(f"Hind{k}", "Core", [P(0.8, -46.0), L(16.0, -46.0), L(27.0, -52.0), L(26.0, -66.0), L(32.0, -76.0)], girth=(3.0, 0.7), design="spar", section=2, step=3.6, sway={"dir": [0, 0, 1], "amp": 4.0, "waves": 0.3, "phase": math.pi * k})
    limbs += [fore, hind]
    for s, limb in enumerate((fore, hind)):
        at = K.along(limb, 0.97)[0]
        r, z = math.hypot(at[0], at[1]), at[2]
        for j in (0, 1):
            limbs.append(K.grown(f"Toe{k}{2 * s + j}", limb["name"], [at, L(r + (7.0 if j else 3.0), z + ((5.0, -2.0), (-3.0, -8.0))[s][j])], girth=(1.2, 0.1), design="spar", section=2, step=3.2, sway=limb["sway"]))
    prisms += [p for j in (1, 4) for p in K.plates(rays[j], (0.72,), (0.5, 2.4, 5.0))] + K.plates(flank, (0.42,), (0.6, 2.4, 5.0)) + K.plates(hind, (0.40,), (0.6, 2.0, 4.6)) + K.plates(fore, (0.44,), (0.6, 2.0, 4.6))
membranes += [K.web("Jaw0", "Jaw1", 3), K.web("Flank0", "Flank1", 3), K.web(f"Ray0{RAYS - 1}", "Ray10", 3), K.web(f"Ray1{RAYS - 1}", "Ray00", 3)]
prisms += K.plates(core, (0.42, 0.62, 0.82), (0.7, 4.0, 5.4)) + K.plates(whip, (0.18, 0.40), (0.6, 2.4, 6.0))
prisms.append(K.sting(whip, -LONG - TAIL + 0.4, 7.0))

K.stout_all(["Fore#", "Hind#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it turned and ran: ribbons off the frill.", grow=[("stream", "Ray{k}3", 0.98, (0.7, 0.0, -1.0), 38.0)]),
    "Charge": K.form(limbs, N, "the threat: a spine through the frill.", grow=[("blade", "Ray{k}1", 0.96, (0.8, 0.0, 0.8), 30.0)], bare=["Toe{k}0", "Toe{k}1", "Toe{k}2", "Toe{k}3", "Flank{k}", "Ridge{k}", "Hem{k}"]),
    "Mass": K.form(limbs, N, "the shield: the frill braced to its hips.", grow=[("prop", "Hind{k}", 0.55, (1.0, -0.2, 0.0), 20.0)], struts=[("Ray{k}3", 0.8, "Hind{k}", 0.4)]),
    "Space": K.form(limbs, N, "a parasol let go: threads from its rim.", grow=[("thread", "Ray{k}2", 0.98, (0.9, 0.0, 0.8), 44.0), ("thread", "Hind{k}", 0.96, (0.8, 0.0, -1.0), 40.0)]),
}


SPEC = {
    "species": "FrilledLizard",
    "premise": "A slender lizard in the middle of a great ribbed ruff, thrown open and held. It is a small thing pretending, very well, to be a large one.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 14.8,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Chlamydosaurus kingii (the frilled lizard)", "kept": ["a scalloped frill on rods from the jaw", "a slim body", "strong hind limbs", "a lashing tail"],
              "changed": ["the frill never closes", "a sting at the tail's end"], "vessel": "no hull is a lizard"},
    "spindles": [core] + limbs + tails,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 28.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 6.5, "feel": "All show ahead and all lash behind. Face them, flare, then bolt."},
}
