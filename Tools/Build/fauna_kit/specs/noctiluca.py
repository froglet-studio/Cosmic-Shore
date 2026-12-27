"""The Noctiluca: two sea sparkles, side by side.

THE REAL ANIMAL (Noctiluca scintillans): one cell as big as a pinhead, a balloon full of water with a dent in it, and out of the dent one thick striped tentacle that sweeps up dinner. All the living stuff is gathered at the dent, and strings of it run out through the clear water to the skin like the ribs of an umbrella. Touch it and it flashes blue. A million of them light up a breaking wave, a wake and the footprints on a wet beach.

THE HYPERSEA'S: N = 2. Two great open balloons, dents outward: a solid knot at the dent, threads running from it to the skin all round like the ribs of an umbrella, and one thick curling tentacle.

PRISMS: 4 along one edge of each (8) + 1 near each back (2) + 1 sting = 11.
MOTION (science): flash.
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
    P = K.domed(a, -8.0, 30.0, 12.0, droop=0.6, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5, c + 5), P(12, c + 15), P(24, c + 24), P(40, c + 28), P(56, c + 27), P(70, c + 20), P(78, c + 11), P(80, c + 4), P(72.0, c)], (2.8, 1.8), 5.0)          # one edge: a balloon with a dent in the front
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5, c - 5), P(12, c - 15), P(24, c - 24), P(40, c - 28), P(56, c - 27), P(70, c - 20), P(78, c - 11), P(80, c - 4), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    a0 = K.along(top, 0.985)[0]
    g0 = rib(f"Ring{k}", f"Fore{k}", [a0, P(72.0, c + 7.0), P(64.0, c + 6.0), P(58.0, c)], (1.6, 1.4), 5.0, normal=out)          # the knot at the dent, solid
    g1 = rib(f"RingIn{k}", f"Fore{k}", [a0, P(72.0, c - 7.0), P(64.0, c - 6.0), P(58.0, c)], (1.6, 1.4), 5.0, normal=out)
    limbs += [g0, g1]
    membranes.append(K.web(g0, g1, 4))
    for q, (tt, o, e, t1) in enumerate(((0.55, g0, top, 0.68), (0.75, g0, top, 0.50), (0.90, g0, top, 0.33), (0.98, g0, top, 0.16), (0.98, g1, low, 0.16), (0.90, g1, low, 0.33), (0.75, g1, low, 0.50), (0.55, g1, low, 0.68))):          # threads out to the skin
        p0, p1 = K.along(o, tt)[0], K.along(e, t1)[0]
        limbs.append(rib(f"Turn{k}_{q}", o["name"], [p0, K.lerp(p0, p1, 0.5), p1], (0.8, 0.8), 7.0, normal=out))
    x = rib(f"Whip{k}", f"Fore{k}", [a0, P(84.0, c + 2.0), P(98.0, c - 6.0), P(112.0, c - 4.0), P(118.0, c + 8.0), P(110.0, c + 16.0)], (3.0, 1.6), 6.0, normal=out, sway=WALK)          # the one tentacle
    limbs.append(x)
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}", "RingIn{k}"] + [f"Turn{{k}}_{q}" for q in range(8)]
FORMS = {
    "Time": K.form(limbs, N, "sweeps up dinner.", grow=[("stream", "Whip{k}", 0.5, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "lights a wave.", grow=[("blade", "Hind{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "one big cell.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "flashes.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Noctiluca",
    "premise": "Two sea sparkles, side by side.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sea sparkles (Noctiluca scintillans)", "kept": ["two great open balloons, dents outward", "a solid knot at the dent with threads running to the skin all round like the ribs of an umbrella", "one thick curling tentacle"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Flash."},
}
