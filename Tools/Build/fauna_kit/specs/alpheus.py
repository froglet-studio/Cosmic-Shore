"""The Alpheus: two pistol shrimps, tail to tail.

THE REAL ANIMAL (Alpheus randalli): five centimetres long and one of the loudest things in the sea. One of its claws is bigger than its head, and it does not pinch with it; it cocks it, like a pistol, and lets it go, and a bubble shoots out so fast that when it collapses it is, for an instant, nearly as hot as the sun. The fish next to it falls over. It is also nearly blind, and lives in a hole with a goby, who keeps watch. If it loses the big claw, the small one grows and becomes the big one.

THE HYPERSEA'S: N = 2. Two small shrimps seen from above, tails to the heart, facing out: one enormous solid claw cocked open on one side, one thin small one on the other, a jointed belly with solid rings, a tail fan, long feelers and thin legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): cock. Bang.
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
    P = K.domed(a, -8.0, 13.0, 9.0, droop=0.5, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, c + 9.0), P(9.0, c + 11.0), P(14.0, c + 5.6), P(26.0, c + 7.6), P(40.0, c + 8.6), P(50.0, c + 8.4), P(53.0, c + 10.4), P(66.0, c + 10.8), P(78.0, c + 8.0), P(84.0, c + 4.0), P(92.0, c)], (2.8, 1.8), 5.0)          # one edge: a tail fan, a jointed belly, a shell, a little spike
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, c - 9.0), P(9.0, c - 11.0), P(14.0, c - 5.6), P(26.0, c - 7.6), P(40.0, c - 8.6), P(50.0, c - 8.4), P(53.0, c - 10.4), P(66.0, c - 10.8), P(78.0, c - 8.0), P(84.0, c - 4.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(18.0, -7.5, c), V(39.6, -10.0, c), V(61.2, -6.0, c), P(72.0, c)], (1.6, 1.0), 9.0, normal=out))          # the belly line
    for q, (r0, r1) in enumerate(((17.0, 21.0), (27.0, 31.0), (37.0, 41.0))):          # solid rings of the belly
        u = rib(f"Bar{k}_{q}", f"Fore{k}", K.across(P, ang, c, min((K.along(top, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r0)), min((K.along(low, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r0))), (1.2, 1.2), 9.0, normal=out)
        v = rib(f"BarIn{k}_{q}", f"Fore{k}", K.across(P, ang, c, min((K.along(top, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r1)), min((K.along(low, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r1))), (1.2, 1.2), 9.0, normal=out)
        limbs += [u, v]
        membranes.append(K.web(u, v, 2))
    side, name = low, "Hind"
    near = lambda side, r: min((K.along(side, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - r))
    arm = rib(f"Claw{k}_0", f"Hind{k}", [near(low, 72.0), P(80.0, c - 18.0), P(84.0, c - 28.0), P(98.0, c - 36.0), P(112.0, c - 32.0), P(124.0, c - 22.0)], (4.0, 1.6), 5.0, normal=out, sway=WAG)          # one enormous claw
    palm = rib(f"ClawIn{k}_0", f"Claw{k}_0", [K.along(arm, 0.40)[0], P(90.0, c - 16.0), P(102.0, c - 13.0), P(113.0, c - 15.0)], (2.2, 1.4), 5.0, normal=out, sway=WAG)
    hand = rib(f"Hand{k}_0", f"Claw{k}_0", [K.along(arm, t)[0] for t in (0.41, 0.58, 0.76)], (1.2, 1.2), 6.0, normal=out, sway=WAG)
    limbs += [arm, palm, hand]
    membranes.append(K.web(hand, palm, 4))
    limbs.append(rib(f"Fang{k}", f"ClawIn{k}_0", [K.along(palm, 0.80)[0], P(116.0, c - 8.0), P(122.0, c - 9.0)], (2.6, 1.0), 4.0, normal=out, sway=WAG))          # the hammer, cocked
    limbs.append(rib(f"Claw{k}_1", f"Fore{k}", [near(top, 72.0), P(82.0, c + 17.0), P(92.0, c + 21.0), P(104.0, c + 17.0)], (2.2, 1.2), 5.0, normal=out, sway=WAG))          # and a small thin one
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [near(side, 83.0), P(98.0, c + s * 5.0), P(116.0, c + s * 2.0 + 5.0), P(125.0, c + s * 7.0 + 8.0)], (1.4, 0.6), 7.0, normal=out, sway=WAG))          # a long feeler
        for q, (r0, r1, z1, r2, z2) in enumerate(((54.0, 48.0, 23.0, 40.0, 29.0), (62.0, 62.0, 25.0, 56.0, 34.0))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [near(side, r0), P(r1, c + s * z1), P(r2, c + s * z2)], (1.6, 0.7), 7.0, sway=WALK))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Keel{k}", "Hand{k}_0", "ClawIn{k}_0"] + [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(3)]

K.stout_all(["Stride#_#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "cock.", grow=[("stream", "Claw{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "BANG.", grow=[("blade", "Claw{k}_0", 0.7, (1.0, 0.0, -0.3), 5.0)], thorns=["Claw{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "nearly as hot as the sun.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the fish falls over.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Alpheus",
    "premise": "Two pistol shrimps, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pistol shrimps (Alpheus randalli)", "kept": ["two small shrimps from above, tails to the heart, facing out", "one enormous solid claw cocked open on one side and a small thin one on the other", "a jointed belly with solid rings, a tail fan, long feelers"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Cock. Bang."},
}
