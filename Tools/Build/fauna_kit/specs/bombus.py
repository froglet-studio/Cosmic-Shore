"""The Bombus: two bumblebees, tail to tail.

THE REAL ANIMAL (Bombus terrestris): it can unhook its wings from the muscles that beat them and run the engine without moving, and that is how it gets warm enough to fly in the rain. It sleeps in a hole a mouse used to live in. A queen spends the winter alone in the ground with next year inside her, and in March comes out and starts a town of three hundred, beginning by herself with one pot of honey, made of wax, about the size of a thimble.

THE HYPERSEA'S: N = 2. Two fat round bees seen from above, tails to the heart, facing out, with solid bands across a barrel of a body, a round solid collar at the shoulders, a small round head with two bent feelers, two pairs of short veined wings held out, and six short legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): warm up. Go anyway.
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
    P = K.domed(a, -16.0, 23.0, 19.0, droop=0, vane=0.35)          # drawn from above, then lifted: a domed back, wings held in a V
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -16.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(7.0, c + 12.0), P(16.0, c + 20.0), P(28.0, c + 23.6), P(40.0, c + 22.0), P(49.0, c + 15.0), P(53.0, c + 13.0), P(60.0, c + 19.6), P(70.0, c + 20.4), P(79.0, c + 14.0), P(82.0, c + 9.6), P(88.0, c + 10.4), P(95.0, c + 6.0), P(98.0, c)], (2.8, 1.8), 5.0)          # one edge: barrel, shoulders, head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(7.0, c - 12.0), P(16.0, c - 20.0), P(28.0, c - 23.6), P(40.0, c - 22.0), P(49.0, c - 15.0), P(53.0, c - 13.0), P(60.0, c - 19.6), P(70.0, c - 20.4), P(79.0, c - 14.0), P(82.0, c - 9.6), P(88.0, c - 10.4), P(95.0, c - 6.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(21.5, -15.1, -16.0), V(47.3, -20.0, -16.0), V(73.1, -12.0, -16.0), P(86.0, -16.0)], (1.6, 1.0), 9.0, normal=out))          # the belly: what is under the back when it is seen from the side
    limbs.append(rib(f"Belt{k}", f"Fore{k}", [min((K.along(top, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 47.3)), V(47.3, -20.0, -16.0), min((K.along(low, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 47.3))], (1.4, 1.4), 9.0, normal=out))          # and a hoop under it, so the belly hangs from both sides
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", K.across(P, ang, c, K.along(top, 0.535)[0], K.along(low, 0.565)[0]), (1.8, 1.8), 6.0, normal=out))          # the waist
    for q, (t0, t1) in enumerate(((0.10, 0.185), (0.29, 0.39), (0.70, 0.80))):          # solid bands: two on the barrel, one on the shoulders
        a = rib(f"Bar{k}_{q}", f"Fore{k}", K.across(P, ang, c, K.along(top, t0)[0], K.along(low, t0 + 0.05)[0]), (1.2, 1.2), 14.0, normal=out)
        b = rib(f"BarIn{k}_{q}", f"Fore{k}", K.across(P, ang, c, K.along(top, t1)[0], K.along(low, t1 + 0.05)[0]), (1.2, 1.2), 14.0, normal=out)
        limbs += [a, b]
        membranes.append(K.web(a, b, 2))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        t = 0.63 if i == 0 else 0.66
        limbs.append(rib(f"Vane{k}_{i}", f"{name}{k}", [K.along(side, t)[0], P(67.0, c + s * 34.0), P(60.0, c + s * 48.0), P(48.0, c + s * 50.6), P(42.0, c + s * 44.0), P(48.0, c + s * 32.0), K.along(side, t - 0.04)[0]], (2.2, 1.2), 7.0, normal=out, sway=WAG))          # a short forewing
        limbs.append(rib(f"VaneIn{k}_{i}", f"Vane{k}_{i}", [K.along(limbs[-1], 0.10)[0], P(56.0, c + s * 34.0), P(47.0, c + s * 46.0)], (1.4, 0.8), 9.0, normal=out, sway=WAG))          # its vein
        limbs.append(rib(f"Aft{k}_{i}", f"{name}{k}", [K.along(side, t - 0.05)[0], P(44.0, c + s * 30.0), P(33.0, c + s * 39.0), P(27.0, c + s * 34.0), P(34.0, c + s * 27.0), K.along(side, t - 0.08)[0]], (1.8, 1.0), 7.0, normal=out, sway=WAG))          # a smaller hind wing
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [K.along(side, 0.955)[0], P(105.0, c + s * 8.0), P(110.0, c + s * 17.0)], (1.8, 1.2), 5.0, normal=out, sway=WAG))          # a bent feeler
        limbs.append(rib(f"Stride{k}_{i}", f"{name}{k}", [K.along(side, 0.84)[0], P(86.0, c + s * 24.0), P(93.0, c + s * 31.0), P(100.0, c + s * 30.0)], (2.8, 1.2), 6.0, sway=WALK))          # a front leg
        limbs.append(rib(f"Step{k}_{i}", f"{name}{k}", [K.along(side, 0.24)[0], P(17.0, c + s * 31.0), P(8.0, c + s * 38.0)], (3.4, 1.2), 6.0, sway=WALK))          # a hind leg
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(3)] + [f"{w}{{k}}_{i}" for w in ("Vane", "VaneIn", "Aft", "Mask") for i in range(2)]

K.stout_all(["Stride#_#", "Step#_#", "Mask#_#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "one pot of honey.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "warm up.", grow=[("blade", "Stride{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "next year, inside.", grow=[("prop", "Hind{k}", 0.25, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "go anyway.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Bombus",
    "premise": "Two bumblebees, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Buff-tailed bumblebees (Bombus terrestris)", "kept": ["two fat round bees from above, tails to the heart, facing out", "solid bands across a barrel of a body and a solid collar at the shoulders", "a small round head with bent feelers, two pairs of short wings held out"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Warm up. Go anyway."},
}
