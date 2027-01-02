"""The Quetzal: a small round bird with a bristling crest and short round wings, and behind it two green plumes four times as long as it is.

THE REAL ANIMAL (Pharomachrus mocinno): the plumes ripple behind it like two ribbons in water. It backs out of its nest hole so as not to break them.
THE HYPERSEA'S: N = 2, seen from above. The Nightjar's flags are on bare shafts; these are plume from end to end.

PRISMS: 1 on the wing, 2 on the plume and 1 on the flank a side, + 1 sting = 9.
MOTION (science): it rises and dips, and the wave runs down both plumes long after.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 24.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -16.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

WING = {"dir": [0.3, 1, 0], "amp": 7.0, "waves": 0.2, "pow": 1.2}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
TRAIL = {"dir": [0.8, 1, 0], "amp": 7.0, "waves": 1.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 32.0], [0, 0, -LONG - 65.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 4.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(2.2, 2.0), P(4.6, 3.6), P(5.0, 6.8), P(3.4, 9.8), P(1.3, 11.0), P(1.0, 13.0), P(0.2, 14.8)], (1.6, 1.0), 1.4)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.30)[0]] + [P(*q) for q in loop(3.4, 6.4, 1.1, 1.2, 8)], (1.5, 1.4), 0.9)
    side = rib(f"Side{k}", None, [P(2.2, 2.0), P(6.4, -1.6), P(8.0, -7.0), P(7.6, -14.0), P(5.4, -20.0), P(3.4, -25.0), P(0.4, -27.0)], (1.7, 1.2), 1.8)
    limbs += [cap, lamp, side]
    for j in range(5):          # the crest
        q = K.rz(K.along(cap, 0.24 + 0.09 * j)[0])
        limbs.append(rib(f"Crest{k}_{j}", f"Cap{k}", [K.along(cap, 0.24 + 0.09 * j)[0], P(q[0] + 2.6 - 0.3 * j, q[1] + S - 0.6 + 0.3 * j)], (0.8, 0.4), 1.4, sway=STILL))
    lead = rib(f"Fore{k}", f"Side{k}", [K.along(side, 0.10)[0], P(12.0, 2.4), P(19.0, 1.0), P(25.0, -5.0)], (2.0, 1.1), 2.2, sway=WING)
    limbs.append(lead)
    tips = ((11.4, -15.4), (15.6, -18.0), (20.4, -18.0), (25.0, -15.4), (28.4, -10.6))
    for j, (r, z) in enumerate(tips):          # five broad feathers in a round wing
        sh = 0.24 + 0.74 * j / 4
        q = K.rz(K.along(lead, sh)[0])
        q = (q[0], q[1] + S)
        d = math.hypot(r - q[0], z - q[1])
        w = 1.9
        m = lambda f, h, q=q, r=r, z=z, d=d: P(q[0] + (r - q[0]) * f - (z - q[1]) / d * h, q[1] + (z - q[1]) * f + (r - q[0]) / d * h)
        limbs.append(rib(f"Quill{k}_{j}", f"Fore{k}", [K.along(lead, sh)[0], m(0.45, w), m(0.86, w), m(1.0, 0.0), m(0.86, -w), m(0.45, -w), K.along(lead, max(0.0, sh - 0.05))[0]], (1.0, 0.7), 2.6, sway=dict(WING, amp=1.8)))
    keel = rib(f"Plume{k}", f"Side{k}", [K.along(side, 0.78)[0], P(8.6, -32.0), P(13.4, -42.0), P(12.0, -54.0), P(8.4, -65.0), P(9.4, -76.0), P(14.0, -86.0)], (1.4, 0.8), 2.4, sway=TRAIL)          # the long plume: a shaft with a scalloped edge each side
    limbs.append(keel)
    for m in (-1, 1):
        pts = [K.along(keel, 0.14)[0]]
        for j in range(1, 18):
            s = 0.14 + 0.85 * j / 17.0
            p, q = K.rz(K.along(keel, s - 0.08)[0]), K.rz(K.along(keel, min(1.0, s + 0.08))[0])
            l = math.hypot(q[0] - p[0], q[1] - p[1])
            h = m * ((4.6 if j % 2 else 2.2) * min(1.0, 3.2 * (1.02 - s), 0.15 + 4.5 * (s - 0.14)))
            pts.append(P((p[0] + q[0]) / 2 - (q[1] - p[1]) / l * h, (p[1] + q[1]) / 2 + (q[0] - p[0]) / l * h + S))
        limbs.append(rib(f"Fringe{k}_{(m + 1) // 2}", f"Plume{k}", pts + [K.along(keel, 1.0)[0]], (0.8, 0.6), 2.0, sway=STILL))
    fan = rib(f"Fan{k}", f"Side{k}", [K.along(side, 0.86)[0], P(4.4, -30.0), P(4.6, -36.0), P(2.6, -39.0), P(1.4, -35.0)], (1.2, 0.8), 2.0)
    limbs.append(fan)
    for j in range(3):          # the soft breast
        z = -8.0 - 5.0 * j
        limbs.append(rib(f"Hoop{k}_{j}", "Core", [P(0.2, z), P(3.6, z - 1.4), P((7.8, 7.2, 5.4)[j], z - 0.2)], (0.9, 0.8), 1.8))
    prisms += K.plates(lead, (0.86,), (0.5, 1.6, 3.6)) + K.plates(keel, (0.42, 0.74), (0.5, 1.6, 3.6)) + K.plates(side, (0.44,), (0.5, 1.6, 3.2))
membranes += [K.web("Side0", "Side1", 2), K.web("Cap0", "Cap1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Quill{k}_0", f"Quill{k}_1", f"Quill{k}_2", f"Quill{k}_3",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 64.6, 5.0))
K.stout_all(["Plume#"], limbs, membranes, N, (2.4, 2.0), every=6.0)          # wide enough to see in the game
SKIN = ["Lamp{k}", "Fan{k}"] + [f"Hoop{{k}}_{j}" for j in range(3)] + [f"Crest{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "the bird went by. The rest is still going by.", grow=[("stream", "Plume{k}", 0.9, (0.5, 0.0, -1.0), 26.0)]),
    "Charge": K.form(limbs, N, "mind the plumes. Mind them.", grow=[("blade", "Side{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a round green bird, nearly all of it breast.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "two ribbons, and a bird somewhere.", grow=[("thread", "Plume{k}", 0.6, (1.0, 0.0, 0.3), 32.0)]),
}


SPEC = {
    "species": "Quetzal",
    "premise": "It leaves its house backwards, so as not to crease anything. It is right to.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 11.4,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Resplendent quetzal (Pharomachrus mocinno)", "kept": ["two rippling plumes", "a crest", "short round wings"],
              "changed": ["no up: two faces the same", "a sting between the plumes"], "vessel": "no hull has a train"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 4.4, "speed_ease": 1.4, "feel": "Rise and dip. What you do now, the plumes do a second later."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
