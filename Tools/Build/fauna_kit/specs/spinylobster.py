"""The Spiny Lobster: no claws at all, only two enormous thorny whips swept back past its tail, and a jointed tail that ends in a wide fan.

THE REAL ANIMAL (Panulirus argus): in autumn hundreds of them walk across the sea floor in single file, each one touching the one in front.
THE HYPERSEA'S: N = 2, seen from above. The Crayfish is all pincers; this one gave them up and put everything into the whips.

PRISMS: 1 on the whip, 2 down the shell and 1 on the tail a side, + 1 sting = 9.
MOTION (science): the whips sweep and return; one flick of the fan and it is gone backwards.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 58.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -19.0], [0, 0, -38.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

LASH = {"dir": [1, 0, 0.3], "amp": 5.0, "waves": 0.5, "pow": 1.5}
STEP = {"dir": [0.2, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.3}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
FAN = {"dir": [1, 0, 0], "amp": 2.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 30.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 5.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    shell = rib(f"Shell{k}", None, [P(2.0, 3.2), P(5.4, 3.6), P(8.0, -1.0), P(9.2, -8.0), P(9.4, -17.0), P(8.0, -24.0), P(0.4, -25.4)], (2.0, 1.6), 1.9)
    horn = rib(f"Horn{k}", None, [P(2.0, 3.2), P(3.0, 7.0), P(5.8, 10.6)], (1.6, 0.5), 1.6)          # the two thorns over the eyes
    lamp = rib(f"Lamp{k}", f"Shell{k}", [K.along(shell, 0.08)[0]] + [P(*q) for q in loop(7.4, 6.0, 1.6, 1.6, 9)], (1.6, 1.5), 1.0)
    limbs += [shell, horn, lamp]
    butt = rib(f"Butt{k}", f"Shell{k}", [K.along(shell, 0.12)[0], P(11.0, 5.4), P(15.4, 6.4), P(19.0, 3.4), P(17.0, 0.4), P(12.0, 1.6), K.along(shell, 0.20)[0]], (2.0, 1.6), 1.8, sway=STILL)          # the thick root of the whip
    whip = rib(f"Lash{k}", f"Butt{k}", [min((K.along(butt, i / 60)[0] for i in range(61)), key=lambda p: math.dist(p, P(19.0, 3.4))), P(27.0, 1.0), P(35.0, -8.0), P(40.0, -24.0), P(41.0, -44.0), P(38.0, -66.0), P(32.0, -84.0)], (2.4, 0.5), 2.6, sway=LASH)
    limbs += [butt, whip]
    for j in range(9):          # thorns down the whip
        s = 0.10 + 0.075 * j
        q, w = K.rz(K.along(whip, s)[0]), K.rz(K.along(whip, s + 0.04)[0])
        l = math.hypot(w[0] - q[0], w[1] - q[1])
        m = 1 if j % 2 else -1
        limbs.append(rib(f"Thorn{k}_{j}", f"Lash{k}", [K.along(whip, s)[0], P(q[0] - m * (w[1] - q[1]) / l * 1.9, q[1] + S + m * (w[0] - q[0]) / l * 1.9)], (0.8, 0.3), 1.6, sway=STILL))
    small = rib(f"Feeler{k}", f"Horn{k}", [K.along(horn, 0.45)[0], P(6.6, 12.6), P(11.0, 16.0), P(15.6, 16.6)], (0.9, 0.5), 1.8, sway=FORE)
    limbs.append(small)
    drum = rib(f"Drum{k}", f"Shell{k}", [K.along(shell, 0.78)[0], P(7.8, -30.0), P(7.2, -39.0), P(6.0, -48.0), P(4.6, -54.0)], (1.8, 1.4), 2.0)
    limbs.append(drum)
    for j in range(5):          # the plates of the tail, each with a hooked end
        z = -28.0 - 5.6 * j
        w = 7.9 - 0.55 * j
        limbs.append(rib(f"Hoop{k}_{j}", "Core", [P(0.2, z), P(w * 0.6, z - 0.2), P(w + 0.6, z - 1.4), P(w + 2.2, z - 4.0)], (1.4, 0.7), 1.9, sway=STILL))
    for j, pts in enumerate((((8.0, -57.0), (13.0, -61.0), (14.0, -66.0), (10.6, -69.0), (6.4, -64.0)), ((5.0, -60.0), (7.0, -66.0), (6.6, -71.6), (3.0, -72.0), (2.4, -64.0)))):          # the fan, two blades a side
        limbs.append(rib(f"Fan{k}_{j}", f"Drum{k}", [K.along(drum, 0.96)[0]] + [P(*q) for q in pts] + [K.along(drum, 0.985)[0]], (1.3, 1.0), 2.0, sway=FAN))
        mid = pts[2]
        limbs.append(rib(f"Ray{k}_{j}", f"Drum{k}", [K.along(drum, 0.97)[0], P((4.6 + mid[0]) / 2 + 0.4, (-54.0 + mid[1]) / 2), P(mid[0] - 1.4, mid[1])], (0.8, 0.6), 2.2, sway=FAN))
    for j, (s, pts) in enumerate(((0.34, ((17.0, -4.0), (23.0, -7.6), (26.0, -14.0))), (0.44, ((18.0, -11.0), (25.0, -17.0), (27.0, -25.0))), (0.55, ((17.6, -18.6), (23.6, -26.0), (25.0, -35.0))), (0.66, ((15.4, -25.6), (20.0, -34.0), (20.6, -43.0))))):
        limbs += K.leg(f"Stilt{k}_{j}", shell, s, [(r, z - S) for r, z in pts], a, wide=0.8, hook=1.4, lift=0.10, sway=dict(STEP, phase=0.8 * j))
    prisms += K.plates(whip, (0.22,), (0.5, 1.5, 4.0)) + K.plates(shell, (0.42, 0.62), (0.5, 1.7, 3.8)) + K.plates(drum, (0.55,), (0.5, 1.6, 3.6))
membranes += [K.web("Shell0", "Shell1", 3), K.web("Drum0", "Drum1", 2)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Butt{k}", f"Fan{k}_0", f"Fan{k}_1",):
        K.fill(outline, limbs, membranes, prisms, across=2, every=9.0)
prisms.append(K.sting(tail, -LONG - 29.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Thorn{{k}}_{j}" for j in range(9)] + [f"Hoop{{k}}_{j}" for j in range(5)] + [f"Ray{{k}}_{j}" for j in range(2)] + [f"Stilt{{k}}_{j}Hook" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "nothing moves but the whips. Then everything, backwards.", grow=[("stream", "Lash{k}", 0.6, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "it creaks at you first. That is a courtesy.", grow=[("blade", "Shell{k}", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Lash{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a suit of armour with a tail that means it.", grow=[("prop", "Shell{k}", 0.4, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "it can feel you from over there.", grow=[("thread", "Lash{k}", 0.8, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "SpinyLobster",
    "premise": "It has no claws and has never once felt the lack.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.6,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Caribbean spiny lobster (Panulirus argus)", "kept": ["two thorny whips longer than its body", "no claws", "a wide tail fan"],
              "changed": ["the whips swept back", "no up: two faces the same", "a sting past the fan"], "vessel": "no hull feels its way with whips"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 4.2, "speed_ease": 1.4, "feel": "Cruise slow with the whips out. One flick takes you away."},
}
