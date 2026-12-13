"""LunaMothEyespot: the wing panel that carries the eyespot: the same sector of the fan as a panel, with a ringed
window in it.

THE REAL ANIMAL: each of the luna moth's four wings carries one eyespot near its middle: a clear window ringed with
yellow, black and maroon (from memory, not looked up); eyespots startle and deflect predators.
THE HYPERSEA'S: the ring stands on the spar (N = 2: half a ring each side), a pupil inside it, and the annulus between
pupil and ring is left OPEN, a window onto the sea; the ring's prisms take the member's domain colour, so the spots are
the wing's coloured jewels. Deliberately big: the ring fills most of the sector's width at its middle.
"""
import math

from _env import K, member

N = 2
D = 30.0           # the same sector as parts/luna_moth_panel.py, so it slots into a ray in a panel's place
L = 60.0
T = 0.4
NEST = 1.0
ZC = -0.52 * L     # the ring's centre on the spar
RHO = 20.0         # the ring's radius (the sector's half-width there is about 24)
PUP = 8.0          # the pupil's radius
prisms, membranes, limbs = [], [], []
flap = {"dir": [0, 1, 0], "amp": 1.0, "waves": 0.5, "pow": 1.4}
w = lambda z: T * (D - z)
spar = K.grown("Spar", None, [[0, 0, 2.6], [0, 0, -15.0], [0, 0, -32.0], [0, 0, -L]], girth=(1.1, 0.9), design="spar", step=2.6, sway=flap)
limbs.append(spar)


def arc(rad, a, n=7):
    """Half a circle of radius rad round (0, 0, ZC), on the side at angle a, from its front to its back."""
    return [K.polar(rad * math.sin(math.pi * i / (n - 1)), a, ZC + rad * math.cos(math.pi * i / (n - 1))) for i in range(n)]


for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    ring = K.grown(f"Ring{k}", "Spar", arc(RHO, a), girth=(1.0, 1.0), design="spar", step=2.2, sway=dict(flap, phase=0.3))
    pupil = K.grown(f"Pupil{k}", "Spar", arc(PUP, a, 5), girth=(0.7, 0.7), design="vein", step=1.6, sway=dict(flap, phase=0.3))
    rim = K.grown(f"Rim{k}", "Spar", [[0, 0, 2.4], P(w(0) * 0.6, NEST + 1.0), P(w(0), NEST), P(w(-L * 0.5), -L * 0.5), P(w(-L), -L)],
                  girth=(0.45, 0.35), design="vein", step=3.0, sway=dict(flap, phase=0.8))
    limbs += [ring, pupil, rim]
    membranes.append({"name": f"Pupil{k}", "a": "Spar", "b": f"Pupil{k}", "across": 2})
    membranes.append({"name": f"Web{k}", "a": "Spar", "b": f"Rim{k}", "across": 3})
    for i, t in enumerate((0.08, 0.2, 0.32, 0.44, 0.56, 0.68, 0.8, 0.92)):
        at, axis = K.along(ring, t)
        prisms.append({"name": f"Ring{k}{i}", "spindle": ring["name"], "kind": "health", "at": at, "size": [0.8, 3.0, 5.2], "axis": axis})
    for i, t in enumerate((0.3, 0.7)):
        at, axis = K.along(pupil, t)
        prisms.append({"name": f"Pupil{k}{i}", "spindle": pupil["name"], "kind": "health", "at": at, "size": [0.8, 3.0, 4.4], "axis": axis})

PART = member("LunaMothEyespot", N, limbs, prisms, membranes,
              premise="The luna moth's eyespot panel: a ringed window in the wing, its ring the domain's colour.",
              feel="It stares back.", rear=L, nest=NEST)
