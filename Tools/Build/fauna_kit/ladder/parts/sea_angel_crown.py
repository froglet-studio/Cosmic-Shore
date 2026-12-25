"""SeaAngelCrown: the halo angel's feeding cones, everted: six hooked cones that open from its mouth like a crown.

THE REAL ANIMAL (Clione limacina): it hunts one prey, the shelled pteropod Limacina; when it strikes, three pairs of
buccal cones shoot out of the head and grip the shell (Hermans and Satterlie 1992; Conover and Lalli 1972, on
Clione feeding; from memory, not looked up). A stranger who has seen one remembers the cones.
THE HYPERSEA'S: the cones held open all the time, larger than the animal's and fanned six ways round the travel axis
(N = 6) so from ahead they are a star and from above a crown at the very front. Set facing the tail by the colony,
so the cones reach ahead of the head while their prisms trail the crystal as the law asks.
"""
from _env import K, member

N = 6
L = 12.0
prisms, membranes, limbs = [], [], []
grip = {"dir": "radial", "amp": 1.0, "waves": 0.5, "pow": 1.3}
hub = K.grown("Hub", None, [[0, 0, 0.0], [0, 0, -2.0], [0, 0, -4.0]], girth=(0.8, 0.6), design="rib", step=1.0,
              sway={"dir": [0, 1, 0], "amp": 0.2, "waves": 0.3})
limbs.append(hub)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, da=0.0, a=a: K.polar(r, a + da, z)
    lead = K.grown(f"Cone{k}", "Hub", [[0, 0, -2.0], P(3.4, -2.8, -0.26), P(8.6, -5.6, -0.2), P(14.0, -9.0, -0.1), P(18.0, -L, 0.0)],
                   girth=(0.7, 0.3), design="spar", step=1.4, sway=dict(grip, phase=0.1 * k))
    hind = K.grown(f"ConeHind{k}", "Hub", [[0, 0, -2.0], P(3.4, -2.8, 0.26), P(8.6, -5.6, 0.2), P(14.0, -9.0, 0.1), P(18.0, -L, 0.0)],
                   girth=(0.5, 0.3), design="vein", step=1.4, sway=dict(grip, phase=0.1 * k + 0.2))
    hook = K.grown(f"Hook{k}", f"Cone{k}", [P(18.0, -L), P(19.6, -L - 1.4), P(21.6, -L - 1.0)], girth=(0.5, 0.3), design="spar", step=0.9,
                   sway=dict(grip, amp=0.4))
    limbs += [lead, hind, hook]
    membranes.append({"name": f"Cone{k}", "a": lead["name"], "b": hind["name"], "across": 2})
    at, axis = K.along(lead, 0.66)
    prisms.append({"name": f"Cone{k}", "spindle": lead["name"], "kind": "health", "at": at, "size": [0.5, 1.6, 2.6], "axis": axis})

PART = member("SeaAngelCrown", N, limbs, prisms, membranes,
              premise="The halo angel's feeding cones, held open: six hooked cones round its mouth like a crown.",
              feel="Opens wide and snaps shut on its prey.", rear=L, nest=0.0)
