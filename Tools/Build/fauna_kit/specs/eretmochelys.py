"""The Eretmochelys: two hawksbill turtles, tail to tail.

THE REAL ANIMAL (Eretmochelys imbricata): everything that was ever called tortoiseshell was this turtle's back. The plates overlap like slates on a roof, which no other sea turtle's do, amber and brown, and people wanted them for combs. It has a beak for getting sponges out of cracks, and the sponges are made of glass and poison, and it eats them all day. Under a blue light it glows green. Nobody noticed until 2015, because nobody had looked.

THE HYPERSEA'S: N = 2. Two turtles seen from above, tails to the heart, facing out: a heart-shaped shell with its plates drawn solid in three rows and overlapping, a saw edge at the tail, two very long front flippers swept back, two short hind ones, a narrow head and a hooked beak.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): fly slowly over the reef. Stop for glass.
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
    P = K.domed(a, -8.0, 26.0, 14.0, droop=0.35, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, c + 3.0), P(12.0, c + 11.0), P(24.0, c + 20.0), P(38.0, c + 25.0), P(50.0, c + 24.0), P(60.0, c + 18.0), P(65.0, c + 9.0), P(74.0, c + 7.0), P(84.0, c + 8.6), P(91.0, c + 6.4), P(98.0, c + 2.6), P(102.0, c)], (2.8, 1.8), 5.0)          # one edge: a heart of a shell, a neck, a narrow head, a hooked beak
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, c - 3.0), P(12.0, c - 11.0), P(24.0, c - 20.0), P(38.0, c - 25.0), P(50.0, c - 24.0), P(60.0, c - 18.0), P(65.0, c - 9.0), P(74.0, c - 7.0), P(84.0, c - 8.6), P(91.0, c - 6.4), P(98.0, c - 2.6), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(15.5, -6.0, c), V(34.1, -8.0, c), V(52.7, -4.8, c), P(62.0, c)], (1.6, 1.0), 9.0, normal=out))          # the belly line
    limbs.append(rib(f"Belt{k}", f"Fore{k}", [min((K.along(top, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 34.1)), V(34.1, -8.0, c), min((K.along(low, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 34.1))], (1.4, 1.4), 9.0, normal=out))          # and a hoop under it
    for q, (r0, r1, w) in enumerate(((12.0, 23.0, 5.6), (25.0, 38.0, 8.0), (40.0, 53.0, 8.0))):          # the middle row of plates, solid
        x = rib(f"Bar{k}_{q}", f"Fore{k}" if q == 0 else f"Bar{k}_{q - 1}", [K.along(top, 0.03)[0] if q == 0 else K.along(limbs[-2], 0.98)[0], P(r0, c + w * 0.5), P((r0 + r1) / 2, c + w), P(r1, c + w * 0.4)], (1.4, 1.4), 7.0, normal=out)
        y = rib(f"BarIn{k}_{q}", f"Hind{k}" if q == 0 else f"BarIn{k}_{q - 1}", [K.along(low, 0.03)[0] if q == 0 else K.along(limbs[-1], 0.98)[0], P(r0, c - w * 0.5), P((r0 + r1) / 2, c - w), P(r1, c - w * 0.4)], (1.4, 1.4), 7.0, normal=out)
        limbs += [x, y]
        membranes.append(K.web(x, y, 3))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        near = lambda side, r: min((K.along(side, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - r))
        for q, (r0, r1) in enumerate(((22.0, 34.0), (38.0, 50.0))):          # and a row down each side
            x = rib(f"Plate{k}_{i}_{q}", f"{name}{k}", [near(side, r0), P(r0 + 1.0, c + s * 11.0)], (1.4, 1.4), 7.0, normal=out)
            y = rib(f"PlateIn{k}_{i}_{q}", f"{name}{k}", [near(side, r1), P(r1, c + s * 12.0)], (1.4, 1.4), 7.0, normal=out)
            limbs += [x, y]
            membranes.append(K.web(x, y, 3))
        flip = rib(f"Oar{k}_{i}", f"{name}{k}", [near(side, 58.0), P(66.0, c + s * 30.0), P(64.0, c + s * 38.0), P(48.0, c + s * 42.0), P(24.0, c + s * 42.6)], (3.0, 1.6), 6.0, normal=out, sway=WALK)          # a long front flipper, swept back
        hem = rib(f"OarIn{k}_{i}", f"{name}{k}", [near(side, 53.0), P(55.0, c + s * 31.0), P(43.0, c + s * 36.0), P(24.0, c + s * 41.0)], (1.8, 1.4), 6.0, normal=out, sway=WALK)
        limbs += [flip, hem]
        limbs.append(rib(f"Aft{k}_{i}", f"{name}{k}", [near(side, 15.0), P(12.0, c + s * 23.0), P(4.0, c + s * 28.0), P(3.0, c + s * 21.0)], (3.4, 2.0), 5.0, normal=out, sway=WALK))          # a short hind one
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Keel{k}", "Belt{k}"] + [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(3)] + [f"{w}{{k}}_{i}_{q}" for w in ("Plate", "PlateIn") for i in range(2) for q in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "slates on a roof.", grow=[("stream", "Oar{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "glass for lunch.", grow=[("blade", "Aft{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Aft{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "combs, once.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "glows, if you look.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Eretmochelys",
    "premise": "Two hawksbill turtles, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Hawksbill turtles (Eretmochelys imbricata)", "kept": ["two sea turtles from above, tails to the heart, facing out", "solid plates in three rows over a heart-shaped shell", "two very long front flippers swept back, two short hind ones, a narrow head with a hooked beak"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Fly slowly over the reef. Stop for glass."},
}
