"""The Oarfish: a ribbon longer than a bus, with a crest of tall plumes and two long oars with paddles on the ends.

THE REAL ANIMAL (Regalecus glesne): the longest bony fish there is. It hangs upright in the dark and has been every sea serpent anyone ever saw.
THE HYPERSEA'S: N = 2, seen from the side, the fin that runs its whole length on both edges. The Eel is a rope; this is a ribbon with a crown.

PRISMS: 4 down the ribbon and 1 on each oar's paddle a side (10) + 1 sting = 11.
MOTION (science): the body barely moves. The long fin ripples from end to end, and that is enough.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 146.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -48.0], [0, 0, -97.0], [0, 0, -LONG]], girth=(1.3, 0.9), design="core", step=2.8)

RIPPLE = {"dir": [1, 0, 0], "amp": 3.2, "waves": 1.6, "pow": 0.8}
PLUME = {"dir": [0.6, 0, 1], "amp": 5.0, "waves": 0.4, "pow": 1.5}
OAR = {"dir": [1, 0, 0.2], "amp": 6.0, "waves": 0.4, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 4.0], [0, 0, -LONG - 9.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 8.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Cap{k}", None, [P(1.7, 6.4), P(5.0, 5.0), P(5.2, 11.0), P(4.2, 17.0), P(2.6, 19.6), P(0.3, 19.0)], (1.8, 1.4), 1.5)          # a short blunt face
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(face, 0.30)[0]] + [P(*q) for q in loop(2.6, 11.6, 1.8, 1.8, 10)][1:], (1.6, 1.6), 1.2)
    side = rib(f"Side{k}", None, [P(1.7, 6.4), P(4.4, 3.0), P(4.6, -8.0), P(4.4, -44.0), P(3.6, -84.0), P(2.4, -116.0), P(0.8, -137.0)], (1.5, 1.1), 2.6)
    limbs += [face, lamp, side]
    for j in range(5):          # the crown: tall plumes, each with a flag at the tip
        c = K.along(face, 0.28 + 0.12 * j)[0] if j < 3 else K.along(side, 0.02 + 0.03 * j)[0]
        long, turn = (30.0, 33.0, 31.0, 26.0, 20.0)[j], (0.10, -0.22, -0.52, -0.80, -1.04)[j]
        r, z = K.rz(c)
        z += S
        Q = lambda t, b=0.0, r=r, z=z, long=long, turn=turn: P(r + long * t * math.cos(turn), z + long * t * math.sin(turn) - 13.0 * t * t + b)
        host = f"Cap{k}" if j < 3 else f"Side{k}"
        limbs.append(rib(f"Plume{k}_{j}", host, [c, Q(0.35), Q(0.70), Q(1.0)], (1.2, 0.7), 2.2, sway=PLUME))
    fringe = [K.along(side, 0.13)[0]]
    for j in range(1, 15):          # the long fin, crimped all the way down
        c = K.along(side, 0.13 + 0.0555 * j)[0]
        r, z = K.rz(c)
        fringe.append(P(r + (3.0 if j % 2 else 1.8) * (1.0 - 0.5 * j / 15), z + S))
    fringe.append(K.along(side, 0.95)[0])
    hem = rib(f"Hem{k}", f"Side{k}", fringe, (0.9, 0.7), 2.6, sway=RIPPLE)
    limbs.append(hem)
    membranes.append({"name": f"Fringe{k}", "a": f"Side{k}", "b": f"Hem{k}", "across": 2})
    oar = rib(f"Oar{k}", f"Side{k}", [K.along(side, 0.10)[0], P(12.0, -22.0), P(17.0, -40.0), P(18.0, -60.0), P(15.0, -78.0)], (1.2, 0.8), 2.4, sway=OAR)          # one long ray a side
    limbs.append(oar)
    for j, u in enumerate((0.99,)):          # paddles on it
        c = K.along(oar, u)[0]
        r, z = K.rz(c)
        z += S
        limbs.append(rib(f"Paddle{k}_{j}", f"Oar{k}", [c, P(r + 3.6, z - 3.0), P(r + 2.6, z - 8.0), P(r - 0.6, z - 10.0), P(r - 3.4, z - 7.0), P(r - 3.0, z - 2.6), c], (1.4, 1.4), 1.8, sway=OAR))
    for j in range(5):          # dark dashes down the flank
        z = -16.0 - 20.0 * j
        limbs.append(rib(f"Dash{k}_{j}", "Core", [[0, 0, z - S], P(1.8, z - 1.0), P(3.0 - 0.3 * j, z - 5.0)], (1.4, 1.0), 2.0))
    prisms += K.plates(side, (0.24, 0.42, 0.60, 0.78), (0.5, 1.7, 4.0)) + K.plates(oar, (0.52,), (0.5, 1.6, 3.6))
membranes += [K.web("Side0", "Side1", 2), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 8.6, 5.0))
K.stout_all(["Oar#"], limbs, membranes, N, (1.6, 1.2), every=6.0)          # wide enough to see in the game
SKIN = ["Lamp{k}"] + [f"Dash{{k}}_{j}" for j in range(5)] + ["Paddle{k}_0"]
FORMS = {
    "Time": K.form(limbs, N, "a ribbon somebody let go of.", grow=[("stream", "Oar{k}", 0.8, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "the captain wrote down one hundred feet.", grow=[("blade", "Side{k}", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Oar{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a longer bus.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "still arriving.", grow=[("thread", "Plume{k}_1", 0.7, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Oarfish",
    "premise": "Every sea serpent in every log book, hanging quite still and hoping you will write it down wrong.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 28.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Giant oarfish (Regalecus glesne)", "kept": ["a very long flat ribbon of a body", "a crown of tall plumes", "one fin down the whole length", "two long oars with paddles"],
              "changed": ["no up: two faces the same", "a sting it does not have in life"], "vessel": "no hull is a ribbon"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 19.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 2.4, "speed_ease": 1.4, "feel": "Do not swim. Ripple. The far end will find out in a moment."},
}
