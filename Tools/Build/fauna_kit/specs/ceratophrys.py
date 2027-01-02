"""The Ceratophrys: a horned frog, a mouth that has grown a small frog to carry it about.

THE REAL ANIMAL (Ceratophrys ornata): in Argentina it buries itself to the eyes in wet leaves and waits. Its mouth is more than half as wide as the whole animal is long, and what goes in is other frogs, mice, birds and now and then something larger than itself, which ends badly for both. It has real fangs in the lower jaw and will not let go. Above each eye the skin stands up in a soft horn. People call it the Pac-Man frog.
THE HYPERSEA'S: N = 2. In one plane, a body as round as a coin, the front half of it all mouth from side to side, two eyes with a horn over each, two big blotches with pale edges, short fat front legs turned in and folded back legs with stubby toes. In the other, a swollen dome.

PRISMS: 3 on the rim of each side (6) + 1 on each front leg (2) + 1 on each folded back leg (2) + 1 sting = 11.
MOTION (science): it sits. The body fills and empties. Then the front half opens.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 104.0
FORE = {"dir": [0, 0, 1], "amp": 4.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -26.0], [0, 0, -72.0], [0, 0, -LONG]], girth=(2.4, 0.9), design="core", step=2.8)

PUFF = {"dir": "radial", "amp": 3.0, "waves": 0.1, "pow": 1.0}
HOP = {"dir": [0, 0, 1], "amp": 7.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 20.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 38.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the dome
    jaw = rib(f"Gape{k}", None, [P(1.8, 36.4), P(1.4, 50.0), P(1.0, 57.0), P(18.0, 54.0), P(33.0, 43.0), P(42.0, 26.0), P(43.0, 14.0)], (3.4, 2.6), 3.2, sway=PUFF)          # the front half is all mouth
    limbs.append(jaw)
    lip = rib(f"Lip{k}", f"Gape{k}", [K.along(jaw, 0.30)[0], P(17.0, 47.0), P(30.0, 37.0), P(37.0, 23.0), K.along(jaw, 0.985)[0]], (2.0, 1.6), 3.8, sway=PUFF)          # the other lip
    limbs.append(lip)
    membranes.append(K.web(jaw, lip, 2))
    for j in range(2):          # real fangs
        e = K.along(lip, 0.14 + 0.16 * j)[0]
        r0, z0 = K.rz(e)[0], e[2] + S
        limbs.append(rib(f"Fang{k}_{j}", f"Lip{k}", [e, P(r0 - 2.0, z0 - 6.4)], (1.8, 0.3), 3.4))
    side = rib(f"Side{k}", f"Gape{k}", [K.along(jaw, 0.985)[0], P(43.0, 0.0), P(37.0, -18.0), P(27.0, -34.0), P(14.0, -44.0), P(0.8, -46.0)], (3.0, 2.0), 3.4, sway=PUFF)          # as round as a coin
    limbs.append(side)
    prisms += K.plates(side, (0.18, 0.40, 0.62), (0.5, 2.2, 5.0))
    limbs.append(rib(f"Lamp{k}", f"Lip{k}", [K.along(lip, 0.40)[0]] + [P(*q) for q in loop(17.0, 33.0, 6.6, 6.6, 10)], (1.9, 1.9), 3.4))          # an eye on top
    horn = rib(f"Horn{k}", f"Lip{k}", [K.along(lip, 0.60)[0], P(33.0, 38.0), P(43.0, 42.0), P(54.0, 50.0)], (6.0, 0.4), 3.4)          # and the horn over it, swept out
    limbs.append(horn)
    for j, (t, r, z, w, h) in enumerate(((0.22, 25.0, -6.0, 9.0, 11.0), (0.60, 14.0, -28.0, 8.0, 8.0))):          # blotches
        limbs.append(rib(f"Spot{k}_{j}", f"Side{k}", [K.along(side, t)[0]] + [P(*q) for q in loop(r, z, w, h, 9)], (1.6, 1.6), 3.4))
    fore = rib(f"Fore{k}", f"Gape{k}", [K.along(jaw, 0.95)[0], P(60.0, 10.0), P(68.0, 22.0)], (6.4, 3.4), 3.6, sway=dict(HOP, amp=3.0))          # a fat front leg turned in
    limbs.append(fore)
    prisms += K.plates(fore, (0.44,), (0.5, 2.0, 4.0))
    w = K.along(fore, 0.97)[0]
    limbs += [rib(f"ForeToe{k}_{i}", f"Fore{k}", [w, P(*q)], (1.9, 0.6), 4.0, sway=dict(HOP, amp=3.0)) for i, q in enumerate(((78.0, 28.0), (74.0, 36.0), (64.0, 37.0)))]
    hind = rib(f"Hind{k}", f"Side{k}", [K.along(side, 0.62)[0], P(44.0, -30.0), P(60.0, -14.0), P(68.0, 0.0)], (8.0, 5.0), 3.8, sway=HOP)          # a back leg, folded
    limbs.append(hind)
    prisms += K.plates(hind, (0.42,), (0.5, 2.0, 4.4))
    shin = rib(f"Shin{k}", f"Hind{k}", [K.along(hind, 0.97)[0], P(66.0, -20.0), P(58.0, -44.0)], (5.0, 2.6), 3.8, sway=HOP)
    limbs.append(shin)
    w = K.along(shin, 0.97)[0]
    limbs += [rib(f"HindToe{k}_{i}", f"Shin{k}", [w, P(*q)], (1.9, 0.6), 4.0, sway=HOP) for i, q in enumerate(((74.0, -50.0), (68.0, -62.0), (56.0, -66.0)))]
    dome = rib(f"Case{k}", None, [Q(1.8, 36.4), Q(12.0, 30.0), Q(21.0, 10.0), Q(21.0, -14.0), Q(12.0, -34.0), Q(1.0, -45.0)], (2.2, 1.6), 5.0, sway=PUFF)
    limbs.append(dome)
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 19.6, 5.0))
SKIN = ["Case{k}", "Lamp{k}", "Fang{k}_0", "Fang{k}_1"] + [f"Spot{{k}}_{j}" for j in range(2)] + [f"ForeToe{{k}}_{i}" for i in range(3)] + [f"HindToe{{k}}_{i}" for i in range(3)]

K.stout_all(["Fore#", "Hind#", "Shin#", "Horn#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it sat. It sat. The front half was open.", grow=[("stream", "Shin{k}", 0.95, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "it has fangs, and will not let go.", grow=[("blade", "Horn{k}", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Fang{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a mouth, with a small frog to carry it about.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the rest of it is mostly waiting.", grow=[("thread", "Horn{k}", 0.95, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Ceratophrys",
    "premise": "A mouth that has grown a small frog to carry it about.",
    "role": "predator",
    "symmetry": N,
    "lead": 22.0,
    "sway_hz": 0.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ornate horned frog, or Pac-Man frog (Ceratophrys ornata)", "kept": ["a body as round as a coin, the front half all mouth", "a soft horn over each eye", "pale-edged blotches and short fat legs"],
              "changed": ["swollen on both sides, because there is no up", "a sting, where the real one has fangs"], "vessel": "no hull is mostly mouth"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 10.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Sit. Sit. Open."},
}
