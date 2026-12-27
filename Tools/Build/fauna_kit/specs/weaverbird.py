"""The Weaver Bird: a small stout bird towing the nest it is still weaving.

THE REAL ANIMAL (Ploceidae): a short wedge of a beak, a round body, short wings and a short tail. The male knots strips of grass into a hanging globe with a
tunnel for a door, and is judged on it.
THE HYPERSEA'S: N = 2, seen from above. The nest comes along: a woven globe on two strands behind the tail, longer than the bird, its tunnel
ending in the sting.

PRISMS: 3 on each wing (6) + 1 down each flank (2) + 4 round the nest's globe + 2 on its strands + 1 sting = 15.
MOTION (science): quick shallow strokes; the nest swings late behind.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
FLAP = {"dir": [1, 0, 0], "amp": 10.0, "waves": 0.18, "pow": 1.3}
SWING = {"dir": [0, 1, 0], "amp": 5.0, "waves": 0.35, "pow": 1.4}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -22.0], [0, 0, -31.0]], girth=(1.6, 0.8), design="core", step=3.4)
cord = K.grown("Cord", "Core", [[0, 0, -31.0], [0, 0, -41.0], [0, 0, -52.6]], girth=(0.6, 0.5), design="spar", step=4.4, sway=SWING)
tail = K.grown("Tail", "Cord", [[0, 0, -52.6], [0, 0, -74.0], [0, 0, -98.0]], girth=(0.5, 0.15), design="spar", step=4.4, sway=SWING)
tails = [cord, tail]
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    W = lambda r, z, a=a: K.lifted(r, a, z, 0.16 * max(0.0, r - 5.0))
    beak = K.grown(f"Beak{k}", None, [P(1.2, 3.0), P(3.6, 3.6), P(2.9, 7.6), P(1.5, 11.6), P(0.3, 14.4)], girth=(0.9, 0.5), design="rib", section=2, step=2.0)
    crown = K.grown(f"Crown{k}", None, [P(1.2, 2.6), P(5.6, 2.8), P(8.0, -1.2), P(7.4, -5.8), P(4.8, -9.0)], girth=(0.7, 0.5), design="rib", section=2, step=2.2)
    limbs += [beak, crown]
    ring = [P(5.0 + 1.9 * math.cos(q), -2.8 + 1.9 * math.sin(q)) for q in (0.0, 1.0, 2.1, 3.1, 4.2, 5.2, 6.1)]
    limbs.append(K.grown(f"Ring{k}", f"Crown{k}", ring, girth=(0.6, 0.6), design="rib", step=1.8))
    line = [(0.8, -7.4), (5.4, -9.0), (9.0, -16.0), (7.6, -24.0), (3.6, -30.0), (0.8, -31.0)]
    flank = K.grown(f"Flank{k}", "Core", [P(*q) for q in line], girth=(0.7, 0.35), design="rib", section=2, step=2.6)
    limbs += [flank, K.keel(k, a, "Core", line, 0.7)]
    lead = K.grown(f"Sail{k}", f"Flank{k}", [K.along(flank, 0.22)[0], W(14.0, -6.6), W(22.0, -7.0), W(29.0, -10.6)], girth=(1.4, 0.6), design="spar", section=2, step=2.8, sway=FLAP)
    limbs.append(lead)
    quills = []
    for j, (t, tip) in enumerate(((1.0, (39.0, -15.0)), (0.88, (37.0, -23.0)), (0.70, (31.0, -28.0)), (0.48, (22.0, -29.0)), (0.26, (13.0, -27.0)))):
        root = K.along(lead, min(t, 0.99))[0]
        r0, z0 = math.hypot(root[0], root[1]), root[2]
        q = K.grown(f"Quill{k}{j}", f"Sail{k}", [root, W(r0 + (tip[0] - r0) * 0.5 + 0.8, z0 + (tip[1] - z0) * 0.45), W(*tip)], girth=(0.8, 0.3), design="spar", section=2, step=5.0, sway=dict(FLAP, phase=-0.12 * j))
        quills.append(q)
        limbs.append(q)
    for j in range(4):
        membranes.append(K.web(quills[j], quills[j + 1], 2))
    prisms += K.plates(lead, (0.50, 0.78), (0.6, 1.8, 4.0)) + K.plates(quills[2], (0.55,), (0.5, 1.8, 4.0)) + K.plates(flank, (0.56,), (0.6, 2.2, 4.4))
    vane = K.grown(f"Vane{k}", "Core", [P(0.9, -29.0), P(4.0, -36.0), P(7.6, -45.0)], girth=(0.7, 0.4), design="spar", section=2, step=3.0)
    inner = K.grown(f"Inner{k}", "Core", [P(0.9, -29.0), P(1.8, -36.0), P(2.6, -43.0)], girth=(0.6, 0.4), design="spar", section=2, step=3.0)
    limbs += [vane, inner]
    membranes.append(K.web(vane, inner, 3))
    # the nest: a globe on a strand, wound both ways, and the tunnel under it
    globe = [(0.6, -52.0), (8.0, -54.0), (13.4, -62.0), (12.8, -71.0), (7.6, -79.0), (4.0, -84.0), (3.6, -92.0)]
    strand = K.grown(f"Strand{k}", "Cord", [P(*q) for q in globe], girth=(0.9, 0.5), design="rib", section=2, step=2.8, sway=SWING)
    cheek = K.grown(f"Cheek{k}", "Cord", [K.polar(r, a + math.pi / 2, z) for r, z in globe], girth=(0.9, 0.5), design="rib", section=2, step=2.8, sway=SWING)
    winds = []
    for turn in (1, -1):
        wind = [K.polar(12.4 * math.sin(math.pi * (0.06 + 0.88 * i / 14)) ** 0.7 + 0.4, a + turn * i / 14 * 2.7 * math.pi, -53.4 - 28.0 * i / 14) for i in range(15)]
        winds.append(K.grown(f"Wind{k}{'ab'[turn < 0]}", "Cord", [[0, 0, -52.6]] + wind, girth=(0.8, 0.5), design="rib", section=2, step=3.4, sway=SWING))
    limbs += [strand, cheek] + winds
    prisms += K.plates(strand, (0.44,), (0.6, 2.6, 5.0)) + K.plates(cheek, (0.44, 0.80), (0.6, 2.6, 4.4))
membranes += [K.web("Beak0", "Beak1", 4), K.web("Crown0", "Crown1", 5), K.web("Keel0", "Flank0", 3), K.web("Flank0", "Keel1", 3), K.web("Keel1", "Flank1", 3), K.web("Flank1", "Keel0", 3)]
prisms.append(K.sting(tail, -97.6, 5.0))

K.stout_all(["Cheek#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "back for one more strip: grass streaming off its wings.", grow=[("stream", "Quill{k}0", 0.97, (0.5, 0.0, -1.0), 38.0)]),
    "Charge": K.form(limbs, N, "thorns woven in.", grow=[("blade", "Sail{k}", 0.97, (0.6, 0.2, 1.0), 32.0)], bare=["Quill{k}2", "Quill{k}4", "Ring{k}", "Wind{k}a", "Wind{k}b"]),
    "Mass": K.form(limbs, N, "a nest that will hold a storm: wings braced to it.", grow=[("prop", "Quill{k}2", 0.9, (0.8, -0.4, -0.4), 18.0)], struts=[("Quill{k}3", 0.8, "Strand{k}", 0.3)]),
    "Space": K.form(limbs, N, "loose ends everywhere.", grow=[("thread", "Quill{k}0", 0.97, (1.0, 0.2, 0.7), 46.0), ("thread", "Strand{k}", 0.6, (1.0, 0.0, -0.8), 40.0)]),
}


SPEC = {
    "species": "WeaverBird",
    "premise": "A small stout bird towing the nest it is still weaving: a globe of knotted strands with a tunnel for a door. It will show it to anyone.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 14.4,
    "sway_hz": 1.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ploceidae (the weaver birds)", "kept": ["a short wedge of a beak", "a round body", "short wings", "the woven nest"],
              "changed": ["two identical faces", "the nest comes along, and stings"], "vessel": "no hull is a weaver bird"},
    "spindles": [core] + limbs + tails,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 29.0, "mouth_reach": 46.0, "attack": "whip", "turn_rate": 5.0, "feel": "Quick and light until you turn, and then the nest arrives."},
}
