"""The Olm: a pale blind salamander of the caves. A spade for a snout, two red gill tufts, a long, long body, tiny limbs.

THE REAL ANIMAL (Proteus anguinus): an eel's body on four matchstick limbs, a flat shovel snout with no eyes, a feathery tuft of
gills at each side of the neck, a low fin round the tail. It lives a hundred years in the dark and hardly moves.
THE HYPERSEA'S: N = 2. Its body is a ribbon in the plane it swims in, so from above the whole animal is there. The Axolotl is short,
broad and all gills; this one is all LENGTH, with small gills and smaller limbs.

PRISMS: 5 down each flank (10) + 2 on each gill tuft (4) + 2 on the fin + 1 sting = 17.
MOTION (science): one slow wave from neck to tail, growing as it goes.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 2
WAVE = {"dir": [0, 1, 0], "amp": 8.0, "waves": 1.15, "pow": 1.1}

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -25.0], [0, 0, -50.0], [0, 0, -75.0], [0, 0, -98.0]], girth=(1.6, 0.4), design="core", step=4.0, sway=WAVE)
tail = K.grown("Tail", "Core", [[0, 0, -98.0], [0, 0, -102.0], [0, 0, -106.0]], girth=(0.3, 0.1), design="whip", sway=dict(WAVE, amp=1.0, phase=1.15 * 2 * math.pi, waves=0.1))
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    L = lambda r, z, a=a: K.lifted(r, a, z, 9.0 * (max(0.0, r - 4.0) / 10.0) ** 1.4)          # the tiny limbs reach one way,
    G = lambda r, z, a=a: K.lifted(r, a, z, -8.0 * (r / 16.0) ** 1.5)                          # the gills the other
    flank = K.grown(f"Flank{k}", "Core", [P(0.6, -4.0), P(2.6, -8.0), P(3.6, -22.0), P(3.6, -38.0), P(3.0, -52.0), P(2.0, -62.0)], girth=(0.5, 0.25), design="spar", strands=2, step=3.6, sway=dict(WAVE, amp=5.0, waves=0.75))
    fin = K.grown(f"Fin{k}", "Core", [P(0.6, -60.0), P(3.8, -68.0), P(5.2, -79.0), P(4.0, -92.0), P(0.8, -102.0)], girth=(0.35, 0.15), design="frond", step=3.6, sway={"dir": [0, 1, 0], "amp": 6.0, "waves": 0.6, "phase": 4.4})
    snout = K.grown(f"Snout{k}", None, [P(0.8, -2.2), P(4.6, -4.6), P(7.6, -1.6), P(7.0, 3.4), P(4.4, 8.0), P(0.2, 10.0)], girth=(0.55, 0.3), design="rib", step=2.0)
    spine = K.keel(k, a, "Core", [(0.6, -4.0), (2.6, -8.0), (3.6, -22.0), (3.6, -38.0), (3.0, -52.0), (2.0, -62.0)], 0.85, sway=dict(WAVE, amp=5.0, waves=0.75))
    limbs += [flank, spine, fin, snout]
    for j, (r, z, lean) in enumerate(((15.0, -4.0, 4.0), (18.0, -11.0, 2.5), (15.5, -18.0, 0.5))):
        plume = K.grown(f"Gill{k}{j}", "Core", [G(0.8, -4.0 - 1.5 * j), G(r * 0.45, -4.0 - 2.0 * j + lean * 0.4), G(r * 0.8, z + lean * 0.5), G(r, z)], girth=(0.45, 0.15), design="rachis", section=2, step=3.0,
                        sway={"dir": [0, 0, 1], "amp": 1.8, "waves": 0.4, "phase": 0.6 * j}, barbs={"count": 11, "length": [2.6, 4.2], "angle": 50.0, "sides": 2, "dir": [1, 0, 0] if j == 1 else [0, 0, 1], "flutter": 0.5})
        limbs.append(plume)
        if j > 0:
            prisms += K.plates(plume, (0.66,), (0.5, 1.3, 3.0))
    for j, (z, foot) in enumerate(((-30.0, (14.0, -34.0)), (-57.0, (13.0, -62.0)))):
        stub = K.grown(f"Stub{k}{j}", f"Flank{k}", [K.along(flank, 0.44 if j == 0 else 0.90)[0], L(8.0, z + 1.5), L(11.0, z - 1.0), L(*foot)], girth=(0.5, 0.2), design="spar", sway={"dir": [0, 0, 1], "amp": 1.6, "waves": 0.3, "phase": math.pi * (j + k)},
                       barbs={"count": 3, "length": [2.2, 2.2], "angle": 35.0, "sides": 2, "dir": [0, 0, 1], "from": 0.9, "to": 1.0, "flutter": 0.0})
        limbs.append(stub)
    prisms += K.plates(flank, (0.28, 0.44, 0.6, 0.75, 0.92), (0.5, 1.6, 4.4)) + K.plates(fin, (0.52,), (0.5, 1.6, 4.2))
membranes += [K.web("Keel0", "Flank0", 3), K.web("Flank0", "Keel1", 3), K.web("Keel1", "Flank1", 3), K.web("Flank1", "Keel0", 3), K.web("Fin0", "Fin1", 6), K.web("Snout0", "Snout1", 6)]
prisms.append(K.sting(tail, -105.6, 5.0))

K.stout_all(["Stub#", "Gill#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the drift: ribbons stream from its hind feet.",
                  grow=[("stream", "Stub{k}1", 0.9, (0.9, -0.5, 0.7), 38.0)]),
    "Charge": K.form(limbs, N, "the salamander of the fire: a long horn at each gill.",
                    grow=[("blade", "Gill{k}1", 0.85, (1.0, -0.3, -0.8), 32.0, -6.0)], thorns=["Flank{k}"]),
    "Mass": K.form(limbs, N, "a hundred years old: a broad braced frill.",
                  grow=[("prop", "Stub{k}0", 0.6, (1.0, 0.1, 0.3), 28.0), ("prop", "Stub{k}1", 0.6, (1.0, -0.1, 0.3), 28.0)], struts=[("Gill{k}0", 0.75, "Gill{k}1", 0.75), ("Gill{k}1", 0.75, "Gill{k}2", 0.75)]),
    "Space": K.form(limbs, N, "the dark water: threads hang out from its sides.",
                   grow=[("thread", "Stub{k}0", 0.92, (1.0, 0.1, 1.0), 42.0), ("thread", "Stub{k}1", 0.92, (0.6, -0.1, -1.0), 40.0)]),
}


SPEC = {
    "species": "Olm",
    "premise": "A pale blind thing from the oldest water: a spade of a snout, a feather of gills at each side, and a body that goes on "
               "and on. It is for patience.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 10.2,
    "sway_hz": 0.32,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Proteus anguinus (the olm)", "kept": ["the flat eyeless snout", "a gill tuft at each side", "a very long body on tiny limbs", "a low fin round the tail"],
              "changed": ["two identical faces", "a sting on its tail"], "vessel": "no hull is this"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.2, "feel": "Slow, long and sure. Turn, and wait for the rest of you to follow."},
}
