"""The Gulper: almost all mouth: two enormous jaws joined by loose black skin, tiny eyes right at the tip, and behind them a body that is only a whip with a small light at the end of it.

THE REAL ANIMAL (Eurypharynx pelecanoides): it opens like an umbrella and closes on whatever was there.
THE HYPERSEA'S: N = 2, seen from above with the mouth open: the two jaws bow out and meet again at the throat. The Eel is an even ribbon; this one is a purse on a string.

PRISMS: 3 on the jaw and 1 on the whip a side, + 1 sting = 9.
MOTION (science): slow long waves down the whip; the purse hardly moves until it does.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 66.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -22.0], [0, 0, -44.0], [0, 0, -LONG]], girth=(1.3, 0.9), design="core", step=2.8)

WAVE = {"dir": [1, 0, 0], "amp": 11.0, "waves": 1.1, "pow": 1.5}
S = 5.0
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 17.0], [0, 0, -LONG - 34.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=WAVE)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    jaw = rib(f"Gape{k}", "Core", [P(0.6, -30.0), P(5.0, -24.0), P(9.6, -14.0), P(13.4, -3.0), P(16.0, 7.0), P(17.0, 14.6), P(15.4, 17.0)], (2.0, 1.2), 2.0,
              barbs={"count": 12, "length": [1.1, 0.8], "angle": 85.0, "sides": 1, "dir": [round(-v, 6) for v in K.polar(1.0, a, 0.0)], "from": 0.34, "to": 0.97, "flutter": 0.0})
    skin = rib(f"Purse{k}", f"Gape{k}", [K.along(jaw, 0.04)[0], P(7.0, -28.0), P(13.0, -20.0), P(17.4, -9.0), P(19.2, 2.0), P(18.6, 11.0), K.along(jaw, 0.92)[0]], (1.3, 0.9), 2.4)
    lamp = rib(f"Lamp{k}", f"Gape{k}", [K.along(jaw, 0.90)[0]] + [P(*q) for q in loop(17.6, 12.4, 0.9, 1.0, 8)], (1.4, 1.4), 0.7)
    gullet = rib(f"Gullet{k}", "Core", [P(0.6, -11.0), P(4.0, -10.0), P(8.4, -6.0), P(11.8, 1.0), P(14.4, 9.0)], (1.0, 0.7), 2.0)
    limbs += [jaw, skin, lamp, gullet]
    for j, (s, r, z) in enumerate(((0.30, 11.4, -16.6), (0.50, 15.0, -6.0), (0.68, 17.2, 3.0))):          # pleats in the loose skin
        q = K.along(jaw, s)[0]
        limbs.append(rib(f"Pleat{k}_{j}", f"Gape{k}", [q, P(r, z), P(r + 1.9, z - 2.4)], (0.8, 0.6), 1.9))
    membranes += [K.web(jaw, skin, 3), K.web(jaw, gullet, 4)]
    side = rib(f"Side{k}", "Core", [P(0.6, -31.0), P(1.6, -40.0), P(1.3, -52.0), P(1.1, -66.0), P(0.8, -80.0), P(0.5, -92.0)], (1.1, 0.6), 2.8, sway=WAVE)
    fin = rib(f"Hem{k}", f"Side{k}", [K.along(side, 0.10)[0], P(3.0, -46.0), P(2.9, -56.0), P(2.2, -68.0), P(1.2, -80.0)], (0.7, 0.5), 2.8, sway=WAVE)
    limbs += [side, fin]
    membranes.append(K.web(side, fin, 3))
    prisms += K.plates(skin, (0.18, 0.34, 0.50), (0.5, 1.7, 3.8)) + K.plates(side, (0.30,), (0.5, 1.3, 3.0))
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 33.6, 5.0))
SKIN = ["Lamp{k}", "Hem{k}", "Gullet{k}"] + [f"Pleat{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "an umbrella, closing.", grow=[("stream", "Gape{k}", 0.4, (0.5, 0.0, -1.0), 26.0)]),
    "Charge": K.form(limbs, N, "it only needed to be right once.", grow=[("blade", "Side{k}", 0.25, (1.0, 0.0, -0.3), 6.0)], thorns=["Gape{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "room for one more.", grow=[("prop", "Side{k}", 0.25, (1.0, 0.0, -0.2), 6.0)]),
    "Space": K.form(limbs, N, "the dark, with a hinge.", grow=[("thread", "Gape{k}", 0.5, (1.0, 0.0, 0.3), 30.0)]),
}


SPEC = {
    "species": "Gulper",
    "premise": "A purse on a string, a mile down, held open. You are not in it yet. Look again.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 0.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pelican eel (Eurypharynx pelecanoides)", "kept": ["the enormous loose mouth", "tiny eyes at the very tip", "a whip for a body"],
              "changed": ["no up: two faces the same", "a sting where the small light was"], "vessel": "no hull is mostly mouth"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 1.4, "feel": "Drift, open, close. The rest of it finds out later."},
}


K.solid(SPEC, hoops=4, line=False)          # drawn flat, then given its thickness
