"""The Cicindela: two tiger beetles, tail to tail.

THE REAL ANIMAL (Cicindela hybrida): it runs so fast that it goes blind. The eyes cannot gather enough light at that speed to make a picture, so it runs, and stops, and looks where the thing has got to, and runs again. For its size it is the fastest runner there is. It carries its feelers held stiffly out in front of it all the way, for the same reason that anybody would, running in the dark.

THE HYPERSEA'S: N = 2. Two slender long-legged beetles seen from above, tails to the heart, facing out, three solid crooked marks on each wing case, a narrow collar, a head wider than the collar with two great solid eyes, crossed sickle jaws, long stiff feelers held out ahead, and six very long thin legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): run. Stop. Look. Run.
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
    P = K.domed(a, -8.0, 18.0, 13.0, droop=0.7, vane=0)          # drawn from above, then lifted: a domed back, legs bent down
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, c + 10.0), P(16.0, c + 16.6), P(30.0, c + 18.6), P(46.0, c + 17.0), P(55.0, c + 13.0), P(58.0, c + 7.6), P(64.0, c + 9.4), P(71.0, c + 7.6), P(74.0, c + 6.4), P(77.0, c + 13.6), P(84.0, c + 13.6), P(88.0, c + 6.4), P(92.0, c + 5.0), P(94.0, c)], (2.8, 1.8), 5.0)          # one edge: wing case, collar, a great eye, a lip
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6.0, c - 10.0), P(16.0, c - 16.6), P(30.0, c - 18.6), P(46.0, c - 17.0), P(55.0, c - 13.0), P(58.0, c - 7.6), P(64.0, c - 9.4), P(71.0, c - 7.6), P(74.0, c - 6.4), P(77.0, c - 13.6), P(84.0, c - 13.6), P(88.0, c - 6.4), P(92.0, c - 5.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(19.5, -8.3, -8.0), V(42.9, -11.0, -8.0), V(66.3, -6.6, -8.0), P(78.0, -8.0)], (1.6, 1.0), 9.0, normal=out))          # the belly: what is under the back when it is seen from the side
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.565)[0], P(56.0, c), P(34.0, c), P(8.0, c)], (1.8, 1.8), 14.0, normal=out))          # the back of the collar and the seam
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        for q, (t0, t1, one, two) in enumerate(((0.115, 0.175, ((13.0, 7.0), (18.0, 4.0)), ((19.0, 9.0), (22.0, 6.0))),          # three solid crooked marks on each wing case
                                                (0.275, 0.34, ((28.0, 11.0), (24.0, 4.0)), ((35.0, 10.0), (30.0, 3.4))),
                                                (0.44, 0.50, ((44.0, 11.0), (41.0, 7.0)), ((51.0, 8.0), (46.0, 5.0))))):
            x = rib(f"Bar{k}_{i}_{q}", f"{name}{k}", [K.along(side, t0)[0]] + [P(r, c + s * z) for r, z in one], (1.3, 1.3), 6.0, normal=out)
            y = rib(f"BarIn{k}_{i}_{q}", f"{name}{k}", [K.along(side, t1)[0]] + [P(r, c + s * z) for r, z in two], (1.3, 1.3), 6.0, normal=out)
            limbs += [x, y]
            membranes.append(K.web(x, y, 2))
        e = rib(f"Case{k}_{i}", f"{name}{k}", [K.along(side, t)[0] for t in (0.755, 0.80, 0.85, 0.895)], (1.2, 1.2), 6.0, normal=out)          # a great solid eye
        f = rib(f"CaseIn{k}_{i}", f"{name}{k}", [K.along(side, 0.75)[0], P(78.0, c + s * 5.4), P(83.0, c + s * 5.0), P(87.0, c + s * 5.4)], (1.2, 1.2), 6.0, normal=out)
        limbs += [e, f]
        membranes.append(K.web(e, f, 3))
        limbs.append(rib(f"Fang{k}_{i}", f"{name}{k}", [K.along(side, 0.95)[0], P(99.0, c + s * 7.0), P(105.0, c + s * 3.0), P(107.0, c - s * 3.0)], (3.0, 1.0), 4.0, normal=out, sway=WAG))          # a sickle jaw, crossing the other
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [K.along(side, 0.91)[0], P(98.0, c + s * 16.0), P(112.0, c + s * 24.0), P(124.0, c + s * 28.0)], (1.8, 1.0), 7.0, normal=out, sway=WAG))          # a stiff feeler held out ahead
        for q, (t, r0, z0, dr) in enumerate(((0.33, 33.0, 18.6, -10.0), (0.51, 53.0, 14.6, -2.0), (0.66, 66.0, 9.0, 8.0))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [K.along(side, t)[0], P(r0 + 0.8 * dr, c + s * (z0 + 11.0)), P(r0 + 1.4 * dr, c + s * (z0 + 16.0)), P(r0 + 3.4 * dr, c + s * min(42.4, z0 + 27.0))], (2.6, 1.0), 6.0, sway=WALK))          # a very long thin leg
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{i}_{q}" for w in ("Bar", "BarIn") for i in range(2) for q in range(3)] + [f"{w}{{k}}_{i}" for w in ("Case", "CaseIn") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "run.", grow=[("stream", "Stride{k}_0_2", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "stop.", grow=[("blade", "Stride{k}_0_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "look.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "run.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Cicindela",
    "premise": "Two tiger beetles, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Northern dune tiger beetles (Cicindela hybrida)", "kept": ["two slender long-legged beetles from above, tails to the heart, facing out", "three solid crooked marks on each wing case, two great solid eyes", "crossed sickle jaws, stiff feelers held out ahead, six very long thin legs"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Run. Stop. Look. Run."},
}
