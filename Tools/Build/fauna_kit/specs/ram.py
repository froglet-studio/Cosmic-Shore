"""The Ram: two great horns that curl round beside the face, a fleece in soft lumps, and four neat hooves.

THE REAL ANIMAL (Ovis canadensis, the bighorn): horns that sweep back, down and forward again in a full curl, ridged all the way, a narrow face between them, and a thick coat.
THE HYPERSEA'S: N = 2, seen from above and spread like a hide; each horn is a flat spiral beside the face.

PRISMS: 1 at the root of each horn, 3 down the fleece, 1 on each limb = 6 a side, + 1 sting = 13.
MOTION (science): a stiff trot, a stop, and then a run with the brow down.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 46.0
FORE = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.4, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10, start=0.0):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(start + 2 * math.pi * i / n), z + rz * math.sin(start + 2 * math.pi * i / n)) for i in range(n + 1)]


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -16.0], [0, 0, -31.0], [0, 0, -LONG]], girth=(1.8, 1.0), design="core", step=3.0)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 10.0]], girth=(0.6, 0.2), design="spar", step=2.4, sway=SWING)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = K.grown(f"Mask{k}", None, [P(0.3, -2.0), P(0.3, 11.4), P(2.4, 10.8), P(3.0, 6.6), P(4.2, 1.6), P(4.4, -4.4), P(3.0, -8.0)], girth=(1.1, 0.8), design="rib", section=2, step=1.8)
    lamp = K.grown(f"Lamp{k}", f"Mask{k}", [K.along(face, 0.02)[0]] + [P(*q) for q in loop(2.9, 1.4, 1.0, 1.0, 8)], girth=(0.9, 0.9), design="rib", section=2, step=0.8)
    nib = K.grown(f"Nib{k}", f"Mask{k}", [K.along(face, 0.52)[0], P(1.5, 9.4), P(0.3, 8.0)], girth=(0.8, 0.5), design="rib", section=2, step=0.9)
    turn = [(9.4 - 8.8 * (1 - 0.62 * u) * math.cos(4.6 * math.pi / 2 * u + 0.35), -4.4 - 8.8 * (1 - 0.62 * u) * math.sin(4.6 * math.pi / 2 * u + 0.35)) for u in (i / 18 for i in range(19))]
    core_line = [(9.4 - 4.6 * (1 - 0.46 * u) * math.cos(4.6 * math.pi / 2 * u + 0.35), -4.4 - 4.6 * (1 - 0.46 * u) * math.sin(4.6 * math.pi / 2 * u + 0.35)) for u in (i / 18 for i in range(19))]
    horn = K.grown(f"Horn{k}", f"Mask{k}", [K.along(face, 0.93)[0]] + [P(*q) for q in turn[1:]], girth=(1.6, 0.4), design="rib", section=2, step=1.8)
    bore = K.grown(f"Bore{k}", f"Mask{k}", [K.along(face, 0.82)[0]] + [P(*q) for q in core_line[1:]], girth=(1.0, 0.3), design="rib", section=2, step=1.6)
    lobe = K.grown(f"Lobe{k}", f"Mask{k}", [K.along(face, 0.70)[0], P(7.0, 4.4), P(10.4, 5.4), P(8.0, 3.0), K.along(face, 0.76)[0]], girth=(0.7, 0.5), design="rib", section=2, step=1.4)
    limbs += [face, lamp, nib, horn, bore, lobe]
    membranes.append(K.web(horn, bore, 2))
    fleece = [P(0.6, -9.0)]
    line = [(6.0, -13.6), (9.8, -17.0), (11.8, -22.0), (11.8, -27.6), (11.2, -33.0), (11.6, -38.4), (9.4, -43.4), (5.0, -46.2)]
    for j, (r, z) in enumerate(line):                                              # the fleece: one soft lump after another
        r0, z0 = line[j - 1] if j else (0.6, -9.6)
        fleece += [P(0.5 * (r + r0) + 1.6 * (1 if j else 0.6), 0.5 * (z + z0) + (1.2 if j < 3 else 0.0 if j < 6 else -1.2)), P(r - 0.5, z)]
    side = K.grown(f"Side{k}", "Core", fleece + [P(0.5, -LONG - 0.6)], girth=(1.1, 0.8), design="rib", section=2, step=1.9)
    limbs.append(side)
    for j, (r, z, s) in enumerate(((3.4, -16.0, 2.2), (6.6, -22.0, 2.4), (3.0, -25.4, 2.3), (7.0, -30.4, 2.3), (3.4, -34.0, 2.3), (6.8, -38.6, 2.1), (3.0, -42.0, 1.9))):          # curls
        limbs.append(K.grown(f"Curl{k}_{j}", "Core", [[0, 0, z]] + [P(r - s * (1 - 0.55 * u) * math.cos(5.2 * u), z + s * (1 - 0.55 * u) * math.sin(5.2 * u)) for u in (i / 7 for i in range(8))], girth=(0.6, 0.3), design="rib", section=2, step=1.7))
    fore = K.pawed(f"Fore{k}", side, (0.31, 0.38), [(16.6, -19.6), (20.0, -13.0), (21.0, -7.0)], a, widths=(1.7, 1.0, 1.5), claws=0, step=2.4, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.70, 0.78), [(15.6, -44.0), (19.0, -51.0), (19.6, -58.0)], a, widths=(1.9, 1.0, 1.5), claws=0, step=2.4, sway=HIND)
    limbs += fore + hind
    prisms += K.plates(horn, (0.26,), (0.6, 1.8, 3.6)) + K.plates(side, (0.24, 0.46, 0.62), (0.5, 1.8, 3.6)) + K.plates(fore[0], (0.20,), (0.5, 1.6, 3.4)) + K.plates(hind[0], (0.20,), (0.5, 1.6, 3.4))
    scut = K.grown(f"Tuft{k}", "Core", [P(0.4, -LONG + 0.4), P(2.4, -LONG - 3.0), P(1.8, -LONG - 7.0), P(0.3, -LONG - 9.0)], girth=(0.6, 0.4), design="rib", section=2, step=1.6)
    limbs.append(scut)
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}", f"Lobe{k}",):
        K.fill(outline, limbs, membranes, prisms)
membranes += [K.web("Side0", "Side1", 4, every=2.6), K.web("Mask0", "Mask1", 4, every=2.6)]
prisms.append(K.sting(tail, -LONG - 10.4, 5.0))
FORMS = {
    "Time": K.form(limbs, N, "the high path: ribbons off its fleece.", grow=[("stream", "Side{k}", 0.34, (0.8, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the run with the brow down: hooks behind the horns.", grow=[("blade", "Hind{k}", 0.40, (0.8, 0.0, -0.8), 10.0)], thorns=["Fore{k}"], bare=["Side{k}", "Hind{k}", "Mask{k}", "Bore{k}", "Tuft{k}"] + [f"Curl{{k}}_{j}" for j in range(7)]),
    "Mass": K.form(limbs, N, "the old one at the front of the line: braced and square.", grow=[("prop", "Side{k}", 0.54, (1.0, 0.0, -0.2), 8.0)]),
    "Space": K.form(limbs, N, "a shape on the ridge: threads trail from its coat.", grow=[("thread", "Side{k}", 0.80, (0.4, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Ram",
    "premise": "Two great horns that curl round beside a narrow face, over a fleece in soft lumps. It is for settling a question by running at it.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ovis canadensis (bighorn sheep)", "kept": ["horns in a full curl", "the narrow face", "the lumpy fleece", "neat hooves"],
              "changed": ["spread flat, so both sides are its top", "a sting under the tuft"], "vessel": "no hull is a ram"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {'top_speed': 32.0, 'mouth_reach': 28.0, 'attack': 'whip', 'turn_rate': 5.0, 'speed_ease': 1.8, 'feel': 'Sure and stubborn. It gathers itself, puts its brow down and goes straight.'},
}
