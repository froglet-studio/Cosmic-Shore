"""The Deinocheirus: for forty years it was a pair of arms, and everybody was right to worry.

THE REAL ANIMAL (Deinocheirus mirificus): two arms, each longer than a person, with three claws like scythes, were found in 1965 and nothing else. When the rest turned up it had a duck's bill, a hump like a sail, a tuft on its tail and a stomach full of fish and stones. The arms were for pulling weeds.
THE HYPERSEA'S: N = 2. In one plane, a tall round sail over the back, a long bent neck of a head with a flat bill. In the other, two enormous arms held out in front with three long curved claws on each, two heavy legs and a fan at the end of the tail.

PRISMS: 3 on the edge of each sail (6) + 2 on each arm (4) + 1 sting = 11.
MOTION (science): it reaches. It pulls up a weed.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 172.0
FORE = {"dir": [0, 0, 1], "amp": 3.8, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -30.0], [0, 0, -104.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

REACH = {"dir": [0, 0, 1], "amp": 8.0, "waves": 0.2, "pow": 1.2}
WALK = {"dir": [0, 0, 1], "amp": 6.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 20.0], [0, 0, -LONG - 28.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 32.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the arms
    sail = rib(f"Sail{k}", None, [P(1.8, 30.4), P(6.0, 22.0), P(12.0, 8.0), P(27.0, -10.0), P(41.0, -32.0), P(41.0, -52.0), P(26.0, -68.0), P(11.0, -84.0), P(5.0, -108.0), P(3.0, -126.0)], (3.0, 1.6), 3.8)
    limbs.append(sail)
    prisms += K.plates(sail, (0.32, 0.45, 0.58), (0.5, 2.1, 5.0))
    for j in range(4):          # the tall spines that hold the sail up
        t = (0.32, 0.40, 0.50, 0.58)[j]
        q = K.along(sail, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        limbs.append(rib(f"Spar{k}_{j}", f"Sail{k}", [q, P(r0 * 0.55, z0 + 1.0), P(6.0, z0 + 2.0)], (1.6, 1.0), 4.0))
    brow = rib(f"Brow{k}", None, [P(1.8, 30.4), P(5.0, 40.0), P(8.0, 49.0), P(6.0, 57.0), P(3.0, 66.0), P(3.4, 73.0), P(0.4, 75.0)], (2.4, 1.8), 2.8)          # the head in profile
    limbs.append(brow)
    bill = rib(f"Bill{k}", None, [Q(1.8, 30.4), Q(4.0, 42.0), Q(6.0, 50.0), Q(4.4, 58.0), Q(6.0, 65.0), Q(10.0, 71.0), Q(8.4, 76.0), Q(0.4, 77.0)], (2.4, 1.8), 2.8)          # and from above: a duck's
    limbs.append(bill)
    flank = rib(f"Case{k}", None, [Q(1.8, 30.4), Q(6.0, 22.0), Q(15.0, 10.0), Q(16.0, -10.0), Q(19.0, -36.0), Q(12.0, -62.0), Q(5.0, -92.0), Q(2.4, -124.0)], (2.4, 1.4), 4.2)
    limbs.append(flank)
    arm = rib(f"Fore{k}", f"Case{k}", [K.along(flank, 0.13)[0], Q(35.0, 0.0), Q(43.0, 12.0), Q(52.0, 30.0), Q(55.0, 38.0)], (4.6, 3.0), 2.8, sway=dict(REACH, phase=3.1 * k))
    limbs.append(arm)
    prisms += K.plates(arm, (0.34, 0.72), (0.5, 1.9, 4.6))
    w = K.along(arm, 0.97)[0]
    for j, pts in enumerate((((46.0, 48.0), (42.0, 60.0), (32.0, 68.0)), ((54.0, 52.0), (52.0, 66.0), (42.0, 76.0)), ((63.0, 49.0), (66.0, 62.0), (59.0, 74.0)))):          # three scythes
        limbs.append(rib(f"Claw{k}_{j}", f"Fore{k}", [w] + [Q(*q) for q in pts], (3.6, 0.4), 2.8, sway=dict(REACH, phase=3.1 * k)))
    leg = rib(f"Pillar{k}", f"Case{k}", [K.along(flank, 0.50)[0], Q(41.0, -26.0), Q(47.0, -54.0), Q(62.0, -46.0)], (6.4, 3.0), 3.2, sway=dict(WALK, phase=3.1 * k))
    limbs.append(leg)
    w = K.along(leg, 0.96)[0]
    for j, (r, z) in enumerate(((71.0, -33.0), (76.0, -44.0), (71.0, -55.0))):
        limbs.append(rib(f"Toe{k}_{j}", f"Pillar{k}", [w, Q(r, z)], (2.0, 0.6), 3.4, sway=dict(WALK, phase=3.1 * k)))
    fan = [rib(f"Fan{k}_{j}", f"Case{k}", [K.along(flank, 0.985)[0], Q(r, z)], (1.6, 0.6), 4.4) for j, (r, z) in enumerate(((14.0, -138.0), (5.0, -150.0)))]
    limbs += fan
    membranes.append(K.web(fan[0], fan[1], 2))
membranes += [K.web("Sail0", "Sail1", 2), K.web("Bill0", "Bill1", 2)]
prisms.append(K.sting(tail, -LONG - 27.6, 6.0))
SKIN = ["Case{k}", "Brow{k}", "Bill{k}", "Fan{k}_0", "Fan{k}_1"] + [f"Spar{{k}}_{j}" for j in range(4)] + [f"Toe{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "for forty years it was only the arms.", grow=[("stream", "Claw{k}_1", 0.95, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "three claws, and you have counted them.", grow=[("blade", "Claw{k}_0", 0.95, (1.0, 0.0, -0.3), 8.0)], thorns=["Claw{k}_2"], bare=SKIN),
    "Mass": K.form(limbs, N, "a sail, a bill and a stomach full of stones.", grow=[("prop", "Sail{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the arms arrive some time before it does.", grow=[("thread", "Claw{k}_1", 0.95, (1.0, 0.0, 0.3), 26.0)]),
}


SPEC = {
    "species": "Deinocheirus",
    "premise": "For forty years it was a pair of arms, and everybody was right to worry.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 45.0,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Deinocheirus mirificus", "kept": ["two enormous arms with three scythes each", "a tall round sail", "a duck's bill, and a fan on the tail"],
              "changed": ["a sail above and below, because there is no up", "a sting beyond the fan"], "vessel": "no hull is mostly arms"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Reach. Pull. A weed."},
}
