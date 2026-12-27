"""The Gharial: a snout as thin as a stick with a round knob on the end of it, set all the way along with small even teeth, then suddenly a wide low face, a back of plates and a very long sawn tail.

THE REAL ANIMAL (Gavialis gangeticus): the knob on the old males is a pot, a ghara, and they hum through it.
THE HYPERSEA'S: N = 2, seen from above. The Crocodile's snout is a third of this one's length and three times as wide.

PRISMS: 4 on the flanks and 1 on the hind limb a side, + 1 sting = 11.
MOTION (science): it lies still and sweeps the snout sideways; swimming, the tail does everything.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 52.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -17.0], [0, 0, -34.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

BEND = {"dir": [0, 1, 0], "amp": 2.2, "waves": 0.6, "pow": 1.8}
SWEEP = {"dir": [0, 1, 0], "amp": 7.0, "waves": 0.8, "pow": 1.6}
S = 12.0
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 25.0], [0, 0, -LONG - 52.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWEEP)
limbs, membranes, prisms = [], [], []
rope = tail
tail = K.grown("Tip", "Tail", [[0, 0, -LONG - 52.0], [0, 0, -LONG - 56.0], [0, 0, -LONG - 60.0]], girth=(0.4, 0.2), design="spar", step=2.0, sway=SWEEP)
limbs.append(rope)
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    W = lambda r, z, a=a: K.polar(r, a, z)
    OUT = [round(v, 6) for v in K.polar(1.0, a, 0.0)]
    snout = rib(f"Snout{k}", None, [P(1.9, 11.0), P(1.7, 18.0), P(1.6, 25.0), P(1.7, 29.0), P(3.3, 31.0), P(3.5, 33.4), P(2.2, 35.6), P(0.2, 36.2)], (1.1, 0.9), 1.6,
                barbs={"count": 9, "length": [2.0, 1.7], "angle": 80.0, "sides": 1, "dir": OUT, "from": 0.02, "to": 0.62, "flutter": 0.0})
    cap = rib(f"Cap{k}", None, [P(1.9, 11.0), P(2.3, 6.0), P(3.4, 2.4), P(7.4, -0.8), P(8.8, -5.0), P(8.2, -9.6), P(6.2, -11.0), P(0.5, -11.6)], (1.3, 1.1), 1.6)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.50)[0]] + [P(*q) for q in loop(5.0, -3.6, 1.3, 1.5, 8)], (1.4, 1.3), 1.0)
    limbs += [snout, cap, lamp]
    side = rib(f"Side{k}", "Core", [W(0.5, -23.0), W(5.6, -24.6), W(9.0, -31.0), W(9.6, -39.0), W(7.4, -47.0), W(4.8, -53.0)], (1.3, 1.0), 2.2, sway=BEND)
    limbs.append(side)
    for j in range(5):
        z = -28.6 - 5.0 * j
        s = min((i / 200 for i in range(20, 198)), key=lambda s: abs(K.along(side, s)[0][2] - z))
        r = K.rz(K.along(side, s)[0])[0]
        limbs.append(rib(f"Band{k}_{j}", f"Side{k}", [K.along(side, s)[0], W(r * 0.66, z - 1.2), W(r * 0.62, z + 0.6), W(r * 0.30, z - 1.2), W(0.3, z - 0.2)], (1.1, 0.8), 1.8, sway=BEND))
    hem = rib(f"Hem{k}", f"Side{k}", [W(4.8, -53.0), W(4.6, -64.0), W(3.6, -78.0), W(2.2, -92.0), W(0.3, -103.0)], (0.9, 0.5), 3.0, sway=SWEEP,
              barbs={"count": 13, "length": [3.4, 1.6], "angle": 55.0, "sides": 1, "dir": OUT, "from": 0.0, "to": 0.95, "flutter": 0.0})
    limbs.append(hem)
    fore = K.pawed(f"Fore{k}", side, (0.20, 0.30), [(14.0, -33.0), (17.6, -37.0), (20.4, -36.0)], a, widths=(1.7, 1.2, 1.3), claws=4, step=2.4, reach=2.6, sway=FORE)
    hind = K.pawed(f"Hind{k}", side, (0.76, 0.88), [(14.6, -49.6), (19.6, -54.6), (22.8, -59.0)], a, widths=(2.3, 1.5, 1.7), claws=4, step=2.4, reach=3.2, sway=HIND)
    limbs += fore + hind
    prisms += K.plates(side, (0.30, 0.44, 0.58, 0.72), (0.5, 1.6, 3.4)) + K.plates(hind[0], (0.18,), (0.5, 1.6, 3.2))
membranes += [K.web("Cap0", "Cap1", 2), K.web("Hem0", "Hem1", 3)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}", f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 59.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Band{{k}}_{j}" for j in range(5)]

K.stout_all(["Snout#", "Side#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "one sideways flick, and the fish is already gone.", grow=[("stream", "Hind{k}", 0.45, (0.5, 0.0, -1.0), 30.0)]),
    "Charge": K.form(limbs, N, "every tooth of a very long comb.", grow=[("blade", "Side{k}", 0.4, (1.0, 0.0, -0.3), 6.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a bank of sand with a pot on it.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 6.0)]),
    "Space": K.form(limbs, N, "it hums, and the whole river hums back.", grow=[("thread", "Hind{k}", 0.5, (1.0, 0.0, 0.3), 26.0)]),
}


SPEC = {
    "species": "Gharial",
    "premise": "A snout as thin as a stick with a round pot on the end, lined with small even teeth, and a long sawn tail. The pot is for humming.",
    "role": "predator",
    "symmetry": N,
    "lead": 24.2,
    "sway_hz": 0.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Gharial (Gavialis gangeticus)", "kept": ["the stick of a snout and its knob", "small even teeth", "a sawn tail", "short splayed limbs"],
              "changed": ["no up: two faces the same", "a sting past the tail"], "vessel": "no hull has a snout"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 3.6, "speed_ease": 1.4, "feel": "A long quiet glide, and a flick of the whole front of you."},
}
