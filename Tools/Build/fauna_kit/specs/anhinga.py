"""The Anhinga: a snakebird, which swims with only its neck out, and then has to hang itself up to dry.

THE REAL ANIMAL (Anhinga anhinga): its feathers soak through on purpose, so that it sinks. It hunts under water with the neck folded like a spring and runs the fish through with a straight bill as sharp as a needle, tosses it, and swallows it head first. Afterwards it is too wet to fly, and stands on a branch with both wings held open and its long fan of a tail spread, doing nothing, for as long as that takes. The tail has a pale band at the end and ridges across it like corduroy.
THE HYPERSEA'S: N = 2. In one plane, a needle of a bill on a very small head, a neck as long and thin as a snake with one kink in it, two broad wings held wide open with pale streaks along the shoulder, and a long fan of a tail ridged across. In the other, two folded webbed feet.

PRISMS: 3 on each wing (6) + 1 on each side of the body (2) + 1 on each half of the tail (2) + 1 sting = 11.
MOTION (science): it holds everything open and waits. The neck does not wait.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 162.0
FORE = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -28.0], [0, 0, -116.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

BEAT = {"dir": [0, 1, 0.3], "amp": 9.0, "waves": 0.2, "pow": 1.4}
FAN = {"dir": [0, 1, 0], "amp": 4.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 28.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 62.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane
    bill = rib(f"Bill{k}", None, [P(1.8, 60.4), P(5.0, 63.0), P(4.6, 70.0), P(2.2, 78.0), P(0.3, 101.0)], (2.2, 1.0), 4.4)          # a very small head and a needle
    limbs.append(bill)
    limbs.append(rib(f"Lamp{k}", f"Bill{k}", [K.along(bill, 0.22)[0]] + [P(*q) for q in loop(2.9, 69.0, 1.2, 1.4, 7)], (1.3, 1.3), 1.2))
    neck = rib(f"Neck{k}", None, [P(1.8, 60.4), P(3.0, 52.0), P(2.8, 40.0), P(4.0, 32.0), P(2.8, 24.0), P(3.4, 10.0), P(9.0, 0.0)], (2.4, 1.9), 3.8)          # as long as a snake, with a kink
    limbs.append(neck)
    side = rib(f"Side{k}", f"Neck{k}", [K.along(neck, 0.985)[0], P(14.0, -12.0), P(14.0, -28.0), P(9.0, -48.0), P(5.0, -60.0)], (2.8, 2.0), 3.6)
    limbs.append(side)
    prisms += K.plates(side, (0.62,), (0.5, 2.0, 4.8))
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.10 * r)
    wing = rib(f"Span{k}", f"Side{k}", [K.along(side, 0.06)[0], U(28.0, 6.0), U(46.0, 12.0), U(68.0, 6.0), U(88.0, -6.0)], (3.2, 1.6), 3.8, sway=BEAT)          # held open to dry
    limbs.append(wing)
    prisms += K.plates(wing, (0.26, 0.46, 0.68), (0.5, 2.0, 4.8))
    vanes = []
    for j in range(7):
        q = K.along(wing, 0.10 + 0.145 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        out = max(0.0, (j - 3) / 3.0)
        vane = rib(f"Vane{k}_{j}", f"Span{k}", [q, U(r0 + 1.0 + 4.0 * out, z0 - 20.0 + 3.0 * out), U(r0 + 1.0 + 14.0 * out, z0 - 38.0 + 10.0 * out)], (2.2, 1.0), 6.4, sway=BEAT)
        limbs.append(vane); vanes.append(vane)
    membranes += [K.web(vanes[j], vanes[j + 1], 2) for j in range(4)]
    for j in range(2):          # pale streaks along the shoulder
        q = K.along(wing, 0.26 + 0.20 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        limbs.append(rib(f"Streak{k}_{j}", f"Span{k}", [q, U(r0 + 6.0, z0 - 11.0)], (2.4, 0.5), 5.0, sway=BEAT))
    fan = [rib(f"Fan{k}_{j}", f"Side{k}", [K.along(side, 0.985)[0], P(r1, -84.0), P(r2, z2)], (2.2, 1.4), 4.4, sway=FAN) for j, (r1, r2, z2) in enumerate(((13.0, 25.0, -112.0), (1.8, 1.8, -118.0)))]          # a long fan
    limbs += fan
    membranes.append(K.web(fan[0], fan[1], 2))
    prisms += K.plates(fan[0], (0.55,), (0.5, 1.9, 4.6))
    for j in range(3):          # corduroy, and a band at the end
        e, g = K.along(fan[0], 0.50 + 0.22 * j)[0], K.along(fan[1], 0.50 + 0.22 * j)[0]
        limbs.append(rib(f"Band{k}_{j}", f"Fan{k}_0", [e, g], (1.4, 1.4) if j < 2 else (2.4, 2.4), 5.0, sway=FAN))
    flank = rib(f"Case{k}", None, [Q(1.8, 60.4), Q(3.0, 40.0), Q(3.0, 14.0), Q(9.0, -10.0), Q(9.0, -30.0), Q(1.6, -60.0)], (1.8, 1.3), 6.0)
    limbs.append(flank)
    limbs.append(rib(f"Prop{k}", f"Case{k}", [K.along(flank, 0.78)[0], Q(14.0, -50.0), Q(18.0, -66.0)], (2.2, 1.6), 4.4))          # a folded foot
prisms.append(K.sting(tail, -LONG - 27.6, 5.0))
SKIN = ["Case{k}", "Lamp{k}", "Prop{k}"] + [f"Streak{{k}}_{j}" for j in range(2)] + [f"Band{{k}}_{j}" for j in range(3)]

K.stout_all(["Side#", "Neck#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it was drying. It is dry.", grow=[("stream", "Span{k}", 0.7, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "a needle, on the end of a spring.", grow=[("blade", "Bill{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Span{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "wet through, and in no hurry about it.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "everything open, and nothing doing.", grow=[("thread", "Fan{k}_0", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Anhinga",
    "premise": "It has to hang itself up to dry. Do not mistake that for resting.",
    "role": "predator",
    "symmetry": N,
    "lead": 40.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Anhinga, or snakebird (Anhinga anhinga)", "kept": ["a needle of a bill on a neck as thin as a snake", "broad wings held wide open with pale streaks", "a long ridged fan of a tail with a pale band"],
              "changed": ["the kink in the neck goes both ways", "a sting behind the fan"], "vessel": "no hull hangs itself up to dry"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Open. Wait. Needle."},
}
