"""The Nematistius: a roosterfish, which goes about with a comb folded away, and then there is a sardine.

THE REAL ANIMAL (Nematistius pectoralis): it patrols the surf from Mexico to Peru. Seven spines of its first fin grow into long separate plumes. Most of the time they lie flat in a groove down its back and it is an ordinary silver fish. When it hunts it puts all seven up, taller than the fish is deep, and they cut the surface in front of the wave. Two dark bands sweep down its side and back to the tail, so that it always looks as if it is leaving.
THE HYPERSEA'S: N = 2. In one plane, a strong tapered body with two bands curving back along it, a comb of seven long loose plumes standing up behind the head above and below, a low ribbon of a second fin, and a deep forked tail. In the other, two long curved blades.

PRISMS: 3 on each edge of the body (6) + 1 on each of the first two plumes a side (4) + 1 on each fork (2) + 1 sting = 13.
MOTION (science): silver, silver, silver, and then the comb.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 150.0
FORE = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -28.0], [0, 0, -100.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

BEAT = {"dir": [1, 0, 0], "amp": 7.0, "waves": 0.3, "pow": 2.2}
COMB = {"dir": [0, 0, 1], "amp": 6.0, "waves": 0.5, "pow": 1.7}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 28.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 34.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane
    side = rib(f"Side{k}", None, [P(1.8, 32.4), P(1.6, 48.0), P(1.0, 66.0), P(10.0, 58.0), P(19.0, 42.0), P(24.0, 20.0), P(22.0, -6.0), P(16.0, -34.0), P(8.0, -62.0), P(4.0, -80.0), P(4.0, -88.0)], (3.0, 2.0), 3.8)
    limbs.append(side)
    prisms += K.plates(side, (0.53, 0.65, 0.77), (0.5, 2.1, 5.0))
    limbs.append(rib(f"Lamp{k}", f"Side{k}", [K.along(side, 0.27)[0]] + [P(*q) for q in loop(8.4, 49.0, 2.4, 2.4, 9)], (1.7, 1.7), 1.4))
    for j, (t, pts) in enumerate(((0.44, ((14.0, 14.0), (9.0, -12.0), (6.0, -44.0), (2.4, -76.0))), (0.54, ((15.0, -4.0), (10.0, -30.0), (4.6, -66.0))))):          # two bands, always leaving
        limbs.append(rib(f"Band{k}_{j}", f"Side{k}", [K.along(side, t)[0]] + [P(*q) for q in pts], (3.0, 1.2), 5.0))
    for j in range(7):          # the comb: seven loose plumes
        t = 0.405 + 0.022 * j
        e = K.along(side, t)[0]
        r0, z0 = K.rz(e)[0], e[2] + S
        L = (58.0, 62.0, 58.0, 51.0, 43.0, 34.0, 25.0)[j]
        tip = 0.42 + 0.10 * j
        plume = rib(f"Plume{k}_{j}", f"Side{k}", [e, P(r0 + 0.52 * L, z0 - 0.10 * L * tip), P(r0 + 0.88 * L, z0 - 0.52 * L * tip), P(r0 + L, z0 - 1.25 * L * tip)], (2.0, 0.3), 5.0, sway=dict(COMB, phase=0.4 * j))
        limbs.append(plume)
        if j < 2:
            prisms += K.plates(plume, (0.34 + 0.16 * j,), (0.5, 1.7, 4.0))
    fin = rib(f"Ribbon{k}", f"Side{k}", [K.along(side, 0.66)[0], P(33.0, -24.0), P(25.0, -42.0), P(16.0, -62.0), K.along(side, 0.93)[0]], (1.8, 0.9), 4.4, sway=dict(BEAT, amp=3.0))
    root = rib(f"Root{k}", f"Side{k}", [K.along(side, x)[0] for x in (0.665, 0.75, 0.84, 0.925)], (0.9, 0.9), 7.0)
    limbs += [fin, root]
    membranes.append(K.web(fin, root, 2))
    fork = rib(f"Fork{k}", f"Side{k}", [K.along(side, 0.985)[0], P(16.0, -96.0), P(33.0, -112.0), P(41.0, -128.0)], (2.8, 0.5), 3.8, sway=BEAT)
    hem = rib(f"Hem{k}", f"Side{k}", [K.along(side, 0.985)[0], P(6.0, -98.0), P(20.0, -110.0), P(41.0, -128.0)], (1.5, 0.5), 4.4, sway=BEAT)
    limbs += [fork, hem]
    membranes.append(K.web(fork, hem, 2))
    prisms += K.plates(fork, (0.48,), (0.5, 1.8, 4.4))
    flank = rib(f"Case{k}", None, [Q(1.8, 32.4), Q(11.0, 20.0), Q(12.0, -4.0), Q(7.0, -44.0), Q(1.4, -88.0)], (1.9, 1.3), 6.0)
    limbs.append(flank)
    blade = [rib(f"Blade{k}_{j}", f"Case{k}", [K.along(flank, t)[0], Q(r, z), Q(35.0, -26.0)], (1.8, 0.5), 4.4) for j, (t, r, z) in enumerate(((0.18, 26.0, 4.0), (0.27, 21.0, -7.0)))]
    limbs += blade
    membranes.append(K.web(blade[0], blade[1], 2))
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 27.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "Blade{k}_0", "Blade{k}_1"] + [f"Plume{{k}}_{j}" for j in range(2, 7)]
FORMS = {
    "Time": K.form(limbs, N, "silver, silver, and then there is a sardine fewer.", grow=[("stream", "Plume{k}_1", 0.95, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "the comb is up.", grow=[("blade", "Plume{k}_1", 0.95, (1.0, 0.0, -0.3), 9.0)], thorns=["Plume{k}_3"], bare=SKIN),
    "Mass": K.form(limbs, N, "an ordinary silver fish. Look again.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "seven plumes, and not one of them touching another.", grow=[("thread", "Plume{k}_0", 0.95, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Nematistius",
    "premise": "It goes about with a comb folded away. Then there is a sardine.",
    "role": "predator",
    "symmetry": N,
    "lead": 37.0,
    "sway_hz": 1.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Roosterfish (Nematistius pectoralis)", "kept": ["seven long loose plumes standing up behind the head", "two dark bands sweeping back to the tail", "a deep forked tail"],
              "changed": ["a comb above and a comb below, and both always up", "a sting behind the fork"], "vessel": "no hull wears a comb"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 32.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Silver. Silver. Comb."},
}
