"""CuttlefishAft: the rear band of the Lantern Cuttle's shield, narrowing to the neck, where the fin skirt thins and
ends beside the head.

THE REAL ANIMAL (Sepia): the mantle's rear rim is the collar the head sits in; the fins end just short of it.
"""
from cuttlefish_mantle import band

PART = band("CuttlefishAft", 0.62, 1.0, 0.62, plates=[(0, 0.4), (0, 0.7), (1, 0.5), (2, 0.5), (3, 0.6)],
            frills=[0.12, 0.32, 0.52], skirt_across=2,
            prem="The rear of the Lantern Cuttle's shield, the collar its head sits in, where the skirt ends.")
