"""The Blaberus: two death's-head roaches, tail to tail.

THE REAL ANIMAL (Blaberus craniifer): a cockroach as long as your finger with a mask painted on its shoulders, a small black face with a high forehead, which some people see as a skull and some as Dracula. It is a clean, quiet, slow animal and eats fallen fruit in a forest in Cuba. It cannot climb glass and does not care for kitchens. It has been in more films than most actors, because one can be relied upon to walk where it is put.

THE HYPERSEA'S: N = 2. Two broad flat roaches seen from above, tails to the heart, facing out: a wide round shield with a solid mask painted on it, long wings folded one over the other with a line of veins, very long feelers swept back, and six spiny legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): walk where it is put.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -94.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

WALK = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.2, "pow": 1.4}
WAG = {"dir": [0, 1, 0], "amp": 8.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = K.domed(a, -8.0, 28.0, 13.0, droop=0.35, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, c + 10.0), P(12.0, c + 19.0), P(26.0, c + 25.0), P(44.0, c + 26.0), P(62.0, c + 23.0), P(66.0, c + 20.0), P(70.0, c + 24.0), P(82.0, c + 23.0), P(90.0, c + 14.0), P(95.0, c)], (2.8, 1.8), 5.0)          # one edge: long folded wings, and a round shield that hides the head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, c - 10.0), P(12.0, c - 19.0), P(26.0, c - 25.0), P(44.0, c - 26.0), P(62.0, c - 23.0), P(66.0, c - 20.0), P(70.0, c - 24.0), P(82.0, c - 23.0), P(90.0, c - 14.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(14.5, -7.5, c), V(31.9, -10.0, c), V(49.3, -6.0, c), P(58.0, c)], (1.6, 1.0), 9.0, normal=out))          # the belly line
    limbs.append(rib(f"Belt{k}", f"Fore{k}", [min((K.along(top, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 31.9)), V(31.9, -10.0, c), min((K.along(low, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 31.9))], (1.4, 1.4), 9.0, normal=out))          # and a hoop under it
    limbs.append(rib(f"Crest{k}", f"Fore{k}", K.across(P, ang, c, min((K.along(top, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - 66.0)), min((K.along(low, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - 66.0))), (1.8, 1.8), 6.0, normal=out))          # the back of the shield
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        near = lambda side, r: min((K.along(side, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - r))
        x = rib(f"Bar{k}_{i}", f"Crest{k}", [K.along(limbs[2 + 2 + (0 if i == 0 else 0)] if False else next(m for m in limbs if m["name"] == f"Crest{k}"), 0.5 - 0.10 * s)[0], P(72.0, c + s * 13.0), P(80.0, c + s * 13.0), P(87.0, c + s * 7.0)], (1.3, 1.3), 5.0, normal=out)          # half of the mask, solid
        y = rib(f"BarIn{k}_{i}", f"Crest{k}", [K.along(next(m for m in limbs if m["name"] == f"Crest{k}"), 0.5 - 0.04 * s)[0], P(72.0, c + s * 3.0), P(79.0, c + s * 5.0), P(87.0, c + s * 2.0)], (1.3, 1.3), 5.0, normal=out)
        limbs += [x, y]
        membranes.append(K.web(x, y, 3))
        limbs.append(rib(f"Plate{k}_{i}", f"{name}{k}", [near(side, 60.0), P(44.0, c + s * 14.0), P(20.0, c + s * 9.0)], (1.2, 1.0), 9.0, normal=out))          # a vein of the wing
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [near(side, 92.0), P(108.0, c + s * 14.0), P(116.0, c + s * 28.0), P(106.0, c + s * 40.0), P(84.0, c + s * 42.4)], (1.4, 0.6), 5.0, normal=out, sway=WAG))          # a very long feeler
    limbs.append(rib(f"Seam{k}", f"Crest{k}", [K.along(next(m for m in limbs if m["name"] == f"Crest{k}"), 0.36)[0], P(48.0, c + 1.0), P(14.0, c - 8.0)], (1.4, 1.2), 8.0, normal=out))          # one wing folded over the other
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        for q, (t, r0, z0, dr) in enumerate(((0.34, 34.0, 25.0, -9.0), (0.52, 54.0, 24.6, -5.0), (0.78, 84.0, 22.0, 4.0))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [K.along(side, t)[0], P(r0 + 0.7 * dr, c + s * (z0 + 9.0)), P(r0 + 1.6 * dr, c + s * (z0 + 14.0)), P(r0 + 3.0 * dr, c + s * min(42.4, z0 + 23.0))], (2.8, 1.0), 6.0, sway=WALK))          # a leg
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Keel{k}", "Belt{k}", "Crest{k}", "Seam{k}"] + [f"{w}{{k}}_{i}" for w in ("Bar", "BarIn", "Plate") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "does not care for kitchens.", grow=[("stream", "Mask{k}_0", 0.5, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "some see Dracula.", grow=[("blade", "Mask{k}_1", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "more films than most.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "walks where it is put.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Blaberus",
    "premise": "Two death's-head roaches, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Death's-head roaches (Blaberus craniifer)", "kept": ["two broad flat roaches from above, tails to the heart, facing out", "a wide round shield with a solid mask painted on it", "long folded wings, very long feelers swept back, six spiny legs"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Walk where it is put."},
}
