"""The Markhor: two markhors, rump to rump.

THE REAL ANIMAL (Capra falconeri): a goat with two corkscrews on its head, as long as a man's arm and a half. It stands on nothing at all, half way up a cliff, and looks at you. The males wear a beard that starts at the chin and goes down to the knees. The name may mean snake eater. It does not eat snakes.

THE HYPERSEA'S: N = 2. Two goats side on, rumps to the heart, facing out: a pair of tall straight horns twisted like corkscrews, a solid beard from the chin down the throat to the chest, a narrow face, a strong back and four short thick legs with hooves.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): stand on nothing.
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
    P = K.domed(a, -8.0, 30.0, 14.0, droop=0.3, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(8.0, -4.0), P(20.0, -8.0), P(36.0, -8.0), P(50.0, -3.0), P(60.0, -9.0), P(68.0, -22.0), P(76.0, -30.0), P(86.0, -28.0), P(94.0, -30.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5.0, -13.0), P(9.0, -30.0), P(18.0, -35.0), P(34.0, -32.0), P(48.0, -35.0), P(58.0, -44.0), P(68.0, -52.0), P(76.0, -52.0), P(85.0, -43.0), P(93.0, -35.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    x = rib(f"Band{k}_0", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(84.0, -28.0))), P(82.0, -17.0), P(76.0, -3.0), P(68.0, 11.0)], (1.4, 1.2), 5.0, normal=out, sway=WAG)          # a beard, chin to chest, solid
    y = rib(f"BandIn{k}_0", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(60.0, -9.0))), P(62.0, -4.0), P(64.0, 4.0), P(67.0, 11.0)], (1.4, 1.2), 5.0, normal=out, sway=WAG)
    limbs += [x, y]
    membranes.append(K.web(x, y, 5))
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(80.0, -48.0))), P(79.3, -43.8), P(80.6, -42.9), P(80.7, -41.3), P(79.5, -40.3), P(78.0, -40.5), P(77.2, -41.9), P(77.8, -43.3), P(79.3, -43.8)], (1.4, 1.4), 3.0, normal=out))
    for q, (r0, f) in enumerate(((11.0, -3.0), (19.0, 0.0), (47.0, -2.0), (55.0, 1.0))):          # four legs, each a post with a foot
        a0, a1 = (min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0 + d, 0.0))) for d in (-3.0, 3.0))
        limbs.append(rib(f"Stride{k}_{q}", f"Fore{k}", [a0, P(r0 - 2.1 + f, 13.5), P(r0 - 2.1 + f, 27.0), P(r0 + 4.5 + f, 27.0), P(r0 + 1.8 + f, 21.6), P(r0 + 1.8 + f, 11.3), a1], (1.8, 1.8), 7.0, normal=out, sway=WALK))
    for i, (r0, z0, lean) in enumerate(((66.0, -51.0, -0.42), (75.0, -52.0, -0.10))):          # a tall horn twisted like a corkscrew: two lines crossing
        for w, s in (("Mask", 1.0), ("MaskIn", -1.0)):
            root = min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0 + s * 2.6, z0)))
            twist = [P(r0 + lean * d + s * (5.4 - d * 0.095) * math.cos(math.pi * d / 14.0), z0 - d) for d in (7.0, 14.0, 21.0, 28.0, 35.0, 42.0, 48.0)]
            limbs.append(rib(f"{w}{k}_{i}", f"Hind{k}", [root] + twist, (1.6, 1.0), 7.0, normal=out))
        membranes.append(K.web(limbs[-2], limbs[-1], 2))
    limbs.append(rib(f"Fan{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(63.0, -49.0))), P(56.0, -53.0), P(51.0, -50.0), P(58.0, -46.0)], (1.4, 1.4), 4.0, normal=out, sway=WAG))          # an ear
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Stride{k}_0", f"Stride{k}_1", f"Stride{k}_2", f"Stride{k}_3",):
        K.fill(outline, limbs, membranes, prisms)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0", "Band{k}_0", "BandIn{k}_0", "Fan{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "MaskIn") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "stands on nothing.", grow=[("stream", "Stride{k}_0", 0.28, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "does not eat snakes.", grow=[("blade", "Stride{k}_3", 0.28, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "looks at you.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "half way up a cliff.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Markhor",
    "premise": "Two markhors, rump to rump.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Markhors (Capra falconeri)", "kept": ["two goats side on, rumps to the heart, facing out", "a pair of tall straight horns twisted like corkscrews", "a solid beard from the chin down to the chest, four short thick legs with hooves"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Stand on nothing."},
}
