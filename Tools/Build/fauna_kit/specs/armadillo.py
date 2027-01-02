"""The Armadillo: a dome of plates with nine bands across the middle.

THE REAL ANIMAL (Dasypus): two stiff shields, over shoulders and hips, joined by a row of sliding bands; tall ears, a narrow snout, short digging limbs, a ringed tail.
THE HYPERSEA'S: N = 2, seen from above. The bands stand out past the outline as ridges; each carries a wide prism.

PRISMS: 7 bands and shields down the back + 1 on each limb (4) + 3 on the tail + 1 sting = 15.
MOTION (science): a short quick trundle; the tail drags.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2

DRAG = {"dir": [0, 1, 0], "amp": 5.0, "waves": 0.5, "pow": 1.4}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -38.0], [0, 0, -56.0]], girth=(1.6, 1.0), design="core", step=3.6)
tail = K.grown("Tail", "Core", [[0, 0, -56.0], [0, 0, -78.0], [0, 0, -104.0]], girth=(1.8, 0.2), design="spar", step=3.4, sway=DRAG)
tails = [tail]
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    L = lambda r, z, a=a: K.lifted(r, a, z, K.arch(max(0.0, r - 10.0), 14.0, 3.0, 7.0))
    snout = K.grown(f"Snout{k}", None, [P(1.2, -2.4), P(5.0, -3.6), P(4.6, 1.6), P(3.0, 8.0), P(1.9, 14.0), P(0.3, 17.6)], girth=(0.8, 0.5), design="rib", section=2, step=2.2)
    limbs.append(snout)
    ear = [K.grown(f"Ear{k}{'ab'[m > 0]}", f"Snout{k}", [K.along(snout, 0.22)[0], P(7.6 + 1.9 * m, -5.0 + 1.6 * m), P(11.6, -9.6)], girth=(0.7, 0.3), design="rib", section=2, step=2.4) for m in (-1, 1)]
    limbs += ear
    membranes.append(K.web(ear[0], ear[1], 3))
    fore = [(0.9, -7.0), (8.0, -9.0), (12.4, -14.0), (14.0, -20.0), (13.0, -22.4), (0.9, -23.4)]
    hips = [(0.9, -40.0), (13.4, -40.6), (14.6, -44.0), (12.6, -52.0), (7.4, -58.0), (0.9, -60.0)]
    for tag, line in (("Yoke", fore), ("Hips", hips)):
        limbs.append(K.grown(f"{tag}{k}", "Core", [P(*q) for q in line], girth=(0.9, 0.6), design="rib", section=2, step=2.6))
        limbs.append(K.keel(k, a, "Core", line, 0.8) if tag == "Yoke" else K.grown(f"HipKeel{k}", "Core", [K.polar(r * 0.8, a + math.pi / 2, z) for r, z in line], girth=(0.4, 0.2), design="rib", section=2, step=3.0))
    for j in range(5):                                                                     # the bands: hoops that stand clear of one another
        z = -25.6 - 3.2 * j
        hoop = [K.lifted(14.8 * math.cos(q), a, z - 1.6 * math.cos(q) ** 2, 11.6 * math.sin(q)) for q in (-1.45, -0.9, -0.4, 0.0, 0.4, 0.9, 1.45)]
        limbs.append(K.grown(f"Band{k}{j}", "Core", [[0, 0, z]] + hoop, girth=(1.1, 0.9), design="rib", section=2, step=3.4))
    for tag, root, pts, turn in (("Fore", f"Yoke{k}", [(17.0, -13.0), (19.6, -7.0)], 0.35), ("Hind", f"Hips{k}", [(18.6, -51.0), (22.4, -56.0)], 2.3)):
        at = K.along(limbs[[s["name"] for s in limbs].index(root)], 0.40)[0]
        trot = {"dir": [0, 0, 1], "amp": 2.8, "waves": 0.2, "phase": math.pi * k + (0.0 if tag == "Fore" else 1.6)}
        limb = K.grown(f"{tag}{k}", root, [at] + [L(*q) for q in pts], girth=(2.0, 1.2), design="spar", section=2, step=2.6, sway=trot)
        limbs.append(limb)
        limbs += [K.grown(f"{tag}Claw{k}{j}", f"{tag}{k}", [L(*pts[-1]), L(pts[-1][0] + 6.4 * math.sin(turn + 0.45 * (j - 1)), pts[-1][1] + 6.4 * math.cos(turn + 0.45 * (j - 1)))], girth=(0.9, 0.15), design="spar", section=2, sway=trot) for j in range(3)]
        prisms += K.plates(limb, (0.55,), (0.6, 2.0, 3.4))
    rings = [(0.9, -57.0)] + [q for j in range(6) for q in ((4.4 - 0.5 * j, -61.0 - 6.0 * j), (3.0 - 0.36 * j, -63.8 - 6.0 * j))]
    limbs.append(K.grown(f"Sheath{k}", "Core", [P(*q) for q in rings], girth=(0.7, 0.4), design="rib", section=2, step=2.6, sway=DRAG))
membranes += [K.web("Snout0", "Snout1", 5), K.web("Yoke0", "Keel0", 3), K.web("Keel0", "Yoke1", 3), K.web("Yoke1", "Keel1", 3), K.web("Keel1", "Yoke0", 3), K.web("Hips0", "HipKeel0", 3), K.web("HipKeel0", "Hips1", 3), K.web("Hips1", "HipKeel1", 3), K.web("HipKeel1", "Hips0", 3), K.web("Sheath0", "Sheath1", 3)]
prisms += K.plates(core, (0.26,), (1.0, 9.6, 5.0)) + K.plates(core, (0.44, 0.50, 0.56, 0.62, 0.68), (1.0, 10.0, 1.9)) + K.plates(core, (0.86,), (1.0, 10.0, 5.0)) + K.plates(tail, (0.14, 0.30, 0.46), (0.8, 3.4, 4.0))
prisms.append(K.sting(tail, -103.6, 5.0))

K.stout_all(["Hind#", "Fore#", "HindClaw#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "a trundle at full tilt: ribbons off its hind limbs.", grow=[("stream", "Hind{k}", 0.95, (1.0, 0.1, -0.9), 34.0)]),
    "Charge": K.form(limbs, N, "one plate has an edge.", grow=[("blade", "Fore{k}", 0.6, (0.8, 0.7, 0.5), 28.0)], bare=["Band{k}0", "Band{k}1", "Band{k}2", "Band{k}3", "Band{k}4", "Ear{k}a", "Ear{k}b"]),
    "Mass": K.form(limbs, N, "shut like a gate: limb braced to limb.", grow=[("prop", "Hind{k}", 0.9, (1.0, -0.3, 0.0), 16.0)], struts=[("Fore{k}", 0.8, "Hind{k}", 0.6)]),
    "Space": K.form(limbs, N, "all ears.", grow=[("thread", "Fore{k}", 0.96, (1.0, 0.2, 0.0), 40.0), ("thread", "Hind{k}", 0.96, (1.0, 0.0, -0.7), 38.0)]),
}


SPEC = {
    "species": "Armadillo",
    "premise": "Two stiff shields joined by a row of sliding bands, tall ears, a narrow snout and a ringed tail. It has thought about being hit and is ready.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 17.8,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Dasypus (the long-nosed armadillos)", "kept": ["bands across the back", "two shields", "tall ears", "a ringed tail"],
              "changed": ["two identical faces", "a sting at the tail's end"], "vessel": "no hull is an armadillo"},
    "spindles": [core] + limbs + tails,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 25.0, "mouth_reach": 42.0, "attack": "whip", "turn_rate": 5.2, "feel": "Trundle, trundle. Take the hit and keep going."},
}
