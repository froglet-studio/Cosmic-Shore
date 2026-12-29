"""The Aurelia: a moon jelly, a pale round plate with four horseshoes in the middle and a hem of fine short hairs.

THE REAL ANIMAL (Aurelia aurita): it is ninety-five parts water and does very well on the rest.
THE HYPERSEA'S: N = 4, flying crown first. The Nettle is a deep bell with long whips; this is a saucer with a fringe.

PRISMS: 1 on each horseshoe and 3 round the hem of each quarter (16) + a sting on each lip (4) = 20.
MOTION (science): the hem pulls in and lets go, and the four lips trail after.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 4, 16.0


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -6.0], [0, 0, -11.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)
limbs, membranes, prisms = [], [], []

TAU = 2 * math.pi
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    ARC = lambda r, z, m, a=a: [K.polar(r, a + u / m * TAU / N, z) for u in range(m + 1)]          # from this part round to the next
    PULL = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.2, "pow": 1.6}
    ray = rib(f"Ray{k}", None, [P(1.6, -1.9), P(12.0, -3.2), P(24.0, -7.0), P(33.0, -12.6), P(37.0, -18.0)], (1.1, 1.2), 2.4)
    hem = rib(f"Hem{k}", f"Ray{k}", ARC(37.0, -18.0, 8), (2.2, 2.2), 2.4)          # a quarter of the rim
    band = rib(f"Band{k}", f"Ray{k}", [K.along(ray, 0.605)[0]] + ARC(25.0, -7.5, 6)[1:], (0.8, 0.8), 2.6)
    limbs += [ray, hem, band]
    membranes.append(K.web(band, hem, 7))          # the skirt; the crown stays clear so the horseshoes show
    b = a + TAU / N / 2          # a horseshoe in the middle of the quarter, open towards the heart
    bow = []
    for i in range(11):
        q = -2.5 + 5.0 * i / 10
        x, y = 14.0 + 7.4 * math.cos(q), 8.0 * math.sin(q)
        bow.append(K.polar(math.hypot(x, y), b + math.atan2(y, x), -5.4))
    arch = rib(f"Horseshoe{k}", f"Band{k}", [K.along(band, 0.5)[0]] + bow[5:], (3.4, 3.4), 1.5)
    twin = rib(f"Horseshoe{k}T", f"Band{k}", [K.along(band, 0.5)[0]] + bow[5::-1], (3.4, 3.4), 1.5)
    limbs += [arch, twin]
    membranes.append(K.web(arch, twin, 3))
    for j in range(7):          # hairs, short, all the way round
        c = a + (j + 0.5) / 7 * TAU / N
        limbs.append(rib(f"Hair{k}_{j}", f"Hem{k}", [K.along(hem, (j + 0.5) / 7)[0], K.polar(39.6, c, -23.0), K.polar(38.6, c, -29.0)], (0.8, 0.5), 2.4, sway=dict(PULL, phase=0.5 * j)))
    lip = rib(f"Lip{k}", "Core", [[0, 0, -8.0], P(4.0, -13.0), P(8.0, -20.0), P(12.0, -30.0), P(12.4, -40.0), P(10.6, -48.0)], (2.6, 1.2), 2.2, sway={"dir": [-math.sin(a), math.cos(a), 0], "amp": 4.0, "waves": 0.8, "pow": 1.4})
    limbs.append(lip)
    prisms += K.plates(arch, (0.55,), (0.6, 2.0, 3.6)) + K.plates(hem, (0.18, 0.5, 0.82), (0.6, 2.0, 4.0))
    p = K.along(lip, 1.0)[0]
    prisms.append({"name": f"Sting{k}", "spindle": lip["name"], "kind": "danger", "role": "stinger", "at": [round(p[0], 4), round(p[1], 4), round(p[2] - 1.6, 3)], "size": [0.5, 0.5, 4.6], "axis": [0.0, 0.0, -1.0]})

SKIN = ["Horseshoe{k}", "Horseshoe{k}T", "Band{k}", "Ray{k}"] + [f"Hair{{k}}_{j}" for j in range(7)]
FORMS = {
    "Time": K.form(limbs, N, "the hem lets go and the moon rises.", grow=[("stream", "Hair{k}_3", 0.7, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "the pale ones sting too.", grow=[("blade", "Hem{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Ray{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a full moon.", grow=[("prop", "Hem{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "very thin, very wide, and in no hurry.", grow=[("thread", "Hair{k}_1", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Aurelia",
    "premise": "It has four horseshoes and no horse.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 3.0,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Moon jelly (Aurelia aurita)", "kept": ["four horseshoes in the crown", "a broad shallow saucer", "a hem of fine short hairs", "four trailing lips"],
              "changed": ["it flies crown first, so there is no up", "each lip ends in a sting"], "vessel": "no hull is a saucer of glass"},
    "spindles": [core] + limbs,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Pull in the hem, let go, drift. That is the whole of it."},
}
