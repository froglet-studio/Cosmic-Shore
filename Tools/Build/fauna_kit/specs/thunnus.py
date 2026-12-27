"""The Thunnus: a yellowfin tuna, two hundred kilos of one idea, which is forward.

THE REAL ANIMAL (Thunnus albacares): it may never stop, because it breathes by swimming. It runs warmer than the sea around it, travels in the company of dolphins, and folds its first fin into a slot in its own back to go faster. The second fin and the one below it grow into long yellow sickles as it ages. Only the last part of it moves: a stalk no thicker than a wrist, with a keel on each side, and on the end of that a tail like a new moon. Behind the fins runs a row of little yellow flags. Nobody agrees what they are for.
THE HYPERSEA'S: N = 2. In one plane, a deep smooth body pointed at both ends, a short fin and then a long curved sickle, a row of five small flags down to the stalk, and a tall thin crescent of a tail. In the other, two long blades of side fins and a keel.

PRISMS: 2 on each side of the body (4) + 1 on each sickle (2) + 2 on each horn of the tail (4) + 1 sting = 11.
MOTION (science): the front does not move at all. The back does not stop.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 154.0
FORE = {"dir": [0, 0, 1], "amp": 4.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -28.0], [0, 0, -104.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

BEAT = {"dir": [1, 0, 0], "amp": 9.0, "waves": 0.3, "pow": 2.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 28.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 34.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane
    side = rib(f"Side{k}", None, [P(1.8, 32.4), P(1.6, 48.0), P(1.0, 70.0), P(9.0, 60.0), P(18.0, 42.0), P(24.0, 18.0), P(24.0, -6.0), P(17.0, -34.0), P(8.0, -62.0), P(3.0, -84.0), P(3.0, -94.0)], (3.0, 2.0), 3.8)          # pointed at both ends
    limbs.append(side)
    prisms += K.plates(side, (0.48, 0.62), (0.5, 2.2, 5.2))
    limbs.append(rib(f"Lamp{k}", f"Side{k}", [K.along(side, 0.24)[0]] + [P(*q) for q in loop(6.4, 53.0, 2.0, 2.0, 9)], (1.7, 1.7), 1.4))
    limbs.append(rib(f"Gill{k}", f"Side{k}", [K.along(side, 0.36)[0], P(13.0, 28.0), P(1.6, 27.0)], (1.8, 1.4), 4.0))
    fore = [rib(f"Fore{k}_{j}", f"Side{k}", [K.along(side, t)[0], P(r, z)], (2.0, 0.6), 4.0) for j, (t, r, z) in enumerate(((0.47, 42.0, 0.0), (0.56, 27.0, -8.0)))]          # the short fin
    limbs += fore
    membranes.append(K.web(fore[0], fore[1], 2))
    front = rib(f"Sickle{k}", f"Side{k}", [K.along(side, 0.63)[0], P(40.0, -34.0), P(54.0, -52.0), P(60.0, -76.0)], (2.6, 0.5), 3.8, sway=dict(BEAT, amp=4.0))          # the sickle
    back = rib(f"Hollow{k}", f"Side{k}", [K.along(side, 0.70)[0], P(28.0, -44.0), P(44.0, -56.0), P(60.0, -76.0)], (1.6, 0.5), 4.4, sway=dict(BEAT, amp=4.0))
    limbs += [front, back]
    membranes.append(K.web(front, back, 2))
    prisms += K.plates(front, (0.42,), (0.5, 1.8, 4.6))
    for j in range(5):          # a row of little flags
        e = K.along(side, 0.755 + 0.045 * j)[0]
        r0, z0 = K.rz(e)[0], e[2] + S
        limbs.append(rib(f"Flag{k}_{j}", f"Side{k}", [e, P(r0 + 6.4 - 0.5 * j, z0 - 6.0)], (2.6, 0.3), 5.0))
    horn = rib(f"Horn{k}", f"Side{k}", [K.along(side, 0.985)[0], P(16.0, -96.0), P(36.0, -106.0), P(54.0, -124.0)], (3.2, 0.5), 3.6, sway=BEAT)          # a new moon
    hem = rib(f"Hem{k}", f"Side{k}", [K.along(side, 0.985)[0], P(13.0, -103.0), P(32.0, -112.0), P(54.0, -124.0)], (1.6, 0.5), 4.2, sway=BEAT)
    limbs += [horn, hem]
    membranes.append(K.web(horn, hem, 2))
    prisms += K.plates(horn, (0.36, 0.64), (0.5, 1.8, 4.6))
    flank = rib(f"Case{k}", None, [Q(1.8, 32.4), Q(13.0, 18.0), Q(14.0, -4.0), Q(8.0, -44.0), Q(2.6, -72.0), Q(5.6, -84.0), Q(1.4, -95.0)], (2.0, 1.4), 5.0)          # and the keel on the stalk
    limbs.append(flank)
    blade = [rib(f"Blade{k}_{j}", f"Case{k}", [K.along(flank, t)[0], Q(r, z), Q(37.0, -22.0)], (1.8, 0.5), 4.4) for j, (t, r, z) in enumerate(((0.16, 27.0, 2.0), (0.24, 23.0, -7.0)))]
    limbs += blade
    membranes.append(K.web(blade[0], blade[1], 2))
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 27.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "Gill{k}", "Blade{k}_0", "Blade{k}_1"] + [f"Flag{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "it may never stop, so it did not.", grow=[("stream", "Horn{k}", 0.95, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "it runs warm.", grow=[("blade", "Sickle{k}", 0.95, (1.0, 0.0, -0.3), 9.0)], thorns=["Flag{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "two hundred kilos of one idea.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "there is an ocean in the way. There was.", grow=[("thread", "Horn{k}", 0.95, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Thunnus",
    "premise": "Two hundred kilos of one idea, which is forward.",
    "role": "predator",
    "symmetry": N,
    "lead": 39.0,
    "sway_hz": 2.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Yellowfin tuna (Thunnus albacares)", "kept": ["a deep smooth body pointed at both ends", "a long sickle fin, then a row of little flags", "a crescent tail on a stalk no thicker than a wrist"],
              "changed": ["the sickle above and the sickle below are alike, as they very nearly are in life", "a sting behind the crescent"], "vessel": "no hull may never stop"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 38.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 2.4, "speed_ease": 1.4, "feel": "Forward. Forward. Forward."},
}
