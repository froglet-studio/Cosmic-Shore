"""The Physalia: a man o' war, a balloon with a frill along the top, and thirty metres of regret.

THE REAL ANIMAL (Physalia physalis): it is not one animal but a colony that divides the work. One of them is the float, a blown bag with a crest that it sets like a sail. Others eat. Others sting, on threads that shorten and let down again like springs. It goes where the wind goes. So does everything it has hold of.
THE HYPERSEA'S: N = 2. In one plane, a long blown float carried crossways and pointed at both ends, a pleated crest standing along it, and under it a bunch of short feeders and three coiled threads a side that stream away behind. In the other, the fat of the float.

PRISMS: 2 along the float a side (4) + 1 on each of three threads a side (6) + 1 sting = 11.
MOTION (science): the float hardly stirs. The threads shorten and let go, one after another.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 56.0
FORE = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -16.0], [0, 0, -36.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

COIL = {"dir": [1, 0, 0], "amp": 9.0, "waves": 1.1, "pow": 1.5}
SKIRT = {"dir": [0, 1, 0], "amp": 5.0, "waves": 0.5, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 60.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 14.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the fat of the float
    top = rib(f"Bag{k}", None, [P(1.8, 12.4), P(14.0, 12.0), P(28.0, 9.0), P(40.0, 5.0), P(52.0, 4.0)], (2.4, 1.8), 2.8)          # the float lies crossways, pointed at the ends
    low = rib(f"Keel{k}", "Core", [[0, 0, -10.0 - S], P(14.0, -9.6), P(28.0, -6.0), P(40.0, 0.0), P(52.0, 4.0)], (2.6, 1.8), 2.8)
    limbs += [top, low]
    membranes.append(K.web(top, low, 3))
    crest = []
    for j in range(5):          # the crest: pleats on short stays, scalloped along the edge
        q = K.along(top, 0.06 + 0.17 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        h = (17.0, 17.0, 15.0, 11.0, 6.0)[j]
        crest.append(rib(f"Sail{k}_{j}", f"Bag{k}", [q, P(r0 + 1.6 + 0.8 * j, z0 + h)], (1.9, 1.1), 3.0))
    limbs += crest
    for j in range(4):
        membranes.append(K.web(crest[j], crest[j + 1], 3))
    fat = rib(f"Case{k}", None, [Q(1.8, 12.4), Q(8.0, 8.0), Q(10.0, 0.0), Q(6.0, -8.0), Q(1.0, -11.0)], (1.9, 1.5), 3.0)
    limbs.append(fat)
    for j, (t, w) in enumerate(((0.26, 10.0), (0.52, 8.4), (0.76, 4.6))):          # hoops round the float, so that it is blown up and not a sheet
        q, o = K.along(top, t)[0], Q(1.0, S)
        r0, z0 = K.rz(q)[0], q[2] + S
        z1 = min((K.along(low, m / 40.0)[0] for m in range(41)), key=lambda p: abs(K.rz(p)[0] - r0))[2] + S
        c, h = (z0 + z1) / 2, (z0 - z1) / 2
        hoop = [[u + w * math.sin(b) * v for u, v in zip(P(r0, c + h * math.cos(b)), o)] for b in (math.tau * i / 12 for i in range(1, 12))]
        limbs.append(rib(f"Hoop{k}_{j}", f"Bag{k}", [q] + hoop, (1.3, 1.1), 3.2))
    for j, (t, r, L, turns, w) in enumerate(((0.10, 5.0, 150.0, 9, 3.6), (0.26, 15.0, 112.0, 7, 3.6), (0.44, 25.0, 74.0, 5, 3.4))):          # the long threads, coiled like springs
        q = K.along(low, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        pts, n = [q], turns * 4
        for i in range(1, n + 1):
            u = i / n
            pts.append(P(r0 + (r - r0) * min(1.0, 3.0 * u) + w * math.sin(math.tau * turns * u) * min(1.0, 4.0 * u), z0 - L * u))
        th = rib(f"Thread{k}_{j}", f"Keel{k}", pts, (1.6, 0.8), 3.8, sway=dict(COIL, phase=0.9 * j))
        limbs.append(th)
        prisms += K.plates(th, (0.30,), (0.5, 1.8, 4.2))
    for j, (t, L, x) in enumerate(((0.18, 34.0, 2.0), (0.34, 30.0, 2.0), (0.52, 24.0, 1.0), (0.64, 16.0, 0.0))):          # short feeders between them, in a bunch
        q = K.along(low, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        limbs.append(rib(f"Frill{k}_{j}", f"Keel{k}", [q, P(r0 + x, z0 - L * 0.5), P(r0 - x, z0 - L)], (2.6, 0.8), 3.4, sway=dict(SKIRT, phase=0.6 * j)))
    prisms += K.plates(low, (0.36, 0.62), (0.5, 2.0, 4.6))
membranes += [K.web("Case0", "Case1", 2), K.web("Sail0_0", "Sail1_0", 2)]
prisms.append(K.sting(tail, -LONG - 59.6, 5.0))
K.stout_all(["Thread#_#"], limbs, membranes, N, (1.6, 1.2), every=14.0)          # wide enough to see in the game
SKIN = ["Case{k}", "Hoop{k}_0", "Hoop{k}_1", "Hoop{k}_2"] + [f"Frill{{k}}_{j}" for j in range(4)] + [f"Sail{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "the threads are still in the last bay.", grow=[("stream", "Thread{k}_0", 0.95, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "the threads are what it is for.", grow=[("blade", "Thread{k}_1", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Thread{k}_2"], bare=SKIN),
    "Mass": K.form(limbs, N, "the float is full.", grow=[("prop", "Keel{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "you are inside its reach. You have been for some time.", grow=[("thread", "Thread{k}_0", 0.95, (1.0, 0.0, 0.3), 26.0)]),
}


SPEC = {
    "species": "Physalia",
    "premise": "It is a balloon, a sail and thirty metres of regret.",
    "role": "predator",
    "symmetry": N,
    "lead": 16.4,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Portuguese man o' war (Physalia physalis)", "kept": ["a blown float with a pleated crest", "long coiled stinging threads", "a bunch of short feeders"],
              "changed": ["a crest above and below, because there is no up", "one thread ends in a sting"], "vessel": "no hull is blown along by its own hat"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 8.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 1.4, "speed_ease": 1.4, "feel": "Drift. Let down a thread. Drift."},
}
