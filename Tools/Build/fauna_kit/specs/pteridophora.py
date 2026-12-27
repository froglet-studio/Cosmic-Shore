"""The Pteridophora: the King of Saxony bird of paradise, a small round bird with two streamers on its brow, each twice as long as the bird and hung with little enamel flags.

THE REAL ANIMAL (Pteridophora alberti): when the first skins reached Europe they were taken for a fake. It can swing each streamer by itself, right round to the front.
THE HYPERSEA'S: N = 2, seen from above. The Nightjar trails its flags from its wings and the Quetzal from its tail; this one wears them on its head.

PRISMS: 2 along the wing, 2 along the streamer a side, + 1 sting = 9.
MOTION (science): quick wings, and the streamers lag a whole beat behind.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 30.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

BEAT = {"dir": [0.2, 1, 0], "amp": 7.0, "waves": 0.2, "pow": 1.4}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
TRAIL = {"dir": [1, 0.3, 0], "amp": 5.0, "waves": 0.6, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 38.0], [0, 0, -LONG - 84.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 5.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(1.8, 4.0), P(5.0, 2.0), P(5.2, 5.6), P(2.8, 8.6), P(1.2, 10.6), P(0.2, 14.0)], (1.7, 1.4), 1.5)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.44)[0]] + [P(*q) for q in loop(4.0, 5.8, 1.1, 1.2, 7)], (1.4, 1.4), 1.0)
    side = rib(f"Side{k}", None, [P(1.8, 4.0), P(5.0, 1.0), P(8.0, -5.0), P(8.4, -12.0), P(5.6, -19.0), P(2.6, -23.0)], (1.8, 1.4), 1.8)
    limbs += [cap, lamp, side]
    lead = rib(f"Sail{k}", f"Side{k}", [K.along(side, 0.26)[0], P(13.0, 0.0), P(19.0, 0.6), P(25.0, -4.0), P(28.0, -10.0)], (1.7, 1.0), 1.9, sway=BEAT)
    limbs.append(lead)
    for j in range(7):          # short round wings, feather by feather
        p = K.along(lead, 0.26 + 0.12 * j)[0]
        r = 11.0 + 3.0 * j
        L = (13.0, 15.0, 16.0, 16.0, 15.0, 13.0, 10.0)[j]
        limbs.append(rib(f"Plume{k}_{j}", f"Sail{k}", [p, P(r + 0.4 * j, p[2] + S - L * 0.55), P(r + 0.9 * j, p[2] + S - L)], (1.0, 1.5), 1.9, sway=dict(BEAT, amp=1.8)))
    for j in range(3):          # a short square tail
        limbs.append(rib(f"Quill{k}_{j}", f"Side{k}", [K.along(side, 0.99 - 0.03 * j)[0], P(1.8 + 1.8 * j, -29.0), P(2.2 + 2.4 * j, -36.0 + 0.8 * j)], (1.3, 1.6), 1.9, sway=STILL))
    wire = rib(f"Streamer{k}", f"Cap{k}", [K.along(cap, 0.36)[0], P(12.0, 11.0), P(24.0, 12.0), P(35.0, 4.0), P(40.0, -12.0), P(39.0, -32.0), P(34.0, -52.0), P(28.0, -70.0), P(24.0, -86.0)], (1.2, 0.7), 2.4, sway=TRAIL)          # out from the brow, over the wing and away behind
    limbs.append(wire)
    for j in range(16):          # the flags, all on the outer side
        s = 0.20 + 0.049 * j
        p, back, q = K.along(wire, s)[0], K.along(wire, s - 0.05)[0], K.along(wire, min(1.0, s + 0.05))[0]
        d = [q[c] - back[c] for c in range(3)]
        n = math.sqrt(sum(c * c for c in d)) or 1
        d = [c / n for c in d]
        u = [math.cos(a), math.sin(a)]
        run = d[0] * u[0] + d[1] * u[1]
        cross = [-d[2] * u[0], -d[2] * u[1], run]          # square to the wire, in the plane the bird lies in
        far = P(10.0, -30.0)
        if sum(cross[c] * (p[c] - far[c]) for c in range(3)) < 0:
            cross = [-c for c in cross]
        w = 5.4 - 0.06 * j
        limbs.append(rib(f"Flag{k}_{j}", f"Streamer{k}", [p, [p[c] + cross[c] * w + d[c] * 0.6 for c in range(3)], [p[c] + cross[c] * w * 0.9 + d[c] * 4.2 for c in range(3)], [p[c] + d[c] * 3.4 for c in range(3)]], (0.8, 0.8), 1.6, sway=STILL))
    prisms += K.plates(lead, (0.46, 0.72), (0.5, 1.6, 3.6)) + K.plates(wire, (0.58, 0.78), (0.5, 1.5, 3.8))
membranes += [K.web("Side0", "Side1", 2), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 83.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Flag{{k}}_{j}" for j in range(16)]

K.stout_all(["Streamer#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the bird has landed. The streamers have not.", grow=[("stream", "Sail{k}", 0.8, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "a small bird with two long whips.", grow=[("blade", "Side{k}", 0.4, (1.0, 0.0, -0.3), 4.0)], thorns=["Sail{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "round, and pleased about it.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "two flags' worth of eyebrow.", grow=[("thread", "Streamer{k}", 0.6, (1.0, 0.0, 0.3), 16.0)]),
}


SPEC = {
    "species": "Pteridophora",
    "premise": "Those are its eyebrows. It knows.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 1.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "King of Saxony bird of paradise (Pteridophora alberti)", "kept": ["two brow streamers longer than the bird", "flags down one side of each", "a small round body"],
              "changed": ["no up: two faces the same", "a sting between the streamers"], "vessel": "no hull wears its flags on its brow"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 12.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Short quick beats. Turn hard and the streamers draw the curve."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
