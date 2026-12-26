"""The Wobbegong: a wide flat shark with no edge to its face, only a fringe of leafy tassels, two pairs of broad round fins lying out flat, a coat of rings and saddles, and a long thick tail.

THE REAL ANIMAL (Orectolobus maculatus): a rug with a mouth. It lies still until something mistakes the fringe for weed.
THE HYPERSEA'S: N = 2, seen from above. The Sawfish and the Hammerhead wear their marks in front; this one hides behind its own.

PRISMS: 3 on the flank and 1 on the fin a side, + 1 sting = 9.
MOTION (science): slow wide waves from the middle back; the tassels drift.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 60.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -40.0], [0, 0, -LONG]], girth=(1.9, 0.9), design="core", step=2.8)

WAVE = {"dir": [0, 1, 0], "amp": 6.0, "waves": 0.8, "pow": 1.8}
DRIFT = {"dir": [0, 0, 1], "amp": 1.2, "waves": 0.6, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 17.0], [0, 0, -LONG - 34.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=WAVE)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    cap = rib(f"Cap{k}", None, [P(0.4, -1.8), P(0.4, 9.0), P(5.6, 8.4), P(10.4, 5.6), P(13.6, 0.4), P(14.6, -6.0), P(12.6, -13.0)], (1.5, 1.2), 1.9)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.62)[0]] + [P(*q) for q in loop(7.0, -1.4, 0.8, 1.0, 7)], (1.2, 1.2), 0.9)
    limbs += [cap, lamp]
    for j, (s, long, turn) in enumerate(((0.38, 4.6, 0.3), (0.45, 6.4, 0.45), (0.54, 7.2, 0.8), (0.63, 7.4, 1.1), (0.72, 7.0, 1.4), (0.81, 6.0, 1.7), (0.90, 4.8, 1.95))):      # the fringe: each tassel forks like a leaf
        b = K.rz(K.along(cap, s)[0])
        u, w = math.sin(turn), math.cos(turn)
        m = lambda f, h: P(b[0] + u * long * f + w * h, b[1] + w * long * f - u * h)
        limbs.append(rib(f"Tassel{k}_{j}", f"Cap{k}", [K.along(cap, s)[0], m(0.45, 1.0), m(1.0, 1.9), m(0.72, 0.0), m(1.0, -1.7), m(0.42, -0.9), K.along(cap, s - 0.02)[0]], (0.8, 0.6), 1.9, sway=dict(DRIFT, phase=0.9 * j)))
    side = rib(f"Side{k}", f"Cap{k}", [P(12.6, -13.0), P(11.0, -20.0), P(9.4, -30.0), P(7.6, -42.0), P(5.4, -56.0), P(3.6, -70.0), P(1.6, -86.0)], (1.5, 0.7), 2.8, sway=WAVE)
    limbs.append(side)
    for j, (s0, s1, r1, z1, r2, z2, g) in enumerate(((0.02, 0.17, 22.0, -15.0, 21.0, -26.0, FORE), (0.32, 0.46, 16.6, -40.0, 15.4, -50.0, HIND))):
        fin = rib(f"Fin{k}_{j}", f"Side{k}", [K.along(side, s0)[0], P((r1 + 12.0 - 3 * j) / 2, z1 + 0.6), P(r1, z1), P(r1 + 2.0, (z1 + z2) / 2), P(r2, z2), P((r2 + 9.0 - 2 * j) / 2, z2 + 1.0), K.along(side, s1)[0]], (1.5, 1.0), 2.2, sway=g)
        ray = rib(f"Ray{k}_{j}", f"Side{k}", [K.along(side, (s0 + s1) / 2)[0], P(r1 - 1.0, (z1 + z2) / 2)], (0.7, 0.5), 2.6, sway=g)
        limbs += [fin, ray]
        membranes.append(K.web(fin, ray, 2))
        if j == 0:
            prisms += K.plates(ray, (0.45,), (0.5, 1.7, 3.6))
    sail = rib(f"Sail{k}", f"Side{k}", [K.along(side, 0.62)[0], P(8.0, -63.0), P(10.0, -71.0), P(6.4, -83.0), P(3.6, -93.0), P(0.3, -92.0)], (1.1, 0.7), 2.4, sway=WAVE)
    keel = rib(f"Keel{k}", f"Side{k}", [K.along(side, 0.62)[0], P(4.4, -68.0), P(2.6, -80.0), P(0.3, -91.0)], (0.8, 0.5), 2.8, sway=WAVE)
    limbs += [sail, keel]
    membranes.append(K.web(sail, keel, 2))
    for j, (z, r, h) in enumerate(((-17.0, 6.0, 2.6), (-27.0, 4.8, 2.6), (-38.0, 4.0, 2.4), (-49.0, 3.0, 2.2))):          # the coat: a ring each side of the spine
        limbs.append(rib(f"Ring{k}_{j}", "Core", [P(0.4, z)] + [P(*q) for q in loop(r, z, 0.52 * r + 0.3, h, 9)], (1.5, 1.5), 1.7, sway=WAVE if j > 1 else None))
    prisms += K.plates(side, (0.20, 0.36, 0.54), (0.5, 1.7, 3.8))
membranes += [K.web("Side0", "Side1", 4), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 33.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Ring{{k}}_{j}" for j in range(4)] + ["Ray{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "the rug has left.", grow=[("stream", "Fin{k}_0", 0.45, (0.5, 0.0, -1.0), 26.0)]),
    "Charge": K.form(limbs, N, "the weed bit back.", grow=[("blade", "Side{k}", 0.3, (1.0, 0.0, -0.3), 7.0)], thorns=["Fin{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "nobody here but us rocks.", grow=[("prop", "Side{k}", 0.3, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a long still wait, with tassels.", grow=[("thread", "Fin{k}_1", 0.45, (1.0, 0.0, 0.3), 30.0)]),
}


SPEC = {
    "species": "Wobbegong",
    "premise": "A wide flat shark with a fringe of leafy tassels where its face should stop. You were about to say there was nothing there.",
    "role": "predator",
    "symmetry": N,
    "lead": 15.0,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Spotted wobbegong (Orectolobus maculatus)", "kept": ["the fringe of tassels", "the broad flat face", "round fins in two pairs", "rings down the back"],
              "changed": ["no up: two faces the same", "a sting past the tail"], "vessel": "no hull has a fringe"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 3.8, "speed_ease": 1.4, "feel": "It would rather not. When it does, it is all at once."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
