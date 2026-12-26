"""The skies: what stands behind a cell. Each is the game's own procedural sky (HyperSeaSkybox) with other numbers: the
same shader, and every colour untouched, so a colour set repaints them all alike. A sky here is {float: value} and
{direction: (x, y, z)}; what it does not name stays as the shared sky has it.

The shader skips what is off (a strength of 0) and most of the sky's empty star cells, so keep _StarBaseProb low and
_GalacticWidth under 0.15: those two decide what a sky costs."""
from __future__ import annotations

NO_NET = {"_CellOverlayStrength": 0.0}

SKIES = {
    # nearly nothing out there: the world is alone
    "Abyss": {**NO_NET, "_NebulaStrength": 0.10, "_GalacticBrightness": 0.10, "_CoreBrightness": 0.2, "_AndromedaBrightness": 0.0,
              "_AtmosphereStrength": 0.0, "_StarBaseProb": 0.012, "_StarBrightness": 0.5, "_AmbientStrength": 0.05},
    # clouds as big as the sky, kept under half strength: any brighter and they are the prisms' own cyan and purple, and hide them
    "Nursery": {"_CellOverlayStrength": 0.0, "_NebulaStrength": 0.45, "_NebulaScale": 1.15, "_GalacticBrightness": 0.12,
                "_CoreBrightness": 0.5, "_StarBaseProb": 0.01},
    # many small stars and nothing else
    "Starfield": {**NO_NET, "_NebulaStrength": 0.12, "_StarBaseProb": 0.07, "_StarDensity": 46.0, "_StarBrightness": 1.1,
                  "_StarGalacticBoost": 0.12, "_GalacticBrightness": 0.16, "_CoreBrightness": 0.5},
    # a galaxy seen from inside, wide and torn, right across the sky
    "River": {**NO_NET, "_GalacticWidth": 0.13, "_GalacticBrightness": 0.48, "_CoreBrightness": 0.6, "_GalacticNoiseScale": 5.0, "_GalacticNoiseStrength": 1.0,
              "_DustScale": 2.6, "_DustStrength": 1.0, "_NebulaStrength": 0.22, "_StarGalacticBoost": 0.14, "_StarBrightness": 0.6,
              "_GalacticNormal": (0.72, 0.42, -0.55), "_CoreDirection": (0.35, 0.45, 0.80)},
    # the net alone, with cells as wide as a hand held out
    "Lattice": {"_CellOverlayStrength": 0.27, "_CellOverlayScale": 4.2, "_CellEdgeSharpness": 9.0, "_NebulaStrength": 0.16,
                "_GalacticBrightness": 0.10, "_CoreBrightness": 0.3, "_AndromedaBrightness": 0.0},
    # the net so fine that it reads as tissue
    "Tissue": {"_CellOverlayStrength": 0.19, "_CellOverlayScale": 27.0, "_CellEdgeSharpness": 7.0, "_NebulaStrength": 0.55,
               "_NebulaScale": 1.6, "_GalacticBrightness": 0.10, "_CoreBrightness": 0.3},
    # the galaxy's heart, near and warm: the one sky with a side the light comes from
    "Hearth": {**NO_NET, "_CoreBrightness": 1.5, "_CoreSize": 0.10, "_CoreHaloSize": 0.62, "_GalacticWidth": 0.14, "_GalacticBrightness": 0.34,
               "_NebulaStrength": 0.25, "_GalacticNormal": (-0.35, 0.60, 0.72), "_CoreDirection": (0.80, 0.55, -0.07), "_AndromedaBrightness": 0.0},
    # another galaxy hanging outside, seen whole
    "Spiral": {**NO_NET, "_AndromedaBrightness": 1.05, "_AndromedaSize": 0.40, "_AndromedaDirection": (0.62, 0.30, -0.72),
               "_NebulaStrength": 0.16, "_GalacticBrightness": 0.10, "_CoreBrightness": 0.2, "_StarBaseProb": 0.02, "_StarBrightness": 0.6},
    # lit water: a haze that is deep on one side, and slow cloud
    "Murk": {**NO_NET, "_AtmosphereStrength": 0.055, "_AtmosphereHeight": -0.55, "_AtmosphereFalloff": 1.5, "_NebulaStrength": 0.65,
             "_NebulaScale": 3.6, "_GalacticBrightness": 0.0, "_CoreBrightness": 0.0, "_AndromedaBrightness": 0.0, "_StarBrightness": 0.1,
             "_AmbientStrength": 0.35},
}


def material(text, name, sky):
    """The shared sky's .mat with this sky's numbers in it."""
    import re
    text, n = re.subn(r"(?m)^  m_Name: .*$", f"  m_Name: Sky {name}", text, count=1)
    if n != 1:
        raise SystemExit("HyperSeaSkybox.mat changed: no name")
    for key, value in sky.items():
        new = "{r: %g, g: %g, b: %g, a: 0}" % value if isinstance(value, tuple) else "%g" % value
        text, n = re.subn(rf"(?m)^    - {key}: .*$", f"    - {key}: {new}", text)
        if n != 1:
            raise SystemExit(f"HyperSeaSkybox.mat changed: no {key}")
    return text
