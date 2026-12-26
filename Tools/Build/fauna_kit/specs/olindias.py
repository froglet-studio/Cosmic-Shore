"""The Olindias: the flower hat jelly, pinstriped, with curls round the brim.

THE REAL ANIMAL (Olindias formosus): it lives one season, eats a whole fish at a time, and grows and shrinks its curls as it likes.
THE HYPERSEA'S: N = 8, crown first. A low striped bell; round its edge short stalks, every one wound into a curl with a bright bead at the end; a few long plain ones trail below.

PRISMS: 1 on each stripe (8) + 1 sting = 9.
MOTION (science): the bell closes slowly and the curls bob, never together.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 8, 44.0
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -30.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 30.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

TAU = 2 * math.pi
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    pulse = {"dir": [math.cos(a), math.sin(a), 0], "amp": 2.0, "waves": 0.2, "pow": 1.8}
    ray = rib(f"Ray{k}", None, [P(1.6, -1.9), P(12.0, -2.8), P(23.0, -7.0), P(30.0, -14.0), P(33.0, -22.0)], (1.8, 1.4), 2.4, sway=pulse)          # a stripe of the bell
    limbs.append(ray)
    hem = rib(f"Ring{k}_0", f"Ray{k}", [K.along(ray, 0.99)[0]] + [K.polar(33.0, a + u * TAU / N, -22.0) for u in (0.25, 0.5, 0.75, 1.0)], (1.6, 1.6), 2.8)
    limbs.append(hem)
    pin = rib(f"Pin{k}", f"Ring{k}_0", [K.along(hem, 0.5)[0], K.polar(29.0, a + 0.5 * TAU / N, -14.6), K.polar(20.0, a + 0.5 * TAU / N, -6.4)], (1.0, 0.7), 2.8)          # the finer stripe between
    limbs.append(pin)
    for j in range(3):          # curls: out, and wound up, a bead at the end
        c = a + (j + 0.5) / 3 * TAU / N
        root = K.along(hem, (j + 0.5) / 3)[0]
        far = (17.0, 12.0, 15.0)[j]
        rr = (4.4, 3.6, 4.0)[j]
        bob = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.3, "pow": 1.6, "phase": 1.7 * j + c}
        zc = -22.0 + (3.0, -5.0, -1.0)[j]
        coil = [K.polar(33.0 + far + rr * (1 - 0.055 * u) * math.cos(-1.5 + u * TAU / 8), c, zc + rr + rr * (1 - 0.055 * u) * math.sin(-1.5 + u * TAU / 8)) for u in range(11)]
        limbs.append(rib(f"Curl{k}_{j}", f"Ring{k}_0", [root, K.polar(33.0 + 0.45 * far, c, zc - 0.6)] + coil, (0.9, 1.5), 2.2, sway=bob))
    trail = rib(f"Trail{k}", f"Ray{k}", [K.along(ray, 0.97)[0], P(33.0, -34.0), P(30.0, -48.0), P(31.0, -62.0)], (1.2, 0.6), 3.0, sway=dict(pulse, amp=5.0, waves=0.8))
    limbs.append(trail)
    prisms += K.plates(ray, (0.60,), (0.6, 2.2, 4.4))
for k in range(N):
    membranes.append(K.web(f"Ray{k}", f"Ray{(k + 1) % N}", 2))
prisms.append(K.sting(tail, -LONG - 29.6, 5.0))
SKIN = ["Ring{k}_0", "Pin{k}", "Trail{k}"] + [f"Curl{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "the hat is on. The curls are still being done.", grow=[("stream", "Trail{k}", 0.6, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "everybody touches the hat once.", grow=[("blade", "Ray{k}", 0.6, (1.0, 0.0, -0.3), 8.0)], thorns=["Ring{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a hat with a whole fish in it.", grow=[("prop", "Ring{k}_0", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "curls, and then further curls.", grow=[("thread", "Trail{k}", 0.7, (1.0, 0.0, 0.3), 14.0)]),
}


SPEC = {
    "species": "Olindias",
    "premise": "It dressed for one summer and it means to wear all of it.",
    "role": "predator",
    "symmetry": N,
    "lead": 3.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Flower hat jelly (Olindias formosus)", "kept": ["short stalks round the brim, each wound into a curl", "a low striped bell", "beads on the curls"],
              "changed": ["it flies crown first, so there is no up", "one sting below the middle"], "vessel": "no hull wears a hat"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Close, coast, and let the curls settle."},
}
