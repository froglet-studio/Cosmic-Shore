"""CuttlefishFore: the nose band of the Lantern Cuttle's shield: the oval's rounded front, where the fin skirt wraps
right round from one side to the other so the hem rings the nose.

THE REAL ANIMAL (Sepia): the fins run nearly the mantle's whole length and almost meet over the front; here they DO
meet (exaggerated), so from above the skirt is one ring broken only by the arms. Its crystal sits at the nose.
"""
from cuttlefish_mantle import band

PART = band("CuttlefishFore", -0.03, 0.26, -0.03, plates=[(0, 0.6), (0, 0.9), (1, 0.75), (2, 0.75), (3, 0.7)],
            frills=[0.15, 0.4, 0.65, 0.9], nose=True,
            prem="The nose of the Lantern Cuttle's shield, where the rippling skirt rings round the front.")
