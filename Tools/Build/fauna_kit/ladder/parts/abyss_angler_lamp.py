"""AbyssAnglerLamp: the Lantern Maw's lamp: a great glowing globe hung from the end of the rod, its crystal the
light at its heart, a crown of short glowing threads round its lower pole and two long lures trailing below.

THE REAL ANIMAL (Ceratioidei): the esca, a bulb at the rod's tip full of symbiotic luminous bacteria (Enterobacter-
like Photobacterium relatives); light leaves through a pore and is shaded by pigment, and in many species the esca
carries filaments and appendages the fish twitches to mimic a small animal (Pietsch 2009; from memory, not looked up).
THE HYPERSEA'S: the lamp is the signature, so it is exaggerated: a globe a quarter as wide as the maw, a woven ball
of six bright meridians, the crystal at its centre (the light IS the Etherion), and its threads let out below.
"""
from _env import K, member, math

N = 2
RL = 8.0         # the lamp's radius at scale 1
prisms, membranes, limbs = [], [], []
glow = {"bright": [1.0, 1.0], "waves": 2.0}
pulse = {"dir": "radial", "amp": 0.5, "waves": 0.3}
wick = K.grown("Wick", None, [[0, 0, 1.4], [0, 0, 4.0], [0, 0, RL]], girth=(0.8, 0.8), design="core", step=1.4,
               sway={"dir": [1, 0, 0], "amp": 0.2, "waves": 0.2})
limbs.append(wick)
MER = [90.0, 30.0, 150.0]
for k in range(N):
    for j, a0 in enumerate(MER):
        a = math.radians(a0 + 180.0 * k)
        pts = [[0, 0, RL]] + [K.polar(RL * math.sin(t), a, RL * math.cos(t)) for t in [math.radians(d) for d in (25, 55, 90, 125, 155)]] + [[0, 0, -RL]]
        m = K.grown(f"Meridian{j}_{k}", "Wick", pts, girth=(0.55, 0.55), design="rib", section=2, step=1.5, glow=glow,
                    sway=dict(pulse, phase=0.2 * j))
        limbs.append(m)
        for i, t in enumerate((0.67, 0.86)):
            at, axis = K.along(m, t)
            prisms.append({"name": f"Glow{j}_{k}{i}", "spindle": m["name"], "kind": "health", "at": at, "size": [0.5, 1.2, 2.4], "axis": axis})
ring = sorted(((a0 + 180.0 * k) % 360.0, f"Meridian{j}_{k}") for k in range(N) for j, a0 in enumerate(MER))
for i, (_, a) in enumerate(ring):
    membranes.append({"name": f"Shade{i}", "a": a, "b": ring[(i + 1) % len(ring)][1], "across": 3})
# the lures: two long threads let out from the lower pole, curling a little apart, and a short glowing crown
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    lure = K.grown(f"Lure{k}", f"Meridian0_{k}", [[0, 0, -RL], P(2.0, -RL - 4.0), P(4.5, -RL - 9.0), P(4.0, -RL - 14.0), P(1.8, -RL - 18.0)],
                   girth=(0.5, 0.1), design="tendril", step=1.4, glow={"bright": [1.0, 0.3], "waves": 3.0},
                   sway={"dir": "tangent", "amp": 2.0, "waves": 1.0, "pow": 1.3, "phase": 0.6 * k})
    limbs.append(lure)
    for i, t in enumerate((0.3, 0.62)):
        at, axis = K.along(lure, t)
        prisms.append({"name": f"Bait{k}{i}", "spindle": lure["name"], "kind": "health", "at": at, "size": [0.5, 0.8, 2.0], "axis": axis})
for k, a in enumerate(K.angles(4, phase=45.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    limbs.append(K.grown(f"Flicker{k}", "Meridian0_0" if k % 2 == 0 else "Meridian0_1", [[0, 0, -RL], P(2.6, -RL - 1.6), P(4.2, -RL - 4.0)],
                         girth=(0.35, 0.1), design="vein", glow={"bright": [1.0, 0.5], "waves": 2.0},
                         sway={"dir": "radial", "amp": 0.8, "waves": 0.5, "phase": 0.4 * k}))

PART = member("AbyssAnglerLamp", N, limbs, prisms, membranes,
              premise="The Lantern Maw's lamp: a great glowing globe at the rod's end, the light at its heart its Etherion, threads let out below.",
              feel="It glows, twitches and draws everything in.", rear=RL)
