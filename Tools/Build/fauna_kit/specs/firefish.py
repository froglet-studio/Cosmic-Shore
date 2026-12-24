"""The Firefish (the small lionfish; "Lionfish" is the colony): a small stout fish in the middle of a burst of quills, and it knows what they are for.

THE REAL ANIMAL (Pterois): long separate spines standing off the back, two great side fins split into streamers like open hands, a blunt head with
tassels, bands everywhere. It hovers. Nothing comes near.
THE HYPERSEA'S: N = 2. The quills stand on both faces in one plane; the side fans open in the other, so it is a star from every side.

PRISMS: 4 down the core + 3 on quills a face (6) + 2 on each fan (4) + 1 on each tail ray (2) + 1 sting = 17.
MOTION (science): it hangs in the water. The fans open and close slowly, quill after quill; the tail only trims.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 54.0
TRIM = {"dir": [1, 0, 0], "amp": 2.4, "waves": 0.3, "pow": 1.8}
core = K.grown("Core", None, [[0, 0, -1.6]] + [[0, 0, -LONG * t] for t in (0.3, 0.65, 1.0)], girth=(1.6, 0.7), design="core", step=3.0, sway=TRIM)
pith = K.grown("Pith", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 30.0]], girth=(0.6, 0.15), design="spar", step=4.0)
line = [(1.2, -2.6), (9.8, -4.0), (12.4, -13.0), (11.4, -26.0), (6.6, -41.0), (2.4, -LONG + 1.0)]
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z)
    side = K.grown(f"Side{k}", None, [P(*q) for q in line], girth=(0.8, 0.4), design="rib", section=2, step=3.6, sway=TRIM)
    keel = K.grown(f"Keel{k}", None, [Q(r * 0.62 if i else r, z) for i, (r, z) in enumerate(line)], girth=(0.6, 0.3), design="rib", section=2, step=4.0, sway=TRIM)
    brow = K.grown(f"Brow{k}", None, [P(1.6, -2.4), P(9.4, -3.6), P(8.4, 3.0), P(5.0, 9.6), P(0.4, 12.6)], girth=(0.9, 0.6), design="rib", section=2, step=2.6)
    tassel = K.grown(f"Tassel{k}", f"Brow{k}", [K.along(brow, 0.62)[0], P(10.4, 8.0), P(13.0, 12.0)], girth=(0.6, 0.15), design="spar", section=2, step=2.4, sway={"dir": "radial", "amp": 1.0, "waves": 0.5})
    limbs += [side, keel, brow, tassel]
    for j in range(8):                                                                           # the quills: a fan from leaning forward to lying back
        lean, long = math.radians(66.0 - 15.5 * j), 31.0 - 1.35 * abs(j - 2.4) ** 1.5
        at, _ = K.along(side, 0.20 + 0.076 * j)
        r, z = K.rz(at)
        R = lambda s, lean=lean, r=r, z=z, long=long: P(r + long * s * math.cos(math.radians(36.0) - lean * 0.72), z + long * s * math.sin(lean * 0.72 - math.radians(36.0)))
        limbs.append(K.grown(f"Quill{k}_{j}", f"Side{k}", [at, R(0.35), R(0.7), R(1.0)], girth=(1.5, 0.12), design="spar", section=2, step=3.6, sway={"dir": [0, 0, 1], "amp": 1.6, "waves": 0.2, "phase": -0.5 * j}))
    for j in (1, 3, 5):
        prisms += K.plates(K.find(limbs, f"Quill{k}_{j}"), (0.50,), (0.6, 1.6, 4.4))
    fan = []
    for j in range(6):                                                                           # the side fan: streamers in webbed pairs
        turn, long = math.radians(8.0 - 17.0 * j), 33.0 - 1.4 * j
        at = K.along(keel, 0.30)[0]
        r, z = K.rz(at)
        R = lambda s, turn=turn, r=r, z=z, long=long: Q(r + long * s * math.cos(turn), z + long * s * math.sin(turn))
        fan.append(K.grown(f"Fan{k}_{j}", f"Keel{k}", [at, R(0.3), R(0.65), R(1.0)], girth=(1.0, 0.2), design="spar", section=2, step=4.0, sway={"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "phase": -0.35 * j}))
    limbs += fan
    membranes += [K.web(fan[j], fan[j + 1], 3) for j in (0, 2, 4)]
    prisms += K.plates(fan[1], (0.62,), (0.6, 1.8, 4.4)) + K.plates(fan[4], (0.62,), (0.6, 1.8, 4.4))
    tail = K.grown(f"Tine{k}", "Core", [P(0.8, -LONG + 1.0), P(7.0, -LONG - 7.0), P(12.0, -LONG - 16.0), P(13.0, -LONG - 25.0)], girth=(0.8, 0.3), design="spar", section=2, step=3.6, sway={"dir": [1, 0, 0], "amp": 2.0, "waves": 0.3})
    inner = K.grown(f"Tab{k}", "Core", [P(0.5, -LONG), P(2.6, -LONG - 8.0), P(3.8, -LONG - 18.0), P(4.4, -LONG - 27.0)], girth=(0.5, 0.3), design="spar", section=2, step=4.0, sway={"dir": [1, 0, 0], "amp": 2.0, "waves": 0.3})
    limbs += [tail, inner]
    membranes.append(K.web(tail, inner, 3))
    prisms += K.plates(tail, (0.6,), (0.6, 1.6, 4.2))
membranes += [K.web("Side0", "Keel0", 4), K.web("Keel0", "Side1", 4), K.web("Side1", "Keel1", 4), K.web("Keel1", "Side0", 4), K.web("Brow0", "Brow1", 4)]
prisms += K.plates(core, (0.24, 0.42, 0.60, 0.78), (0.7, 4.0, 4.6))
prisms.append(K.sting(pith, -LONG - 29.6, 6.0))
FORMS = {
    "Time": K.form(limbs, N, "the slow dance: ribbons off its fans.", grow=[("stream", "Fan{k}_2", 0.96, (0.6, 0.0, -1.0), 38.0)]),
    "Charge": K.form(limbs, N, "every quill meant.", grow=[("blade", "Side{k}", 0.24, (1.0, 0.2, 0.3), 30.0)], thorns=["Quill{k}_3"], bare=["Tab{k}", "Tassel{k}", "Fan{k}_0", "Fan{k}_2", "Fan{k}_3", "Fan{k}_5", "Quill{k}_0", "Quill{k}_2", "Quill{k}_4", "Quill{k}_6", "Quill{k}_7", "Keel{k}"]),
    "Mass": K.form(limbs, N, "the old reef king: quills tied to each other.", struts=[("Quill{k}_2", 0.45, "Quill{k}_3", 0.45), ("Quill{k}_4", 0.45, "Quill{k}_5", 0.45)], grow=[("prop", "Side{k}", 0.7, (1.0, 0.0, -0.4), 12.0)]),
    "Space": K.form(limbs, N, "a star with threads for light.", grow=[("thread", "Quill{k}_2", 0.95, (1.0, 0.0, 0.3), 42.0), ("thread", "Fan{k}_4", 0.95, (0.8, 0.0, -0.9), 40.0)]),
}
SPEC = {
    "species": "Firefish",
    "premise": "A small stout fish in the middle of a burst of quills. It hangs perfectly still, because nothing has ever made it move.",
    "role": "predator", "symmetry": N, "lead": 13.4, "sway_hz": 0.45, "steering_up": "carried", "mouth": "front",
    "clade": {"real": "Pterois (the lionfishes)", "kept": ["separate quills off the back", "side fins split into streamers", "tassels on the brow", "it hovers"],
              "changed": ["quills on both faces"], "vessel": "no hull is a burst of quills"},
    "spindles": [core] + limbs + [pith], "membranes": membranes, "prisms": prisms, "elements": K.elements(prisms), "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 6.0, "feel": "Drift in close with the fans open. Let them make the mistake."},
}
