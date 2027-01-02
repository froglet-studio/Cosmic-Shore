"""The Peacock Spider: a thumb-sized hunter that raises a painted fan behind it and waves two limbs over its head.

THE REAL ANIMAL (Maratus volans): a jumping spider. It spins no web: it stalks, judges the distance with two huge front lenses, and leaps. The
male lifts a flap of his body like a peacock's tail, holds up his third pair of limbs, and dances.
THE HYPERSEA'S: N = 2, seen from above with the fan open flat behind. A square front with two great lenses, a short stout body, six short limbs, two raised.

PRISMS: 4 round the rim of each half of the fan (8) + 1 on each walking limb (6) + 1 sting = 15.
MOTION (science): the fan quivers; the raised limbs wave, one and then the other.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
QUIVER = {"dir": [1, 0, 0], "amp": 2.6, "waves": 0.3, "pow": 1.2}
RAYS = 6
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -9.0], [0, 0, -18.0], [0, 0, -27.0]], girth=(1.6, 0.7), design="core", step=3.0)
tail = K.grown("Tail", "Core", [[0, 0, -27.0], [0, 0, -46.0], [0, 0, -68.0]], girth=(0.35, 0.12), design="whip", step=4.0, sway={"dir": [1, 0, 0], "amp": 1.2, "waves": 0.4})
tails = [tail]
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    L = lambda r, z, a=a: K.lifted(r, a, z, K.arch(max(0.0, r - 7.0), 22.0, 8.0, 6.0))
    shield = [(0.8, 3.4), (5.0, 3.6), (9.0, 2.0), (9.6, -4.0), (7.6, -11.0), (0.8, -13.6)]
    face = K.grown(f"Face{k}", None, [P(1.2, 1.2)] + [P(*q) for q in shield[:4]], girth=(0.8, 0.6), design="rib", section=2, step=2.2)
    back = K.grown(f"Shield{k}", "Core", [P(0.9, -3.0), P(6.0, -2.4), P(9.6, -4.0), P(7.6, -11.0), P(0.8, -13.6)], girth=(0.8, 0.5), design="rib", section=2, step=2.4)
    limbs += [face, back, K.keel(k, a, "Core", [(0.9, -3.0), (6.4, -4.0), (7.0, -9.0), (0.8, -13.6)], 0.8)]
    for tag, r, z, s in (("Lens", 3.6, 6.4, 2.9), ("Glint", 9.0, 4.2, 1.6)):                     # two great lenses, two small ones beside them
        ring = [P(r + s * math.cos(q), z + s * math.sin(q)) for q in (-1.6, -0.6, 0.4, 1.4, 2.4, 3.4, 4.4)]
        limbs.append(K.grown(f"{tag}{k}", f"Face{k}", [K.along(face, 0.55 if tag == "Lens" else 0.80)[0]] + ring, girth=(0.8, 0.8), design="rib", step=1.9))
    # the raised pair: up over the head, open-handed
    wave = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.25, "pow": 1.2, "phase": math.pi * k}
    limbs.append(K.grown(f"Raised{k}", f"Shield{k}", [K.along(back, 0.36)[0], K.lifted(15.0, a, 0.0, 5.0), K.lifted(20.0, a, 6.0, 9.0), K.lifted(20.0, a, 12.4, 9.0)], girth=(1.3, 0.7), design="spar", section=2, step=2.4, sway=wave))
    for j, (t, knee, foot) in enumerate(((0.44, (17.0, -4.0), (26.0, 2.0)), (0.56, (17.0, -11.0), (27.0, -12.0)), (0.68, (15.0, -17.0), (23.0, -24.0)))):
        step = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.3, "phase": 2.0 * j + math.pi * k}
        root = K.along(back, t)[0]
        limb = K.grown(f"Stride{k}{j}", f"Shield{k}", [root, L(*knee), L((knee[0] + foot[0]) / 2, (knee[1] + foot[1]) / 2), L(*foot)], girth=(1.5, 0.4), design="spar", section=2, step=2.6, sway=step)
        limbs.append(limb)
        prisms += K.plates(limb, (0.40,), (0.5, 1.7, 3.6))
    rays = []
    for j in range(RAYS):                                                                         # the fan: from straight behind round to the side
        th = math.radians(8.0 + 15.5 * j)
        at = lambda s, th=th: K.lifted(0.9 + math.sin(th) * 33.0 * s, a, -22.0 - math.cos(th) * 33.0 * s, 4.0 * s * s)
        ray = K.grown(f"Ray{k}{j}", "Core", [at(0.0), at(0.35), at(0.7), at(1.0)], girth=(0.6, 0.3), design="spar", section=2, step=4.4, sway=dict(QUIVER, phase=0.15 * j))
        rays.append(ray)
    limbs += rays
    rim = [r["path"][-1] for r in rays]
    edge = [rim[0]]
    for j in range(RAYS - 1):
        m = [(rim[j][c] + rim[j + 1][c]) * 0.5 for c in range(3)]
        edge += [[m[0] * 1.05, m[1] * 1.05, m[2] + (m[2] + 22.0) * 0.05], rim[j + 1]]
        membranes.append(K.web(rays[j], rays[j + 1], 4))
    hem = K.grown(f"Hem{k}", f"Ray{k}0", edge, girth=(0.5, 0.5), design="rib", section=2, step=2.8, sway=QUIVER)
    hem["to_limb"] = f"Ray{k}{RAYS - 1}"
    limbs.append(hem)
    prisms += [p for j in (1, 2, 3, 4) for p in K.plates(rays[j], (0.74,), (0.5, 2.4, 4.2))]
membranes += [K.web("Face0", "Face1", 4), K.web("Keel0", "Shield0", 3), K.web("Shield0", "Keel1", 3), K.web("Keel1", "Shield1", 3), K.web("Shield1", "Keel0", 3)]
prisms.append(K.sting(tail, -67.6, 5.0))

K.stout_all(["Stride#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the leap: ribbons off its hind feet.", grow=[("stream", "Stride{k}2", 0.95, (0.8, 0.2, -1.0), 36.0)]),
    "Charge": K.form(limbs, N, "the pounce: a fang raised at each side.", grow=[("blade", "Raised{k}", 0.55, (0.9, 0.3, 0.8), 28.0)], thorns=["Stride{k}1"], bare=["Ray{k}1", "Ray{k}3", "Glint{k}"]),
    "Mass": K.form(limbs, N, "the fan is a shield: braced to its feet.", grow=[("prop", "Stride{k}1", 0.9, (1.0, -0.3, 0.0), 18.0)], struts=[("Ray{k}4", 0.8, "Stride{k}2", 0.7)]),
    "Space": K.form(limbs, N, "the drag line: silk let go from fan and hand.", grow=[("thread", "Ray{k}4", 0.97, (0.9, 0.2, -0.7), 42.0), ("thread", "Raised{k}", 0.97, (0.9, 0.0, 0.8), 42.0)]),
}


SPEC = {
    "species": "PeacockSpider",
    "premise": "A tiny square-faced hunter with two great lenses, no web, and a painted fan it throws open behind it to dance. It looks straight at you "
               "and decides.",
    "role": "predator",
    "symmetry": N,
    "lead": 13.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Maratus volans (the peacock jumping spider)", "kept": ["a fan raised behind", "a square face with great front lenses", "a raised third pair of limbs", "short stout limbs"],
              "changed": ["two identical faces", "a sting on a silk line"], "vessel": "no hull is a spider"},
    "spindles": [core] + limbs + tails,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 9.0, "speed_ease": 2.0, "feel": "Stop, look, leap. It turns on the spot and is never where it was."},
}
