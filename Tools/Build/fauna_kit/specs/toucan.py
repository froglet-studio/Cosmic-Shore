"""The Toucan: a great bill with a bird behind it.

THE REAL ANIMAL (Ramphastos toco): the bill is a third of its length, hollow and light, and it sheds heat; the wings are short and round,
so it flaps, then dips, then flaps again, bill first, down the length of a forest.
THE HYPERSEA'S: N = 2, seen from above in the dip. The bill is wide as the head and banded, the wings short with open fingers, the tail long and square.

PRISMS: 4 on each wing (8) + 2 down each flank (4) + 3 on the tail + 1 sting = 16.
MOTION (science): deep, quick strokes of short wings, the bill held dead still.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
FLAP = {"dir": [1, 0, 0], "amp": 13.0, "waves": 0.18, "pow": 1.3}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -27.0], [0, 0, -40.0]], girth=(1.6, 0.8), design="core", step=3.4)
tail = K.grown("Tail", "Core", [[0, 0, -40.0], [0, 0, -66.0], [0, 0, -95.0]], girth=(0.7, 0.15), design="spar", step=4.0, sway={"dir": [1, 0, 0], "amp": 2.0, "waves": 0.4})
tails = [tail]
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    W = lambda r, z, a=a: K.lifted(r, a, z, 0.16 * max(0.0, r - 5.0))
    bill = K.grown(f"Bill{k}", None, [P(1.2, 1.4), P(5.4, 2.4), P(6.0, 8.0), P(5.2, 14.0), P(3.0, 20.0), P(0.3, 23.6)], girth=(0.9, 0.5), design="rib", section=2, step=2.2)
    ridge = K.grown(f"Ridge{k}", None, [K.lifted(0.0, a, 1.6, 1.2), K.lifted(0.0, a, 4.0, 4.2), K.lifted(0.0, a, 12.0, 4.0), K.lifted(0.0, a, 20.0, 1.8), K.lifted(0.0, a, 23.6, 0.2)], girth=(0.7, 0.4), design="rib", section=2, step=2.4)
    crown = K.grown(f"Crown{k}", None, [P(1.2, 1.2), P(5.4, 1.4), P(7.0, -1.6), P(6.4, -5.8), P(4.4, -9.0)], girth=(0.7, 0.5), design="rib", section=2, step=2.2)
    limbs += [bill, ridge, crown]
    ring = [P(5.0 + 1.9 * math.cos(q), -2.8 + 1.9 * math.sin(q)) for q in (0.0, 1.0, 2.1, 3.1, 4.2, 5.2, 6.1)]
    limbs.append(K.grown(f"Ring{k}", f"Crown{k}", ring, girth=(0.6, 0.6), design="rib", step=1.8))
    line = [(0.8, -8.0), (5.0, -10.0), (6.8, -18.0), (6.0, -28.0), (3.0, -37.0), (0.8, -40.0)]
    flank = K.grown(f"Flank{k}", "Core", [P(*q) for q in line], girth=(0.7, 0.35), design="rib", section=2, step=2.6)
    limbs += [flank, K.keel(k, a, "Core", line, 0.7)]
    lead = K.grown(f"Sail{k}", f"Flank{k}", [K.along(flank, 0.22)[0], W(14.0, -7.0), W(24.0, -7.6), W(33.0, -12.0)], girth=(1.4, 0.6), design="spar", section=2, step=2.8, sway=FLAP)
    limbs.append(lead)
    quills = []
    for j, (t, tip) in enumerate(((1.0, (46.0, -17.0)), (0.92, (45.0, -25.0)), (0.80, (40.5, -32.0)), (0.64, (33.0, -36.0)), (0.46, (24.0, -37.0)), (0.26, (14.0, -34.0)))):
        root = K.along(lead, min(t, 0.99))[0]
        r0, z0 = math.hypot(root[0], root[1]), root[2]
        q = K.grown(f"Quill{k}{j}", f"Sail{k}", [root, W(r0 + (tip[0] - r0) * 0.5 + 0.8, z0 + (tip[1] - z0) * 0.45), W(*tip)], girth=(0.8, 0.3), design="spar", section=2, step=5.0, sway=dict(FLAP, phase=-0.12 * j))
        quills.append(q)
        limbs.append(q)
    for j in range(5):
        membranes.append(K.web(quills[j], quills[j + 1], 2))
    prisms += K.plates(lead, (0.50, 0.78), (0.6, 1.8, 4.2)) + K.plates(quills[1], (0.55,), (0.5, 1.8, 4.2)) + K.plates(quills[3], (0.55,), (0.5, 1.8, 4.2)) + K.plates(flank, (0.48, 0.70), (0.6, 1.8, 4.0))
    vane = K.grown(f"Vane{k}", "Core", [P(0.9, -38.0), P(3.6, -49.0), P(5.8, -66.0), P(6.8, -82.0)], girth=(0.7, 0.4), design="spar", section=2, step=3.0, sway={"dir": [1, 0, 0], "amp": 2.0, "waves": 0.4})
    limbs.append(vane)
membranes += [K.web("Bill0", "Ridge0", 3), K.web("Ridge0", "Bill1", 3), K.web("Bill1", "Ridge1", 3), K.web("Ridge1", "Bill0", 3), K.web("Crown0", "Crown1", 5),
              K.web("Keel0", "Flank0", 3), K.web("Flank0", "Keel1", 3), K.web("Keel1", "Flank1", 3), K.web("Flank1", "Keel0", 3), K.web("Vane0", "Vane1", 6)]
prisms += K.plates(tail, (0.22, 0.46, 0.70), (0.6, 2.4, 4.4))
prisms.append(K.sting(tail, -94.6, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "down the long green hall: ribbons off its wings.", grow=[("stream", "Quill{k}0", 0.97, (0.5, 0.0, -1.0), 38.0)]),
    "Charge": K.form(limbs, N, "the bill is a weapon after all.", grow=[("blade", "Sail{k}", 0.97, (0.6, 0.2, 1.0), 32.0)], bare=["Quill{k}2", "Quill{k}4", "Ridge{k}", "Ring{k}"]),
    "Mass": K.form(limbs, N, "the carved bird: wings braced to its tail.", grow=[("prop", "Quill{k}2", 0.9, (0.8, -0.4, -0.4), 18.0)], struts=[("Quill{k}4", 0.8, "Vane{k}", 0.7)]),
    "Space": K.form(limbs, N, "a call across the canopy: threads from its wings.", grow=[("thread", "Quill{k}0", 0.97, (1.0, 0.2, 0.7), 46.0), ("thread", "Vane{k}", 0.97, (0.6, 0.0, -1.0), 42.0)]),
}


SPEC = {
    "species": "Toucan",
    "premise": "A bill almost as big as the bird that follows it, short round wings and a long square tail. It crosses a forest in dips, bill first, "
               "as though the bill had decided.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 23.6,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ramphastos toco (the toco toucan)", "kept": ["a huge light bill", "a ring round the eye", "short round wings", "a long square tail"],
              "changed": ["two identical faces", "a sting at the tail's end"], "vessel": "no hull is a toucan"},
    "spindles": [core] + limbs + tails,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 29.0, "mouth_reach": 46.0, "attack": "whip", "turn_rate": 5.0, "feel": "Flap, flap, dip. The bill goes first and you follow it."},
}
