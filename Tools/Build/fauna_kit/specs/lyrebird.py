"""The Lyrebird: a small plain bird with short round wings, dragging a tail three times as long as itself: two broad feathers that bend out and curl in like the arms of a lyre, and a fan of fine threads between them.

THE REAL ANIMAL (Menura novaehollandiae): he throws the whole tail forward over his head and sings everyone else's songs.
THE HYPERSEA'S: N = 2, seen from above. The Peafowl's train is a fan of eyes; this one is two curls.

PRISMS: 2 on the wing and 2 on the great feather a side, + 1 sting = 9.
MOTION (science): short quick wing beats and a long slow tail that arrives late.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 28.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -9.0], [0, 0, -18.0], [0, 0, -LONG]], girth=(1.5, 0.9), design="core", step=2.8)
FLAP = {"dir": [1, 0, 0], "amp": 6.0, "waves": 0.25, "pow": 1.3}

TRAIN = {"dir": [1, 0, 0], "amp": 3.6, "waves": 0.5, "pow": 1.8}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 30.0], [0, 0, -LONG - 62.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 4.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.14 * r)
    cap = rib(f"Cap{k}", None, [P(1.8, 2.0), P(3.3, 4.6), P(3.4, 7.4), P(2.2, 9.6), P(1.3, 11.4), P(0.9, 14.0), P(0.1, 16.6)], (1.5, 0.8), 1.3)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.36)[0]] + [P(*q) for q in loop(1.9, 6.8, 0.6, 0.7, 7)], (1.2, 1.2), 0.7)
    side = rib(f"Side{k}", None, [P(1.8, 2.0), P(3.6, -1.6), P(6.6, -5.4), P(7.4, -11.0), P(5.8, -18.0), P(3.0, -24.0)], (1.4, 1.1), 1.9)
    limbs += [cap, lamp, side]
    lead = rib(f"Spar{k}", f"Side{k}", [K.along(side, 0.22)[0], U(10.0, -0.6), U(16.0, 0.6), U(21.4, -3.6), U(23.6, -10.0)], (1.6, 0.7), 2.0, sway=FLAP)
    pts = [K.along(side, 0.62)[0]]
    for r, z in ((10.6, -15.6), (14.6, -16.0), (18.4, -15.0), (21.6, -13.0)):
        pts += [U(r - 1.8, z + 2.0), U(r, z)]
    hem = rib(f"Hem{k}", f"Side{k}", pts + [U(23.4, -10.6)], (0.9, 0.6), 1.9, sway=FLAP)
    limbs += [lead, hem]
    membranes.append(K.web(lead, hem, 4))
    OUTER = [(1.4, -23.0), (3.6, -32.0), (8.6, -44.0), (15.4, -56.0), (19.0, -68.0), (16.6, -79.0), (10.6, -84.0), (6.6, -80.4), (8.0, -76.6)]
    INNER = [(1.4, -23.0), (2.2, -34.0), (5.4, -46.0), (11.4, -58.0), (14.6, -68.0), (13.0, -75.6), (10.4, -78.6), (8.0, -76.6)]
    lyre = rib(f"Lyre{k}", f"Side{k}", [K.along(side, 1.0)[0]] + [P(*q) for q in OUTER], (1.6, 1.1), 2.6, sway=TRAIN)
    vane = rib(f"Vane{k}", f"Side{k}", [K.along(side, 1.0)[0]] + [P(*q) for q in INNER], (0.9, 0.8), 2.6, sway=TRAIN)
    limbs += [lyre, vane]
    membranes.append(K.web(lyre, vane, 5))
    for j, (r, z) in enumerate(((1.2, -90.0), (3.2, -88.0), (5.4, -84.0), (6.6, -77.0), (7.8, -69.0))):          # the threads between
        limbs.append(rib(f"Thread{k}_{j}", f"Side{k}", [K.along(side, 1.0)[0], P(0.6 + 0.35 * j, -36.0), P(0.62 * r + 0.9, -56.0), P(0.85 * r - 0.5, 0.45 * z - 32.0), P(r, z)], (0.5, 0.4), 4.4, sway=TRAIN))
    foot = rib(f"Perch{k}", f"Side{k}", [K.along(side, 0.72)[0], P(8.4, -20.0), P(9.8, -25.6), P(8.4, -28.6)], (1.1, 0.6), 1.7)
    limbs.append(foot)
    prisms += K.plates(lead, (0.34, 0.70), (0.5, 1.5, 3.4)) + K.plates(lyre, (0.44, 0.60), (0.5, 1.6, 3.6))
membranes += [K.web("Side0", "Side1", 3)]
prisms.append(K.sting(tail, -LONG - 61.6, 5.0))
SKIN = ["Lamp{k}", "Perch{k}"] + [f"Thread{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "the song of something leaving in a hurry.", grow=[("stream", "Spar{k}", 0.97, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "the noise a trap makes, perfectly.", grow=[("blade", "Side{k}", 0.45, (1.0, 0.0, -0.3), 5.0)], thorns=["Spar{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a lyre somebody has left on the ground.", grow=[("prop", "Side{k}", 0.45, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "every song it ever heard, all at once.", grow=[("thread", "Lyre{k}", 0.62, (1.0, 0.0, 0.3), 26.0)]),
}


SPEC = {
    "species": "Lyrebird",
    "premise": "A small plain bird dragging a tail like a lyre: two great curls with a fan of threads between. It can do everyone's voice. Yours is next.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 13.0,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Superb lyrebird (Menura novaehollandiae)", "kept": ["the two curled feathers of the lyre", "the threads between them", "short round wings"],
              "changed": ["no up: two faces the same", "a sting between the curls"], "vessel": "no hull has a tail like this"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 25.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 4.2, "speed_ease": 1.4, "feel": "Quick short beats and a tail that gets there afterwards. Turn, and wait for the rest of you."},
}
