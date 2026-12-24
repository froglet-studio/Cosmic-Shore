"""MantaWhip: one reach of the star manta's tail: a thin whip, the last reach tipped with a sting.

THE REAL ANIMAL: a manta's tail is thin and whip-like, about as long as the disc; unlike its stingray relatives the
giant manta carries no working barb, though a vestigial spine sits at the tail's root in some (from memory, not looked up).
THE HYPERSEA'S: three reaches of lash, each TAPER the scale of the one before, with a fine fin of membrane along both
sides (N = 2, in the icon plane); deliberately bonkers: the last reach carries a long skinny danger prism, the
colony's sting, as every celestial body's ends do.
"""
from _env import K, member

N = 2
L = 60.0
R = 2.2            # the fin's half-width at the front
TAPER = 0.8        # its width at the end over its front: the next reach's scale over this one's


def whip(name, sting=False, premise="A reach of the star manta's whip tail.", feel="It trails and lashes."):
    prisms, membranes, limbs = [], [], []
    lashing = {"dir": [1, 0, 0], "amp": 2.0, "waves": 0.6, "pow": 1.4}
    lash = K.grown("Lash", None, [[0, 0, 2.6], [0, 0, -18.0], [0, 0, -40.0], [0, 0, -L]], girth=(0.7, 0.5), design="whip", step=1.8, sway=lashing)
    limbs.append(lash)
    for k, a in enumerate(K.angles(N, phase=0.0)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        edge = K.grown(f"Fin{k}", "Lash", [[0, 0, 1.0], P(0.8 * R, -2.0), P(R, -8.0), P(R * (1 + TAPER) / 2, -L * 0.5), P(R * TAPER, -L)],
                       girth=(0.35, 0.25), design="frond", step=1.8, sway=dict(lashing, phase=0.4))
        limbs.append(edge)
        membranes.append({"name": f"Web{k}", "a": "Lash", "b": f"Fin{k}", "across": 2})
        for i, t in enumerate((0.3, 0.55, 0.8)):
            at, axis = K.along(edge, t)
            prisms.append({"name": f"Bead{k}{i}", "spindle": edge["name"], "kind": "health", "at": at, "size": [0.5, 1.0, 3.0], "axis": axis})
    if sting:
        tip = K.grown("Barb", "Lash", [[0, 0, -L], [0, 0, -L - 6.0], [0, 0, -L - 14.0]], girth=(0.4, 0.15), design="whip", step=1.4, sway=dict(lashing, amp=0.8))
        limbs.append(tip)
        prisms.append({"name": "Sting", "spindle": "Barb", "kind": "danger", "role": "stinger", "at": [0, 0, -L - 9.0], "size": [0.5, 0.5, 9.0], "axis": [0, 0, 1]})
    return member(name, N, limbs, prisms, membranes, premise=premise, feel=feel, rear=L, nest=2.0)


PART = whip("MantaWhip")
