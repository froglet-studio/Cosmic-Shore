"""The Frilled Lizard: a slender lizard inside a great ribbed ruff, open.

THE REAL ANIMAL (Chlamydosaurus kingii): threatened, it gapes and throws open a frill of skin, wider than it is long in the body, held on
rods of cartilage that fan from the jaw. Then it runs away on two feet.
THE HYPERSEA'S: N = 2, seen from above with the frill already open: a scalloped fan at each side of the neck, cupped forward so it reads from
ahead too. It is always at the instant of the threat.

PRISMS: 4 round the edge of each fan (8) + 2 down each flank (4) + 3 on the tail + 1 sting = 16.
MOTION (science): the frill opens and half closes like breath; the tail lashes.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
LASH = {"dir": [0, 1, 0], "amp": 9.0, "waves": 0.7, "pow": 1.4}
FLARE = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.15, "pow": 1.2}
RAYS = 7
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -28.0], [0, 0, -41.0]], girth=(1.4, 0.7), design="core", step=3.4)
whip = K.grown("Whip", "Core", [[0, 0, -41.0], [0, 0, -60.0], [0, 0, -80.0], [0, 0, -102.0]], girth=(1.5, 0.12), design="spar", step=3.4, sway=LASH)
tails = [whip]
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    L = lambda r, z, a=a: K.lifted(r, a, z, K.arch(max(0.0, r - 4.0), 22.0, 5.0, 8.0))
    jaw = K.grown(f"Jaw{k}", None, [P(1.2, -2.6), P(4.6, -4.0), P(5.8, -0.6), P(4.6, 4.6), P(2.4, 10.0), P(0.3, 13.4)], girth=(0.7, 0.35), design="rib", section=2, step=2.2)
    limbs.append(jaw)
    rays, tips = [], []
    for j in range(RAYS):
        th = math.radians(72.0 + 17.0 * j)          # from the line ahead, round to behind
        long = 27.0 + 3.0 * math.sin(math.pi * j / (RAYS - 1))
        at = lambda s, th=th, long=long, a=a: K.lifted(0.9 + math.sin(th) * long * s, a, -4.6 + math.cos(th) * long * s, 7.0 * s * s * math.cos(math.pi * j / (RAYS - 1)))
        ray = K.grown(f"Ray{k}{j}", "Core", [at(0.0), at(0.35), at(0.7), at(1.0)], girth=(0.6, 0.25), design="spar", section=2, step=5.0, sway=dict(FLARE, phase=0.12 * j))
        rays.append(ray)
        tips.append(at(1.0))
    limbs += rays
    edge = [tips[0]]                                                                             # the scalloped hem, ray to ray
    for j in range(RAYS - 1):
        m = [(tips[j][c] + tips[j + 1][c]) * 0.5 for c in range(3)]
        edge += [[m[c] + (m[c] - (0.0, 0.0, -4.6)[c]) * 0.09 for c in range(3)], tips[j + 1]]
        membranes.append(K.web(rays[j], rays[j + 1], 3))
    hem = K.grown(f"Hem{k}", f"Ray{k}0", edge, girth=(0.5, 0.5), design="rib", section=2, step=2.6, sway=FLARE)
    hem["to_limb"] = f"Ray{k}{RAYS - 1}"
    limbs.append(hem)
    line = [(0.8, -9.0), (3.8, -14.0), (5.0, -22.0), (4.6, -32.0), (3.0, -39.0), (0.8, -41.0)]
    flank = K.grown(f"Flank{k}", "Core", [P(*q) for q in line], girth=(0.6, 0.3), design="rib", section=2, step=2.6)
    limbs += [flank, K.keel(k, a, "Core", line, 0.8)]
    hind = K.grown(f"Hind{k}", f"Flank{k}", [K.along(flank, 0.80)[0], L(11.0, -34.0), L(17.0, -40.0), L(14.5, -48.0), L(19.0, -54.0)], girth=(1.4, 0.5), design="spar", section=2, step=2.6, sway={"dir": [0, 0, 1], "amp": 4.0, "waves": 0.3, "phase": math.pi * k})
    limbs.append(hind)
    for j in range(2):
        th = 2.0 + 0.6 * (j - 0.5)
        limbs.append(K.grown(f"Toe{k}{j}", f"Hind{k}", [L(19.0, -54.0), L(19.0 + math.sin(th) * 6.0, -54.0 + math.cos(th) * 6.0)], girth=(0.5, 0.15), design="spar", section=2, sway=hind["sway"]))
    prisms += [p for j in (1, 2, 4, 5) for p in K.plates(rays[j], (0.8,), (0.5, 1.7, 4.0))] + K.plates(flank, (0.42, 0.66), (0.6, 1.7, 3.8))
membranes += [K.web("Jaw0", "Jaw1", 6), K.web("Keel0", "Flank0", 3), K.web("Flank0", "Keel1", 3), K.web("Keel1", "Flank1", 3), K.web("Flank1", "Keel0", 3)]
prisms += K.plates(whip, (0.14, 0.32, 0.50), (0.6, 1.8, 4.0))
prisms.append(K.sting(whip, -101.6, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "it turned and ran: ribbons off the frill.", grow=[("stream", "Ray{k}5", 0.98, (0.7, 0.0, -1.0), 38.0)]),
    "Charge": K.form(limbs, N, "the threat: a spine through the frill.", grow=[("blade", "Ray{k}1", 0.96, (0.8, 0.0, 0.8), 30.0)], bare=["Toe{k}0", "Toe{k}1", "Ray{k}2", "Ray{k}4"]),
    "Mass": K.form(limbs, N, "the shield: the frill braced to its hips.", grow=[("prop", "Hind{k}", 0.55, (1.0, -0.2, 0.0), 20.0)], struts=[("Ray{k}5", 0.8, "Hind{k}", 0.4)]),
    "Space": K.form(limbs, N, "a parasol let go: threads from its rim.", grow=[("thread", "Ray{k}2", 0.98, (0.9, 0.0, 0.8), 44.0), ("thread", "Hind{k}", 0.96, (0.8, 0.0, -1.0), 40.0)]),
}


SPEC = {
    "species": "FrilledLizard",
    "premise": "A slender lizard in the middle of a great ribbed ruff, thrown open and held. It is a small thing pretending, very well, to be a large one.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 13.4,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Chlamydosaurus kingii (the frilled lizard)", "kept": ["a scalloped frill on rods from the jaw", "a slim body", "strong hind limbs", "a lashing tail"],
              "changed": ["the frill never closes", "no fore limbs: the frill took their place", "a sting at the tail's end"], "vessel": "no hull is a lizard"},
    "spindles": [core] + limbs + tails,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 28.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 6.5, "feel": "All show ahead and all lash behind. Face them, flare, then bolt."},
}
