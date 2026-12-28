"""The cell's sky as the game draws it, for the pictures `look` makes: HyperSeaSkybox.shader's fragment, term for term, in numpy.

    backdrop(name, camera, size)     # H x W x 3, linear light; name None = the shared sky

Its numbers come from HyperSeaSkybox.mat and parts/skies.py, so only a change to the SHADER needs a change here. The clock stands
at 0, so nothing drifts or twinkles.
"""
from __future__ import annotations

import os
import re

import numpy as np

from parts import skies as SK

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
MAT = "Assets/_Graphics/Skyboxes/HyperSeaSkybox.mat"
# [HDR] in the shader: the material holds light. Every other colour is held as sRGB and Unity makes light of it.
HDR = {"_GalacticEmission", "_NebulaColor1", "_NebulaColor2", "_NebulaColor3", "_CoreColor", "_CoreHaloColor",
       "_AndromedaDiskColor", "_AndromedaNucleusColor"}
VECTORS = {"_GalacticNormal", "_CoreDirection", "_AndromedaDirection", "_SisterDirection", "_ShaftDirection", "_HaloDirection", "_RockDirection", "_CanvasDirection", "_DrapeDirection", "_SeaDirection", "_CloudDirection", "_WheelDirection", "_StandDirection", "_PipeDirection", "_GlobeDirection", "_GlobeLight", "_GlobePole"}


def numbers(name=None):
    with open(os.path.join(REPO, MAT), encoding="utf-8") as fh:
        text = fh.read()
    if name:
        text = SK.material(text, name, SK.SKIES[name])
    m = {k: float(v) for k, v in re.findall(r"(?m)^    - (_\w+): (-?[\d.e+-]+)$", text)}
    for k, r, g, b in re.findall(r"(?m)^    - (_\w+): \{r: ([^,]+), g: ([^,]+), b: ([^,]+)", text):
        c = np.array([float(r), float(g), float(b)])
        if k not in HDR and k not in VECTORS:
            c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
        m[k] = c
    return m


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def _mix(p):
    p = np.mod(p * np.array([0.1031, 0.1030, 0.0973]), 1.0)
    return p + np.sum(p * (p[..., [1, 0, 2]] + 33.33), -1, keepdims=True)


def hash31(p):
    p = _mix(p)
    return np.mod((p[..., 0] + p[..., 1]) * p[..., 2], 1.0)


def hash33(p):
    p = _mix(p)
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    return np.mod(np.stack([(x + y) * z, (x + z) * y, (y + z) * x], -1), 1.0)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(p):
    i = np.floor(p)
    f = p - i
    f = f * f * (3 - 2 * f)
    n = 0.0
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                w = (f[..., 0] if x else 1 - f[..., 0]) * (f[..., 1] if y else 1 - f[..., 1]) * (f[..., 2] if z else 1 - f[..., 2])
                n = n + w * hash31(i + (x, y, z))
    return n


def fbm(p, octaves):
    v, a = 0.0, 0.5
    for _ in range(octaves):
        v = v + a * noise(p)
        p, a = p * 2 + (100.0, 0, 0), a * 0.5
    return v


def _soft(m, d):
    """Everything but the stars and the net: smooth enough to work out at a quarter of the pixels."""
    dot = lambda v: d @ unit(v)
    band_at = np.abs(dot(m["_GalacticNormal"]))
    c = m["_DeepColor"] + m["_AmbientColor"] * (m["_AmbientStrength"] * (0.5 + 0.5 * noise(d * 2.5)) + (1 - band_at) * 0.04)[..., None]
    # the galactic plane
    w = m["_GalacticWidth"] * (1 + (noise(d * m["_GalacticNoiseScale"]) - 0.5) * m["_GalacticNoiseStrength"])
    band = np.exp(-band_at ** 2 / (2 * w * w)) * (0.6 + 0.4 * fbm(d * 10, 3))
    core = np.exp(-band_at ** 2 / (2 * (w * 0.3) ** 2))[..., None]
    c = c + band[..., None] * (m["_GalacticColor"] * (1 - core) + m["_GalacticEmission"] * core) * m["_GalacticBrightness"]
    # the nebulae
    p = d * m["_NebulaScale"]
    warp = np.stack([noise(p * 1.5), noise(p * 1.5 + (5.2, 1.3, 0)), noise(p * 1.5 + (2.1, 0, 7.8))], -1)
    wp = p + (warp - 0.5) * 1.4
    cloud = 0.0
    for k, (scale, shift, lo, ds, dshift) in enumerate(((2.0, (0, 0, 0), 0.28, 4.5, (11.3, 0, 0)), (2.5, (5.2, 1.3, 9.1), 0.30, 5.0, (0, 13.7, 0)),
                                                        (3.0, (3.7, 8.4, 2.6), 0.29, 5.5, (0, 0, 15.1)))):
        n = step(lo, lo + 0.6, fbm(wp * scale + shift, 4)) ** 2 * (0.3 + noise(wp * ds + dshift))
        cloud = cloud + n[..., None] * m[f"_NebulaColor{k + 1}"]
    c = c + cloud * (step(0.3, 0.7, noise(d * 1.3 + (42.0, 17.0, 91.0))) * m["_NebulaStrength"])[..., None]
    # the dust, which darkens what is behind it (the stars too, so it is handed back)
    mask = 1 - step(0.0, m["_GalacticWidth"] * 2.5, band_at)
    dust = np.maximum(1 - step(0.3, 0.7, fbm(d * m["_DustScale"] * 1.8, 3)) * m["_DustStrength"] * mask, 0.25)
    # in front of the dust: the core, the other galaxy, the haze
    toward = dot(m["_CoreDirection"])
    on = np.exp(-band_at ** 2 / (2 * m["_GalacticWidth"] ** 2))
    inner = step(1 - m["_CoreSize"], 1.0, toward) ** 2 * on
    halo = step(1 - m["_CoreHaloSize"], 1.0, toward) * on * (0.6 + 0.4 * noise(d * 8 + unit(m["_CoreDirection"]) * 3))
    front = (inner[..., None] * m["_CoreColor"] + halo[..., None] * m["_CoreHaloColor"] * 0.25) * m["_CoreBrightness"]
    if m["_AndromedaBrightness"] > 0:
        a = unit(m["_AndromedaDirection"])
        up = unit(np.cross(a, [0.13, 1.0, 0.24]))
        u, v, size = d @ unit(np.cross(up, a)), d @ up * 3.2, m["_AndromedaSize"]
        r2 = u * u + v * v
        r = np.sqrt(r2)
        turn = np.arctan2(v, u) * 2 + r * 15 / size
        disk = np.exp(-r2 / (size ** 2 * 0.25)) * (0.4 + 0.6 * noise(np.stack([np.sin(turn), np.cos(turn), r * 10 / size + 3.7], -1)))
        disk = disk * (1 - 0.35 * np.exp(-v * v / (size ** 2 * 0.003)))
        glow = disk[..., None] * m["_AndromedaDiskColor"] + np.exp(-r2 / (size ** 2 * 0.008))[..., None] * m["_AndromedaNucleusColor"]
        front = front + glow * (np.clip((d @ a - 0.7) * 5, 0, 1) * m["_AndromedaBrightness"])[..., None]
    if m["_AtmosphereStrength"] >= 0.001:
        haze = np.exp(-np.abs(d[..., 1] - m["_AtmosphereHeight"]) * m["_AtmosphereFalloff"]) * (0.7 + 0.3 * noise(d * 3 + (17.3, 0, 41.7)))
        front = front + haze[..., None] * m["_AtmosphereColor"] * m["_AtmosphereStrength"]
    if m["_ShaftStrength"] >= 0.001:
        source = unit(m["_ShaftDirection"])
        along = d @ source
        side = d - along[..., None] * source
        reached = np.linalg.norm(side, axis=-1)
        side = side / np.maximum(reached, 1e-4)[..., None]
        beam = step(0.38, 0.95, noise(side * m["_ShaftScale"]) * 0.65 + noise(side * m["_ShaftScale"] * 2.7 + (9.0, 0, 4.0)) * 0.45)
        beam = 0.55 + (beam - 0.55) * step(0.02, 0.35, reached)
        front = front + ((beam * np.exp((along - 1) * m["_ShaftFalloff"]))[..., None] * m["_NebulaColor2"]
                         + (np.exp((along - 1) * 26) * 0.35)[..., None] * m["_GalacticEmission"]) * m["_ShaftStrength"]
    if m["_CurtainStrength"] >= 0.001:
        wide = np.maximum(np.hypot(d[..., 0], d[..., 2]), 1e-4)
        for k in (0, 1):
            ring = np.stack([d[..., 0] / wide, np.full(wide.shape, 4.7 + 9.1 * k), d[..., 2] / wide], -1)
            folds = ring * m["_CurtainScale"]
            above = d[..., 1] - (m["_CurtainHeight"] + 0.16 * k + 0.55 * (noise(ring * 1.7) - 0.5) + 0.10 * (noise(folds * 2) - 0.5))
            tall = 0.16 + 0.42 * noise(folds * 1.6 + 31.0)
            light = step(0.0, 0.035, above) * np.exp(-np.maximum(above, 0) / tall) * (0.12 + 1.5 * noise(folds) ** 2) * (0.45 + 0.9 * noise(folds * 9) ** 2)
            hue = np.clip(above / tall * 0.55, 0, 1)[..., None]
            front = front + (m["_NebulaColor2"] * (1 - hue) + m["_NebulaColor3"] * hue) * (light * (1 - 0.45 * k) * m["_CurtainStrength"])[..., None]
    return c, dust, front


def _currents(m, d):
    if m["_CurrentStrength"] < 0.001:
        return 0.0

    def level(d):
        p = d * m["_CurrentScale"]
        bend = np.stack([noise(p * 1.3 + (3.1, 0, 0)), noise(p * 1.3 + (0, 8.7, 0)), noise(p * 1.3 + (0, 0, 5.9))], -1)
        return noise(p + (bend - 0.5) * 1.8 + 13.0) * m["_CurrentLines"]
    u = unit(np.cross(d, np.where(np.abs(d[:, 1:2]) < 0.9, [0.0, 1.0, 0.0], [1.0, 0.0, 0.0])))
    at = level(d)
    steep = np.hypot(level(d + u * 0.004) - at, level(d + np.cross(d, u) * 0.004) - at) * 250
    ink = 1 - step(m["_CurrentWidth"], m["_CurrentWidth"] * 2.2, np.abs(np.mod(at, 1.0) - 0.5) / np.maximum(steep, 1e-3))
    ink = ink * np.where(np.mod(np.floor(at) * 0.25, 1.0) < 0.1, 1.0, 0.45) * step(0.3, 5.0, steep)
    hue = np.clip(at / m["_CurrentLines"], 0, 1)[:, None]
    return (m["_CellOverlayColor"] * (1 - hue) + m["_NebulaColor2"] * hue) * ink[:, None] * m["_CurrentStrength"]


def _sisters(m, d):
    """(their light, how much of the sky behind still shows)."""
    light, show = np.zeros_like(d), np.ones(len(d))
    if m["_SisterStrength"] < 0.001:
        return light, show
    lamp, seed = unit(m["_CoreDirection"]), m["_SisterSeed"]
    for k in range(int(np.ceil(m["_SisterCount"]))):
        at = unit(m["_SisterDirection"] if k == 0 else hash33(np.array([k * 3.1 + 1, seed + 2, k * 1.7 + 5])) - 0.5)
        size = m["_SisterSize"] * (1.0 if k == 0 else 0.22 + 0.55 * hash31(np.array([k * 5.3 + 2, 7.0, seed + 3])))
        along = d @ at
        off = (d - along[:, None] * at) / size
        r2 = np.sum(off * off, -1)
        glow = np.exp(-np.maximum(np.sqrt(r2) - 1, 0) * 9) * 0.07 * step(0.0, 0.35, along) * ((along > 0) & (r2 >= 1))
        light += (glow * show * m["_SisterStrength"])[:, None] * m["_CellOverlayColor"]
        on = np.flatnonzero((along > 0) & (r2 < 1))
        off, r2 = off[on], r2[on]
        z = np.sqrt(1 - r2)
        front, back = off - at * z[:, None], off + at * z[:, None]
        rim = (1 - z) ** 2
        sunlit = 0.25 + 0.75 * np.clip(front @ lamp * 0.5 + 0.5, 0, 1)
        vein = [1 - step(0.0, 0.038, np.abs(noise(side * m["_SisterVeins"] + k * 7.0) - 0.5)) for side in (front, back)]
        seat = off - np.cross(at, lamp) * 0.16
        n2 = np.sum(seat * seat, -1) / 0.07
        bulge = np.sqrt(np.clip(1 - n2, 0, 1))
        facing = np.clip((seat / 0.265 - at * bulge[:, None]) @ lamp * 0.6 + 0.4, 0, 1)
        heart = (n2 < 1) * (0.03 + 0.50 * facing ** 2 + 0.10 * (1 - bulge)) + 0.05 * np.exp(-n2 * 0.6)
        body = (((0.05 + 1.05 * rim) * sunlit)[:, None] * m["_CellOverlayColor"] + (0.50 * vein[0] * sunlit + 0.16 * vein[1])[:, None] * m["_NebulaColor3"]
                + heart[:, None] * m["_CoreHaloColor"])
        edge = 1 - step(0.97, 1.0, r2)
        light[on] += body * (edge * show[on] * m["_SisterStrength"])[:, None]
        show[on] *= 1 - edge * (0.62 + 0.30 * rim)
    return light, show


def _halos(m, d):
    if m["_HaloStrength"] < 0.001:
        return 0.0
    w, size, count = m["_HaloWidth"], m["_HaloSize"], m["_HaloCount"]
    away = np.arccos(np.clip(d @ unit(m["_HaloDirection"]), -1, 1))
    ring = np.clip(np.floor(away / (size / count) + 0.5), 1, count)
    off = np.abs(away - ring * size / count)
    ink = (1 - step(w, w * 2.4, off) + 0.22 * np.exp(-off / (w * 6))) * (away <= size + w * 30)
    out = (ring - 1) / max(count - 1, 1)
    ink = ink * (0.45 + 0.75 * noise(d * 5 + (ring * 7)[:, None])) * (1.25 - 0.75 * out)
    hue = np.clip(out * 1.4 - 0.4, 0, 1)[:, None]
    return (m["_CoreHaloColor"] * (1 - hue) + m["_CellOverlayColor"] * hue) * ink[:, None] * m["_HaloStrength"]


def _ridges(m, d):
    """(their light, how much of the sky behind still shows)."""
    light, show = np.zeros_like(d), np.ones(len(d))
    if m["_RidgeStrength"] < 0.001:
        return light, show
    rise, mirror = m["_RidgeRise"], m["_RidgeMirror"]
    on = np.flatnonzero(d[:, 1] - m["_RidgeHeight"] <= rise * 1.7)
    e = d[on]
    up = e[:, 1] - m["_RidgeHeight"]
    water = (up < 0) & (mirror > 0.001)
    up = np.where(water, -up + (noise(e * (9.0, 130.0, 9.0)) - 0.5) * 0.10 * rise, up)
    around = e * (1.0, 0.0, 1.0)
    around = around / np.maximum(np.linalg.norm(around, axis=1, keepdims=True), 1e-4) * m["_RidgeScale"]
    tent = lambda p: 1 - np.abs(2 * noise(p) - 1)
    glow, seen = np.zeros_like(e), np.ones(len(e))
    for k in range(4):
        far = k / 3
        p = around * (1 + 0.45 * k) + k * 17.0
        line = tent(p) * 0.6 + tent(p * 2.1 + 31.0) * 0.28 + tent(p * 4.7 + 57.0) * 0.12
        below = rise * (0.05 + 0.62 * far + (1 - 0.35 * far) * line) - rise * 0.25 * (1 - far) - up
        cover, deep = step(-0.0012, 0.0012, below), np.maximum(below, 0)
        body = (0.02 + 0.16 * far * far + np.exp(-deep / (0.05 * rise)) * (0.16 + 0.34 * far)) * np.exp(-deep * 5)
        glow += (body * cover * seen)[:, None] * m["_CellOverlayColor"]
        seen = seen * (1 - cover)
    glow *= np.where(water, mirror * np.exp(-up * 2.5), 1.0)[:, None]
    seen = np.where(water, 0.45 + (seen - 0.45) * mirror, seen)
    light[on] = glow * m["_RidgeStrength"]
    show[on] = 1 + (seen - 1) * min(m["_RidgeStrength"], 1.0)
    return light, show


def _trunks(m, d):
    """(their light, how much of the sky behind still shows)."""
    light, show = np.zeros_like(d), np.ones(len(d))
    if m["_TrunkStrength"] < 0.001:
        return light, show
    on = np.flatnonzero(np.hypot(d[:, 0], d[:, 2]) >= 0.10)
    e, seed = d[on], m["_TrunkSeed"]
    level = np.hypot(e[:, 0], e[:, 2])
    around = np.arctan2(e[:, 2], e[:, 0]) / 6.2831853 + 0.5
    opened, roots = step(0.10, 0.45, level), 1 + 0.7 * step(0.15, 0.75, -e[:, 1])
    glow, seen = np.zeros(len(e)), np.ones(len(e))
    for k in range(4):
        far = k / 3
        many = np.floor(m["_TrunkCount"] * (1 + 0.7 * k) + 0.5)
        p = around * many + (noise(e * (1.5, 4.0, 1.5) + k * 11.0) - 0.5) * min(0.30, many * 0.013)
        spot = np.floor(p)
        tree = spot - many * np.floor(spot / many)
        roll = lambda n: hash31(np.stack([tree + 0.5, np.full_like(tree, k * 3.0 + seed), np.full_like(tree, n)], -1))
        thick = m["_TrunkWidth"] * (0.10 + 0.16 * roll(9.0)) * roots
        off = p - spot - 0.5 - (roll(13.0) - 0.5) * 0.36
        soft = 0.0003 * many / level
        cover = (1 - step(thick - soft, thick + soft, np.abs(off))) * opened * (roll(5.0) >= 0.22)
        bark = noise(np.stack([tree * 7 + off / thick * 3, e[:, 1] / level * 9, np.full_like(tree, k * 5.0)], -1))
        body = 0.015 + 0.07 * far * far + np.exp(-np.maximum(thick - off, 0) / thick * 5) * (0.12 + 0.30 * far) + 0.05 * bark * bark
        glow += body * cover * seen
        seen = seen * (1 - cover)
    light[on] = glow[:, None] * m["_CellOverlayColor"] * m["_TrunkStrength"]
    show[on] = 1 + (seen - 1) * min(m["_TrunkStrength"], 1.0)
    return light, show


def _rock(m, d):
    """(its light, how much of the sky behind still shows)."""
    if m["_RockStrength"] < 0.001:
        return np.zeros_like(d), np.ones(len(d))
    seed, deep = m["_RockSeed"], np.full(len(d), 10.0)
    for k in range(int(min(np.ceil(m["_RockCount"]), 7))):
        at = unit(m["_RockDirection"] if k == 0 else hash33(np.array([k * 2.3 + 1, seed + 4, k * 1.9 + 3])) - 0.5)
        size = m["_RockOpen"] * (1.0 if k == 0 else 0.35 + 0.55 * hash31(np.array([k * 4.1 + 2, 6.0, seed + 1])))
        deep = np.minimum(deep, np.arccos(np.clip(d @ at, -1, 1)) - size)
    deep = deep + ((noise(d * 3.2 + seed) - 0.5) * 0.9 + (noise(d * 8.0 + 9.0) - 0.5) * 0.36 + (noise(d * 23.0 + 5.0) - 0.5) * 0.10) * min(m["_RockOpen"], 0.6)
    cover, deep = step(0.0, 0.006, deep), np.maximum(deep, 0)
    bed = 1 - np.abs(2 * noise(d * (5.0, 19.0, 5.0) + ((noise(d * 4.0) - 0.5) * 5)[:, None]) - 1)
    body = 0.012 + 0.03 * bed ** 2 + np.exp(-deep * 3.2) * (0.03 + 0.26 * bed ** 3) + 0.55 * np.exp(-deep * 45)
    return (body * cover * m["_RockStrength"])[:, None] * m["_CellOverlayColor"], 1 - cover * min(m["_RockStrength"], 1.0)


def _town(m, d):
    """(its light, how much of the sky behind still shows)."""
    light, show = np.zeros_like(d), np.ones(len(d))
    if m["_TownStrength"] < 0.001:
        return light, show
    level = np.maximum(np.hypot(d[:, 0], d[:, 2]), 0.02)
    slope = d[:, 1] / level - m["_TownHeight"]
    on = np.flatnonzero(slope <= m["_TownRise"] * 1.4 + 6 / m["_TownCount"])
    e, level, slope, pitch = d[on], level[on], slope[on], m["_TownRoof"]
    around = np.arctan2(e[:, 2], e[:, 0]) / 6.2831853 + 0.5
    glow, seen = np.zeros_like(e), np.ones(len(e))
    for k in range(3):
        far, many = k / 2, np.floor(m["_TownCount"] * (1 + 0.6 * k) + 0.5)
        lot, p = 6.2831853 / many, around * many
        spot = np.floor(p)
        x, house = p - spot - 0.5, spot - many * np.floor(spot / many) + 0.5
        roll = lambda n, at=house: hash31(np.stack([at, np.full_like(house, k * 3.0 + m["_TownSeed"]), np.zeros_like(house) + n], -1))
        broad, kind = 0.43 + 0.07 * roll(9.0), roll(13.0)
        wall = m["_TownRise"] * (0.25 + 0.75 * roll(5.0)) * (0.65 + 0.70 * far)
        roof = pitch * lot * np.where(kind < 0.2, 0, 0.45 + 0.35 * kind)
        top = wall + roof * np.maximum(1 - np.abs(x) / broad, 0)
        sx, sy = 0.0004 * many / level, 0.0008
        cover = (1 - step(broad - sx, broad + sx, np.abs(x))) * (1 - step(top - sy, top + sy, slope))
        pot = wall + (roof + 0.10 * lot) * min(pitch, 1.0)
        cover = np.maximum(cover, (1 - step(0.05 - sx, 0.05 + sx, np.abs(x - (kind - 0.5) * 0.7))) * (1 - step(pot - sy, pot + sy, slope)) * (pitch > 0.01))
        across = np.floor(2 + 2.99 * roll(17.0))
        u, v = (x / broad * 0.5 + 0.5) * across, (wall - slope) / (2 * broad * lot / across * 1.25)
        lamp, su = roll(np.floor(v) + 21.0, house + 31.0 * np.floor(u)), sx * across
        pane = (1 - step(0.22 - su, 0.22 + su, np.abs(u - np.floor(u) - 0.5))) * (1 - step(0.26 - su, 0.26 + su, np.abs(v - np.floor(v) - 0.5)))
        lit = np.where((v > 0) & (lamp < m["_TownLit"]), pane * (0.35 + 0.65 * lamp / m["_TownLit"]) * step(-2 * m["_TownRise"] - 0.02, -0.4 * m["_TownRise"], slope) * (1 - 0.45 * far), 0)
        rim = np.exp(-np.maximum(top - slope, 0) / (0.05 * lot))
        body = (0.02 + 0.10 * far * far + rim * (0.16 + 0.26 * far)) * np.exp(np.minimum(slope, 0) * 2.5)
        glow += (body[:, None] * m["_CellOverlayColor"] + lit[:, None] * 0.17 * m["_CoreColor"]) * (cover * seen)[:, None]
        seen = seen * (1 - cover)
    light[on] = glow * m["_TownStrength"]
    show[on] = 1 + (seen - 1) * min(m["_TownStrength"], 1.0)
    return light, show


def _canvas(m, d):
    """(its light, how much of the sky behind still shows)."""
    if m["_CanvasStrength"] < 0.001:
        return np.zeros_like(d), np.ones(len(d))
    hub, reach = unit(m["_CanvasDirection"]), m["_CanvasReach"]
    far = np.arccos(np.clip(d @ hub, -1, 1))
    side = unit(np.cross(hub, (0.0, 1.0, 0.0) if abs(hub[1]) < 0.9 else (1.0, 0.0, 0.0)))
    many = 2 * np.floor(m["_CanvasCount"] * 0.5 + 0.5)
    p = (np.arctan2(d @ np.cross(hub, side), d @ side) / 6.2831853 + 0.5) * many
    spot = np.floor(p)
    f, pale = p - spot, spot - 2 * np.floor(spot * 0.5)
    swell = 4 * f * (1 - f)
    hem = reach - 0.05 + 0.05 * np.sqrt(np.maximum(swell, 0))
    cover = 1 - step(hem - 0.002, hem + 0.002, far)
    seam = np.exp(-np.minimum(f, 1 - f) * 6.2831853 / many * np.sin(np.minimum(far, 1.5707)) * 160)
    border = np.exp(-np.abs(far - reach + 0.15) * 220) + np.exp(-np.maximum(hem - far, 0) * 220)
    lit = 0.30 + 0.70 * np.exp(-far * 1.4)
    cloth = ((0.03 + 0.20 * pale) * (0.55 + 0.45 * swell) + 0.16 * seam + 0.30 * border) * lit * step(0.02, 0.05, far)
    return (cloth * cover * m["_CanvasStrength"])[:, None] * m["_CellOverlayColor"], 1 - cover * min(m["_CanvasStrength"], 1.0)


def _drapes(m, d):
    """(their light, how much of the sky behind still shows)."""
    if m["_DrapeStrength"] < 0.001:
        return np.zeros_like(d), np.ones(len(d))
    way = np.array(m["_DrapeDirection"], float)[[0, 2]]
    way = way / max(np.hypot(*way), 1e-4)
    x, z = d[:, 0], d[:, 2]
    aside = np.arctan2(z * way[0] - x * way[1], x * way[0] + z * way[1])
    slope, a = d[:, 1] / np.maximum(np.hypot(x, z), 0.02), np.abs(aside)
    gap = m["_DrapeOpen"] * np.where(slope > -0.25, 1 - 0.80 * step(-0.25, 0.95, slope), 1 - 0.22 * step(0.25, 0.6, -slope))
    inside = a - gap
    cover, deep = step(-0.002, 0.002, inside), np.maximum(inside, 0)
    fold = 0.5 + 0.5 * np.sin(((a - gap * 0.7 * np.exp(-deep * 1.3)) * m["_DrapeCount"] + (noise(d * 2.2 + 7.0) - 0.5) * 1.6) * 6.2831853)
    cloth = 0.02 + 0.24 * fold ** 3 + 0.45 * np.exp(-deep * 90)
    cloth = cloth + 0.45 * np.exp(-np.abs(slope + 0.25 + 0.5 * deep) * 70) * (1 - step(0.22, 0.30, inside))
    cloth = cloth * (0.25 + 0.75 * np.exp(-deep * 1.1))
    hem = 0.66 - 0.05 * np.abs(np.sin(aside * 9))
    over, above = step(hem - 0.002, hem + 0.002, slope), np.maximum(slope - hem, 0)
    pelmet = (0.03 + 0.10 * (0.5 + 0.5 * np.sin(aside * 90)) ** 2 + 0.45 * np.exp(-above * 60)) * np.exp(-above * 1.2) * (0.30 + 0.70 * np.exp(-a * 0.8))
    boards = step(0.90, 0.904, -slope)
    cloth = cloth + (pelmet - cloth) * over
    cloth = cloth + (0.010 + 0.14 * np.exp(np.minimum(slope + 0.90, 0) * 40) * np.exp(-a) - cloth) * boards
    cover = np.maximum(np.maximum(cover, over), boards)
    return (cloth * cover * m["_DrapeStrength"])[:, None] * m["_CellOverlayColor"], 1 - cover * min(m["_DrapeStrength"], 1.0)


def _shelf(m, d):
    """(its light, how much of the sky behind still shows)."""
    light, show = np.zeros_like(d), np.ones(len(d))
    if m["_ShelfStrength"] < 0.001:
        return light, show
    level = np.maximum(np.hypot(d[:, 0], d[:, 2]), 0.02)
    on = np.flatnonzero(d[:, 1] / level <= m["_ShelfTop"] + 0.05)
    e, level, jars, seed = d[on], level[on], m["_ShelfJars"], m["_ShelfSeed"]
    slope = e[:, 1] / level
    many = 12 * np.floor(m["_ShelfCount"] / 12 + 0.5)
    lot, rise = 6.2831853 / many, m["_ShelfRise"]
    p, q = (np.arctan2(e[:, 2], e[:, 0]) / 6.2831853 + 0.5) * many, (m["_ShelfTop"] - slope) / rise
    spot, row = np.floor(p), np.floor(q)
    x, y = p - spot - 0.5, 1 - (q - row)
    here = lambda n: hash31(np.stack([spot + 0.5, row + seed, np.zeros_like(p) + n], -1))
    case = np.floor(spot / 12)
    sx, sy = 0.0004 / lot / level, 0.0008 / rise
    # what stands on the shelf: a book, or a jar with its lid
    tall = (0.52 + 0.33 * here(3.0)) * (1 - 0.20 * jars)
    broad = 0.36 + 0.13 * here(7.0) - 0.05 * jars
    neck = np.maximum(broad * (1 - jars * (0.34 * step(tall - 0.20, tall - 0.12, y) - 0.12 * step(tall - 0.10, tall - 0.09, y))), 0.05)
    some = (here(11.0) < 0.90 - 0.18 * jars) * 1.0
    thing = some * (1 - step(neck - sx, neck + sx, np.abs(x))) * (1 - step(tall - sy, tall + sy, y))
    edge = np.exp(-np.maximum(neck - np.abs(x), 0) * lot * level / 0.0022) + np.exp(-np.maximum(tall - y, 0) * rise / 0.0022)
    band = np.exp(-np.abs(y - tall * (0.22 + 0.5 * here(17.0))) * rise / 0.0020)
    # the wood: a board under each row and an upright at each end of a case
    board = np.exp(-np.minimum(y, 1 - y) * rise / 0.006)
    post = np.exp(-np.maximum(np.minimum(p - 12 * case, 12 * case + 12 - p) - 0.10, 0) * lot * level / 0.003)
    fall = np.exp(-np.abs(slope) * 0.9) * (0.45 + 0.55 * hash31(np.stack([case + 0.5, row + seed, np.zeros_like(p) + 23.0], -1)))
    pale = here(29.0)
    ink = thing * (0.03 + 0.26 * pale * pale + 0.28 * edge + 0.24 * band * (1 - jars)) + 0.30 * np.maximum(board, post)
    gilt = here(31.0)
    warm = thing * (jars * (gilt < 0.22) * np.exp(-((x / 0.30) ** 2 + ((y - 0.30) / 0.22) ** 2) * 1.6) * 0.26 + (1 - jars) * (gilt < 0.14) * (0.035 + 0.10 * band))
    cover = 1 - step(m["_ShelfTop"] - 0.001, m["_ShelfTop"] + 0.001, slope)
    light[on] = ((0.006 + ink * fall)[:, None] * m["_CellOverlayColor"] + (warm * fall)[:, None] * m["_CoreColor"]) * cover[:, None] * m["_ShelfStrength"]
    show[on] = 1 - cover * min(m["_ShelfStrength"], 1.0)
    return light, show


def _arches(m, d):
    """(their light, how much of the sky behind still shows)."""
    light, show = np.zeros_like(d), np.ones(len(d))
    if m["_ArchStrength"] < 0.001:
        return light, show
    level = np.maximum(np.hypot(d[:, 0], d[:, 2]), 0.02)
    slope = d[:, 1] / level - m["_ArchHeight"]
    deep = np.where(slope < 0, 1 - 0.55 * m["_ArchMirror"], 1.0)
    slope = np.where((m["_ArchMirror"] > 0.01) & (slope < 0), -slope, slope)
    around = np.arctan2(d[:, 2], d[:, 0]) / 6.2831853 + 0.5
    glow, seen = np.zeros(len(d)), np.ones(len(d))
    for k in range(3):
        far, many = k / 2, np.floor(m["_ArchCount"] * (1 + 0.6 * k) + 0.5)
        lot, rise = 6.2831853 / many, m["_ArchRise"] * (1 - 0.30 * far)
        p = around * many + 0.5 * k
        x, q = (p - np.floor(p) - 0.5) * lot, slope / rise
        row = np.floor(q)
        y, half = (q - row) * rise, 0.36 * lot
        spring = max(rise - half - 0.16 * lot, 0.1 * rise)
        up = np.maximum(y - spring, 0)
        # how far outside the opening of this arch
        out = np.sqrt(x * x + up * up) - half
        soft = 0.0008
        wall = step(-soft, soft, out) * (1 - step(m["_ArchTiers"] * rise - soft, m["_ArchTiers"] * rise + soft, slope)) * (row >= 0)
        rim = np.exp(-np.maximum(out, 0) / (0.012 * lot + 0.0015))
        ring = np.exp(-np.abs(out - 0.085 * lot) / (0.006 * lot + 0.001))
        stone = np.arctan2(up, x) * 15 / 3.14159265
        joint = np.exp(-np.abs(stone - np.floor(stone + 0.5)) * 0.2 * half / 0.0015) * (up > 0) * (out < 0.085 * lot)
        ledge = np.exp(-np.minimum(y, np.abs(rise - y)) / 0.0035)
        body = 0.012 + 0.07 * far * far + rim * (0.42 + 0.10 * far) + (0.20 * ring + 0.14 * joint + 0.26 * ledge) * (1 - 0.4 * far)
        glow += body * wall * seen * np.exp(-np.abs(slope) * 0.8)
        seen = seen * (1 - wall)
    # the floor, where there is no water to see it all again in
    floor = 1 - step(-0.0008, 0.0008, slope)
    glow = glow + floor * seen * (0.010 + 0.30 * np.exp(-np.maximum(-slope, 0) * 160) + 0.05 * np.exp(-np.maximum(-slope, 0) * 5))
    seen = seen * (1 - floor)
    light = (glow * deep * m["_ArchStrength"])[:, None] * m["_CellOverlayColor"]
    return light, 1 + (seen * deep - 1) * min(m["_ArchStrength"], 1.0)


def _sea(m, d):
    """(its light, how much of the sky behind still shows)."""
    light, show = np.zeros_like(d), np.ones(len(d))
    if m["_SeaStrength"] < 0.001:
        return light, show
    level = np.maximum(np.hypot(d[:, 0], d[:, 2]), 0.02)
    flat = np.stack([d[:, 0], np.zeros(len(d)), d[:, 2]], -1) / level[:, None]
    under = m["_SeaHeight"] - d[:, 1] / level
    on = np.flatnonzero(under > -0.002 - m["_SeaRise"])
    f, u = flat[on], under[on]
    way = np.array(m["_SeaDirection"], float)[[0, 2]]
    way = way / max(np.hypot(*way), 1e-4)
    away = 1 / (np.maximum(u, 0) + 0.02)
    p = f * away[:, None] * m["_SeaScale"]
    lie = lambda s, t: noise(np.stack([(p[:, 0] * way[1] - p[:, 2] * way[0]) * 0.45 * s, np.zeros(len(p)) + t, (p[:, 0] * way[0] + p[:, 2] * way[1]) * s], -1))
    wave, sum_ = np.zeros(len(on)), 0.0
    for s, w, t in ((1.0, 0.55, 1.0), (2.7, 0.30, 5.0), (6.9, 0.15, 9.0)):
        n = 1 - np.abs(2 * lie(s, t) - 1)
        keep = 1 - step(6.0, 30.0, away * m["_SeaScale"] * s)
        wave += w * (n * keep + 0.45 * (1 - keep))
    crest = wave ** 4
    cos = f[:, 0] * way[0] + f[:, 2] * way[1]
    path = np.exp(-(1 - cos) * (14 + 60 * np.exp(-np.maximum(u, 0) * 6)))
    fade = np.exp(-np.maximum(u, 0) * 0.9)
    cool = 0.012 + (0.60 * crest + 0.04 * np.exp(-np.maximum(u, 0) * 14)) * fade + 0.22 * np.exp(-np.maximum(u, 0) / 0.003)
    warm = m["_SeaGlint"] * path * (step(0.42, 0.72, wave) * 0.55 + 0.05) * fade
    cover = step(-0.0008, 0.0008, u)
    glow = (cool[:, None] * m["_CellOverlayColor"] + warm[:, None] * m["_CoreColor"]) * cover[:, None]
    seen = 1 - cover
    # great swells one before another, the nearest last
    if m["_SeaRise"] > 0.001:
        for k in range(4):
            hump = 1 - np.abs(2 * noise(f * (6.5 - 1.2 * k) + 3.0 + 7.0 * k) - 1)
            hump = 0.75 * hump * hump + 0.25 * noise(f * (17.0 - 3.0 * k) + 11.0 * k)
            line = m["_SeaRise"] * (hump * (0.55 + 0.25 * k) - 0.30 * k * k * 0.75)
            deep = line + u
            over = step(-0.0008, 0.0008, deep)
            deep = np.maximum(deep, 0)
            torn = 1 - np.abs(2 * noise(np.stack([f[:, 0] * 16, deep * 34 - hump * 9, f[:, 2] * 16], -1) + 5.0 * k) - 1)
            foam = 0.012 + 0.03 * k * np.exp(-deep * 6) + 0.34 * np.exp(-deep / 0.004) + 0.26 * torn ** 6 * np.exp(-deep * 7) + 0.18 * hump * np.exp(-deep * 26)
            gold = m["_SeaGlint"] * np.exp(-(1 - cos) * 5) * (0.45 * np.exp(-deep / 0.004) + 0.22 * torn ** 6 * np.exp(-deep * 9))
            glow = glow * (1 - over)[:, None] + (foam[:, None] * m["_CellOverlayColor"] + gold[:, None] * m["_CoreColor"]) * over[:, None]
            seen = seen * (1 - over)
    light[on] = glow * m["_SeaStrength"]
    show[on] = 1 + (seen - 1) * min(m["_SeaStrength"], 1.0)
    return light, show


def _clouds(m, d):
    """(their light, how much of the sky behind still shows)."""
    light, show = np.zeros_like(d), np.ones(len(d))
    if m["_CloudStrength"] < 0.001:
        return light, show
    level = np.maximum(np.hypot(d[:, 0], d[:, 2]), 0.02)
    u = m["_CloudHeight"] - d[:, 1] / level
    on = np.flatnonzero(u > -0.01 - 1.1 * m["_CloudRise"])
    u, e, lamp = u[on], d[on], unit(m["_CloudDirection"])
    f = np.stack([e[:, 0], np.zeros(len(e)), e[:, 2]], -1) / level[on][:, None]
    facing = e @ lamp
    lit = np.exp((facing - 1) * 2.2)
    glow, seen = np.zeros_like(e), np.ones(len(e))
    # the nearest bank first
    for k in range(4):
        far = 1 - k / 3
        size = m["_CloudScale"] * (1.0 + 0.55 * k)
        heap = noise(f * size * 0.55 + 13.0 * k + 2.0)
        puff = np.abs(2 * noise(np.stack([f[:, 0] * size * 1.7, u * size * 1.1, f[:, 2] * size * 1.7], -1) + 5.0 * k) - 1)
        curl = np.abs(2 * noise(np.stack([f[:, 0] * size * 4.6, u * size * 3.4, f[:, 2] * size * 4.6], -1) + 9.0 * k) - 1)
        wisp = np.abs(2 * noise(np.stack([f[:, 0] * size * 11.0, u * size * 9.0, f[:, 2] * size * 11.0], -1) + 3.0 * k) - 1)
        top = m["_CloudRise"] * (1.25 * step(0.25, 0.85, heap) - 0.45 * far * 1.6 + 0.30 * puff + 0.13 * curl + 0.05 * wisp - 0.25)
        deep = top + u
        cover = step(0.0, 0.012 + 0.02 * m["_CloudRise"], deep)
        deep = np.maximum(deep, 0) / m["_CloudRise"]
        edge = np.exp(-deep * 9)
        round_ = 0.35 + 0.65 * (0.55 * puff + 0.30 * curl + 0.15 * wisp)
        cool = round_ * (0.03 + 0.10 * (1 - far) + 0.34 * edge * (0.35 + 0.65 * lit)) * np.exp(-deep * 0.5)
        warm = m["_CloudGlow"] * lit * lit * round_ * round_ * (0.10 + 0.55 * edge)
        glow += (cool[:, None] * m["_CellOverlayColor"] + warm[:, None] * m["_CoreColor"]) * (cover * seen)[:, None]
        seen = seen * (1 - cover)
    light[on] = glow * m["_CloudStrength"]
    show[on] = 1 + (seen - 1) * min(m["_CloudStrength"], 1.0)
    return light, show


def _wheels(m, d):
    """(their light, how much of the sky behind still shows)."""
    light, show = np.zeros_like(d), np.ones(len(d))
    if m["_WheelStrength"] < 0.001:
        return light, show
    face, ink, warm, seen = m["_WheelFace"], np.zeros(len(d)), np.zeros(len(d)), np.ones(len(d))
    for k in range(int(min(m["_WheelCount"], 9))):
        roll = hash33(np.array([[k * 2.3 + 1.0, m["_WheelSeed"] + 4.0, k * 1.9 + 3.0]]))[0]
        at = unit(np.asarray(m["_WheelDirection"], float)) if k == 0 else unit(roll - 0.5)
        size = m["_WheelSize"] * (1.0 if k == 0 else 0.30 + 0.60 * hash31(np.array([[k * 4.1 + 2.0, 6.0, m["_WheelSeed"] + 1.0]]))[0])
        far = np.arccos(np.clip(d @ at, -1, 1)) / size
        side = unit(np.cross(at, (0.0, 1.0, 0.0) if abs(at[1]) < 0.9 else (1.0, 0.0, 0.0)))
        turn = np.arctan2(d @ np.cross(side, at), d @ side)
        fine = 0.0012 / size
        teeth = np.floor(14 + 60 * size + 0.5)
        saw = np.abs(np.mod(turn / 6.2831853 * teeth, 1.0) - 0.5) * 2
        rim = 0.92 + 0.08 * step(0.35, 0.65, saw) * (1 - face)
        arms = np.floor(4 + 3.99 * roll[1])
        q = np.mod(turn / 6.2831853 * arms, 1.0) - 0.5
        off = np.abs(q) * 6.2831853 / arms * np.maximum(far, 0.05)
        spoke = 1 - step(0.045 - fine, 0.045 + fine, np.abs(np.sin(np.minimum(np.abs(q) * 6.2831853 / arms, 1.5707))) * far)
        body = 1 - step(rim - fine, rim + fine, far)
        gear = np.maximum(np.maximum(step(0.74 - fine, 0.74 + fine, far), 1 - step(0.20 - fine, 0.20 + fine, far)), spoke) * step(0.07 - fine, 0.07 + fine, far)
        line = lambda x, w: np.exp(-np.abs(x) * size / w)
        cut = 0.40 * line(far - rim, 0.004) + 0.30 * line(far - 0.74, 0.003) + 0.26 * line(far - 0.20, 0.003) + 0.26 * line(far - 0.07, 0.002) + 0.12 * line(far - 0.83, 0.002)
        gear_ink = (0.035 + 0.05 * (1 - far) + cut) * gear
        # a clock's face: twelve strokes, sixty dots, two hands and nothing behind them
        hour = (np.mod(turn / 6.2831853 * 12, 1.0) - 0.5) * 0.5235988 * far
        minute = (np.mod(turn / 6.2831853 * 60 + 0.5, 1.0) - 0.5) * 0.10471976 * far
        hand = lambda a, long, wide: (1 - step(wide - fine, wide + fine, np.abs(np.sin(turn - a)) * far * (1 + 1.5 * far / long))) * (1 - step(long - fine, long + fine, far)) * (np.cos(turn - a) > 0)
        a = np.floor(roll[0] * 144) / 144 * 6.2831853
        marks = np.maximum((1 - step(0.018 - fine, 0.018 + fine, np.abs(hour))) * (far > 0.70) * (far < 0.84), (1 - step(0.005, 0.005 + fine, np.abs(minute))) * (far > 0.875) * (far < 0.90))
        hands = np.maximum(np.maximum(hand(a * 12, 0.74, 0.030), hand(a, 0.48, 0.045)), 1 - step(0.05 - fine, 0.05 + fine, far))
        face_ink = 0.02 + 0.03 * np.exp(-far * 2) + 0.40 * line(far - rim, 0.005) + 0.22 * line(far - 0.92, 0.002)
        solid = body * (gear * (1 - face) + face)
        ink += (gear_ink * (1 - face) + face_ink * face * (1 - np.maximum(marks, hands))) * body * seen
        warm += face * body * seen * (0.16 * marks + 0.20 * hands)
        seen = seen * (1 - solid)
    s = m["_WheelStrength"]
    return s * (ink[:, None] * m["_CellOverlayColor"] + warm[:, None] * m["_CoreColor"]), 1 + (seen - 1) * min(s, 1.0)


def _grass(m, d):
    """(its light, how much of the sky behind still shows)."""
    light, show = np.zeros_like(d), np.ones(len(d))
    if m["_GrassStrength"] < 0.001:
        return light, show
    level = np.maximum(np.hypot(d[:, 0], d[:, 2]), 0.02)
    slope = d[:, 1] / level - m["_GrassHeight"]
    on = np.flatnonzero(slope <= 1.35 * m["_GrassRise"])
    e, level, slope = d[on], level[on], slope[on]
    around = np.arctan2(e[:, 2], e[:, 0]) / 6.2831853 + 0.5
    cool, warm, seen = np.zeros(len(e)), np.zeros(len(e)), np.ones(len(e))
    # the nearest stand first
    for k in range(3):
        far = k / 2
        many = np.floor(m["_GrassCount"] * (1 + 0.9 * k) + 0.5)
        lot, p = 6.2831853 / many, around * many
        spot = np.floor(p)
        for n in (-1, 0, 1):
            blade = spot + n - many * np.floor((spot + n) / many) + 0.5
            roll = lambda j: hash31(np.stack([blade, np.full_like(blade, k * 3.0 + m["_GrassSeed"]), np.zeros_like(blade) + j], -1))
            tall = m["_GrassRise"] * (0.35 + 0.65 * roll(5.0)) * (1 - 0.30 * far)
            t = np.maximum(slope / tall, 0)
            lean = (roll(9.0) - 0.5) * 2 * m["_GrassLean"]
            x = p - spot - 0.5 - n - (roll(13.0) - 0.5) * 0.6 - lean * t * t
            soft = 0.0006 / lot / level
            bloom = (roll(17.0) < m["_GrassBloom"]) * 1.0
            wide = np.maximum((0.15 + 0.10 * roll(21.0)) * (1 - 0.65 * bloom) * (1 - t * t * (1 - 0.6 * bloom)), 0)
            cover = (1 - step(wide - soft, wide + soft, np.abs(x))) * (t < 1)
            rib = np.exp(-np.abs(x) * lot * level / 0.0016)
            edge = np.exp(-np.maximum(wide - np.abs(x), 0) * lot * level / 0.0016)
            ink = (0.02 + 0.05 * far + 0.22 * edge + 0.10 * rib) * (0.12 + 0.88 * np.minimum(t, 1))
            # the flower: petals round an eye
            size = lot * (0.42 + 0.30 * roll(25.0))
            dx, dy = (x) * lot, slope - tall
            r = np.sqrt(dx * dx + dy * dy) / size
            petal = 0.72 + 0.28 * np.abs(np.cos(np.arctan2(dy, dx + 1e-6) * 2.5 + 6.0 * roll(29.0)))
            head = bloom * (1 - step(petal - 0.03, petal + 0.03, r))
            hue = (0.015 + 0.07 * np.exp(-np.abs(r - petal) * 9) + 0.025 * r) * head * (1 - 0.45 * far)
            eye = 0.18 * np.exp(-r * r * 22) * head
            whole_ = np.maximum(cover, head)
            cool += (ink * cover * (1 - head) + 0.25 * hue) * seen
            warm += (hue + eye) * seen
            seen = seen * (1 - whole_)
    # the ground they stand in
    floor = 1 - step(-0.05 * m["_GrassRise"], 0.12 * m["_GrassRise"], slope)
    cool = cool + floor * seen * 0.008
    seen = seen * (1 - floor)
    s = m["_GrassStrength"]
    light[on] = s * (cool[:, None] * m["_CellOverlayColor"] + warm[:, None] * m["_CoreColor"])
    show[on] = 1 + (seen - 1) * min(s, 1.0)
    return light, show


def _globe(m, d):
    """(its light, how much of the sky behind still shows)."""
    light, show = np.zeros_like(d), np.ones(len(d))
    if m["_GlobeStrength"] < 0.001:
        return light, show
    at, lamp, pole = unit(m["_GlobeDirection"]), unit(m["_GlobeLight"]), unit(m["_GlobePole"])
    reach = np.sin(m["_GlobeSize"])
    on = np.flatnonzero(d @ at > 0)
    e = d[on]
    flat = (e - (e @ at)[:, None] * at) / reach                 # across the disc, 1 at its limb
    r = np.linalg.norm(flat, axis=1)
    fine = 0.0012 / reach
    disc = 1 - step(1 - fine, 1 + fine, r)
    n = flat - at * np.sqrt(np.maximum(1 - r * r, 0))[:, None]  # the way its surface looks
    day = step(-0.06, 0.55, n @ lamp)
    # the bands of a giant, or the plains and pits of a moon
    h = n @ pole
    stir = noise(n * 3.1 + 7) - 0.5
    curl = noise(np.stack([n[:, 0] * 5, h * 21, n[:, 2] * 5], -1) + 3) - 0.5
    band = 0.5 + 0.5 * np.sin(h * m["_GlobeBands"] + 1.6 * stir + 1.9 * curl)
    band = band * (0.72 + 0.28 * np.sin(h * m["_GlobeBands"] * 2.7 + 2.0 * curl))
    plain = step(0.42, 0.62, noise(n * 2.3 + 11) * 0.7 + noise(n * 6.1 + 5) * 0.3)
    grit = noise(n * 26.0 + 9)
    stone = (0.42 + 0.58 * plain) * (0.80 + 0.20 * grit)
    if m["_GlobeStone"] > 0.001:
        for k in range(40):                                     # its craters, each lit on the side that faces the sun
            y, roll = 1 - (k + 0.5) / 20, k * 0.7548777 % 1.0
            c = np.array([np.sqrt(1 - y * y) * np.cos(k * 2.3999632), y, np.sqrt(1 - y * y) * np.sin(k * 2.3999632)])
            wide = 0.07 + 0.26 * roll * roll * roll
            off = n - c
            a = np.linalg.norm(off, axis=1) / wide
            lean = off @ lamp / np.maximum(a * wide, 1e-4)
            rim = np.exp(-((a - 0.92) / 0.13) ** 2)
            stone = stone * (1 - 0.45 * (1 - step(0.60, 0.95, a))) * (1 + rim * (0.30 + 1.3 * lean * (2 * step(0.75, 1.0, a) - 1)))
    face = band + (stone - band) * m["_GlobeStone"]
    limb = np.exp(-(1 - np.minimum(r, 1)) * 26)
    cool = disc * (face * day * 0.42 + 0.012 + limb * (0.10 + 0.50 * day))
    warm = disc * face * day * day * m["_GlobeWarm"]
    hidden = disc.copy()
    # its rings lie in the plane of its equator
    if m["_GlobeRing"] > 0.001:
        tilt = at @ pole
        tilt = tilt if abs(tilt) > 0.02 else 0.02
        depth = (flat @ pole) / tilt                            # how far beyond the globe's middle the plane is met
        q = flat - at * depth[:, None]
        w = np.linalg.norm(q, axis=1)
        gap = 0.55 + 0.45 * np.sin(w * 31.0) * np.sin(w * 13.0 + 1.0)
        ring = step(1.32, 1.36, w) * (1 - step(2.28, 2.34, w)) * (1 - np.exp(-((w - 1.93) / 0.035) ** 2)) * (0.30 + 0.70 * gap)
        front = np.where(depth > 0, 1.0, 1 - disc)
        along = q @ lamp
        shade = 1 - (along < 0) * (1 - step(0.92, 1.04, np.linalg.norm(q - along[:, None] * lamp, axis=1)))
        ring = ring * front * m["_GlobeRing"]
        cool = cool * (1 - 0.85 * ring) + ring * (0.05 + 0.40 * shade)
        warm = warm * (1 - 0.85 * ring) + ring * shade * 0.35 * m["_GlobeWarm"]
        hidden = 1 - (1 - hidden) * (1 - 0.80 * ring)
    # a sun behind it: the corona
    if m["_GlobeCrown"] > 0.001:
        out = np.maximum(r - 1, 0)
        way = flat / np.maximum(r, 1e-4)[:, None]
        ray = noise(way * 3.3 + 4) * 0.6 + noise(way * 11.0 + 8) * 0.4
        crown = (1 - disc) * (0.55 * np.exp(-out * 9) + 0.50 * np.exp(-out / (0.10 + 1.5 * ray * ray * ray)) * ray)
        warm = warm + m["_GlobeCrown"] * (crown + np.exp(-((r - 1.0) / 0.012) ** 2) * 0.8)
    s = m["_GlobeStrength"]
    light[on] = s * (cool[:, None] * m["_CellOverlayColor"] + warm[:, None] * m["_CoreColor"])
    show[on] = 1 - hidden * min(s, 1.0)
    return light, show


def _panes(m, d):
    """(their light, how much of the sky behind still shows)."""
    light, show = np.zeros_like(d), np.ones(len(d))
    if m["_PaneStrength"] < 0.001:
        return light, show
    level = np.maximum(np.hypot(d[:, 0], d[:, 2]), 0.02)
    slope = d[:, 1] / level - m["_PaneHeight"]
    around = np.arctan2(d[:, 2], d[:, 0]) / 6.2831853 + 0.5
    many = np.floor(m["_PaneCount"] + 0.5)
    lot, rise = 6.2831853 / many, m["_PaneRise"]
    row = np.clip(np.floor(slope / rise), 0, max(m["_PaneTiers"] - 1, 0))
    p = around * many
    x, y = (p - np.floor(p) - 0.5) * lot, slope - row * rise
    half, tall = 0.5 * lot * m["_PaneWidth"], rise * m["_PaneTall"]
    # how far outside this window
    up = np.maximum(y - (tall - half), 0)
    square = np.maximum(np.abs(x) - half, np.maximum(-y, y - tall))
    arched = np.maximum(np.sqrt(x * x + up * up) - half, -y)
    round_ = np.sqrt(x * x + (y - 0.5 * tall) ** 2) - min(half, 0.5 * tall)
    out = square if m["_PaneShape"] < 0.5 else arched if m["_PaneShape"] < 1.5 else round_
    soft = 0.0008
    glass = 1 - step(-soft, soft, out)
    # its bars
    wide = 2 * half / m["_PaneBars"]
    a, b = (x + half) / wide, y / (wide * 1.35)
    bar = np.minimum(np.abs(a - np.clip(np.floor(a + 0.5), 1, max(m["_PaneBars"] - 1, 1))) * wide + 9 * (m["_PaneBars"] < 1.5), np.abs(b - np.maximum(np.floor(b + 0.5), 1)) * wide * 1.35 + 9 * (m["_PaneBars"] < 1.5))
    thick = 0.0022 + 0.020 * wide
    bars = (1 - step(thick - soft, thick + soft, bar)) * glass
    barline = np.exp(-np.abs(bar - thick) / 0.0012)
    # curtains, tied back a third of the way up
    gather = np.where(y >= tall * 0.34, 0.50 - 0.42 * step(0.0, 1.0, (y / tall - 0.34) / 0.60), 0.50 + 0.30 * step(0.0, 1.0, (0.34 - y / tall) / 0.34))
    s = np.abs(x) / half
    t = (s - gather) / (1.16 - gather)
    cloth = m["_PaneCloth"] * step(0.0, 0.02, t) * (1 - step(1.14, 1.16, s)) * (y > -0.05 * tall) * (y < 1.04 * tall)
    fold = 0.5 + 0.5 * np.sin(t * 22.0)
    tie = np.exp(-((y / tall - 0.34) / 0.016) ** 2)
    weave = cloth * ((0.006 + 0.036 * fold * fold + 0.036 * np.exp(-np.maximum(t, 0) * 16)) * (0.45 + 0.55 * np.clip(1 - y / tall, 0, 1)) + 0.07 * tie)
    dark = cloth * 0.05 * fold
    # the wall: paper above the rail, panels under it
    q = around * many * 8
    stripe = q - np.floor(q) - 0.5
    line = np.exp(-np.abs(np.abs(stripe) - 0.40) * lot / 8 / 0.0012)
    high = slope / (lot / 8)
    v = high + 0.5 * np.mod(np.floor(q), 2)
    v = v - np.floor(v) - 0.5
    r, turn = np.sqrt(stripe * stripe + v * v), np.arctan2(v, stripe + 1e-6)
    leaf = 0.24 + 0.09 * np.cos(4 * turn)
    print_ = np.exp(-np.abs(r - leaf) * lot / 8 / 0.0014) + 0.7 * np.exp(-r * r * 160)
    paper = m["_PanePaper"] * (0.26 * print_ + 0.12 * line) * (slope > -0.10 * rise)
    lit = np.exp(-np.maximum(out, 0) / (0.30 * half))
    rim = np.exp(-np.maximum(out, 0) / 0.0016) + 0.6 * np.exp(-np.abs(out - 0.12 * half) / 0.0014)
    rail = np.exp(-np.abs(slope + 0.10 * rise) / 0.0018) + 0.6 * np.exp(-np.abs(slope + 0.13 * rise) / 0.0014)
    panel = np.maximum(np.abs(x) - 0.40 * lot, np.abs(slope + 0.13 * rise + 0.24) - 0.18)
    panel = np.exp(-np.abs(panel) / 0.0018) * (slope < -0.13 * rise)
    wall = 0.010 + 0.05 * lit + paper * (0.5 + 0.5 * lit) + 0.55 * rim + 0.40 * rail + 0.24 * panel
    # the top of the wall, and the floor
    top = m["_PaneTiers"] * rise
    over = step(-soft, soft, slope - top) if m["_PaneRoof"] < 0.5 else 0.0 * slope
    roof = step(-soft, soft, slope - top) * m["_PaneRoof"]
    wall = wall + 0.22 * np.exp(-np.abs(slope - top) / 0.002)
    foot = -0.13 * rise - 0.48
    floor = 1 - step(-soft, soft, slope - foot)
    away = np.minimum(np.abs(foot + m["_PaneHeight"]), 9) / np.maximum(np.abs(d[:, 1]), 1e-3)
    fx, fz = d[:, 0] * away * 9, d[:, 2] * away * 2.2 
    board = np.floor(fx)
    plank = np.exp(-np.abs(fx - np.floor(fx + 0.5)) / 0.03)
    grain = hash31(np.stack([board, 0 * board + 3, 0 * board + 7], -1))
    sheen = np.exp(-np.abs(slope - foot) * 2.2) * np.exp(-(x / half) ** 2 * 1.2)
    boards = 0.012 + 0.030 * grain + 0.07 * plank + 0.16 * sheen * (0.5 + 0.5 * grain)
    wall = wall * (1 - floor) + boards * floor
    beam = np.minimum(1.0 / np.maximum(np.abs(d[:, 1]), 1e-3) * top, 40.0)
    c = d[:, 0] * beam * 2.0
    joist = np.abs(c - np.floor(c) - 0.5)
    joist = 0.008 + 0.05 * step(0.34, 0.36, joist) + 0.12 * np.exp(-np.abs(joist - 0.35) / 0.02)
    wall = wall * (1 - roof) + joist * roof
    glass = glass * (1 - floor) * (1 - roof) * (1 - over)
    open_ = np.maximum(glass * (1 - bars), over)
    cloth = cloth * (1 - floor) * (1 - roof) * (1 - over)
    pane = 0.010 + 0.03 * step(0.80, 1.0, np.sin((x + y) / half * 2.6 + np.floor(p) * 1.7))
    cool = (wall * (1 - glass) * (1 - over) + (0.02 + 0.45 * barline) * bars + pane * glass * (1 - bars)) * (1 - cloth) + dark * (1 - floor) * (1 - roof) * (1 - over)
    warm = weave * (1 - floor) * (1 - roof) * (1 - over)
    seen = open_ * (1 - cloth)
    s = m["_PaneStrength"]
    return s * (cool[:, None] * m["_CellOverlayColor"] + warm[:, None] * m["_CoreColor"]), 1 + (seen - 1) * min(s, 1.0)


def _pipe(m, d):
    """(its light, how much of the sky behind still shows)."""
    light, show = np.zeros_like(d), np.ones(len(d))
    if m["_PipeStrength"] < 0.001:
        return light, show
    axis = unit(m["_PipeDirection"])
    side = unit(np.cross(axis, (0.0, 1.0, 0.0) if abs(axis[1]) < 0.9 else (1.0, 0.0, 0.0)))
    rise = np.cross(side, axis)
    c = d @ axis
    s = np.sqrt(np.maximum(1 - c * c, 1e-6))
    z = c / s                                                   # how far along the wall is, in its own radii
    px, py = d @ side / s, d @ rise / s                         # where round the wall
    # water lying in the bottom of it shows the roof again
    wet = (py < -m["_PipeWater"]) * (m["_PipeWater"] < 0.999) * 1.0
    # the same line of sight, met by the water before the wall
    zw = z * m["_PipeWater"] / np.maximum(-py, 1e-3)
    xw = px * m["_PipeWater"] / np.maximum(-py, 1e-3)
    ripple = noise(np.stack([xw * 5, zw * 2.2, np.zeros(len(d)) + 3], -1)) - 0.5
    py = np.where(wet > 0, -2 * m["_PipeWater"] - py + 0.10 * ripple, py)
    turn = np.arctan2(px, py + 1e-6) / 6.2831853 + 0.5
    many = np.floor(m["_PipeStaves"] + 0.5)
    v = z * m["_PipeRings"]
    row = np.floor(v)
    odd = row - 2 * np.floor(row * 0.5)
    u = turn * many + 0.5 * m["_PipeBond"] * odd + m["_PipeTwist"] * z
    u = u - many * np.floor(u / many)
    stave = np.floor(u)
    near = 1 / (1 + z * z)                                      # an angle on the wall shrinks so with distance
    keep = np.exp(-np.abs(z) * m["_PipeRings"] * 0.10)
    along = np.abs(v - np.floor(v + 0.5)) / m["_PipeRings"] * near
    around = np.abs(u - np.floor(u + 0.5)) / many * 6.2831853 * s
    seam = np.exp(-along / 0.0022) * keep + 0.8 * np.exp(-around / 0.0022) * (0.25 + 0.75 * np.exp(-np.abs(z) * 0.25)) * (many > 1.5)
    tone = hash31(np.stack([stave, row, np.zeros(len(d)) + 5], -1))
    tone = 0.5 + (tone - 0.5) * keep
    swell = 0.5 + 0.5 * np.cos((v - np.floor(v + 0.5)) * 6.2831853)     # between two ribs
    swell = 1 + m["_PipeRibs"] * ((1 - swell) ** 2 * 1.6 - 0.8) * keep
    rough = noise(np.stack([px * 3.0, py * 3.0, z * 1.6], -1)) * 0.6 + noise(np.stack([px * 9.0, py * 9.0, z * 4.5], -1)) * 0.4
    rough = 1 + m["_PipeRough"] * (rough - 0.5) * 2.4 * np.exp(-np.abs(z) * 0.10)
    # the light that comes in at its ends
    far, back = np.exp(-np.maximum(m["_PipeLong"] - z, 0) * 4.5 / m["_PipeLong"]), np.exp(-np.maximum(m["_PipeLong"] + z, 0) * 4.5 / m["_PipeLong"])
    glow = 0.020 + 0.022 * np.exp(-z * z * 0.6)
    wall = (glow * (0.2 + 1.6 * tone) + (0.26 * far + 0.12 * back) * (0.6 + 0.8 * tone)) * swell * np.maximum(rough, 0) + 0.34 * m["_PipeSeams"] * seam * (0.35 + far + 0.5 * np.exp(-z * z * 0.25))
    warm = m["_PipeWarm"] * (0.34 * far * far * np.maximum(rough, 0) * swell * (0.6 + 0.8 * tone) + 0.10 * np.exp(-np.maximum(m["_PipeLong"] - z, 0) * 0.16) * seam * m["_PipeSeams"])
    dim = 1 - wet * (0.45 + 0.25 * np.exp(-np.abs(zw)))
    line = np.exp(-np.abs(d @ rise / s + m["_PipeWater"]) / 0.006) * (m["_PipeWater"] < 0.999)
    wall = wall * dim + 0.30 * line * (0.3 + 0.7 * near) + wet * step(0.10, 0.34, ripple) * (0.03 + 0.30 * far)
    warm = warm * dim
    out = step(m["_PipeLong"] - 0.15, m["_PipeLong"] + 0.15, np.abs(z))
    st = m["_PipeStrength"]
    return st * (1 - out)[:, None] * (wall[:, None] * m["_CellOverlayColor"] + warm[:, None] * m["_CoreColor"]), 1 + (out - 1) * min(st, 1.0)


def _reach(x, y, ax, ay, bx, by):
    """How far a point is from the line between two others."""
    ux, uy = bx - ax, by - ay
    t = np.clip(((x - ax) * ux + (y - ay) * uy) / np.maximum(ux * ux + uy * uy, 1e-6), 0, 1)
    return np.sqrt((x - ax - ux * t) ** 2 + (y - ay - uy * t) ** 2)


def _oval(x, y, w, h):
    """How far outside an oval a point is, near enough."""
    q = np.sqrt((x / w) ** 2 + (y / h) ** 2)
    return (q - 1) * q / np.maximum(np.sqrt((x / w / w) ** 2 + (y / h / h) ** 2), 1e-3)


def _past(edge, x):
    """1 from the edge on, 0 before it."""
    return (x >= edge) * 1.0


def _unit(x):
    return np.clip(x, 0, 1)


def _grain(x, y, z):
    return noise(np.stack([x, y, np.zeros_like(x) + z], -1))


def _standing(kind, x, y, a, b):
    """How far outside one standing thing a point is, the thing being one tall; below nought is inside. And its lamps."""
    lamp = np.zeros_like(x)
    if kind == 0:                                               # a tree with a flat top
        lean = (a - 0.5) * 0.24
        crown = np.minimum(_oval(x - lean, y - 0.80, 0.46, np.where(y > 0.80, 0.13, 0.045)), _oval(x - lean * 2 - 0.10, y - 0.90, 0.25, np.where(y > 0.90, 0.10, 0.04)))
        crown = crown + 0.011 * np.sin(x * 47 + a * 40) * np.sin(y * 31 + b * 30)
        limbs = np.minimum(_reach(x, y, 0, 0, lean * 0.4, 0.42) - 0.030, _reach(x, y, lean * 0.4, 0.42, lean - 0.32, 0.82) - 0.014)
        limbs = np.minimum(limbs, np.minimum(_reach(x, y, lean * 0.4, 0.42, lean + 0.28, 0.82) - 0.014, _reach(x, y, lean * 0.4, 0.42, lean + 0.02, 0.82) - 0.012))
        return np.minimum(crown, limbs), lamp
    if kind == 1:                                               # a palm
        lean = (a - 0.5) * 0.7
        trunk = np.abs(x - lean * y * y) - 0.022 - 0.012 * (1 - y)
        trunk = np.maximum(trunk, np.maximum(y - 0.80, -y))
        px, py = x - lean * 0.64, y - 0.80
        r = np.sqrt(px * px + py * py)
        turn = np.arctan2(px, py + r * r * 1.6 + 1e-6) * 11 / 6.2831853 + b      # each leaf hangs over at its end
        leaf = np.abs(turn - np.floor(turn + 0.5)) / 11 * 6.2831853 * r
        leaf = leaf - 0.035 * np.maximum(1 - (r / 0.36) ** 2, 0)
        return np.minimum(trunk, np.maximum(leaf, r - 0.36)), lamp
    if kind == 2:                                               # a cactus with its arms up
        ya, yb = 0.28 + 0.22 * a, 0.30 + 0.24 * b
        d = _reach(x, y, 0, 0, 0, 0.94) - 0.062
        d = np.minimum(d, np.minimum(_reach(x, y, 0, ya, -0.20, ya), _reach(x, y, -0.20, ya, -0.20, ya + 0.20 + 0.22 * b)) - 0.042)
        if_b = np.minimum(_reach(x, y, 0, yb, 0.19, yb), _reach(x, y, 0.19, yb, 0.19, yb + 0.16 + 0.24 * a)) - 0.040
        return np.where(b > 0.3, np.minimum(d, if_b), d), lamp
    if kind == 3:                                               # a pylon
        half = 0.13 * (1 - y) ** 2 + 0.022
        s = np.abs(x)
        v = y * 9 * (0.6 + 0.4 * y)
        zig = np.abs(v - np.floor(v) - 0.5) * 2                 # the lacing between its legs
        d = np.minimum(np.abs(s - half), np.abs(s - half * zig) * 0.55) - 0.006
        d = np.maximum(d, np.maximum(y - 1, -y))
        for h, w in ((0.62, 0.20), (0.76, 0.25), (0.90, 0.17)):
            d = np.minimum(d, np.minimum(_reach(s, y, 0, h, w, h), _reach(s, y, 0, h + 0.05, w, h)) - 0.006)
        return d, np.exp(-np.sqrt(x * x + (y - 1.01) ** 2) / 0.012)
    if kind == 4:                                               # a windmill
        d = np.maximum(np.abs(x) - 0.13 + 0.07 * y, np.maximum(y - 0.62, -y))
        d = np.minimum(d, np.sqrt(x * x + (y - 0.62) ** 2) - 0.085)
        px, py = x, y - 0.62
        t = (a - 0.5) * 1.5
        px, py = px * np.cos(t) - py * np.sin(t), px * np.sin(t) + py * np.cos(t)
        q = np.where(np.abs(px) > np.abs(py), 1.0, 0.0)          # the sail this is nearest
        along = np.where(q > 0.5, np.abs(px), np.abs(py))
        off = np.where(q > 0.5, py * np.sign(px), -px * np.sign(py))
        sail = np.maximum(np.maximum(np.abs(off - 0.035) - 0.035, along - 0.42), 0.09 - along)
        grid = np.minimum(np.abs(off - 0.035), np.abs(along * 18 - np.floor(along * 18) - 0.5) / 18)
        sail = np.maximum(sail, 0.008 - grid)
        d = np.minimum(d, np.minimum(sail, np.maximum(np.abs(off) - 0.008, along - 0.43)))
        lx, ly = (np.abs(x) - 0.0) / 0.026, (y - 0.27) / 0.034
        return d, np.exp(-np.maximum(np.maximum(np.abs(lx), np.abs(ly)) - 1, 0) * 3) * (b > 0.4)
    if kind == 5:                                               # a crane on a quay
        h = np.where(a > 0.5, 1.0, -1.0)
        x = x * h
        legs = np.minimum(np.abs(x + 0.10), np.abs(x - 0.10)) - 0.011
        legs = np.maximum(legs, np.maximum(y - 0.56, -y))
        d = np.minimum(legs, np.minimum(_reach(x, y, -0.10, 0.30, 0.10, 0.30), _reach(x, y, -0.10, 0.02, 0.10, 0.30)) - 0.007)
        tip = 0.56 + 0.30 * b
        d = np.minimum(d, _reach(x, y, -0.26, 0.56, 0.12, 0.56) - 0.020)
        d = np.minimum(d, _reach(x, y, 0.10, 0.57, 0.52, tip) - 0.011)
        d = np.minimum(d, _reach(x, y, -0.02, 0.56, 0.02, 0.96) - 0.010)
        d = np.minimum(d, np.minimum(_reach(x, y, 0.02, 0.96, 0.50, tip), _reach(x, y, 0.02, 0.96, -0.24, 0.57)) - 0.004)
        drop = 0.16 + 0.3 * a
        d = np.minimum(d, np.minimum(_reach(x, y, 0.42, tip - 0.05, 0.42, drop) - 0.003, np.maximum(np.abs(x - 0.42) - 0.050, np.abs(y - drop) - 0.026)))
        return d, np.exp(-np.minimum(np.sqrt((x - 0.52) ** 2 + (y - tip) ** 2), np.sqrt((x + 0.02) ** 2 + (y - 0.50) ** 2)) / 0.013)
    if kind == 6:                                               # a big wheel
        px, py = x, y - 0.54
        r = np.sqrt(px * px + py * py)
        t = np.arctan2(px, py + 1e-6) / 6.2831853 * 16 + a
        f = t - np.floor(t + 0.5)
        spoke = np.maximum(np.abs(f) / 16 * 6.2831853 * r - 0.0035, r - 0.42)
        d = np.minimum(np.minimum(np.abs(r - 0.42), np.abs(r - 0.37)) - 0.006, spoke)
        d = np.minimum(d, np.minimum(_reach(np.abs(x), y, 0, 0.54, 0.20, 0.0) - 0.013, r - 0.030))
        cx, cy = np.abs(f) / 16 * 6.2831853 * 0.42, r - 0.445
        d = np.minimum(d, np.sqrt(cx * cx + cy * cy) - 0.026)
        g = (t * 3 - np.floor(t * 3 + 0.5)) / 48 * 6.2831853 * 0.395
        return d, np.exp(-np.sqrt(g * g + (r - 0.395) ** 2) / 0.009) + 0.5 * np.exp(-np.maximum(np.sqrt(cx * cx + cy * cy) - 0.018, 0) / 0.007)
    if kind == 7:                                               # two stones and the one across them
        lump = 0.012 * np.sin(x * 21 + a * 30) * np.sin(y * 15 + b * 20)
        d = np.maximum(np.abs(np.abs(x) - 0.21 - 0.03 * a * (1 - y)) - 0.085 - 0.02 * (1 - y), np.maximum(y - 0.80, -y))
        top = np.maximum(np.abs(x) - 0.36, np.abs(y - 0.885) - 0.075)
        return np.where(b > 0.35, np.minimum(d, top), np.maximum(d, x * np.where(a > 0.5, 1.0, -1.0) - 0.05)) + lump, lamp
    if kind == 8:                                               # a ship under sail
        h = np.where(a > 0.5, 1.0, -1.0)
        x = x * h
        d = np.maximum(np.abs(y - 0.055 - 0.10 * x * x) - 0.050, np.abs(x) - 0.40 - 0.5 * (y - 0.05))
        d = np.minimum(d, _reach(x, y, 0.40, 0.12, 0.62, 0.22) - 0.006)
        for c, tall in ((-0.25, 0.78), (0.02, 1.0), (0.26, 0.84)):
            d = np.minimum(d, _reach(x, y, c, 0.08, c, tall) - 0.006)
            for low, high, w in ((0.16, 0.42, 0.125), (0.45, 0.66, 0.105), (0.69, 0.86, 0.080)):
                t = np.clip((y - low * tall) / ((high - low) * tall), 0, 1)
                sail = np.abs(x - c - 0.045 * np.sin(t * 3.14159)) - w * tall * (1 - 0.18 * t)
                d = np.minimum(d, np.maximum(sail, np.abs(y - 0.5 * (low + high) * tall) - 0.5 * (high - low) * tall))
        d = np.minimum(d, np.minimum(_reach(x, y, 0.27, 0.80, 0.60, 0.21), _reach(x, y, 0.27, 0.56, 0.50, 0.17)) - 0.003)
        return d, np.exp(-np.sqrt((x + 0.40) ** 2 + (y - 0.16) ** 2) / 0.012)
    if kind == 9:                                               # an onion dome, and its tower
        w = 0.10 + 0.05 * a
        d = np.maximum(np.abs(x) - w, np.maximum(y - 0.56, -y))
        d = np.minimum(d, np.maximum(np.abs(x) - w - 0.03, np.abs(y - 0.56) - 0.014))
        t = np.clip((y - 0.57) / 0.30, 0, 1)
        onion = np.maximum(np.abs(x) - w * (0.78 + 1.5 * t * (1 - t) * (1 - t) * 2.2) * np.sqrt(np.maximum(1 - t ** 1.6, 0)), np.maximum(y - 0.87, 0.57 - y))
        d = np.minimum(d, np.minimum(onion, _reach(x, y, 0, 0.84, 0, 1.0) - 0.005))
        d = np.minimum(d, np.maximum(np.abs(x) - 0.30 - 0.12 * b, np.maximum(y - 0.20 - 0.12 * b, -y)))
        lx, ly = np.abs(x) / 0.022, np.abs(y - 0.45) / 0.045
        return d, np.exp(-np.maximum(np.maximum(lx, ly) - 1, 0) * 3)
    if kind == 10:                                              # a dish that listens
        d = np.minimum(_reach(np.abs(x), y, 0.0, 0.50, 0.20, 0.0) - 0.012, _reach(np.abs(x), y, 0.0, 0.18, 0.13, 0.18) - 0.008)
        t = 0.5 + 0.5 * a
        px, py = x * np.cos(t) - (y - 0.54) * np.sin(t), x * np.sin(t) + (y - 0.54) * np.cos(t)
        bowl = np.maximum(np.abs(py - 1.0 * px * px + 0.02) - 0.022 * (1.2 - 2.4 * np.abs(px)), np.abs(px) - 0.42)
        d = np.minimum(d, np.minimum(bowl, _reach(np.abs(px), py, 0.26, 0.06, 0.0, 0.40) - 0.005))
        return np.minimum(d, np.sqrt(px * px + (py - 0.40) ** 2) - 0.022), np.exp(-np.sqrt(px * px + (py - 0.43) ** 2) / 0.010)
    if kind == 12:                                              # a great stone head
        h = np.where(a > 0.5, 1.0, -1.0)
        x = x * h - 0.02
        d = np.maximum(np.maximum(-x - 0.13 - 0.04 * y, x - 0.15 + 0.10 * np.abs(y - 0.62)), np.maximum(y - 0.96 - 0.12 * x, 0.18 - y))
        d = np.minimum(d, np.maximum(_oval(x + 0.01, y - 0.04, 0.24, 0.24), -y))                     # chest
        d = np.minimum(d, _reach(x, y, 0.10, 0.80, 0.19, 0.79) - 0.030)                              # brow
        d = np.minimum(d, np.minimum(_reach(x, y, 0.13, 0.74, 0.24, 0.52) - 0.026, _reach(x, y, 0.12, 0.50, 0.22, 0.51) - 0.022))
        return np.minimum(d, np.minimum(_reach(x, y, 0.10, 0.415, 0.19, 0.42) - 0.024, _reach(x, y, 0.06, 0.32, 0.18, 0.31) - 0.040)), lamp
    if kind == 13:                                              # a pagoda
        s = np.abs(x)
        k = np.clip(np.floor(y / 0.17), 0, 4)
        t = y - k * 0.17
        w = 0.20 - 0.026 * k
        d = np.maximum(s - w * 0.62, np.maximum(y - 0.86, -y))
        roof = np.maximum(np.abs(t - 0.125 - 0.55 * np.maximum(s - w * 0.55, 0) ** 2 / w) - 0.022 * np.maximum(1.5 - s / w, 0.25), s - w * 1.28)
        d = np.minimum(d, np.where(y < 0.88, roof, 9.0))
        d = np.minimum(d, _reach(x, y, 0, 0.84, 0, 1.0) - 0.008)
        lx = np.abs(s - 0.045) / 0.018
        return d, np.where((y > 0) & (y < 0.84), np.exp(-np.maximum(np.maximum(lx, np.abs(t - 0.055) / 0.026) - 1, 0) * 3), 0) * (b > 0.25)
    if kind == 14:                                              # a church
        h = np.where(a > 0.5, 1.0, -1.0)
        x = x * h
        d = np.maximum(np.abs(x + 0.20) - 0.075, np.maximum(y - 0.56, -y))
        d = np.minimum(d, np.maximum((np.abs(x + 0.20) - 0.088 * (0.98 - y) / 0.42) * 0.95, np.maximum(y - 0.98, 0.55 - y)))
        d = np.minimum(d, np.maximum(np.abs(x - 0.07) - 0.22, np.maximum(y - 0.22, -y)))
        d = np.minimum(d, np.maximum(np.maximum(np.abs(x - 0.07) - 0.24 + 0.25 * (y - 0.22), y - 0.36), 0.21 - y))
        d = np.minimum(d, np.minimum(_reach(x, y, -0.20, 0.96, -0.20, 1.06), _reach(x, y, -0.225, 1.03, -0.175, 1.03)) - 0.005)
        q = np.abs((x - 0.07) / 0.11 - np.clip(np.floor((x - 0.07) / 0.11 + 0.5), -1, 1)) * 0.11
        return d, np.exp(-np.maximum(np.maximum(q / 0.017, np.abs(y - 0.12) / 0.045) - 1, 0) * 3) * (b > 0.35)
    if kind == 15:                                              # a lighthouse on its rock
        s = np.abs(x)
        d = np.maximum(s - 0.075 + 0.035 * y, np.maximum(y - 0.80, -y))
        d = np.maximum(d, 0.004 - np.abs(np.abs(y - 0.42) - 0.12))
        d = np.minimum(d, np.minimum(np.maximum(s - 0.075, np.abs(y - 0.80) - 0.012), np.maximum(s - 0.036, np.abs(y - 0.86) - 0.055)))
        d = np.minimum(d, np.maximum(s - 0.060 * (0.99 - y) / 0.08, np.maximum(y - 0.99, 0.91 - y)))
        d = np.minimum(d, _oval(x - 0.05 * (a - 0.5), y, 0.30, 0.10) + 0.012 * np.sin(x * 40 + a * 9))
        far = np.sqrt(x * x + (y - 0.86) ** 2)
        beam = np.abs(y - 0.86 - (b - 0.5) * 0.16 * np.abs(x)) / (0.012 + 0.10 * s)
        return d, np.exp(-far / 0.025) + 0.34 * np.exp(-beam * beam) * np.exp(-s * 1.8) * step(0.92, 0.45, s) * np.where(x * (a - 0.5) > 0, 1.0, 0.25)
    if kind == 16:                                              # a rocket and its tower
        s = np.abs(x)
        d = np.maximum(s - 0.060 * np.sqrt(np.maximum(1 - (np.maximum(y - 0.72, 0) / 0.24) ** 2, 0)), np.maximum(y - 0.96, 0.07 - y))
        d = np.minimum(d, np.maximum(s - 0.060 - 0.55 * np.maximum(0.24 - y, 0), np.maximum(y - 0.24, 0.05 - y)))
        tx = x - 0.21
        zig = np.abs(y * 8 - np.floor(y * 8) - 0.5) * 2 * 0.09 - 0.045
        tower = np.minimum(np.abs(np.abs(tx) - 0.045), np.abs(tx - zig) * 0.75) - 0.005
        d = np.minimum(d, np.maximum(tower, np.maximum(y - 0.90, -y)))
        k = np.clip(np.floor(y / 0.22 + 0.5), 1, 3) * 0.22
        d = np.minimum(d, np.minimum(_reach(x, y, 0.05, k, 0.17, k) - 0.007, np.maximum(np.abs(x - 0.06) - 0.30, np.abs(y - 0.02) - 0.022)))
        return d, np.exp(-np.sqrt(tx * tx + (y - 0.92) ** 2) / 0.012) + 0.7 * np.exp(-np.sqrt((s - 0.02) ** 2 + (y - 0.05) ** 2) / 0.030)
    if kind == 17:                                              # a tent of skins, a fire inside
        s = np.abs(x)
        d = np.maximum((s - 0.46 * (0.88 - y)) * 0.9, np.maximum(y - 0.84, -y))
        d = np.minimum(d, np.minimum(_reach(s, y, 0.0, 0.88, 0.10, 1.06), _reach(x, y, 0.02, 0.84, 0.03, 1.10)) - 0.006)
        door = np.maximum(s - 0.11 * (1 - y / 0.42), np.maximum(y - 0.42, -y))
        band = np.abs(np.abs(y - 0.50) - 0.06)
        return d, np.where(d < 0, 0.10 * np.exp(-np.maximum(y, 0) / 0.45) + 0.12 * np.exp(-band / 0.008) + 0.85 * np.exp(-np.maximum(door, 0) / 0.012), 0)
    if kind == 18:                                              # weed, taller than anything
        bend = 0.07 * np.sin(y * 5 + a * 6) * y
        d = np.full_like(x, 9.0)
        for k, tall in ((-1.0, 0.78), (0.0, 1.0), (1.0, 0.62)):
            px = x - k * 0.13 * (0.5 + 0.5 * y) - bend * (1 + 0.4 * k)
            f = y * 13 + k * 0.4
            side = np.where(np.floor(f) - 2 * np.floor(np.floor(f) / 2) > 0.5, 1.0, -1.0)
            t = f - np.floor(f)
            leaf = np.abs(t - 0.30 - 5.0 * px * side) / 13 * 0.5 - 0.013 * np.maximum(1 - np.abs(px * side - 0.055) / 0.055, 0)
            leaf = np.where((px * side > 0) & (px * side < 0.11), leaf, 9.0)
            d = np.minimum(d, np.maximum(np.minimum(np.abs(px) - 0.006, leaf), y - tall))
        return d, lamp
    if kind == 19:                                              # toadstools as tall as trees
        d = np.full_like(x, 9.0)
        for px, tall in ((-0.10 + 0.1 * a, 1.0), (0.22, 0.55 + 0.15 * b), (-0.34, 0.40 + 0.15 * a)):
            q, r = (x - px) / tall, y / tall
            stem = np.maximum(np.abs(q - 0.05 * np.sin(r * 3 + a * 6)) - 0.040 - 0.03 * (1 - r) ** 3, np.maximum(r - 0.80, -r))
            cap = np.maximum(_oval(q - 0.02, r - 0.70, 0.33, 0.28), 0.70 + 0.35 * (q - 0.02) ** 2 - r)
            d = np.minimum(d, np.minimum(stem, cap) * tall)
        gill = np.abs(x + 0.10 - 0.1 * a - 0.02)
        return d, 0.5 * np.exp(-np.abs(y - 0.69 - 0.3 * gill * gill) / 0.014) * step(0.29, 0.20, gill)
    if kind == 20:                                              # firs
        s = np.abs(x)
        t = y * 6 * (1.25 - 0.25 * y)
        k = t - np.floor(t)
        w = 0.27 * (1 - y) * (0.72 + 0.42 * (1 - k)) + 0.004 + 0.012 * np.sin(y * 60 + a * 20)
        d = np.maximum((s - w) * 0.85, np.maximum(y - 1.0, 0.08 - y))
        return np.minimum(d, np.maximum(s - 0.022, np.abs(y - 0.05) - 0.05)), lamp
    if kind == 21:                                              # a pump that nods over an oil well
        h = np.where(a > 0.5, 1.0, -1.0)
        x = x * h
        t = (b - 0.5) * 0.5
        px, py = x * np.cos(t) + (y - 0.70) * np.sin(t), -x * np.sin(t) + (y - 0.70) * np.cos(t)
        d = _reach(px, py, -0.36, 0, 0.36, 0) - 0.024
        d = np.minimum(d, np.maximum(np.abs(np.sqrt((px - 0.02) ** 2 + py * py) - 0.40) - 0.030, np.maximum(0.30 - px, np.abs(py) - 0.16)))
        d = np.minimum(d, np.minimum(_reach(x, y, 0, 0.70, -0.14, 0), _reach(x, y, 0, 0.70, 0.12, 0)) - 0.014)
        d = np.minimum(d, _reach(x, y, 0.43, 0.70 + 0.4 * np.sin(t) - 0.1, 0.43, 0) - 0.005)
        d = np.minimum(d, _reach(x, y, -0.34 * np.cos(t), 0.70 - 0.34 * np.sin(t), -0.30, 0.20) - 0.009)
        d = np.minimum(d, np.minimum(np.sqrt((x + 0.33) ** 2 + (y - 0.17) ** 2) - 0.085, np.maximum(np.abs(x + 0.06) - 0.42, np.abs(y - 0.02) - 0.022)))
        return d, np.exp(-np.sqrt(x * x + (y - 0.76) ** 2) / 0.012)
    if kind == 22:                                              # something with a very long neck
        h = np.where(a > 0.5, 1.0, -1.0)
        x = x * h
        t = np.clip((x - 0.14) / 0.36, 0, 1)
        neck = np.where((x > 0.10) & (x < 0.50), np.abs(y - 0.44 - (0.40 + 0.08 * b) * t * t * (3 - 2 * t)) / np.sqrt(1 + (3.6 * t * (1 - t)) ** 2) - 0.060 + 0.034 * t, 9.0)
        t2 = np.clip((-x - 0.16) / 0.50, 0, 1)
        tail = np.where((x < -0.12) & (x > -0.66), np.abs(y - 0.40 + 0.24 * t2 * (1.6 - t2)) - 0.075 * (1 - t2) ** 1.5 - 0.004, 9.0)
        d = np.minimum(np.minimum(neck, tail), _oval(x + 0.02, y - 0.40, 0.25, 0.145))
        d = np.minimum(d, _oval(x - 0.53, y - 0.835 - 0.08 * b, 0.062, 0.030))
        legs = np.minimum(np.minimum(_reach(x, y, -0.15, 0.36, -0.17, 0), _reach(x, y, 0.13, 0.36, 0.15, 0)) - 0.034, np.minimum(_reach(x, y, -0.09, 0.32, -0.06, 0), _reach(x, y, 0.08, 0.32, 0.04, 0)) - 0.028)
        return np.minimum(d, legs), lamp
    if kind == 23:                                              # a mountain that is awake
        s = np.abs(x)
        side = 0.09 + 0.62 * np.maximum(1 - y / 0.62, 0) ** 1.7
        d = np.maximum((s - side) * 0.7, np.maximum(y - 0.62 + 0.03 * np.cos(x * 40 + a * 9), -y)) + 0.006 * np.sin(x * 50 + a * 30) * np.sin(y * 40)
        run = np.abs(x - 0.05 * np.sin(y * 14 + a * 9) - (a - 0.5) * 0.5 * (0.62 - y))
        px = x - 0.12 * np.maximum(y - 0.62, 0) * (1 + b)
        cloud = noise(np.stack([px * 9, y * 9, np.zeros_like(x) + 7 * a], -1)) * 0.6 + noise(np.stack([px * 24, y * 24, np.zeros_like(x) + 9 * b], -1)) * 0.4
        puff = np.exp(-(px / (0.05 + 0.42 * np.maximum(y - 0.62, 0))) ** 2) * step(0.30, 0.62, cloud) * np.exp(-np.maximum(y - 0.62, 0) * 3.4) * (y > 0.60)
        return d, 0.8 * np.exp(-run / 0.007) * np.exp(-np.maximum(0.60 - y, 0) * 3.0) * (y < 0.60) + 0.65 * puff + 0.8 * np.exp(-np.sqrt((x / 2.5) ** 2 + (y - 0.62) ** 2) / 0.022)
    if kind == 24:                                              # a bridge hung between two towers
        s = np.abs(x)
        q = np.abs(s - 0.80)
        sag = 0.30 + 0.68 * np.minimum((s / 0.80) * (s / 0.80), 1)
        hang = np.maximum(1 - np.maximum(s - 0.80, 0) / 0.85, 0)
        rope = sag * (1 - _past(0.80, s)) + (0.22 + 0.76 * hang * hang) * _past(0.80, s)
        d = np.maximum(np.minimum(np.abs(q - 0.035) - 0.016, np.maximum(q - 0.045, np.abs(np.abs(y - 0.63) - 0.22) - 0.014)), np.maximum(y - 1, -y))
        d = np.minimum(d, np.maximum(np.abs(y - 0.22) - 0.020, s - 1.75))
        d = np.minimum(d, np.maximum(np.abs(y - rope) * 0.6 - 0.005, s - 1.65))
        p = s * 14
        d = np.minimum(d, np.maximum(np.maximum(np.abs(p - np.floor(p) - 0.5) / 14 - 0.0025, np.maximum(y - rope, 0.22 - y)), s - 1.60))
        u = s * 6
        lamp = np.exp(-np.sqrt((u - np.floor(u) - 0.5) * (u - np.floor(u) - 0.5) / 36 + (y - 0.26) * (y - 0.26)) / 0.011) * (1 - _past(1.75, s)) + np.exp(-np.sqrt(q * q + (y - 1.02) * (y - 1.02)) / 0.013)
        return d, lamp
    if kind == 25:                                              # pyramids, a great one and its small one
        x = x * np.sign(a - 0.5)
        s = np.abs(x)
        t = x - 0.95
        one = np.maximum((s - 0.80 * (1 - y)) * 0.78, -y)
        two = np.maximum((np.abs(t) - 0.80 * (0.42 + 0.2 * b - y)) * 0.78, -y)
        d = np.minimum(one, two) + 0.004 * np.sin(y * 95) + 0.003 * np.sin(x * 60 + y * 40)
        edge = x - 0.26 * (1 - y)
        row = np.abs(y * 16 - np.floor(y * 16) - 0.5)
        lamp = (1 - _past(-0.004, one)) * _past(0, edge) * (0.16 + 0.10 * row) + (1 - _past(-0.004, two)) * _past(0, t - 0.26 * (0.42 + 0.2 * b - y)) * (0.12 + 0.08 * row)
        return d, lamp
    if kind == 26:                                              # a tall mast and its three blades
        t = a * 2.0944
        q = y - 0.70
        d = np.maximum(np.abs(x) - 0.012 - 0.012 * (1 - y), np.maximum(y - 0.70, -y))
        d = np.minimum(d, _reach(x, q, 0, 0, 0.30 * np.sin(t), 0.30 * np.cos(t)) - 0.020 + 0.045 * np.sqrt(x * x + q * q))
        d = np.minimum(d, _reach(x, q, 0, 0, 0.30 * np.sin(t + 2.0944), 0.30 * np.cos(t + 2.0944)) - 0.020 + 0.045 * np.sqrt(x * x + q * q))
        d = np.minimum(d, _reach(x, q, 0, 0, 0.30 * np.sin(t + 4.1888), 0.30 * np.cos(t + 4.1888)) - 0.020 + 0.045 * np.sqrt(x * x + q * q))
        d = np.minimum(d, np.sqrt(x * x + q * q) - 0.024)
        lamp = np.exp(-np.sqrt(x * x + (q - 0.03) * (q - 0.03)) / 0.013)
        return d, lamp
    if kind == 27:                                              # a castle on its hill
        x = x * np.sign(a - 0.5)
        s = np.abs(x)
        notch = 0.020 * _past(0.5, x * 14 - np.floor(x * 14))
        d = np.maximum(s - 0.42, np.maximum(y - 0.44 - notch, -y))
        d = np.minimum(d, np.maximum(np.abs(x + 0.10) - 0.13, np.maximum(y - 0.70 - notch, -y)))
        d = np.minimum(d, np.maximum(np.abs(s - 0.42) - 0.060, np.maximum(y - 0.58, -y)))
        d = np.minimum(d, np.maximum((np.abs(s - 0.42) - 0.085 * (0.80 - y) / 0.22) * 0.9, 0.57 - y))
        d = np.minimum(d, np.maximum(np.abs(x - 0.16) - 0.050, np.maximum(y - 0.80, -y)))
        d = np.minimum(d, np.maximum((np.abs(x - 0.16) - 0.075 * (1.02 - y) / 0.23) * 0.9, 0.79 - y))
        d = np.minimum(d, np.maximum(np.maximum(np.abs(x + 0.045) - 0.050, np.abs(y - 0.90) - 0.026), (x + 0.045) * 0.4 + np.abs(y - 0.90) - 0.030))
        d = np.minimum(d, _reach(x, y, -0.10, 0.68, -0.10, 0.93) - 0.005)
        d = np.minimum(d, _oval(x, y - 0, 0.85, 0.17) + 0.012 * np.sin(x * 23 + b * 9))
        u = x * 9
        v = y * 7
        lamp = np.exp(-np.maximum(np.maximum(np.abs(u - np.floor(u) - 0.5) / 9 / 0.012, np.abs(v - np.floor(v) - 0.5) / 7 / 0.020) - 1, 0) * 3) * _past(0.45, np.sin(np.floor(u) * 12.9 + np.floor(v) * 78.2 + b * 40)) * (1 - _past(0.60, y)) * _past(0.20, y) * (1 - _past(0.42, s))
        return d, lamp
    if kind == 28:                                              # an iceberg, lit from somewhere inside
        x = x * np.sign(a - 0.5)
        top = 0.93 - 1.9 * np.abs(x + 0.10) * _past(x, -0.10) - 0.95 * (x + 0.10) * _past(-0.10, x)
        back = 0.60 - 1.25 * np.abs(x - 0.36)
        top = np.maximum(np.maximum(top, back), 0.20 - 0.30 * np.maximum(np.abs(x) - 0.45, 0) - 3 * np.maximum(np.abs(x) - 0.72, 0))
        d = np.maximum((y - top) * 0.55, -y) + 0.014 * np.abs(np.sin(x * 17 + a * 20)) + 0.006 * np.sin(x * 60 + y * 25)
        crack = np.minimum(np.abs(x + 0.10 - 0.33 * (0.93 - y) + 0.02 * np.sin(y * 30)), np.abs(x - 0.36 + 0.28 * (0.60 - y)))
        band = np.abs(y - 0.24 - 0.10 * x - 0.03 * np.sin(x * 9 + b * 9))
        lamp = (1 - _past(-0.004, d)) * (0.08 + 0.30 * np.exp(-crack / 0.02) + 0.22 * np.exp(-np.maximum(y, 0) / 0.10) + 0.18 * np.exp(-band / 0.012))
        return d, lamp
    if kind == 29:                                              # a switchback, all hills and trestles
        s = np.abs(x)
        track = 0.50 + 0.40 * np.cos(x * 4.2 + 0.7) * np.exp(-0.35 * (x + 1) * _past(-1, x)) + 0.05 * np.sin(x * 9 + a * 6)
        track = track * (1 - step(1.15, 1.50, s)) + 0.03
        d = np.maximum(np.abs(y - track) * 0.55 - 0.012, s - 1.50)
        u = x * 9
        v = y * 9
        post = np.abs(u - np.floor(u) - 0.5) / 9 - 0.004
        cross = np.minimum(np.abs(u - np.floor(u) - v + np.floor(v)), np.abs(u - np.floor(u) + v - np.floor(v) - 1)) / 9 * 0.7 - 0.0028
        d = np.minimum(d, np.maximum(np.maximum(np.minimum(post, cross), y - track), s - 1.45))
        c = x - 0.45 + 0.9 * b
        d = np.minimum(d, np.maximum(np.abs(c) - 0.16, np.abs(y - track - 0.045) - 0.025 - 0.010 * np.sin(c * 60)))
        w = x * 12
        lamp = np.exp(-np.sqrt((w - np.floor(w) - 0.5) * (w - np.floor(w) - 0.5) / 144 + (y - track - 0.012) * (y - track - 0.012)) / 0.010) * (1 - _past(1.46, s))
        return d, lamp
    if kind == 30:                                              # a bonfire, and people round it
        s = np.abs(x)
        stick = np.minimum(_reach(x, y, -0.24, 0, 0.06, 0.34), _reach(x, y, 0.24, 0, -0.06, 0.34)) - 0.016
        stick = np.minimum(stick, np.minimum(_reach(x, y, -0.13, 0, 0.03, 0.38), _reach(x, y, 0.13, 0, -0.04, 0.36)) - 0.014)
        f = s - 0.62
        g = f - 0.20
        man = np.minimum(np.minimum(_reach(f, y, 0, 0.10, 0, 0.17) - 0.026, np.sqrt(f * f + (y - 0.225) * (y - 0.225)) - 0.022), np.minimum(_reach(f, y, -0.012, 0.10, -0.025, 0), _reach(f, y, 0.012, 0.10, 0.025, 0)) - 0.010)
        man = np.minimum(man, _reach(f, y, 0, 0.17, -0.055, 0.24) - 0.008)
        man = np.minimum(man, np.minimum(np.minimum(_reach(g, y, 0, 0.08, 0, 0.13) - 0.022, np.sqrt(g * g + (y - 0.175) * (y - 0.175)) - 0.019), _reach(g, y, 0, 0.08, 0, 0) - 0.016))
        d = np.minimum(stick, man)
        sway = x + 0.05 * np.sin(y * 9 + a * 20) * y
        wide = 0.27 * (1 - 0.95 * y) * (0.55 + 0.9 * np.sqrt(np.maximum(y, 0) + 0.02)) + 0.09 * (_grain(x * 8, y * 5, 9 * a) - 0.5)
        torn = _grain(x * 13, y * 6 + 3 * b, 5) - 0.75 * y
        fire = step(0, 0.07, wide - np.abs(sway)) * step(0.02, 0.30, torn) * _past(0, y)
        lamp = fire * (1.15 - 0.75 * y) + 0.16 * np.exp(-np.sqrt(x * x + (y - 0.25) * (y - 0.25)) / 0.26)
        return d, lamp
    if kind == 31:                                              # a giant in stone, one arm up
        x = x * np.sign(a - 0.5)
        s = np.abs(x)
        d = np.maximum(s - 0.17, np.maximum(y - 0.16, -y))
        d = np.minimum(d, np.maximum(s - 0.20, np.abs(y - 0.165) - 0.014))
        d = np.minimum(d, np.minimum(_reach(x, y, -0.030, 0.46, -0.050, 0.18), _reach(x, y, 0.030, 0.46, 0.055, 0.18)) - 0.028)
        d = np.minimum(d, np.maximum(s - 0.062 - 0.05 * np.maximum(y - 0.44, 0), np.maximum(y - 0.70, 0.40 - y)))
        d = np.minimum(d, np.sqrt(x * x + (y - 0.765) * (y - 0.765)) - 0.038)
        d = np.minimum(d, _reach(x, y, 0, 0.66, 0, 0.76) - 0.022)
        d = np.minimum(d, _reach(x, y, -0.055, 0.685, 0.055, 0.685) - 0.026)
        d = np.minimum(d, np.minimum(_reach(x, y, 0.065, 0.68, 0.125, 0.80), _reach(x, y, 0.125, 0.80, 0.105, 0.95)) - 0.019)
        d = np.minimum(d, np.minimum(_reach(x, y, -0.065, 0.68, -0.130, 0.56), _reach(x, y, -0.130, 0.56, -0.085, 0.46)) - 0.018)
        d = np.minimum(d, np.maximum(np.maximum(-0.040 - x - 0.30 * (0.70 - y), x - 0.02), np.maximum(y - 0.70, 0.22 - y)))
        d = np.minimum(d, np.maximum(np.abs(x - 0.105) - 0.022, np.abs(y - 0.965) - 0.012))
        lamp = np.exp(-np.sqrt((x - 0.105) * (x - 0.105) * 2 + (y - 1.01) * (y - 1.01)) / 0.024) * (0.4 + b)
        return d, lamp
    if kind == 32:                                              # a mill with its chimneys going
        x = x * np.sign(a - 0.5)
        u = x * 7
        saw = 0.24 + 0.09 * (u - np.floor(u))
        d = np.maximum(np.maximum(-0.62 - x, x - 0.30), np.maximum(y - saw, -y))
        d = np.minimum(d, np.maximum(np.abs(x - 0.40) - 0.045 + 0.018 * y, np.maximum(y - 0.98, -y)))
        d = np.minimum(d, np.maximum(np.abs(x - 0.55) - 0.042 + 0.018 * y, np.maximum(y - 0.78, -y)))
        d = np.minimum(d, np.minimum(np.maximum(np.abs(x - 0.40) - 0.036, np.abs(y - 0.96) - 0.012), np.maximum(np.abs(x - 0.55) - 0.036, np.abs(y - 0.76) - 0.012)))
        over = np.maximum(y - 0.98, 0)
        px = (x - 0.40 - 0.7 * over) / (0.03 + 0.35 * over)
        low = np.maximum(y - 0.78, 0)
        qx = (x - 0.55 - 0.65 * low) / (0.03 + 0.32 * low)
        cloud = step(0.32, 0.60, _grain(x * 9 - y * 7, y * 12, 7 * a))
        lamp = 0.36 * cloud * (np.exp(-px * px) * _past(0.98, y) * np.exp(-over * 5) + np.exp(-qx * qx) * _past(0.78, y) * np.exp(-low * 5))
        v = y * 11
        w = x * 14
        lamp = lamp + np.exp(-np.maximum(np.maximum(np.abs(w - np.floor(w) - 0.5) / 14 / 0.018, np.abs(v - np.floor(v) - 0.5) / 11 / 0.022) - 1, 0) * 3) * _past(0.1, np.sin(np.floor(w) * 12.9 + np.floor(v) * 78.2 + b * 40)) * (1 - _past(0.182, y)) * _past(-0.57, x) * (1 - _past(0.28, x))
        return d, lamp
    if kind == 33:                                              # a poplar, straight up
        lean = 0.03 * np.sin(y * 3 + a * 6)
        q = _unit(y / 1)
        wide = 0.125 * np.sqrt(np.maximum(q * (1 - q) * 4, 0)) * (1.12 - 0.55 * q)
        d = np.maximum(np.abs(x - lean) - wide - 0.012 * np.sin(y * 55 + a * 40) * np.sin(x * 70) - 0.008 * np.sin(y * 23 + b * 9), np.maximum(y - 1, 0.07 - y)) * 0.9
        d = np.minimum(d, np.maximum(np.abs(x) - 0.014, np.maximum(y - 0.2, -y)))
        return d, lamp
    if kind == 34:                                              # a firework, open
        q = y - 0.45 - 0.75 * b
        r = np.sqrt(x * x + q * q)
        big = 0.30 + 0.14 * a
        turn = np.arctan2(x, q + 0.0001) / 6.2831853
        u = turn * 22 + a
        v = turn * 13 + b
        f = np.abs(u - np.floor(u) - 0.5) / 22 * 6.2831853 * r
        g = np.abs(v - np.floor(v) - 0.5) / 13 * 6.2831853 * r
        fall = q + 0.5 * r * r
        far = np.sqrt(x * x + fall * fall)
        lamp = np.exp(-f / 0.0045) * step(0.12 * big, big, r) * (1 - step(0.93 * big, big, r)) * 0.8 + 1.2 * np.exp(-np.sqrt(f * f + (r - big) * (r - big)) / 0.012)
        lamp = lamp + 0.7 * np.exp(-g / 0.004) * (1 - step(0.40 * big, 0.55 * big, r)) + 0.20 * np.exp(-r / 0.13)
        lamp = lamp + 0.35 * np.exp(-np.abs(x - 0.03 * np.sin(y * 9)) / 0.004) * _past(0, y) * (1 - _past(0, q)) * _unit(y * 1.2)
        d = 9 + 0 * x
        return d, lamp
    if kind == 35:                                              # a camel, one of a string of them
        t = 0.05 * np.sin(a * 20)
        d = _oval(x, y - 0.58, 0.27, 0.120)
        hump = (x + 0.02) / 0.17
        d = np.minimum(d, np.maximum((y - 0.62 - 0.24 * np.exp(-hump * hump * 1.6)) * 0.75, np.maximum(np.abs(x + 0.02) - 0.25, 0.56 - y)))
        d = np.minimum(d, np.minimum(_reach(x, y, 0.20, 0.58, 0.35, 0.51) - 0.062, np.minimum(_reach(x, y, 0.35, 0.50, 0.42, 0.62) - 0.044, _reach(x, y, 0.42, 0.62, 0.43, 0.85) - 0.031)))
        d = np.minimum(d, np.minimum(_oval(x - 0.49, y - 0.86, 0.085, 0.034), _reach(x, y, 0.43, 0.88, 0.425, 0.93) - 0.010))
        d = np.minimum(d, np.minimum(_reach(x, y, 0.19, 0.54, 0.20 + t, 0.28), _reach(x, y, 0.20 + t, 0.28, 0.17 + 2 * t, 0)) - 0.022)
        d = np.minimum(d, np.minimum(_reach(x, y, 0.13, 0.54, 0.13 - t, 0.28), _reach(x, y, 0.13 - t, 0.28, 0.08 - 2 * t, 0)) - 0.020)
        d = np.minimum(d, np.minimum(_reach(x, y, -0.20, 0.56, -0.17 + t, 0.28), _reach(x, y, -0.17 + t, 0.28, -0.22 + 2 * t, 0)) - 0.022)
        d = np.minimum(d, np.minimum(_reach(x, y, -0.13, 0.54, -0.10 - t, 0.28), _reach(x, y, -0.10 - t, 0.28, -0.14 - 2 * t, 0)) - 0.020)
        d = np.minimum(d, np.minimum(_reach(x, y, -0.26, 0.60, -0.30, 0.38) - 0.008, np.maximum(np.abs(np.abs(x + 0.02) - 0.13) - 0.055, np.abs(y - 0.60) - 0.075)))
        lamp = np.exp(-np.sqrt((x + 0.02) * (x + 0.02) + (y - 0.93) * (y - 0.93)) / 0.014) * _past(0.72, b)
        return d, lamp
    if kind == 36:                                              # a viaduct, and now and then a train
        s = np.abs(x)
        arch = np.maximum(np.sqrt(x * x + np.maximum(y - 0.52, 0) * np.maximum(y - 0.52, 0)) - 0.375, y - 0.90)
        d = np.maximum(0 - arch, np.maximum(y - 0.96, -y))
        d = np.minimum(d, np.maximum(s - 0.6, np.abs(y - 0.965) - 0.018))
        d = np.minimum(d, np.maximum(np.abs(s - 0.5) - 0.150, np.abs(y - 0.50) - 0.012))
        train = _past(0.60, b)
        d = np.minimum(d, np.maximum(np.maximum(s - 0.485, np.abs(y - 1.055) - 0.050), 9 * (1 - train)))
        w = x * 7
        lamp = train * np.exp(-np.maximum(np.maximum(np.abs(w - np.floor(w) - 0.5) / 7 / 0.042, np.abs(y - 1.068) / 0.018) - 1, 0) * 3) * (1 - _past(0.44, s))
        return d, lamp
    if kind == 37:                                              # hot water going up
        over = np.maximum(y - 0.02, 0)
        wide = 0.030 + 0.16 * over * over + 0.20 * step(0.55, 1, y) * (0.6 + 0.4 * b)
        px = (x - 0.10 * over * over * (a - 0.5)) / wide
        tall = 1 - 0.45 * px * px * 0.5
        torn = _grain(x * 15, y * 7, 9 * a) * 0.55 + _grain(x * 34, y * 17, 7 * b) * 0.45
        lamp = np.exp(-px * px) * step(0.05, 0.62, torn + 0.30 * (1 - y)) * _past(0, y) * (1 - step(tall * 0.80, tall * 1.12, y)) * (1.05 - 0.45 * y)
        lamp = lamp + 0.30 * np.exp(-np.abs(x) / 0.12) * np.exp(-over / 0.05) * _past(0, y)
        d = _oval(x, y, 0.34, 0.055) + 0.010 * np.sin(x * 33 + a * 9)
        return d, lamp
    if kind == 38:                                              # a scarecrow, not managing it
        t = 0.12 * (a - 0.5)
        x = x - t * y
        s = np.abs(x)
        d = np.maximum(s - 0.013, np.maximum(y - 0.92, -y))
        d = np.minimum(d, _reach(x, y, -0.34, 0.66, 0.34, 0.68) - 0.011)
        rag = 0.030 * np.abs(np.sin(x * 30 + b * 9))
        d = np.minimum(d, np.maximum(s - 0.10 - 0.10 * (0.70 - y), np.maximum(y - 0.71, 0.34 + rag - y)))
        d = np.minimum(d, np.maximum(np.maximum(s - 0.30, 0.08 - s), np.maximum(y - 0.71, 0.58 + rag - y)))
        d = np.minimum(d, np.sqrt(x * x + (y - 0.80) * (y - 0.80)) - 0.066)
        d = np.minimum(d, np.maximum(s - 0.150, np.abs(y - 0.865 + 0.03 * s) - 0.011))
        d = np.minimum(d, np.maximum(s - 0.072 + 0.10 * (y - 0.87), np.maximum(y - 0.97, 0.86 - y)))
        p = x - 0.27
        d = np.minimum(d, np.minimum(_oval(p, y - 0.735, 0.052, 0.027), np.minimum(np.sqrt((p - 0.045) * (p - 0.045) + (y - 0.765) * (y - 0.765)) - 0.020, _reach(p, y, -0.04, 0.73, -0.10, 0.70) - 0.009)))
        d = np.minimum(d, np.minimum(_reach(s, y, 0.34, 0.67, 0.385, 0.69), _reach(s, y, 0.34, 0.67, 0.375, 0.64)) - 0.005)
        return d, lamp
    if kind == 39:                                              # a gate with nothing on either side of it
        s = np.abs(x)
        d = np.maximum(np.abs(s - 0.30 + 0.05 * y) - 0.030, np.maximum(y - 0.90, -y))
        d = np.minimum(d, np.maximum(s - 0.38, np.abs(y - 0.70) - 0.022))
        d = np.minimum(d, np.maximum(s - 0.45, np.abs(y - 0.885 - 0.10 * s * s) - 0.020))
        d = np.minimum(d, np.maximum(s - 0.52 + 0.3 * (0.94 - y), np.abs(y - 0.94 - 0.14 * s * s) - 0.030))
        d = np.minimum(d, np.maximum(s - 0.028, np.abs(y - 0.79) - 0.075))
        d = np.minimum(d, np.maximum(np.abs(s - 0.30) - 0.048, np.maximum(y - 0.05, -y)))
        lamp = np.exp(-np.maximum(np.maximum(np.abs(s - 0.17) / 0.024, np.abs(y - 0.61) / 0.036) - 1, 0) * 2.5) * _past(0.35, b)
        d = np.minimum(d, np.maximum(np.abs(s - 0.17) - 0.004, np.abs(y - 0.665) - 0.03))
        return d, lamp
    if kind == 40:                                              # a sunflower, its face to you
        t = 0.10 * (a - 0.5)
        px = x - t
        py = y - 0.80
        r = np.sqrt(px * px + py * py)
        turn = np.arctan2(py, px)
        d = np.minimum(_reach(x, y, 0, 0, 0.6 * t, 0.40), _reach(x, y, 0.6 * t, 0.40, t, 0.72)) - 0.013
        d = np.minimum(d, r - 0.140 - 0.045 * np.abs(np.cos(turn * 8 + a * 6)))
        d = np.minimum(d, _oval(x - 0.10, y - 0.36 - 0.35 * (x - 0.10), 0.100, 0.034))
        d = np.minimum(d, _oval(x + 0.09, y - 0.22 + 0.35 * (x + 0.09), 0.095, 0.032))
        lamp = 0.85 * np.exp(-np.abs(r - 0.150) / 0.018) * (0.25 + 0.75 * np.abs(np.cos(turn * 8 + a * 6))) + 0.30 * np.exp(-np.abs(r - 0.085) / 0.010)
        return d, lamp
    if kind == 41:                                              # a candle that has been burning for some time
        s = np.abs(x)
        high = 0.62 - 0.26 * a
        d = np.maximum(s - 0.075, np.maximum(y - high - 0.020 * np.sin(x * 70 + b * 9), -y))
        d = np.minimum(d, np.maximum(np.abs(x - 0.062) - 0.017, np.maximum(y - high, high - 0.17 - 0.10 * b - y)))
        d = np.minimum(d, np.maximum(np.abs(x + 0.055) - 0.015, np.maximum(y - high, high - 0.09 - 0.12 * a - y)))
        d = np.minimum(d, np.minimum(_oval(x, y - 0.030, 0.170, 0.034), _oval(x - 0.19, y - 0.05, 0.045, 0.040)))
        d = np.minimum(d, np.maximum(s - 0.005, np.abs(y - high - 0.035) - 0.035))
        py = y - high - 0.115
        px = x - 0.018 * np.sin(9 * b) * (py + 0.06) / 0.1
        wide = 0.032 * _unit(1 - py / 0.090) * _unit((py + 0.070) / 0.045)
        lamp = 1.2 * np.exp(-np.maximum(np.abs(px) - wide, 0) / 0.008) * _past(np.abs(py - 0.010), 0.080) + 0.30 * np.exp(-np.sqrt(x * x + py * py) / 0.060)
        return d, lamp
    if kind == 42:                                              # a whale going down
        t = 0.16 * (a - 0.5)
        p = np.abs(x - t * y)
        d = np.maximum(p - 0.040 - 0.16 * _unit(1 - y / 0.62) * _unit(1 - y / 0.62), np.maximum(y - 0.70, -y))
        d = np.minimum(d, _reach(p, y, 0, 0.67, 0.24, 0.84) - 0.075 + 0.10 * p)
        d = np.minimum(d, _reach(p, y, 0.24, 0.84, 0.45, 0.83) - 0.052 + 0.115 * (p - 0.24) / 0.5)
        d = np.minimum(d, _reach(p, y, 0.45, 0.83, 0.50, 0.78) - 0.006)
        lamp = 0.8 * np.exp(-np.abs(y - 0.010) / 0.012) * np.exp(-np.maximum(p - 0.20, 0) / 0.10) * _past(0, y)
        return d, lamp
    if kind == 43:                                              # chessmen, left where they were
        s = np.abs(x)
        d = np.maximum(s - 0.060 - 0.13 * _unit(1 - y / 0.55) * _unit(1 - y / 0.55), np.maximum(y - 0.68, -y))
        d = np.minimum(d, np.maximum(s - 0.215, np.abs(y - 0.040) - 0.040))
        d = np.minimum(d, np.maximum(s - 0.170, np.abs(y - 0.110) - 0.016))
        d = np.minimum(d, np.maximum(s - 0.115, np.abs(y - 0.665) - 0.020))
        pawn = np.sqrt(x * x + (y - 0.775) * (y - 0.775)) - 0.105
        king = np.minimum(np.maximum(s - 0.075 - 0.35 * (y - 0.70), np.abs(y - 0.770) - 0.090), np.minimum(np.maximum(s - 0.014, np.abs(y - 0.925) - 0.075), np.maximum(s - 0.046, np.abs(y - 0.940) - 0.014)))
        tower = np.maximum(s - 0.112, np.maximum(y - 0.785 - 0.055 * _unit(4 * np.cos(x * 58) + 0.5), 0.680 - y))
        d = np.minimum(d, np.where(a < 0.45, pawn, ( np.where(a < 0.75, king, tower))))
        return d, lamp
    if kind == 44:                                              # a street lamp, lit
        s = np.abs(x)
        d = np.maximum(s - 0.011, np.maximum(y - 0.80, -y))
        d = np.minimum(d, np.minimum(np.maximum(s - 0.030, np.abs(y - 0.070) - 0.070), np.maximum(s - 0.020, np.abs(y - 0.180) - 0.012)))
        d = np.minimum(d, np.maximum(s - 0.075, np.abs(y - 0.735) - 0.006))
        d = np.minimum(d, np.maximum(np.abs(s - 0.040 - 0.28 * (y - 0.80)) - 0.004, np.abs(y - 0.855) - 0.055))
        d = np.minimum(d, np.maximum(s - 0.068 + 1.1 * (y - 0.912), np.maximum(y - 0.970, 0.910 - y)))
        d = np.minimum(d, np.maximum(s - 0.005, np.abs(y - 0.975) - 0.020))
        py = y - 0.850
        r = np.sqrt(x * x + py * py)
        lamp = 1.2 * np.exp(-r / 0.022) + 0.28 * np.exp(-r / 0.110)
        return d, lamp
    if kind == 45:                                              # a dandelion clock, some of it gone
        t = 0.16 * (a - 0.5)
        px = x - t
        py = y - 0.79
        r = np.sqrt(px * px + py * py)
        turn = np.arctan2(py, px)
        d = np.minimum(_reach(x, y, 0, 0, 0.3 * t, 0.42), _reach(x, y, 0.3 * t, 0.42, t, 0.77)) - 0.009
        d = np.minimum(d, r - 0.026)
        left = _unit(1 - 2.2 * _unit(np.cos(turn - 0.6) - 1.35 + 0.9 * b))
        spoke = np.abs(np.cos(turn * 9))
        lamp = left * (0.55 * np.exp(-np.abs(r - 0.165) / 0.016) * (0.30 + 0.70 * spoke) + 0.22 * _past(r, 0.165) * step(0.90, 1, spoke) + 0.10 * np.exp(-r / 0.12))
        px = x - t - 0.24 - 0.10 * b
        py = y - 0.90 - 0.08 * a
        lamp = lamp + 0.6 * np.exp(-np.abs(np.sqrt(px * px + py * py) - 0.022) / 0.006) * _past(-0.004, py) + 0.4 * np.exp(-_reach(px, py, 0, 0, -0.010, -0.055) / 0.004)
        return d, lamp
    if kind == 46:                                              # a fan of coral
        p = np.abs(x - 0.03 * np.sin(y * 9 + a * 6))
        d = _reach(p, y, 0, 0, 0, 0.34) - 0.030 + 0.030 * y
        d = np.minimum(d, _reach(p, y, 0, 0.18, 0.24, 0.50) - 0.022 + 0.020 * p)
        d = np.minimum(d, _reach(p, y, 0, 0.34, 0.11, 0.68) - 0.017)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.24, 0.50, 0.42, 0.62), _reach(p, y, 0.24, 0.50, 0.29, 0.80)) - 0.014)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.14, 0.37, 0.41, 0.40), _reach(p, y, 0.33, 0.56, 0.41, 0.75)) - 0.012)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.11, 0.68, 0.18, 0.93), _reach(p, y, 0.11, 0.68, 0.03, 0.96)) - 0.012)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.26, 0.62, 0.19, 0.76), _reach(p, y, 0.055, 0.51, 0.01, 0.66)) - 0.010)
        d = d + 0.006 * np.sin(x * 90) * np.sin(y * 90)
        lamp = 0.5 * np.exp(-np.sqrt((p - 0.42) * (p - 0.42) + (y - 0.62) * (y - 0.62)) / 0.012) + 0.5 * np.exp(-np.sqrt((p - 0.18) * (p - 0.18) + (y - 0.93) * (y - 0.93)) / 0.012)
        return d, lamp
    if kind == 47:                                              # a parasol, and somebody's chair
        t = 0.30 * (a - 0.5)
        p = x - t * (y - 0.1)
        q = y + t * p
        d = np.maximum(np.abs(p) - 0.009, np.maximum(q - 0.93, -y))
        rib = p / 0.115
        hang = 0.030 * np.abs(np.sin(rib * 3.14159))
        d = np.minimum(d, np.maximum(_oval(p, q - 0.60, 0.345, 0.310), 0.63 - hang - q))
        d = np.minimum(d, np.sqrt(p * p + (q - 0.935) * (q - 0.935)) - 0.014)
        c = x - 0.30
        d = np.minimum(d, np.minimum(_reach(c, y, -0.13, 0, 0.10, 0.30), _reach(c, y, 0.07, 0, -0.12, 0.17)) - 0.007)
        d = np.minimum(d, np.minimum(_reach(c, y, -0.12, 0.17, -0.03, 0.09), _reach(c, y, -0.03, 0.09, 0.10, 0.30)) - 0.011)
        lamp = 0.35 * _past(np.maximum(_oval(p, q - 0.60, 0.330, 0.295), 0.645 - hang - q), 0) * _past(0.5, ((rib * 0.5 + 0.25) - np.floor(rib * 0.5 + 0.25)))
        return d, lamp
    if kind == 48:                                              # a teapot, just made
        s = np.abs(x)
        d = np.maximum(_oval(x, y - 0.33, 0.300, 0.270), 0.06 - y)
        d = np.minimum(d, np.maximum(s - 0.170, np.abs(y - 0.055) - 0.030))
        d = np.minimum(d, np.maximum(_oval(x, y - 0.585, 0.150, 0.060), 0.585 - y))
        d = np.minimum(d, np.sqrt(x * x + (y - 0.675) * (y - 0.675)) - 0.030)
        d = np.minimum(d, np.minimum(_reach(x, y, 0.24, 0.26, 0.40, 0.40) - 0.045, _reach(x, y, 0.40, 0.40, 0.47, 0.60) - 0.028))
        px = x + 0.33
        py = y - 0.36
        d = np.minimum(d, np.abs(np.sqrt(px * px + 0.75 * py * py) - 0.130) - 0.022)
        over = np.maximum(y - 0.62, 0)
        reel = x - 0.485 - 0.035 * np.sin(y * 24 + a * 9) * _unit(over * 6)
        lamp = 0.55 * np.exp(-reel * reel / (0.00012 + 0.004 * over)) * _past(0.62, y) * _unit(1 - over / 0.42)
        lamp = lamp + 0.40 * np.exp(-np.abs(y - 0.34 - 0.03 * np.sin(x * 42)) / 0.008) * _past(_oval(x, y - 0.33, 0.285, 0.255), 0)
        return d, lamp
    if kind == 49:                                              # a straw hive on its bench
        s = np.abs(x)
        d = np.maximum(_oval(x, y - 0.30, 0.270 + 0.012 * np.sin(y * 70), 0.560), 0.26 - y)
        d = np.minimum(d, np.maximum(s - 0.360, np.abs(y - 0.235) - 0.022))
        d = np.minimum(d, np.maximum(np.abs(s - 0.280 - 0.10 * (0.22 - y)) - 0.017, np.maximum(y - 0.22, -y)))
        d = np.minimum(d, _reach(x, y, 0, 0.84, 0, 0.89) - 0.018)
        py = np.maximum(y - 0.30, 0)
        lamp = 0.9 * np.exp(-np.maximum(np.sqrt(x * x + py * py) - 0.036, 0) / 0.007) * _past(0.262, y)
        px = x - 0.36 - 0.10 * np.sin(a * 31)
        py = y - 0.62 - 0.16 * np.sin(b * 27)
        lamp = lamp + 0.6 * np.exp(-np.sqrt(px * px + py * py) / 0.009)
        px = x + 0.38 + 0.08 * np.sin(b * 41)
        py = y - 0.48 - 0.20 * np.sin(a * 19)
        lamp = lamp + 0.6 * np.exp(-np.sqrt(px * px + py * py) / 0.009)
        return d, lamp
    if kind == 50:                                              # a headstone, and not a straight one
        t = 0.22 * (a - 0.5)
        p = x - t * y
        q = y + t * x
        pa = np.abs(p)
        rounded = np.maximum(np.sqrt(p * p + np.maximum(q - 0.52, 0) * np.maximum(q - 0.52, 0)) - 0.230, -y)
        cross = np.minimum(np.maximum(pa - 0.050, np.maximum(q - 0.96, -y)), np.maximum(pa - 0.215, np.abs(q - 0.700) - 0.048))
        cross = np.minimum(cross, np.abs(np.sqrt(p * p + (q - 0.700) * (q - 0.700)) - 0.140) - 0.022)
        cross = np.minimum(cross, np.maximum(pa - 0.150, np.maximum(q - 0.140, -y)))
        d = np.where(b < 0.55, rounded, cross)
        d = np.minimum(d, _oval(x - 0.03, y, 0.360, 0.050 + 0.02 * a))
        lamp = 0.9 * np.exp(-np.sqrt((x - 0.27) * (x - 0.27) + (y - 0.105) * (y - 0.105)) / 0.013) * _past(0.62, a)
        return d, lamp
    if kind == 51:                                              # a cat sitting up with its back to nobody
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        d = np.maximum(_oval(x, y - 0.27, 0.190, 0.320), -y)
        d = np.minimum(d, np.maximum(s - 0.105, np.abs(y - 0.50) - 0.10))
        d = np.minimum(d, _oval(x, y - 0.690, 0.140, 0.115))
        d = np.minimum(d, _reach(s, y, 0.080, 0.740, 0.112, 0.870) - 0.040 + 0.24 * np.maximum(y - 0.740, 0))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.12, 0.030, 0.33, 0.040) - 0.030, _reach(p, y, 0.33, 0.040, 0.42, 0.150) - 0.027))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.42, 0.150, 0.41, 0.270) - 0.024, _reach(p, y, 0.41, 0.270, 0.34, 0.310) - 0.020))
        lamp = 1 * np.exp(-np.maximum(_oval(s - 0.055, y - 0.700, 0.026, 0.017), 0) / 0.006) * _past(0.25, a)
        return d, lamp
    if kind == 52:                                              # a penguin, waiting
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        d = np.maximum(_oval(x, y - 0.38, 0.185, 0.410), -y)
        d = np.minimum(d, _oval(p - 0.010, y - 0.810, 0.098, 0.105))
        d = np.minimum(d, _reach(p, y, 0.070, 0.820, 0.200, 0.790) - 0.024 + 0.090 * np.maximum(p - 0.070, 0))
        d = np.minimum(d, _reach(s, y, 0.165, 0.590, 0.265, 0.300) - 0.030 + 0.050 * np.maximum(0.590 - y, 0))
        d = np.minimum(d, _oval(s - 0.090, y - 0.016, 0.090, 0.026))
        lamp = 0.42 * _past(_oval(p - 0.030, y - 0.350, 0.120, 0.290), 0) + 0.55 * _past(_oval(p - 0.045, y - 0.700, 0.050, 0.030), 0)
        return d, lamp
    if kind == 53:                                              # a meerkat, whose turn it is
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(_reach(x, y, 0, 0.200, 0, 0.420) - 0.115, _reach(x, y, 0, 0.420, 0, 0.740) - 0.078)
        d = np.minimum(d, _oval(p - 0.010, y - 0.810, 0.118, 0.098))
        d = np.minimum(d, _reach(p, y, 0.070, 0.785, 0.150, 0.765) - 0.042 + 0.200 * np.maximum(p - 0.070, 0))
        d = np.minimum(d, _oval(s - 0.108, y - 0.850, 0.030, 0.030))
        d = np.minimum(d, _reach(s, y, 0.055, 0.150, 0.092, 0.010) - 0.038)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.060, 0.610, 0.150, 0.500), _reach(p, y, 0.150, 0.500, 0.165, 0.420)) - 0.024)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.060, 0.110, -0.220, 0.020), _reach(p, y, -0.220, 0.020, -0.400, 0.030)) - 0.017)
        lamp = 0.9 * np.exp(-np.maximum(np.sqrt((p - 0.062) * (p - 0.062) + (y - 0.825) * (y - 0.825)) - 0.012, 0) / 0.006) + 0.30 * _past(_oval(p - 0.045, y - 0.440, 0.050, 0.190), 0)
        return d, lamp
    if kind == 54:                                              # a heron who has not moved since breakfast
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(_reach(p, y, -0.010, 0, 0, 0.400), _reach(p, y, 0.050, 0, 0.040, 0.400)) - 0.009
        d = np.minimum(d, _oval(p + 0.030, y - 0.460 - 0.300 * p, 0.215, 0.088))
        d = np.minimum(d, _reach(p, y, -0.180, 0.400, -0.310, 0.310) - 0.024)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.130, 0.500, 0.215, 0.620) - 0.034, _reach(p, y, 0.215, 0.620, 0.120, 0.740) - 0.026))
        d = np.minimum(d, _reach(p, y, 0.120, 0.740, 0.165, 0.880) - 0.023)
        d = np.minimum(d, _oval(p - 0.195, y - 0.895, 0.058, 0.032))
        d = np.minimum(d, _reach(p, y, 0.240, 0.895, 0.440, 0.865) - 0.015 + 0.050 * np.maximum(p - 0.240, 0))
        d = np.minimum(d, _reach(p, y, 0.160, 0.915, 0.030, 0.900) - 0.007)
        lamp = 0.8 * np.exp(-np.maximum(np.sqrt((p - 0.212) * (p - 0.212) + (y - 0.902) * (y - 0.902)) - 0.006, 0) / 0.005) + 0.5 * np.exp(-np.abs(y - 0.012) / 0.007) * np.exp(-np.maximum(s - 0.10, 0) / 0.12)
        return d, lamp
    if kind == 55:                                              # a snowman, in somebody's good hat
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        d = np.maximum(np.sqrt(x * x + (y - 0.200) * (y - 0.200)) - 0.235, -y)
        d = np.minimum(d, np.sqrt(x * x + (y - 0.530) * (y - 0.530)) - 0.165)
        d = np.minimum(d, np.sqrt(x * x + (y - 0.765) * (y - 0.765)) - 0.112)
        d = np.minimum(d, np.minimum(np.maximum(s - 0.092, np.abs(y - 0.925) - 0.060), np.maximum(s - 0.158, np.abs(y - 0.862) - 0.012)))
        d = np.minimum(d, np.minimum(_reach(s, y, 0.130, 0.560, 0.360, 0.690), np.minimum(_reach(s, y, 0.300, 0.655, 0.330, 0.745), _reach(s, y, 0.300, 0.655, 0.390, 0.640))) - 0.009)
        lamp = 0.9 * np.exp(-np.maximum(_reach(p, y, 0, 0.760, 0.135, 0.745) - 0.018 + 0.110 * np.maximum(p, 0), 0) / 0.006)
        lamp = lamp + 0.55 * np.exp(-np.maximum(np.sqrt((s - 0.040) * (s - 0.040) + (y - 0.800) * (y - 0.800)) - 0.008, 0) / 0.005)
        lamp = lamp + 0.45 * np.exp(-np.maximum(np.maximum(s - 0.110, np.abs(y - 0.665 - 0.020 * np.cos(x * 20)) - 0.018), 0) / 0.005) + 0.45 * np.exp(-np.maximum(_reach(p, y, 0.065, 0.660, 0.095, 0.500) - 0.018, 0) / 0.005)
        return d, lamp
    if kind == 56:                                              # a pumpkin with a candle in it
        s = np.abs(x)
        d = np.minimum(_oval(x, y - 0.300, 0.160, 0.300), _oval(s - 0.130, y - 0.290, 0.185, 0.280))
        d = np.minimum(d, _oval(s - 0.235, y - 0.270, 0.150, 0.235))
        d = np.maximum(d, -y)
        d = np.minimum(d, np.minimum(_reach(x, y, 0, 0.560, 0.030, 0.680) - 0.034, _reach(x, y, 0.030, 0.680, 0.100, 0.720) - 0.026))
        eyes = np.maximum(np.abs(s - 0.140) - 0.75 * (0.460 - y), 0.330 - y)
        nose = np.maximum(s - 0.65 * (0.320 - y), 0.265 - y)
        grin = np.maximum(np.abs(y - 0.115 - 1.5 * x * x) - 0.045 * _unit(1 - s / 0.270) - 0.012 * np.cos(x * 62), s - 0.260)
        face = np.minimum(np.minimum(eyes, nose), grin)
        lamp = 1.15 * np.exp(-np.maximum(face, 0) / 0.007) + 0.22 * np.exp(-np.maximum(face, 0) / 0.060)
        return d, lamp
    if kind == 57:                                              # a flask of something that has started
        s = np.abs(x)
        cone = np.maximum(s - 0.050 - 0.40 * _unit(1 - y / 0.620) * 0.620, np.maximum(y - 0.860, 0.012 - y))
        bulb = np.minimum(np.maximum(np.sqrt(x * x + (y - 0.290) * (y - 0.290)) - 0.265, 0.020 - y), np.maximum(s - 0.050, np.abs(y - 0.680) - 0.180))
        glass = np.where(b < 0.5, cone, bulb)
        d = np.maximum(glass, -glass - 0.022)
        d = np.minimum(d, np.maximum(s - 0.075, np.abs(y - 0.865) - 0.014))
        level = 0.250 + 0.120 * a + 0.010 * np.sin(x * 40)
        inside = _unit((-glass - 0.030) / 0.010)
        lamp = inside * ( np.where(y < level, 0.42 + 0.35 * np.exp(-np.maximum(level - y, 0) / 0.030), 0))
        px = x - 0.055
        py = y - level + 0.080
        lamp = lamp + 0.6 * inside * np.exp(-np.abs(np.sqrt(px * px + py * py) - 0.032) / 0.006)
        px = x + 0.080
        py = y - level + 0.140
        lamp = lamp + 0.6 * inside * np.exp(-np.abs(np.sqrt(px * px + py * py) - 0.022) / 0.006)
        px = x - 0.040 * np.sin(a * 19)
        py = y - 0.940
        lamp = lamp + 0.7 * np.exp(-np.abs(np.sqrt(px * px + py * py) - 0.024) / 0.006)
        return d, lamp
    if kind == 58:                                              # a cello, left on its spike
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(_oval(x, y - 0.235, 0.205, 0.180), _oval(x, y - 0.520, 0.160, 0.140))
        d = np.minimum(d, np.maximum(s - 0.112, np.abs(y - 0.380) - 0.110))
        d = np.minimum(d, np.maximum(s - 0.020, np.abs(y - 0.760) - 0.150))
        d = np.minimum(d, np.sqrt((p - 0.012) * (p - 0.012) + (y - 0.935) * (y - 0.935)) - 0.034)
        d = np.minimum(d, np.minimum(np.maximum(s - 0.075, np.abs(y - 0.862) - 0.008), np.maximum(s - 0.068, np.abs(y - 0.895) - 0.008)))
        d = np.minimum(d, np.maximum(s - 0.007, np.abs(y - 0.035) - 0.035))
        d = np.minimum(d, _reach(p, y, 0.330, 0.020, 0.250, 0.800) - 0.008)
        lamp = 0.65 * np.exp(-np.maximum(_reach(s, y, 0.090, 0.300, 0.072, 0.430) - 0.005, 0) / 0.005)
        lamp = lamp + 0.50 * np.exp(-np.abs(s - 0.010) / 0.004) * _past(np.abs(y - 0.560), 0.340) + 0.45 * np.exp(-np.maximum(np.maximum(s - 0.050, np.abs(y - 0.345) - 0.006), 0) / 0.004)
        return d, lamp
    if kind == 59:                                              # an elephant, going the same way as you
        p = np.where(b < 0.5, x, -x)
        d = _oval(p + 0.080, y - 0.560, 0.285, 0.225)
        d = np.minimum(d, _oval(p - 0.205, y - 0.640, 0.140, 0.150))
        d = np.minimum(d, np.maximum(np.abs(np.abs(p + 0.080) - 0.175) - 0.058, np.maximum(y - 0.500, -y)))
        d = np.minimum(d, np.maximum(np.abs(np.abs(p + 0.060) - 0.095) - 0.045, np.maximum(y - 0.450, 0.020 - y)))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.300, 0.600, 0.375, 0.380) - 0.050, _reach(p, y, 0.375, 0.380, 0.385, 0.160) - 0.034))
        d = np.minimum(d, _reach(p, y, 0.385, 0.160, 0.450, 0.110) - 0.024)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.350, 0.620, -0.395, 0.350) - 0.011, _oval(p + 0.397, y - 0.335, 0.018, 0.032)))
        lamp = 0.55 * np.exp(-np.abs(_oval(p - 0.110, y - 0.610, 0.105, 0.150)) / 0.008)
        lamp = lamp + 0.80 * np.exp(-np.maximum(_reach(p, y, 0.300, 0.520, 0.440, 0.470) - 0.012, 0) / 0.005) + 0.7 * np.exp(-np.maximum(np.sqrt((p - 0.255) * (p - 0.255) + (y - 0.680) * (y - 0.680)) - 0.008, 0) / 0.005)
        return d, lamp
    if kind == 60:                                              # a tulip, a day from open
        t = 0.12 * (a - 0.5)
        px = x - t
        d = np.minimum(_reach(x, y, 0, 0, 0.3 * t, 0.36), _reach(x, y, 0.3 * t, 0.36, t, 0.66)) - 0.013
        d = np.minimum(d, np.maximum(_oval(px, y - 0.790, 0.150, 0.190), y - 0.880 - 0.075 * np.abs(np.cos(px * 21))))
        d = np.minimum(d, _oval(x - 0.080 - 0.24 * y, y - 0.230, 0.036, 0.250))
        d = np.minimum(d, _oval(x + 0.070 + 0.20 * y, y - 0.190, 0.034, 0.210))
        lamp = _past(_oval(px, y - 0.790, 0.138, 0.178), 0) * (0.55 * np.exp(-np.abs(np.abs(px) - 0.075 * np.sin(_unit((y - 0.600) / 0.340) * 2.6)) / 0.008) + 0.12)
        lamp = lamp * _past(y, 0.880 + 0.075 * np.abs(np.cos(px * 21)))
        return d, lamp
    if kind == 61:                                              # a stalagmite, and the next drop
        s = np.abs(x)
        high = 0.50 + 0.32 * a
        rise = _unit(1 - y / high)
        d = np.maximum(s - 0.022 - 0.050 * rise - 0.055 * rise * rise * rise * rise + 0.006 * np.sin(y * 42 + b * 6), np.maximum(y - high, -y))
        px = np.abs(x - 0.200 + 0.40 * _past(0.5, b))
        low = high * 0.52
        slope = _unit(1 - y / low)
        d = np.minimum(d, np.maximum(px - 0.016 - 0.030 * slope - 0.045 * slope * slope * slope + 0.005 * np.sin(y * 60), np.maximum(y - low, -y)))
        d = np.minimum(d, np.sqrt(x * x + 1.6 * (y - high) * (y - high)) - 0.024)
        py = y - high - 0.110
        lamp = 1 * np.exp(-np.maximum(np.sqrt(x * x + py * py) - 0.011, 0) / 0.007) + 0.8 * np.exp(-np.maximum(_reach(x, y, 0, high + 0.110, 0, high + 0.155) - 0.004, 0) / 0.005)
        lamp = lamp + 0.45 * np.exp(-np.abs(y - 0.008) / 0.006) * np.exp(-np.maximum(s - 0.12, 0) / 0.07) + 0.35 * np.exp(-np.maximum(np.sqrt(x * x + (y - high) * (y - high)) - 0.020, 0) / 0.012)
        return d, lamp
    if kind == 62:                                              # a stag, listening
        p = np.where(b < 0.5, x, -x)
        d = _oval(p + 0.050, y - 0.430, 0.235, 0.110)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.110, 0.360, 0.120, 0.010), _reach(p, y, 0.165, 0.380, 0.200, 0.010)) - 0.018)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.215, 0.360, -0.250, 0.190), _reach(p, y, -0.250, 0.190, -0.215, 0.010)) - 0.018)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.165, 0.340, -0.180, 0.190), _reach(p, y, -0.180, 0.190, -0.150, 0.010)) - 0.018)
        d = np.minimum(d, _reach(p, y, 0.130, 0.460, 0.225, 0.640) - 0.058 + 0.110 * np.maximum(y - 0.460, 0))
        d = np.minimum(d, _reach(p, y, 0.220, 0.665, 0.335, 0.620) - 0.040 + 0.100 * np.maximum(p - 0.220, 0))
        d = np.minimum(d, _reach(p, y, 0.200, 0.690, 0.120, 0.710) - 0.017)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.225, 0.690, 0.150, 0.800), _reach(p, y, 0.150, 0.800, 0.170, 0.970)) - 0.011)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.150, 0.800, 0.060, 0.900), _reach(p, y, 0.200, 0.730, 0.265, 0.800)) - 0.009)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.240, 0.690, 0.310, 0.790), _reach(p, y, 0.310, 0.790, 0.290, 0.980)) - 0.011)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.310, 0.790, 0.400, 0.900), _reach(p, y, 0.300, 0.870, 0.355, 0.960)) - 0.009)
        d = np.minimum(d, _reach(p, y, -0.275, 0.460, -0.315, 0.400) - 0.020)
        lamp = 0.8 * np.exp(-np.maximum(np.sqrt((p - 0.255) * (p - 0.255) + (y - 0.660) * (y - 0.660)) - 0.008, 0) / 0.006)
        return d, lamp
    if kind == 63:                                              # a hare, sitting up to see who that is
        p = np.where(b < 0.5, x, -x)
        d = np.maximum(_oval(p + 0.050, y - 0.230, 0.190, 0.245), -y)
        d = np.minimum(d, _reach(p, y, 0.030, 0.300, 0.080, 0.500) - 0.092)
        d = np.minimum(d, _oval(p - 0.115, y - 0.610, 0.112, 0.088))
        d = np.minimum(d, np.maximum(_oval(p - 0.050 + 0.200 * (y - 0.830), y - 0.830, 0.032, 0.175), 0.660 - y))
        d = np.minimum(d, np.maximum(_oval(p - 0.115 - 0.080 * (y - 0.830), y - 0.830, 0.032, 0.175), 0.660 - y))
        d = np.minimum(d, np.sqrt((p + 0.245) * (p + 0.245) + (y - 0.100) * (y - 0.100)) - 0.055)
        d = np.minimum(d, _reach(p, y, 0.090, 0.400, 0.150, 0.030) - 0.032)
        d = np.minimum(d, np.maximum(_oval(p - 0.060, y - 0.030, 0.170, 0.040), -y))
        lamp = 0.8 * np.exp(-np.maximum(np.sqrt((p - 0.150) * (p - 0.150) + (y - 0.630) * (y - 0.630)) - 0.012, 0) / 0.006) + 0.22 * _past(_oval(p + 0.050 - 0.040 + 0.200 * (y - 0.830) - 0.060, y - 0.830, 0.014, 0.130), 0)
        return d, lamp
    if kind == 64:                                              # an owl on a post, who has the rest of the night
        s = np.abs(x)
        d = np.maximum(s - 0.050 - 0.012 * np.sin(y * 31), np.abs(y - 0.200) - 0.200)
        d = np.minimum(d, _oval(x, y - 0.620, 0.150, 0.235))
        d = np.minimum(d, _oval(x, y - 0.820, 0.150, 0.115))
        d = np.minimum(d, _reach(s, y, 0.080, 0.860, 0.140, 0.965) - 0.030 + 0.200 * np.maximum(y - 0.860, 0))
        d = np.minimum(d, np.maximum(s - 0.055, np.abs(y - 0.350) - 0.080))
        eye = np.sqrt((s - 0.062) * (s - 0.062) + (y - 0.830) * (y - 0.830))
        lamp = 1 * np.exp(-np.abs(eye - 0.038) / 0.006) * _past(0.15, a) + 0.7 * np.exp(-np.maximum(eye - 0.016, 0) / 0.006) * _past(0.15, a)
        lamp = lamp + 0.6 * np.exp(-np.maximum(np.maximum(s - 0.5 * (y - 0.745), y - 0.790), 0) / 0.005) + 0.20 * _past(0.55, np.sin(y * 62 + 6 * np.cos(x * 40))) * _past(_oval(x, y - 0.600, 0.095, 0.165), 0)
        return d, lamp
    if kind == 65:                                              # a tyrant lizard, out late
        p = np.where(b < 0.5, x, -x)
        d = _oval(p + 0.020 , y - 0.520 - 0.250 * p, 0.215, 0.120)
        d = np.minimum(d, _reach(p, y, -0.150, 0.500, -0.520, 0.560) - 0.075 - 0.170 * np.minimum(p + 0.150, 0))
        d = np.minimum(d, _reach(p, y, 0.120, 0.580, 0.225, 0.780) - 0.075)
        d = np.minimum(d, _reach(p, y, 0.210, 0.860, 0.400, 0.850) - 0.060 + 0.050 * np.maximum(p - 0.210, 0))
        d = np.minimum(d, _reach(p, y, 0.210, 0.790, 0.375, 0.725) - 0.028)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.150, 0.560, 0.235, 0.520), _reach(p, y, 0.235, 0.520, 0.255, 0.460)) - 0.014)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.040, 0.470, 0.060, 0.300) - 0.070, _reach(p, y, 0.060, 0.300, -0.030, 0.130) - 0.036))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.030, 0.130, 0.020, 0.020), _reach(p, y, 0.000, 0.020, 0.110, 0.018)) - 0.022)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.120, 0.450, -0.150, 0.260) - 0.055, _reach(p, y, -0.150, 0.260, -0.230, 0.130) - 0.030))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.230, 0.130, -0.190, 0.020), _reach(p, y, -0.200, 0.020, -0.100, 0.018)) - 0.020)
        lamp = 1 * np.exp(-np.maximum(np.sqrt((p - 0.265) * (p - 0.265) + (y - 0.875) * (y - 0.875)) - 0.011, 0) / 0.006)
        return d, lamp
    if kind == 66:                                              # a bear, standing up to be sure
        s = np.abs(x)
        d = np.maximum(_oval(x, y - 0.360, 0.235, 0.330), 0.090 - y)
        d = np.minimum(d, _oval(x, y - 0.620, 0.170, 0.190))
        d = np.minimum(d, _oval(x, y - 0.840, 0.130, 0.118))
        d = np.minimum(d, np.sqrt((s - 0.105) * (s - 0.105) + (y - 0.935) * (y - 0.935)) - 0.044)
        d = np.minimum(d, _reach(s, y, 0.120, 0.200, 0.135, 0.040) - 0.078)
        d = np.maximum(d, -y)
        d = np.minimum(d, _reach(s, y, 0.150, 0.660, 0.265, 0.420) - 0.055)
        lamp = 0.8 * np.exp(-np.maximum(np.sqrt((s - 0.045) * (s - 0.045) + (y - 0.865) * (y - 0.865)) - 0.009, 0) / 0.006) + 0.30 * _past(_oval(x, y - 0.800, 0.058, 0.044), 0)
        lamp = lamp + 0.5 * np.exp(-np.maximum(_oval(x, y - 0.820, 0.022, 0.013), 0) / 0.005) + 0.20 * _past(_oval(x, y - 0.420, 0.120, 0.180), 0)
        return d, lamp
    if kind == 67:                                              # a frog, about to say something
        s = np.abs(x)
        d = np.maximum(_oval(x, y - 0.330, 0.285, 0.300), -y)
        d = np.minimum(d, _oval(x, y - 0.600, 0.275, 0.165))
        d = np.minimum(d, np.sqrt((s - 0.160) * (s - 0.160) + (y - 0.760) * (y - 0.760)) - 0.092)
        d = np.minimum(d, np.maximum(_oval(s - 0.300, y - 0.170, 0.150, 0.190), -y))
        d = np.minimum(d, _reach(s, y, 0.170, 0.300, 0.150, 0.030) - 0.038)
        d = np.minimum(d, np.minimum(_reach(s, y, 0.300, 0.020, 0.480, 0.018), _reach(s, y, 0.150, 0.020, 0.230, 0.018)) - 0.020)
        eye = np.sqrt((s - 0.160) * (s - 0.160) + (y - 0.765) * (y - 0.765))
        lamp = 0.9 * np.exp(-np.abs(eye - 0.056) / 0.007) + 0.6 * np.exp(-np.maximum(_oval(s - 0.160, y - 0.765, 0.036, 0.012), 0) / 0.005)
        lamp = lamp + 0.6 * np.exp(-np.abs(y - 0.560 - 0.9 * x * x) / 0.006) * _past(s, 0.225) + 0.18 * _past(_oval(x, y - 0.360, 0.150, 0.150 + 0.030 * a), 0)
        return d, lamp
    if kind == 68:                                              # a snail, nearly there
        p = np.where(b < 0.5, x, -x)
        ex = p + 0.070
        ey = y - 0.440
        gone = np.sqrt(ex * ex + ey * ey)
        d = gone - 0.330
        d = np.minimum(d, np.maximum(_reach(p, y, -0.420, 0.030, 0.330, 0.045) - 0.050, -y))
        d = np.minimum(d, _reach(p, y, 0.300, 0.080, 0.390, 0.330) - 0.062)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.380, 0.370, 0.350, 0.560), _reach(p, y, 0.410, 0.370, 0.470, 0.540)) - 0.010)
        d = np.minimum(d, np.minimum(np.sqrt((p - 0.350) * (p - 0.350) + (y - 0.570) * (y - 0.570)), np.sqrt((p - 0.472) * (p - 0.472) + (y - 0.550) * (y - 0.550))) - 0.024)
        coil = gone / 0.095 - np.arctan2(ey, ex + 0.00001) / 6.2831853
        lamp = 0.8 * np.exp(-np.abs(((coil) - np.floor(coil)) - 0.5) / 0.070) * _past(gone, 0.300)
        return d, lamp
    if kind == 69:                                              # a pile of books, still being read
        shelf = np.floor(y / 0.105)
        jut = np.sin(shelf * 2.7 + a * 19)
        broad = 0.225 + 0.050 * np.sin(shelf * 4.1 + b * 23) - 0.008 * shelf
        bx = x - 0.045 * jut
        rise = y - (shelf + 0.5) * 0.105
        d = np.maximum(np.abs(bx) - broad, np.abs(rise) - 0.046)
        d = np.maximum(d, np.maximum(y - 0.840, -y))
        d = np.minimum(d, np.maximum(np.maximum(np.abs(x) - 0.130, y - 0.945 + 0.30 * np.abs(x) * np.abs(x) * 4), 0.835 - y))
        lamp = 0.45 * _past(np.abs(rise), 0.026) * _past(broad - 0.028, np.abs(bx)) * _past(np.abs(bx), broad - 0.006) * _past(y, 0.835) * _past(0, y)
        lamp = lamp + 0.65 * np.exp(-np.abs(np.abs(bx + 0.060 * jut) - 0.050) / 0.004) * _past(np.abs(rise), 0.036) * _past(y, 0.835) * _past(0, y)
        lamp = lamp + 0.5 * np.exp(-np.maximum(np.abs(x) - 0.004, 0) / 0.004) * _past(0.845, y) * _past(y, 0.940)
        return d, lamp
    if kind == 70:                                              # a gramophone, wound up
        p = np.where(b < 0.5, x, -x)
        d = np.maximum(np.abs(p + 0.030) - 0.235, np.abs(y - 0.120) - 0.095)
        d = np.minimum(d, np.maximum(np.abs(p + 0.030) - 0.275, np.abs(y - 0.022) - 0.022))
        d = np.minimum(d, np.maximum(np.abs(p + 0.060) - 0.170, np.abs(y - 0.232) - 0.010))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.215, 0.215, -0.240, 0.400), _reach(p, y, -0.240, 0.400, -0.130, 0.440)) - 0.022)
        t = _unit((p + 0.130 + y - 0.440) / 0.720)
        off = np.abs((y - 0.440) - (p + 0.130)) * 0.7071
        d = np.minimum(d, np.maximum(off - 0.022 - 0.330 * t * t, np.maximum(-(p + 0.130 + y - 0.440), (p + 0.130 + y - 0.440) - 0.720 - 0.5 * off * off) * 0.7071))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.205, 0.130, 0.290, 0.130), _reach(p, y, 0.290, 0.130, 0.290, 0.060)) - 0.010)
        lamp = 0.6 * np.exp(-np.abs(np.sin(3.1415927 * (off / (0.022 + 0.330 * t * t)) * 1.5)) / 0.110) * _past(off, 0.022 + 0.330 * t * t) * _past(0.10, t) * _past(p + 0.130 + y - 0.440, 0.700)
        lamp = lamp + 0.45 * np.exp(-np.abs(np.maximum(np.abs(p + 0.030) - 0.190, np.abs(y - 0.120) - 0.055)) / 0.005)
        return d, lamp
    if kind == 71:                                              # an hourglass, and it is running
        s = np.abs(x)
        d = np.maximum(s - 0.270, np.abs(y - 0.030) - 0.030)
        d = np.minimum(d, np.maximum(s - 0.270, np.abs(y - 0.940) - 0.030))
        d = np.minimum(d, np.maximum(np.abs(s - 0.235) - 0.014, np.abs(y - 0.485) - 0.440))
        q = np.abs(y - 0.485) / 0.425
        glass = 0.016 + 0.180 * step(0.02, 0.75, q)
        d = np.minimum(d, np.maximum(np.abs(s - glass) - 0.007, np.abs(y - 0.485) - 0.425))
        left = 0.10 + 0.24 * a
        lamp = 0.8 * _past(s, glass - 0.012) * _past(0.485, y) * _past(y, 0.485 + left + 0.25 * s)
        lamp = lamp + 0.8 * _past(s, glass - 0.012) * _past(0.060, y) * _past(y, 0.060 + (0.34 - left) * (1 - 0.55 * s / 0.180) + 0.030)
        lamp = lamp + 0.8 * np.exp(-s / 0.005) * _past(0.060, y) * _past(y, 0.485)
        return d, lamp
    if kind == 72:                                              # a robot, waiting for the next instruction
        s = np.abs(x)
        d = np.maximum(s - 0.165, np.abs(y - 0.450) - 0.170)
        d = np.minimum(d, np.maximum(s - 0.140, np.abs(y - 0.765) - 0.095))
        d = np.minimum(d, np.maximum(s - 0.035, np.abs(y - 0.645) - 0.040))
        d = np.minimum(d, np.minimum(_reach(x, y, 0, 0.850, 0, 0.950) - 0.008, np.sqrt(x * x + (y - 0.960) * (y - 0.960)) - 0.022))
        d = np.minimum(d, np.maximum(np.abs(s - 0.080) - 0.045, np.abs(y - 0.160) - 0.130))
        d = np.minimum(d, np.maximum(np.abs(s - 0.095) - 0.075, np.abs(y - 0.025) - 0.025))
        d = np.minimum(d, np.minimum(_reach(s, y, 0.170, 0.570, 0.270, 0.440), _reach(s, y, 0.270, 0.440, 0.255, 0.300)) - 0.030)
        d = np.minimum(d, np.abs(np.sqrt((s - 0.252) * (s - 0.252) + (y - 0.235) * (y - 0.235)) - 0.040) - 0.014)
        d = np.minimum(d, np.maximum(np.abs(s - 0.155) - 0.016, np.abs(y - 0.765) - 0.034))
        lamp = 1 * np.exp(-np.maximum(np.maximum(np.abs(s - 0.060) - 0.026, np.abs(y - 0.790) - 0.020), 0) / 0.006) + 0.6 * _past(np.abs(y - 0.715), 0.014) * _past(s, 0.080) * _past(0.35, ((x * 32) - np.floor(x * 32)))
        lamp = lamp + 0.45 * np.exp(-np.abs(np.maximum(s - 0.110, np.abs(y - 0.470) - 0.095)) / 0.005) + 0.7 * np.exp(-np.maximum(np.sqrt((x - 0.045) * (x - 0.045) + (y - 0.500) * (y - 0.500)) - 0.018, 0) / 0.006) * _past(0.4, b)
        lamp = lamp + 0.7 * np.exp(-np.maximum(np.sqrt((x + 0.045) * (x + 0.045) + (y - 0.440) * (y - 0.440)) - 0.018, 0) / 0.006) + 0.9 * np.exp(-np.maximum(np.sqrt(x * x + (y - 0.960) * (y - 0.960)) - 0.012, 0) / 0.008) * _past(0.5, a)
        return d, lamp
    if kind == 73:                                              # a seahorse, holding on
        p = np.where(b < 0.5, x, -x)
        d = _reach(p, y, 0.100, 0.780, 0.255, 0.735) - 0.024
        d = np.minimum(d, np.sqrt((p - 0.268) * (p - 0.268) + (y - 0.732) * (y - 0.732)) - 0.032)
        d = np.minimum(d, _oval(p - 0.050, y - 0.800, 0.095, 0.080))
        d = np.minimum(d, _reach(p, y, 0.000, 0.760, -0.080, 0.640) - 0.060)
        d = np.minimum(d, _oval(p + 0.020, y - 0.510, 0.130, 0.185))
        d = np.minimum(d, _reach(p, y, -0.010, 0.380, -0.060, 0.220) - 0.055 + 0.120 * np.maximum(0.380 - y, 0))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.060, 0.220, -0.010, 0.090) - 0.034, _reach(p, y, -0.010, 0.090, 0.090, 0.060) - 0.028))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.090, 0.060, 0.140, 0.130) - 0.023, _reach(p, y, 0.140, 0.130, 0.080, 0.170) - 0.018))
        d = np.minimum(d, np.maximum(_oval(p + 0.150, y - 0.500, 0.095, 0.120), -p - 0.225 - 0.012 * np.sin(y * 90)))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.030, 0.860, 0.010, 0.945), _reach(p, y, 0.050, 0.860, 0.070, 0.940)) - 0.015)
        d = np.minimum(d, _reach(p, y, 0.110, 0, 0.110 + 0.040 * np.sin(y * 9), 0.330) - 0.012)
        lamp = 0.8 * np.exp(-np.maximum(np.sqrt((p - 0.075) * (p - 0.075) + (y - 0.815) * (y - 0.815)) - 0.013, 0) / 0.006) + 0.40 * np.exp(-np.abs(((y * 17 + 1.2 * p) - np.floor(y * 17 + 1.2 * p)) - 0.5) / 0.090) * _past(_oval(p + 0.010, y - 0.480, 0.100, 0.200), 0)
        return d, lamp
    if kind == 74:                                              # a giraffe, who saw you some time ago
        p = np.where(b < 0.5, x, -x)
        d = _oval(p + 0.060, y - 0.470 - 0.250 * p, 0.180, 0.085)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.075, 0.440, 0.085, 0.010), _reach(p, y, 0.115, 0.450, 0.150, 0.010)) - 0.018)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.180, 0.400, -0.200, 0.010), _reach(p, y, -0.205, 0.410, -0.255, 0.010)) - 0.018)
        d = np.minimum(d, _reach(p, y, 0.080, 0.490, 0.230, 0.880) - 0.070 + 0.105 * np.maximum(y - 0.490, 0))
        d = np.minimum(d, _reach(p, y, 0.225, 0.900, 0.335, 0.855) - 0.036 + 0.110 * np.maximum(p - 0.225, 0))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.215, 0.920, 0.205, 0.985), _reach(p, y, 0.240, 0.920, 0.245, 0.985)) - 0.010)
        d = np.minimum(d, _reach(p, y, 0.200, 0.910, 0.135, 0.930) - 0.013)
        d = np.minimum(d, _reach(p, y, -0.235, 0.440, -0.275, 0.270) - 0.010)
        lamp = 0.8 * np.exp(-np.maximum(_reach(p, y, 0.255, 0.905, 0.255, 0.905) - 0.007, 0) / 0.006) + 0.24 * _past(0.30, np.sin(p * 62 + 2 * np.sin(y * 23)) * np.sin(y * 54 + 2 * np.sin(p * 31))) * _past(0.012, -d) * _past(0.380, y)
        return d, lamp
    if kind == 75:                                              # a telephone box, and it is ringing
        s = np.abs(x)
        d = np.maximum(s - 0.190, np.abs(y - 0.420) - 0.420)
        d = np.minimum(d, np.maximum(s - 0.215, np.abs(y - 0.025) - 0.025))
        d = np.minimum(d, np.maximum(s - 0.210, np.abs(y - 0.850) - 0.022))
        d = np.minimum(d, np.maximum(_oval(x, y - 0.870, 0.190, 0.100), 0.860 - y))
        q = (y - 0.110) / 0.080
        q = q - np.floor(q)
        t = x / 0.095 + 0.5
        t = t - np.floor(t)
        lamp = 0.62 * _past(0.110, y) * _past(y, 0.750) * _past(s, 0.142) * _past(0.10, q) * _past(0.10, t) + 0.95 * _past(np.abs(y - 0.798), 0.016) * _past(s, 0.130)
        lamp = lamp * (0.45 + 0.55 * _past(0.25, a)) * (1 - 0.75 * _past(0.55, b) * _past(_reach(x, y, 0.010, 0.520, 0.010, 0.520), 0.060)) * (1 - 0.75 * _past(0.55, b) * _past(np.maximum(np.abs(x - 0.010) - 0.070, np.abs(y - 0.290) - 0.180), 0))
        return d, lamp
    if kind == 76:                                              # a steam train, on its way home
        d = np.maximum(np.maximum(x - 0.420, -0.300 - x), np.abs(y - 0.390) - 0.125)
        d = np.minimum(d, np.maximum(np.abs(x + 0.370) - 0.130, np.abs(y - 0.440) - 0.230))
        d = np.minimum(d, np.maximum(np.abs(x + 0.370) - 0.165, np.abs(y - 0.690) - 0.022))
        d = np.minimum(d, np.maximum(np.abs(x - 0.320) - 0.036 - 0.10 * np.maximum(y - 0.620, 0), np.abs(y - 0.600) - 0.110))
        d = np.minimum(d, np.maximum(_oval(x - 0.080, y - 0.510, 0.070, 0.090), 0.500 - y))
        d = np.minimum(d, np.maximum(_oval(x + 0.120, y - 0.510, 0.050, 0.060), 0.500 - y))
        d = np.minimum(d, np.maximum(np.maximum(x - 0.500, -0.520 - x), np.abs(y - 0.225) - 0.030))
        d = np.minimum(d, _reach(x, y, 0.500, 0.200, 0.590, 0.050) - 0.020)
        d = np.minimum(d, np.minimum(_reach(x, y, -0.360, 0.130, -0.360, 0.130), _reach(x, y, -0.110, 0.130, -0.110, 0.130)) - 0.125)
        d = np.minimum(d, np.minimum(_reach(x, y, 0.140, 0.130, 0.140, 0.130) - 0.125, np.minimum(_reach(x, y, 0.340, 0.075, 0.340, 0.075), _reach(x, y, 0.470, 0.075, 0.470, 0.075)) - 0.070))
        q = 0.012 * np.sin(x * 41 + a * 9) + 0.012 * np.sin(y * 47)
        d = np.minimum(d, np.minimum(_reach(x, y, 0.250, 0.800, 0.250, 0.800) - 0.050, np.minimum(_reach(x, y, 0.120, 0.860, 0.120, 0.860) - 0.072, _reach(x, y, -0.060, 0.910, -0.060, 0.910) - 0.090)) + q)
        lamp = 0.9 * _past(np.abs(x + 0.370), 0.070) * _past(np.abs(y - 0.570), 0.060) + 1.1 * np.exp(-np.maximum(_reach(x, y, 0.440, 0.440, 0.440, 0.440) - 0.022, 0) / 0.014) + 0.5 * np.exp(-np.maximum(_reach(x, y, -0.240, 0.240, -0.500, 0.240) - 0.006, 0) / 0.010)
        lamp = lamp + 0.35 * np.exp(-np.abs(np.minimum(_reach(x, y, -0.360, 0.130, -0.360, 0.130), np.minimum(_reach(x, y, -0.110, 0.130, -0.110, 0.130), _reach(x, y, 0.140, 0.130, 0.140, 0.130))) - 0.085) / 0.005)
        return d, lamp
    if kind == 77:                                              # arms, and nobody has seen the rest
        p = np.where(b < 0.5, x, -x)
        d = _reach(p, y, 0.020, -0.050, -0.060, 0.300) - 0.088 + 0.070 * np.maximum(y, 0)
        d = np.minimum(d, _reach(p, y, -0.060, 0.300, 0.010, 0.620) - 0.066 + 0.060 * np.maximum(y - 0.300, 0))
        d = np.minimum(d, _reach(p, y, 0.010, 0.620, 0.120, 0.840) - 0.046 + 0.050 * np.maximum(y - 0.620, 0))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.120, 0.840, 0.240, 0.890) - 0.034, _reach(p, y, 0.240, 0.890, 0.330, 0.810) - 0.030))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.330, 0.810, 0.310, 0.700) - 0.026, _reach(p, y, 0.310, 0.700, 0.220, 0.690) - 0.021))
        d = np.minimum(d, _reach(p, y, 0.220, 0.690, 0.205, 0.760) - 0.016)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.330, -0.050, -0.360, 0.200) - 0.052, _reach(p, y, -0.360, 0.200, -0.290, 0.400) - 0.036))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.290, 0.400, -0.360, 0.510) - 0.026, _reach(p, y, -0.360, 0.510, -0.430, 0.450) - 0.018))
        q = y * 15
        q = q - np.floor(q) - 0.5
        t = np.minimum(_reach(p, y, 0.055, 0, -0.018, 0.300), np.minimum(_reach(p, y, -0.018, 0.300, 0.045, 0.600), _reach(p, y, 0.045, 0.600, 0.145, 0.805)))
        lamp = 0.75 * np.exp(-np.maximum(np.sqrt(t * t + q * q / 225) - 0.011, 0) / 0.005)
        return d, lamp
    if kind == 78:                                              # a ghost, not very frightening
        t = 0.030 * np.sin(y * 8 + a * 6)
        d = _oval(x - t, y - 0.700, 0.215, 0.250)
        d = np.minimum(d, np.maximum(np.maximum(np.abs(x - t) - 0.213 - 0.090 * (0.700 - y), y - 0.700), 0.120 + 0.045 * np.sin(x * 33 + b * 6) - y))
        d = np.minimum(d, _reach(np.abs(x - t), y, 0.180, 0.560, 0.330, 0.660) - 0.044)
        q = np.abs(x - t)
        lamp = 0.95 * np.exp(-np.maximum(_oval(q - 0.075, y - 0.760, 0.030, 0.048), 0) / 0.006) + 0.7 * np.exp(-np.maximum(_oval(x - t, y - 0.630, 0.032, 0.038 * a + 0.014), 0) / 0.006) + 0.16 * _past(0, -d) * _past(0.150, y)
        return d, lamp
    if kind == 79:                                              # a cake with a cherry on it
        s = np.abs(x)
        d = np.maximum(s - 0.200 - 0.240 * y, np.abs(y - 0.190) - 0.190)
        d = np.minimum(d, _oval(x, y - 0.430, 0.330, 0.105))
        d = np.minimum(d, _oval(x - 0.010, y - 0.570, 0.255, 0.100))
        d = np.minimum(d, _oval(x + 0.010, y - 0.695, 0.170, 0.090))
        d = np.minimum(d, _oval(x, y - 0.790, 0.085, 0.070))
        d = np.minimum(d, np.minimum(_reach(x, y, 0, 0.880, 0, 0.880) - 0.060, _reach(x, y, 0.010, 0.930, 0.060, 1.010) - 0.007))
        q = x / (0.200 + 0.240 * y) * 4.5
        q = q - np.floor(q) - 0.5
        lamp = 0.40 * _past(np.abs(q), 0.20) * _past(y, 0.325) * _past(0.012, y) * _past(s, 0.190 + 0.240 * y) + 1 * _past(_reach(x, y, 0, 0.880, 0, 0.880), 0.050)
        q = np.sin(x * 47 + a * 40) * np.sin(y * 53 + b * 40)
        lamp = lamp + 0.55 * _past(0.86, q) * _past(0.012, -d) * _past(0.390, y) * _past(y, 0.780)
        return d, lamp
    if kind == 80:                                              # a diver, on the end of a long pipe
        s = np.abs(x)
        d = _reach(x, y, 0, 0.830, 0, 0.830) - 0.128
        d = np.minimum(d, np.maximum(_oval(x, y - 0.660, 0.205, 0.075), 0.640 - y))
        d = np.minimum(d, np.maximum(s - 0.150, np.abs(y - 0.500) - 0.160))
        d = np.minimum(d, np.minimum(_reach(s, y, 0.160, 0.620, 0.260, 0.470), _reach(s, y, 0.260, 0.470, 0.270, 0.330)) - 0.042)
        d = np.minimum(d, _reach(s, y, 0.272, 0.300, 0.272, 0.300) - 0.046)
        d = np.minimum(d, _reach(s, y, 0.085, 0.350, 0.110, 0.080) - 0.060)
        d = np.minimum(d, np.maximum(np.maximum(s - 0.215, 0.040 - s), np.abs(y - 0.035) - 0.035))
        d = np.minimum(d, np.maximum(np.abs(x - 0.110 - 0.040 * np.sin(y * 7)) - 0.012 + 0.018 * np.maximum(y - 0.880, 0), 0.880 - y))
        q = _reach(x, y, 0, 0.820, 0, 0.820)
        lamp = 0.8 * np.exp(-np.abs(q - 0.072) / 0.006) + 0.55 * _past(q, 0.058) + 0.6 * np.exp(-np.maximum(_reach(s, y, 0.108, 0.850, 0.108, 0.850) - 0.010, 0) / 0.006) + 0.45 * np.exp(-np.abs(y - 0.655) / 0.005) * _past(s, 0.180) + 0.4 * _past(np.abs(y - 0.470), 0.020) * _past(s, 0.150)
        return d, lamp
    if kind == 81:                                              # a ball of wool with its needles in it
        p = np.where(b < 0.5, x, -x)
        d = _reach(p, y, 0, 0.330, 0, 0.330) - 0.330
        d = np.minimum(d, np.minimum(_reach(p, y, -0.120, 0.300, 0.330, 0.930), _reach(p, y, 0.120, 0.300, -0.250, 0.980)) - 0.013)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.330, 0.930, 0.330, 0.930), _reach(p, y, -0.250, 0.980, -0.250, 0.980)) - 0.030)
        d = np.minimum(d, np.maximum(np.abs(y - 0.022 - 0.014 * np.sin(p * 21)) - 0.010, np.maximum(p - 0.700, -p)))
        q = _reach(p, y, -0.420, 0.760, -0.420, 0.760)
        t = _reach(p, y, 0.560, 0.560, 0.560, 0.560)
        u = _reach(p, y, 0.060, -0.420, 0.060, -0.420)
        v = _past(u, 0.640) * _past(0.500, t)
        q = (v * u + (1 - v) * (_past(t, 0.500) * t + _past(0.500, t) * q)) * 24
        q = q - np.floor(q) - 0.5
        lamp = 0.62 * np.exp(-np.abs(q) / 0.13) * _past(0.012, 0.330 - _reach(p, y, 0, 0.330, 0, 0.330))
        return d, lamp
    if kind == 82:                                              # a tall clock, ten minutes slow
        s = np.abs(x)
        d = np.maximum(s - 0.185, np.abs(y - 0.110) - 0.110)
        d = np.minimum(d, np.maximum(s - 0.205, np.abs(y - 0.020) - 0.020))
        d = np.minimum(d, np.maximum(s - 0.125, np.abs(y - 0.420) - 0.220))
        d = np.minimum(d, np.maximum(s - 0.170, np.abs(y - 0.760) - 0.130))
        d = np.minimum(d, np.maximum(s - 0.195, np.abs(y - 0.630) - 0.016))
        d = np.minimum(d, np.maximum(s - 0.195, np.abs(y - 0.892) - 0.016))
        d = np.minimum(d, np.maximum(y - 0.990 + 0.40 * np.abs(s - 0.090), np.maximum(s - 0.185, 0.890 - y)))
        d = np.minimum(d, _reach(x, y, 0, 0.965, 0, 0.965) - 0.028)
        q = _reach(x, y, 0, 0.765, 0, 0.765)
        t = a * 6.2831853
        lamp = 0.62 * _past(q, 0.108) * (1 - _past(_reach(x, y, 0, 0.765, 0.085 * np.sin(t), 0.765 + 0.085 * np.cos(t)), 0.009)) * (1 - _past(_reach(x, y, 0, 0.765, 0.055 * np.sin(t * 0.083), 0.765 + 0.055 * np.cos(t * 0.083)), 0.011))
        u = 0.050 * (2 * b - 1)
        lamp = lamp + 0.45 * np.exp(-np.abs(np.maximum(s - 0.085, np.abs(y - 0.420) - 0.170)) / 0.005) + 0.85 * np.exp(-np.maximum(_reach(x, y, u, 0.330, u, 0.330) - 0.034, 0) / 0.006) + 0.5 * np.exp(-np.maximum(_reach(x, y, 0, 0.590, u, 0.330) - 0.003, 0) / 0.004)
        return d, lamp
    if kind == 83:                                              # somebody waiting in the rain, with an umbrella
        p = np.where(b < 0.5, x, -x)
        d = np.maximum(_oval(p - 0.040, y - 0.745, 0.350, 0.225), 0.745 + 0.030 * np.abs(np.sin((p - 0.040) * 13.5)) - y)
        d = np.minimum(d, _reach(p, y, 0.040, 0.960, 0.040, 1.000) - 0.008)
        d = np.minimum(d, _reach(p, y, 0.040, 0.900, 0.090, 0.420) - 0.009)
        d = np.minimum(d, _oval(p + 0.055, y - 0.665, 0.058, 0.070))
        d = np.minimum(d, np.maximum(np.abs(p + 0.055) - 0.085 - 0.170 * (0.590 - y), np.abs(y - 0.375) - 0.215))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.010, 0.540, 0.070, 0.430), _reach(p, y, 0.070, 0.430, 0.090, 0.470)) - 0.030)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.100, 0.200, -0.105, 0.030), _reach(p, y, -0.010, 0.200, -0.005, 0.030)) - 0.027)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.105, 0.020, -0.060, 0.018), _reach(p, y, -0.005, 0.020, 0.045, 0.018)) - 0.020)
        q = p * 23 + y * 3 + a * 7
        t = np.sin(np.floor(q) * 12.9898 + a * 78) * 43.7
        t = y * 2.6 + t
        t = t - np.floor(t)
        q = q - np.floor(q) - 0.5
        lamp = 0.34 * np.exp(-np.abs(q) / 0.050) * _past(t, 0.20) * _past(np.abs(p), 0.470) * _past(y, 1.05) * _past(0.02, d) * (1 - _past(y, 0.760) * _past(np.abs(p - 0.040), 0.350))
        lamp = lamp + 0.30 * np.exp(-np.abs(_oval(p - 0.040, y - 0.745, 0.140, 0.205)) / 0.006) * _past(0.775, y)
        return d, lamp
    if kind == 84:                                              # a cow, thinking about it
        p = np.where(b < 0.5, x, -x)
        d = np.maximum(_oval(p + 0.030, y - 0.500, 0.370, 0.255), y - 0.690)
        d = np.minimum(d, np.maximum(np.maximum(p - 0.270, -0.330 - p), np.abs(y - 0.570) - 0.120))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.200, 0.420, 0.200, 0.020), _reach(p, y, 0.120, 0.400, 0.110, 0.020)) - 0.034)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.290, 0.450, -0.300, 0.020), _reach(p, y, -0.210, 0.400, -0.200, 0.020)) - 0.034)
        d = np.minimum(d, _reach(p, y, 0.250, 0.590, 0.350, 0.690) - 0.105)
        d = np.minimum(d, _reach(p, y, 0.370, 0.750, 0.480, 0.600) - 0.078 + 0.120 * np.maximum(p - 0.370, 0))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.380, 0.820, 0.430, 0.850), _reach(p, y, 0.430, 0.850, 0.420, 0.920)) - 0.013)
        d = np.minimum(d, _reach(p, y, 0.320, 0.790, 0.230, 0.800) - 0.026)
        d = np.minimum(d, _oval(p + 0.120, y - 0.310, 0.075, 0.060))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.350, 0.660, -0.400, 0.380) - 0.011, _reach(p, y, -0.402, 0.350, -0.402, 0.350) - 0.026))
        q = _oval(p + 0.180 - 0.200 * a, y - 0.600, 0.120, 0.085) + 0.018 * np.sin(p * 33) + 0.014 * np.sin(y * 47)
        t = _oval(p - 0.170 - 0.060 * b, y - 0.540, 0.085, 0.100) + 0.018 * np.sin(p * 41 + 2)
        lamp = 0.34 * _past(np.minimum(q, t), 0) * _past(0.008, -d) + 0.8 * np.exp(-np.maximum(_reach(p, y, 0.395, 0.770, 0.395, 0.770) - 0.009, 0) / 0.006)
        return d, lamp
    if kind == 85:                                              # a swan, on her own water
        p = np.where(b < 0.5, x, -x)
        d = np.maximum(_oval(p + 0.080, y - 0.170, 0.370, 0.210), -y)
        d = np.minimum(d, _reach(p, y, -0.330, 0.240, -0.500, 0.360) - 0.050 - 0.200 * np.minimum(p + 0.330, 0))
        d = np.minimum(d, np.maximum(_oval(p + 0.130 + 0.500 * (y - 0.400), y - 0.400, 0.250, 0.170), 0.012 * np.sin(p * 55) + 0.180 - y))
        d = np.minimum(d, _reach(p, y, 0.190, 0.190, 0.310, 0.400) - 0.070 + 0.080 * np.maximum(y - 0.190, 0))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.310, 0.400, 0.260, 0.600) - 0.048, _reach(p, y, 0.260, 0.600, 0.200, 0.760) - 0.042))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.200, 0.760, 0.220, 0.880) - 0.038, _reach(p, y, 0.220, 0.880, 0.300, 0.920) - 0.038))
        d = np.minimum(d, _oval(p - 0.315, y - 0.910, 0.070, 0.050))
        d = np.minimum(d, _reach(p, y, 0.360, 0.895, 0.450, 0.850) - 0.024 + 0.120 * np.maximum(p - 0.360, 0))
        q = (p + 0.500 * (y - 0.400)) * 16
        q = q - np.floor(q) - 0.5
        lamp = 0.8 * np.exp(-np.maximum(_reach(p, y, 0.335, 0.920, 0.335, 0.920) - 0.008, 0) / 0.006) + 0.32 * np.exp(-np.abs(q) / 0.12) * _past(_oval(p + 0.130 + 0.500 * (y - 0.400), y - 0.400, 0.220, 0.140), 0) + 0.5 * np.exp(-np.maximum(_reach(p, y, 0.370, 0.890, 0.440, 0.852) - 0.010, 0) / 0.005)
        return d, lamp
    if kind == 86:                                              # somebody fishing from a boat, by lamplight
        p = np.where(b < 0.5, x, -x)
        d = np.maximum(np.maximum(_oval(p, y - 0.170, 0.520, 0.190), y - 0.170), -y)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.420, 0.160, 0.530, 0.215), _reach(p, y, -0.420, 0.160, -0.510, 0.205)) - 0.020)
        d = np.minimum(d, _reach(p, y, -0.160, 0.180, -0.110, 0.400) - 0.070)
        d = np.minimum(d, _reach(p, y, -0.075, 0.500, -0.075, 0.500) - 0.052)
        d = np.minimum(d, np.maximum(np.abs(p + 0.075) - 0.105, np.abs(y - 0.540) - 0.010))
        d = np.minimum(d, np.maximum(np.abs(p + 0.080) - 0.052, np.abs(y - 0.575) - 0.032))
        d = np.minimum(d, _reach(p, y, -0.110, 0.390, 0.050, 0.330) - 0.024)
        d = np.minimum(d, _reach(p, y, -0.130, 0.200, 0.060, 0.230) - 0.036)
        d = np.minimum(d, _reach(p, y, 0.030, 0.310, 0.600, 0.820) - 0.009 + 0.008 * np.maximum(p, 0))
        d = np.minimum(d, _reach(p, y, 0.600, 0.820, 0.610, 0.060) - 0.003)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.420, 0.160, -0.420, 0.560), _reach(p, y, -0.420, 0.560, -0.340, 0.560)) - 0.010)
        d = np.minimum(d, np.maximum(np.abs(p + 0.340) - 0.030, np.abs(y - 0.485) - 0.040))
        q = _reach(p, y, -0.340, 0.485, -0.340, 0.485)
        lamp = 1.2 * np.exp(-np.maximum(q - 0.024, 0) / 0.020) + 0.22 * np.exp(-q / 0.120) + 0.7 * np.exp(-np.maximum(_reach(p, y, 0.610, 0.050, 0.610, 0.050) - 0.012, 0) / 0.006)
        return d, lamp
    if kind == 87:                                              # a dragon, breathing out
        p = np.where(b < 0.5, x, -x)
        d = np.maximum(_oval(p + 0.150, y - 0.060, 0.330, 0.260), -y)
        d = np.minimum(d, _reach(p, y, 0.000, 0.140, 0.200, 0.450) - 0.115 + 0.090 * np.maximum(y - 0.140, 0))
        d = np.minimum(d, _reach(p, y, 0.200, 0.450, 0.120, 0.740) - 0.078 + 0.070 * np.maximum(y - 0.450, 0))
        d = np.minimum(d, _reach(p, y, 0.130, 0.790, 0.330, 0.790) - 0.056 + 0.110 * np.maximum(p - 0.130, 0))
        d = np.minimum(d, _reach(p, y, 0.150, 0.740, 0.310, 0.680) - 0.022)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.110, 0.820, -0.030, 0.950), _reach(p, y, 0.160, 0.830, 0.060, 0.990)) - 0.017 + 0.070 * np.maximum(y - 0.850, 0))
        d = np.minimum(d, _reach(p, y, -0.400, 0.080, -0.640, 0.170) - 0.040 - 0.110 * np.minimum(p + 0.400, 0) - 0.200 * np.maximum(-p - 0.600, 0))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.080, 0.260, -0.280, 0.900) - 0.018, _reach(p, y, -0.280, 0.900, -0.660, 0.640) - 0.012))
        q = np.maximum((p + 0.080) * 0.954 + (y - 0.260) * 0.298, 0.825 * (y - 0.900) - 0.565 * (p + 0.280))
        t = 0.250 * (y - 0.260) * -3.350 - (p + 0.080) * 0.548 + 0.055 * np.abs(np.sin(p * 16.5 + 0.4))
        d = np.minimum(d, np.maximum(q, t))
        q = np.sin(y * 52)
        d = np.minimum(d, np.maximum(_reach(p, y, 0.060, 0.330, 0.060, 0.700) - 0.052 - 0.018 * q, 0.300 - y))
        t = np.maximum(p - 0.330, 0)
        u = 0.725 + 0.012 * np.sin(p * 38 + a * 9)
        lamp = 0.9 * np.exp(-np.maximum(_reach(p, y, 0.235, 0.808, 0.235, 0.808) - 0.010, 0) / 0.006) + 1.3 * _past(0.30, a) * _past(0.330, p) * np.exp(-np.maximum(np.abs(y - u) - 0.016 - 0.260 * t, 0) / 0.016) * np.exp(-t / 0.130)
        return d, lamp
    if kind == 88:                                              # a kangaroo with somebody in her pocket
        p = np.where(b < 0.5, x, -x)
        d = _reach(p, y, -0.080, 0.280, 0.050, 0.580) - 0.140 + 0.210 * np.maximum(y - 0.300, 0)
        d = np.minimum(d, _oval(p + 0.075, y - 0.225, 0.155, 0.170))
        d = np.minimum(d, _reach(p, y, 0.060, 0.580, 0.140, 0.780) - 0.052)
        d = np.minimum(d, _oval(p - 0.175, y - 0.805, 0.080, 0.052))
        d = np.minimum(d, _reach(p, y, 0.200, 0.795, 0.300, 0.765) - 0.030)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.130, 0.840, 0.080, 0.985), _reach(p, y, 0.165, 0.845, 0.160, 1.000)) - 0.020)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.090, 0.570, 0.200, 0.470) - 0.026, _reach(p, y, 0.200, 0.470, 0.260, 0.520) - 0.018))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.170, 0.150, -0.110, 0.030) - 0.038, _reach(p, y, -0.110, 0.028, 0.190, 0.024) - 0.028))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.170, 0.210, -0.360, 0.070) - 0.060, _reach(p, y, -0.360, 0.065, -0.660, 0.026) - 0.036 - 0.060 * np.minimum(p + 0.360, 0)))
        d = np.minimum(d, np.minimum(_oval(p - 0.125, y - 0.385, 0.056, 0.044), np.minimum(_reach(p, y, 0.110, 0.410, 0.090, 0.480), _reach(p, y, 0.135, 0.415, 0.140, 0.485)) - 0.012))
        lamp = 0.8 * np.exp(-np.maximum(_reach(p, y, 0.195, 0.820, 0.195, 0.820) - 0.009, 0) / 0.006) + 0.7 * np.exp(-np.maximum(_reach(p, y, 0.145, 0.392, 0.145, 0.392) - 0.006, 0) / 0.005) + 0.45 * np.exp(-np.abs(_oval(p - 0.070, y - 0.330, 0.110, 0.080)) / 0.005) * _past(y, 0.330)
        return d, lamp
    if kind == 89:                                              # a wizard, in the middle of something
        p = np.where(b < 0.5, x, -x)
        d = np.maximum(np.abs(p) - 0.085 - 0.250 * (0.620 - y), np.abs(y - 0.310) - 0.310)
        d = np.minimum(d, _reach(p, y, 0.015, 0.660, 0.015, 0.660) - 0.066)
        d = np.minimum(d, np.maximum(np.abs(p - 0.010) - 0.200, np.abs(y - 0.705) - 0.013))
        q = p - 0.010 + 0.500 * np.maximum(y - 0.850, 0)
        d = np.minimum(d, np.maximum(np.abs(q) - 0.108 * (1 - (y - 0.700) / 0.330), np.maximum(0.700 - y, y - 1.030)))
        d = np.minimum(d, np.maximum(_reach(p, y, 0.050, 0.530, 0.300, 0.520) - 0.036 - 0.110 * np.maximum(p - 0.080, 0), p - 0.290))
        d = np.minimum(d, _reach(p, y, 0.330, 0.000, 0.330, 0.840) - 0.012)
        d = np.minimum(d, _reach(p, y, 0.330, 0.510, 0.330, 0.510) - 0.027)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.330, 0.840, 0.285, 0.900), _reach(p, y, 0.330, 0.840, 0.375, 0.900)) - 0.012)
        q = _reach(p, y, 0.330, 0.920, 0.330, 0.920)
        lamp = 1.3 * np.exp(-np.maximum(q - 0.028, 0) / 0.016) + 0.30 * np.exp(-np.abs(q - 0.105 - 0.050 * a) / 0.008) * _past(0.10, np.sin((p - 0.330) * 60) * np.sin((y - 0.920) * 60) + 0.45)
        lamp = lamp + 0.42 * _past(np.abs(p - 0.045) + 0.300 * np.abs(y - 0.540), 0.075) * _past(y, 0.620) * _past(0.400, y) + 0.8 * _past(0.930, np.sin(p * 44 + a * 30) * np.sin(y * 39 + b * 30)) * _past(0.012, -d) * _past(y, 0.420)
        return d, lamp
    if kind == 90:                                              # a wishing well
        s = np.abs(x)
        d = np.maximum(s - 0.255, np.abs(y - 0.140) - 0.140)
        d = np.minimum(d, np.maximum(s - 0.290, np.abs(y - 0.300) - 0.022))
        d = np.minimum(d, np.maximum(np.abs(s - 0.225) - 0.018, np.abs(y - 0.530) - 0.230))
        d = np.minimum(d, np.maximum(y - 0.985 + 0.640 * s, np.maximum(0.735 - y, s - 0.380)))
        d = np.minimum(d, _reach(x, y, -0.225, 0.610, 0.225, 0.610) - 0.022)
        d = np.minimum(d, np.minimum(_reach(x, y, 0.225, 0.610, 0.320, 0.610), _reach(x, y, 0.320, 0.610, 0.320, 0.530)) - 0.011)
        u = 0.450 + 0.080 * (a - 0.5)
        d = np.minimum(d, np.maximum(s - 0.005, np.maximum(u - y, y - 0.610)))
        d = np.minimum(d, np.maximum(s - 0.044 - 0.200 * (y - u + 0.040), np.abs(y - u + 0.040) - 0.042))
        q = y / 0.070
        t = x / 0.130 + 0.5 * np.floor(q) - np.floor(0.5 * np.floor(q))
        q = q - np.floor(q)
        t = t - np.floor(t)
        lamp = 0.30 * _past(y, 0.275) * _past(s, 0.250) * (1 - _past(0.10, q) * _past(0.07, t)) + 0.95 * np.exp(-np.maximum(y - 0.322, 0) / 0.055) * _past(0.322, y) * _past(s, 0.205)
        lamp = lamp + 0.24 * _past(np.abs(np.sin((y - 0.735) * 62)), 0.20) * _past(0.740, y) * _past(0.010, -d)
        return d, lamp
    if kind == 91:                                              # a grand piano, and somebody who can play it
        p = np.where(b < 0.5, x, -x)
        d = np.maximum(np.abs(p - 0.150) - 0.340, np.abs(y - 0.355) - 0.048)
        d = np.minimum(d, _reach(p, y, -0.140, 0.415, 0.450, 0.860) - 0.015)
        d = np.minimum(d, _reach(p, y, 0.300, 0.400, 0.300, 0.740) - 0.007)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.120, 0.310, -0.130, 0.020), _reach(p, y, 0.420, 0.310, 0.430, 0.020)) - 0.021)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.140, 0.310, 0.150, 0.060) - 0.010, np.maximum(np.abs(p - 0.140) - 0.045, np.abs(y - 0.050) - 0.012)))
        d = np.minimum(d, _reach(p, y, -0.080, 0.410, -0.030, 0.530) - 0.010)
        d = np.minimum(d, np.maximum(np.abs(p + 0.420) - 0.085, np.abs(y - 0.215) - 0.018))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.480, 0.210, -0.495, 0.010), _reach(p, y, -0.360, 0.210, -0.345, 0.010)) - 0.011)
        d = np.minimum(d, _reach(p, y, -0.430, 0.270, -0.380, 0.520) - 0.062)
        d = np.minimum(d, _reach(p, y, -0.345, 0.655, -0.345, 0.655) - 0.056)
        d = np.minimum(d, _reach(p, y, -0.375, 0.700, -0.440, 0.640) - 0.022)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.375, 0.510, -0.290, 0.410), _reach(p, y, -0.290, 0.410, -0.190, 0.425)) - 0.022)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.420, 0.255, -0.260, 0.255) - 0.036, _reach(p, y, -0.255, 0.250, -0.235, 0.040) - 0.025))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.235, 0.022, -0.170, 0.022) - 0.020, _reach(p, y, -0.470, 0.260, -0.540, 0.100) - 0.022))
        d = np.minimum(d, np.maximum(np.abs(p - 0.060) - 0.012, np.abs(y - 0.455) - 0.050))
        lamp = 1.2 * np.exp(-np.maximum(_oval(p - 0.060, y - 0.535, 0.011, 0.026), 0) / 0.012) + 0.7 * _past(np.abs(p + 0.130), 0.055) * _past(np.abs(y - 0.392), 0.010) + 0.4 * np.exp(-np.abs(_reach(p, y, 0.000, 0.480, 0.420, 0.795)) / 0.005)
        return d, lamp
    if kind == 92:                                              # a flamingo, on the leg it likes
        p = np.where(b < 0.5, x, -x)
        d = _reach(p, y, 0.000, 0.000, 0.010, 0.420) - 0.012
        d = np.minimum(d, _reach(p, y, 0.000, 0.012, 0.075, 0.012) - 0.012)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.020, 0.430, -0.150, 0.300), _reach(p, y, -0.150, 0.300, 0.000, 0.225)) - 0.011)
        d = np.minimum(d, _oval(p + 0.050, y - 0.510, 0.205, 0.108))
        d = np.minimum(d, _reach(p, y, -0.180, 0.520, -0.330, 0.440) - 0.036 - 0.100 * np.minimum(p + 0.180, 0))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.090, 0.540, 0.190, 0.630) - 0.038, _reach(p, y, 0.190, 0.630, 0.190, 0.710) - 0.030))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.190, 0.710, 0.080, 0.810) - 0.028, _reach(p, y, 0.080, 0.810, 0.090, 0.910) - 0.026))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.090, 0.910, 0.150, 0.955) - 0.027, _reach(p, y, 0.150, 0.955, 0.205, 0.930) - 0.036))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.225, 0.920, 0.275, 0.880) - 0.022, _reach(p, y, 0.275, 0.880, 0.268, 0.825) - 0.014))
        q = (p + 0.700 * y) * 20
        q = q - np.floor(q) - 0.5
        lamp = 0.42 * np.exp(-np.abs(q) / 0.12) * _past(_oval(p + 0.080, y - 0.520, 0.170, 0.080), 0) + 0.9 * np.exp(-np.maximum(_reach(p, y, 0.195, 0.943, 0.195, 0.943) - 0.008, 0) / 0.006)
        return d, lamp
    if kind == 93:                                              # a wolf, and what it has to say
        p = np.where(b < 0.5, x, -x)
        d = _reach(p, y, -0.080, 0.180, 0.030, 0.480) - 0.145 + 0.120 * np.maximum(y - 0.180, 0)
        d = np.minimum(d, _oval(p + 0.110, y - 0.150, 0.165, 0.150))
        d = np.minimum(d, _reach(p, y, 0.035, 0.480, 0.070, 0.700) - 0.092 + 0.090 * np.maximum(y - 0.480, 0))
        d = np.minimum(d, _reach(p, y, 0.080, 0.740, 0.150, 0.830) - 0.062)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.150, 0.840, 0.205, 0.970) - 0.022, _reach(p, y, 0.180, 0.810, 0.255, 0.900) - 0.017))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.050, 0.780, -0.055, 0.800), _reach(p, y, 0.060, 0.750, -0.040, 0.745)) - 0.024 - 0.120 * np.minimum(p - 0.050, 0))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.090, 0.420, 0.110, 0.030), _reach(p, y, 0.030, 0.380, 0.040, 0.030)) - 0.034)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.110, 0.022, 0.150, 0.020), _reach(p, y, -0.080, 0.022, -0.020, 0.020)) - 0.022)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.220, 0.070, -0.420, 0.050) - 0.052, _reach(p, y, -0.420, 0.050, -0.540, 0.090) - 0.034))
        q = _reach(p, y, 0.240, 0.960, 0.240, 0.960)
        t = q * 13 - a
        t = t - np.floor(t) - 0.5
        lamp = 0.62 * np.exp(-np.abs(t) / 0.090) * _past(0.055, q) * np.exp(-q / 0.200) * _past(np.abs(0.866 * (p - 0.240) - 0.500 * (y - 0.960)), 0.420 * (0.500 * (p - 0.240) + 0.866 * (y - 0.960))) + 0.7 * np.exp(-np.maximum(_reach(p, y, 0.125, 0.825, 0.125, 0.825) - 0.008, 0) / 0.006)
        return d, lamp
    if kind == 94:                                              # a house up a tree
        s = np.abs(x)
        d = np.maximum(np.abs(x - 0.018 * np.sin(y * 8)) - 0.064 - 0.300 * np.maximum(0.140 - y, 0), np.abs(y - 0.250) - 0.250)
        d = np.minimum(d, np.maximum(s - 0.310, np.abs(y - 0.455) - 0.018))
        d = np.minimum(d, _reach(s, y, 0.050, 0.280, 0.240, 0.440) - 0.015)
        d = np.minimum(d, np.maximum(s - 0.190, np.abs(y - 0.590) - 0.130))
        d = np.minimum(d, np.maximum(y - 0.915 + 0.700 * s, np.maximum(0.715 - y, s - 0.255)))
        q = 0.018 * np.sin(x * 43 + a * 9) + 0.018 * np.sin(y * 39 + b * 9)
        d = np.minimum(d, np.minimum(_reach(x, y, -0.330, 0.790, -0.330, 0.790) - 0.155, np.minimum(_reach(x, y, 0.340, 0.750, 0.340, 0.750) - 0.140, _reach(x, y, 0.220, 0.930, 0.220, 0.930) - 0.130)) + q)
        d = np.minimum(d, np.minimum(_reach(x, y, -0.170, 0.960, -0.170, 0.960) - 0.130, _reach(x, y, 0.030, 1.000, 0.030, 1.000) - 0.100) + q)
        t = y / 0.056
        t = t - np.floor(t) - 0.5
        d = np.minimum(d, np.maximum(np.maximum(np.abs(x + 0.250) - 0.045, y - 0.450), np.minimum(np.abs(np.abs(x + 0.250) - 0.040) - 0.007, np.abs(t) * 0.056 - 0.006)))
        d = np.minimum(d, _reach(x, y, 0.280, 0.440, 0.280, 0.360) - 0.004)
        d = np.minimum(d, _reach(x, y, 0.280, 0.330, 0.280, 0.330) - 0.028)
        u = np.maximum(np.abs(x - 0.085) - 0.050, np.abs(y - 0.610) - 0.050)
        lamp = 1 * _past(u, 0) * _past(0.007, np.abs(x - 0.085)) * _past(0.007, np.abs(y - 0.610)) + 0.75 * _past(np.abs(x + 0.080), 0.042) * _past(np.abs(y - 0.560), 0.085) * _past(0.35, b) + 1.1 * np.exp(-np.maximum(_reach(x, y, 0.280, 0.330, 0.280, 0.330) - 0.016, 0) / 0.012)
        return d, lamp
    if kind == 95:                                              # somebody in a tall hat on a taller bicycle
        p = np.where(b < 0.5, x, -x)
        q = _reach(p, y, 0.080, 0.270, 0.080, 0.270)
        d = np.abs(q - 0.255) - 0.013
        t = np.minimum(np.minimum(np.abs(p - 0.080), np.abs(y - 0.270)), 0.7071 * np.minimum(np.abs(p - 0.080 - y + 0.270), np.abs(p - 0.080 + y - 0.270)))
        d = np.minimum(d, np.maximum(t - 0.0035, q - 0.255))
        d = np.minimum(d, q - 0.024)
        d = np.minimum(d, np.abs(_reach(p, y, -0.370, 0.085, -0.370, 0.085) - 0.073) - 0.011)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.070, 0.560, -0.200, 0.440), _reach(p, y, -0.200, 0.440, -0.370, 0.085)) - 0.013)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.080, 0.270, 0.095, 0.610) - 0.011, _reach(p, y, 0.095, 0.610, 0.170, 0.640) - 0.011))
        d = np.minimum(d, _oval(p + 0.040, y - 0.565, 0.070, 0.022))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.030, 0.600, 0.130, 0.480) - 0.034, _reach(p, y, 0.130, 0.480, 0.100, 0.290) - 0.024))
        d = np.minimum(d, _reach(p, y, -0.030, 0.620, 0.030, 0.800) - 0.056)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.035, 0.790, 0.100, 0.690), _reach(p, y, 0.100, 0.690, 0.165, 0.655)) - 0.019)
        d = np.minimum(d, _reach(p, y, -0.060, 0.600, -0.150, 0.520) - 0.024)
        d = np.minimum(d, _reach(p, y, 0.060, 0.905, 0.060, 0.905) - 0.046)
        d = np.minimum(d, np.minimum(np.maximum(np.abs(p - 0.055) - 0.072, np.abs(y - 0.942) - 0.008), np.maximum(np.abs(p - 0.052) - 0.042, np.abs(y - 0.990) - 0.050)))
        lamp = 1.2 * np.exp(-np.maximum(_reach(p, y, 0.215, 0.590, 0.215, 0.590) - 0.016, 0) / 0.014) + 0.35 * np.exp(-_reach(p, y, 0.215, 0.590, 0.215, 0.590) / 0.070) + 0.5 * _past(np.abs(p - 0.052), 0.042) * _past(np.abs(y - 0.960), 0.007)
        return d, lamp
    if kind == 96:                                              # a peacock, with everything out
        s = np.abs(x)
        q = _reach(x, y, 0, 0.330, 0, 0.330)
        t = np.minimum(_reach(x, y, 0, 0.900, 0, 0.900), np.minimum(_reach(s, y, 0.218, 0.857, 0.218, 0.857), np.minimum(_reach(s, y, 0.403, 0.733, 0.403, 0.733), np.minimum(_reach(s, y, 0.527, 0.548, 0.527, 0.548), _reach(s, y, 0.570, 0.330, 0.570, 0.330)))))
        d = np.minimum(np.maximum(q - 0.570, 0.170 - y), t - 0.098)
        u = np.minimum(_oval(x, y - 0.310, 0.105, 0.185), _reach(x, y, 0, 0.440, 0, 0.640) - 0.042)
        u = np.minimum(u, np.minimum(_reach(x, y, 0, 0.675, 0, 0.675) - 0.052, _reach(s, y, 0, 0.700, 0.036, 0.790) - 0.007))
        u = np.minimum(u, _reach(s, y, 0.038, 0.795, 0.038, 0.795) - 0.013)
        d = np.minimum(d, np.minimum(u, _reach(s, y, 0.042, 0.160, 0.060, 0.010) - 0.013))
        v = np.minimum(_reach(x, y, 0, 0.330, 0, 0.900), np.minimum(_reach(s, y, 0, 0.330, 0.218, 0.857), np.minimum(_reach(s, y, 0, 0.330, 0.403, 0.733), np.minimum(_reach(s, y, 0, 0.330, 0.527, 0.548), _reach(s, y, 0, 0.330, 0.570, 0.330)))))
        lamp = _past(0.004, u) * (0.75 * np.exp(-np.abs(t - 0.058) / 0.007) + 1 * _past(t, 0.026) + 0.32 * np.exp(-v / 0.005)) + 0.60 * np.exp(-np.abs(u) / 0.006) + 0.9 * _past(_reach(s, y, 0.020, 0.682, 0.020, 0.682), 0.008)
        return d, lamp
    if kind == 97:                                              # a squirrel with something it found
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(_oval(p, y - 0.260, 0.165, 0.250), _oval(p - 0.100, y - 0.610, 0.118, 0.098))
        d = np.minimum(d, _reach(p, y, 0.030, 0.420, 0.080, 0.580) - 0.085)
        d = np.minimum(d, _oval(p - 0.205, y - 0.580, 0.050, 0.040))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.050, 0.690, 0.030, 0.800), _reach(p, y, 0.110, 0.690, 0.110, 0.790)) - 0.022)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.110, 0.080, -0.300, 0.220) - 0.070, _reach(p, y, -0.300, 0.220, -0.350, 0.560) - 0.105))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.350, 0.560, -0.290, 0.780) - 0.120, _reach(p, y, -0.290, 0.800, -0.440, 0.860) - 0.085))
        d = np.minimum(d, _reach(p, y, -0.020, 0.035, 0.190, 0.032) - 0.036)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.070, 0.430, 0.170, 0.360), _reach(p, y, 0.170, 0.360, 0.240, 0.400)) - 0.026)
        q = _oval(p - 0.265, y - 0.430, 0.044, 0.056)
        d = np.minimum(d, np.minimum(q, np.maximum(np.abs(p - 0.265) - 0.052, np.abs(y - 0.478) - 0.014)))
        lamp = 1.1 * _past(q, -0.006) * _past(y, 0.462) + 0.35 * np.exp(-np.maximum(q, 0) / 0.050) + 0.9 * _past(_reach(p, y, 0.130, 0.632, 0.130, 0.632), 0.014) + 0.40 * np.exp(-np.abs(np.minimum(_reach(p, y, -0.300, 0.220, -0.350, 0.560), np.minimum(_reach(p, y, -0.350, 0.560, -0.290, 0.780), _reach(p, y, -0.290, 0.780, -0.440, 0.850)))) / 0.008)
        return d, lamp
    if kind == 98:                                              # somebody playing the harp
        p = np.where(b < 0.5, x, -x)
        d = _reach(p, y, 0.380, 0.020, 0.380, 0.900) - 0.018
        d = np.minimum(d, np.minimum(_reach(p, y, 0.380, 0.900, 0.240, 0.800), _reach(p, y, 0.240, 0.800, 0.040, 0.860)) - 0.022)
        d = np.minimum(d, _reach(p, y, 0.040, 0.860, 0.340, 0.050) - 0.030)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.380, 0.945, 0.380, 0.945) - 0.028, np.maximum(np.abs(p - 0.350) - 0.090, np.abs(y - 0.020) - 0.020)))
        d = np.minimum(d, np.maximum(np.abs(p + 0.330) - 0.110, np.abs(y - 0.270) - 0.018))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.400, 0.260, -0.430, 0.010), _reach(p, y, -0.260, 0.260, -0.240, 0.010)) - 0.011)
        d = np.minimum(d, _reach(p, y, -0.310, 0.360, -0.260, 0.600) - 0.066)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.310, 0.330, -0.100, 0.320) - 0.050, _reach(p, y, -0.090, 0.310, -0.070, 0.050) - 0.040))
        d = np.minimum(d, _reach(p, y, -0.070, 0.024, 0.010, 0.022) - 0.022)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.215, 0.770, -0.215, 0.770) - 0.058, _reach(p, y, -0.285, 0.810, -0.285, 0.810) - 0.034))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.240, 0.610, -0.060, 0.520) - 0.024, _reach(p, y, -0.060, 0.520, 0.170, 0.640) - 0.018))
        t = p / 0.034
        t = t - np.floor(t) - 0.5
        u = np.maximum(np.maximum(0.920 - 2.70 * (p - 0.040) - y, y - 0.790), np.maximum(p - 0.350, 0.080 - p))
        lamp = 0.85 * _past(u, 0) * np.exp(-np.abs(t) / 0.075) + 0.7 * np.exp(-np.maximum(_reach(p, y, 0.380, 0.945, 0.380, 0.945) - 0.012, 0) / 0.010)
        return d, lamp
    if kind == 99:                                              # a merry-go-round, going round
        s = np.abs(x)
        d = np.maximum(s - 0.470, np.abs(y - 0.050) - 0.050)
        d = np.minimum(d, np.maximum(np.maximum(y - 0.960 + 0.500 * s, 0.700 - y), s - 0.520))
        d = np.minimum(d, np.maximum(s - 0.500, np.abs(y - 0.680) - 0.030 - 0.012 * np.sin(x * 62)))
        d = np.minimum(d, np.minimum(np.maximum(s - 0.050, np.abs(y - 0.400) - 0.320), _reach(x, y, 0, 0.940, 0, 1.040) - 0.008))
        d = np.minimum(d, np.maximum(np.abs(x - 0.050) - 0.050, np.abs(y - 1.020 - 0.010 * np.sin(x * 50)) - 0.022))
        u = x + 0.270 - 0.540 * _past(0, x)
        v = y - 0.360 - 0.050 * np.sin(a * 20 + 3 * _past(0, x))
        d = np.minimum(d, np.minimum(np.maximum(np.abs(u) - 0.006, np.abs(y - 0.400) - 0.310), _reach(u, v, -0.070, 0, 0.060, 0.010) - 0.044))
        d = np.minimum(d, np.minimum(_reach(u, v, 0.070, 0.030, 0.110, 0.130) - 0.028, _reach(u, v, 0.110, 0.130, 0.170, 0.095) - 0.020))
        d = np.minimum(d, np.minimum(_reach(u, v, 0.070, -0.010, 0.150, -0.060), _reach(u, v, 0.150, -0.060, 0.120, -0.120)) - 0.013)
        d = np.minimum(d, np.minimum(_reach(u, v, -0.090, -0.010, -0.140, -0.110), _reach(u, v, -0.110, 0.020, -0.170, -0.040)) - 0.013)
        t = x / 0.080
        t = (t - np.floor(t) - 0.5) * 0.080
        q = x / np.maximum(1.000 - y, 0.030) * 2.6
        q = q - np.floor(q)
        lamp = 1.1 * _past(s, 0.490) * (np.exp(-np.maximum(np.sqrt(t * t + (y - 0.690) * (y - 0.690)) - 0.010, 0) / 0.006) + np.exp(-np.maximum(np.sqrt(t * t + (y - 0.080) * (y - 0.080)) - 0.008, 0) / 0.005)) + 0.34 * _past(0.5, q) * _past(np.maximum(y - 0.945 + 0.500 * s, 0.725 - y), 0) + 0.26 * np.exp(-np.abs(y - 0.640) / 0.040) * _past(y, 0.640) * np.maximum(1 - s / 0.420, 0)
        return d, lamp
    if kind == 100:                                             # somebody who has got as far as the moon
        s = np.abs(x)
        d = np.minimum(_reach(x, y, 0, 0.820, 0, 0.820) - 0.130, _reach(x, y, 0, 0.500, 0, 0.600) - 0.150)
        d = np.minimum(d, np.maximum(s - 0.200, np.abs(y - 0.590) - 0.140))
        d = np.minimum(d, _reach(s, y, 0.080, 0.400, 0.115, 0.090) - 0.064)
        d = np.minimum(d, np.maximum(np.abs(s - 0.130) - 0.080, np.abs(y - 0.036) - 0.036))
        d = np.minimum(d, np.minimum(_reach(x, y, -0.150, 0.640, -0.310, 0.500), _reach(x, y, -0.310, 0.500, -0.290, 0.340)) - 0.048)
        d = np.minimum(d, np.minimum(_reach(x, y, 0.150, 0.640, 0.290, 0.540), _reach(x, y, 0.290, 0.540, 0.400, 0.620)) - 0.046)
        d = np.minimum(d, _reach(x, y, 0.420, 0, 0.420, 1.000) - 0.010)
        q = np.maximum(np.abs(x - 0.570) - 0.150, np.abs(y - 0.890 - 0.014 * np.sin(x * 24)) - 0.095)
        d = np.minimum(d, q)
        t = _oval(x, y - 0.825, 0.092, 0.070)
        u = np.maximum(np.abs(x) - 0.070, np.abs(y - 0.560) - 0.045)
        lamp = 0.55 * _past(t, 0) + 0.7 * np.exp(-np.abs(t) / 0.007) + 0.7 * _past(_oval(x + 0.035, y - 0.850, 0.022, 0.014), 0) + 0.55 * np.exp(-np.abs(u) / 0.005) + 1 * _past(_reach(s, y, 0.035, 0.560, 0.035, 0.560), 0.014) + 0.7 * _past(_reach(x, y, 0.570, 0.890, 0.570, 0.890), 0.045) + 0.45 * np.exp(-np.abs(q + 0.012) / 0.005)
        return d, lamp
    if kind == 101:                                             # a mermaid on her rock, keeping a light
        p = np.where(b < 0.5, x, -x)
        d = np.maximum(_oval(p + 0.040, y - 0.010, 0.480, 0.190 + 0.020 * np.sin(p * 21)), -y)
        d = np.minimum(d, _reach(p, y, -0.080, 0.270, 0.190, 0.280) - 0.082 + 0.120 * np.maximum(p - 0.050, 0))
        d = np.minimum(d, _reach(p, y, 0.190, 0.280, 0.440, 0.150) - 0.062 + 0.150 * np.maximum(p - 0.200, 0))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.440, 0.150, 0.600, 0.290), _reach(p, y, 0.440, 0.150, 0.640, 0.130)) - 0.018 - 0.120 * np.maximum(p - 0.460, 0))
        d = np.minimum(d, _reach(p, y, -0.090, 0.300, -0.080, 0.560) - 0.060 + 0.030 * np.sin(y * 11))
        d = np.minimum(d, _reach(p, y, -0.075, 0.560, -0.060, 0.680) - 0.026)
        d = np.minimum(d, _oval(p + 0.050, y - 0.735, 0.056, 0.068))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.090, 0.770, -0.150, 0.620) - 0.050, _reach(p, y, -0.150, 0.620, -0.190, 0.330) - 0.055 + 0.012 * np.sin(y * 40)))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.060, 0.570, 0.100, 0.590) - 0.024, _reach(p, y, 0.100, 0.590, 0.180, 0.800) - 0.019))
        d = np.minimum(d, _reach(p, y, 0.180, 0.820, 0.230, 0.780) - 0.006)
        q = np.maximum(np.abs(p - 0.230) - 0.038, np.abs(y - 0.715) - 0.050)
        d = np.minimum(d, np.minimum(q, np.maximum(y - 0.810 + 0.700 * np.abs(p - 0.230), 0.760 - y)))
        t = np.sin((p + y) * 74) * np.sin((p - y) * 74)
        lamp = 1.2 * _past(np.maximum(np.abs(p - 0.230) - 0.026, np.abs(y - 0.712) - 0.036), 0) + 0.45 * np.exp(-np.maximum(q, 0) / 0.055) + 0.38 * _past(0.45, t) * _past(d, -0.010) * _past(-0.060, p) * _past(0.215, y) * _past(y, 0.400)
        return d, lamp
    if kind == 102:                                             # a house that has got up and gone for a walk
        p = np.where(b < 0.5, x, -x)
        u = p + 0.100 * (y - 0.580)
        d = np.maximum(np.abs(u) - 0.215, np.abs(y - 0.590) - 0.125)
        d = np.minimum(d, np.maximum(np.maximum(y - 1.000 + 0.900 * np.abs(u), 0.690 - y), np.abs(u) - 0.330))
        d = np.minimum(d, np.maximum(np.abs(u + 0.150) - 0.036, np.abs(y - 0.910) - 0.085))
        d = np.minimum(d, np.maximum(np.abs(u) - 0.250, np.abs(y - 0.465) - 0.014))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.090, 0.460, -0.210, 0.270) - 0.034, _reach(p, y, -0.210, 0.270, -0.110, 0.030) - 0.017))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.110, 0.025, 0.000, 0.012), _reach(p, y, -0.110, 0.025, -0.190, 0.012)) - 0.013)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.110, 0.460, 0.110, 0.290) - 0.034, _reach(p, y, 0.110, 0.290, 0.270, 0.130) - 0.017))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.270, 0.130, 0.370, 0.140), np.minimum(_reach(p, y, 0.270, 0.130, 0.330, 0.050), _reach(p, y, 0.270, 0.130, 0.220, 0.050))) - 0.012)
        q = np.maximum(np.abs(u - 0.085) - 0.062, np.abs(y - 0.600) - 0.058)
        t = y / 0.050
        t = t - np.floor(t) - 0.5
        lamp = 1.1 * _past(q, 0) * _past(0.007, np.abs(u - 0.085)) * _past(0.007, np.abs(y - 0.600)) + 0.8 * _past(np.maximum(np.abs(u + 0.100) - 0.045, np.abs(y - 0.560) - 0.085), 0) + 0.9 * _past(_reach(u, y, 0, 0.830, 0, 0.830), 0.034) + 0.30 * np.exp(-np.abs(t) / 0.10) * _past(np.maximum(y - 0.975 + 0.900 * np.abs(u), 0.715 - y), 0) * _past(0.050, _reach(u, y, 0, 0.830, 0, 0.830))
        return d, lamp
    if kind == 103:                                             # somebody juggling, on one wheel
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        q = _reach(p, y, 0, 0.165, 0, 0.165)
        d = np.minimum(np.abs(q - 0.150) - 0.013, q - 0.018)
        t = np.minimum(np.minimum(np.abs(p), np.abs(y - 0.165)), 0.7071 * np.minimum(np.abs(p - y + 0.165), np.abs(p + y - 0.165)))
        d = np.minimum(d, np.maximum(t - 0.0035, q - 0.150))
        d = np.minimum(d, np.minimum(_reach(p, y, 0, 0.165, 0, 0.430) - 0.012, _reach(p, y, -0.060, 0.440, 0.060, 0.440) - 0.016))
        d = np.minimum(d, np.minimum(_reach(p, y, 0, 0.480, 0.130, 0.390) - 0.034, _reach(p, y, 0.130, 0.390, 0.070, 0.180) - 0.024))
        d = np.minimum(d, np.minimum(_reach(p, y, 0, 0.480, 0.080, 0.320) - 0.032, _reach(p, y, 0.080, 0.320, -0.060, 0.130) - 0.022))
        d = np.minimum(d, _reach(p, y, -0.010, 0.490, 0, 0.640) - 0.052)
        d = np.minimum(d, np.minimum(_reach(p, y, 0, 0.755, 0, 0.755) - 0.052, _reach(s, y, 0.020, 0.790, 0.100, 0.850) - 0.026 + 0.120 * np.maximum(s - 0.020, 0)))
        d = np.minimum(d, np.minimum(_reach(s, y, 0.040, 0.640, 0.160, 0.540), _reach(s, y, 0.160, 0.540, 0.260, 0.640)) - 0.020)
        u = np.minimum(_reach(s, y, 0.300, 0.760, 0.300, 0.760), np.minimum(_reach(s, y, 0.210, 0.930, 0.210, 0.930), _reach(x, y, 0, 1.010, 0, 1.010)))
        d = np.minimum(d, u - 0.030)
        v = np.abs(_reach(x, y, 0, 0.710, 0, 0.710) - 0.302)
        lamp = 1.1 * _past(u, 0.026) + 0.35 * np.exp(-np.maximum(u - 0.026, 0) / 0.030) + 0.30 * np.exp(-v / 0.006) * _past(0.680, y) + 0.7 * _past(_reach(s, y, 0.104, 0.853, 0.104, 0.853), 0.012) + 0.45 * _past(0, np.sin(y * 90)) * _past(np.abs(p), 0.050) * _past(np.abs(y - 0.570), 0.080)
        return d, lamp
    if kind == 104:                                             # the one who lights the lamps
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(_reach(p, y, 0.160, 0, 0.160, 0.790) - 0.014, np.maximum(np.abs(p - 0.160) - 0.045, np.abs(y - 0.040) - 0.040))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.060, 0.720, 0.260, 0.720) - 0.009, np.maximum(np.abs(p - 0.160) - 0.030, np.abs(y - 0.200) - 0.012)))
        q = np.maximum(np.abs(p - 0.160) - 0.050 - 0.200 * (y - 0.870), np.abs(y - 0.870) - 0.075)
        d = np.minimum(d, np.minimum(q, np.maximum(y - 1.030 + 0.900 * np.abs(p - 0.160), 0.940 - y)))
        d = np.minimum(d, _reach(p, y, 0.160, 1.040, 0.160, 1.040) - 0.014)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.290, 0, 0.040, 0.730), _reach(p, y, -0.190, 0, 0.130, 0.710)) - 0.009)
        t = y / 0.066
        t = (t - np.floor(t) - 0.5) * 0.066
        d = np.minimum(d, np.maximum(np.maximum(np.abs(t) - 0.006, np.abs(p + 0.240 - 0.448 * y) - 0.050), np.abs(y - 0.350) - 0.340))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.170, 0.440, -0.130, 0.300), _reach(p, y, -0.130, 0.300, -0.170, 0.165)) - 0.030)
        d = np.minimum(d, _reach(p, y, -0.180, 0.460, -0.140, 0.640) - 0.056)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.110, 0.755, -0.110, 0.755) - 0.048, np.maximum(np.abs(p + 0.095) - 0.075, np.abs(y - 0.785) - 0.010)))
        d = np.minimum(d, np.maximum(_oval(p + 0.115, y - 0.785, 0.055, 0.045), 0.785 - y))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.140, 0.640, -0.010, 0.640) - 0.021, _reach(p, y, -0.040, 0.590, 0.110, 0.850) - 0.006))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.150, 0.560, -0.040, 0.520) - 0.019, _reach(p, y, -0.180, 0.420, -0.260, 0.300) - 0.020))
        u = _reach(p, y, 0.160, 0.870, 0.160, 0.870)
        lamp = 1.2 * _past(np.maximum(np.abs(p - 0.160) - 0.040 - 0.200 * (y - 0.870), np.abs(y - 0.870) - 0.062), 0) + 0.55 * np.exp(-np.maximum(u - 0.050, 0) / 0.045)
        return d, lamp
    if kind == 105:                                             # somebody being taken home by boat
        p = np.where(b < 0.5, x, -x)
        q = 0.110 + 0.400 * p * p
        d = np.maximum(np.abs(y - q) - 0.088 + 0.090 * np.abs(p), np.abs(p) - 0.640)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.610, 0.260, 0.680, 0.520) - 0.022, _reach(p, y, 0.680, 0.520, 0.750, 0.500) - 0.020))
        t = y / 0.042
        t = t - np.floor(t) - 0.5
        d = np.minimum(d, np.maximum(np.maximum(np.abs(t) * 0.042 - 0.010, np.abs(y - 0.400) - 0.084), np.abs(p - 0.700) - 0.044))
        d = np.minimum(d, _reach(p, y, -0.610, 0.260, -0.700, 0.420) - 0.016)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.400, 0.170, -0.370, 0.440), _reach(p, y, -0.310, 0.150, -0.350, 0.440)) - 0.029)
        d = np.minimum(d, _reach(p, y, -0.360, 0.450, -0.340, 0.640) - 0.052)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.320, 0.765, -0.320, 0.765) - 0.045, np.maximum(np.abs(p + 0.320) - 0.085, np.abs(y - 0.800) - 0.009)))
        d = np.minimum(d, np.maximum(np.abs(p + 0.320) - 0.045, np.abs(y - 0.825) - 0.022))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.330, 0.640, -0.190, 0.600), _reach(p, y, -0.350, 0.570, -0.250, 0.490)) - 0.021)
        d = np.minimum(d, _reach(p, y, -0.140, 0.720, -0.500, 0.000) - 0.010)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.000, 0.455, 0.000, 0.455) - 0.044, _reach(p, y, 0.160, 0.440, 0.160, 0.440) - 0.042))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.000, 0.230, 0.000, 0.330), _reach(p, y, 0.160, 0.230, 0.160, 0.320)) - 0.066)
        d = np.minimum(d, _reach(p, y, 0.420, 0.180, 0.420, 0.440) - 0.008)
        u = np.maximum(np.abs(p - 0.420) - 0.032, np.abs(y - 0.480) - 0.045)
        d = np.minimum(d, u)
        v = np.sin(y * 130)
        lamp = 1.2 * _past(u, -0.008) + 0.45 * np.exp(-np.maximum(u, 0) / 0.060) + 0.42 * _past(0.1, v) * _past(_reach(p, y, -0.360, 0.460, -0.340, 0.630), 0.046) + 0.5 * np.exp(-np.abs(y - q - 0.045) / 0.005) * _past(np.abs(p), 0.560)
        return d, lamp
    if kind == 106:                                             # a dancer, on the tip of one toe
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(_reach(p, y, 0, 0.050, 0.004, 0.420) - 0.012 - 0.040 * np.maximum(y - 0.050, 0), _reach(p, y, 0, 0.004, 0, 0.060) - 0.010)
        d = np.minimum(d, np.minimum(_reach(p, y, 0, 0.440, -0.240, 0.540) - 0.026, _reach(p, y, -0.240, 0.540, -0.500, 0.690) - 0.015))
        q = np.minimum(_oval(p, y - 0.470 + 0.180 * p, 0.235, 0.034), _oval(p, y - 0.440 + 0.180 * p, 0.180, 0.034))
        d = np.minimum(d, q)
        d = np.minimum(d, _reach(p, y, 0.004, 0.470, 0.030, 0.640) - 0.034 - 0.060 * np.maximum(y - 0.530, 0))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.034, 0.660, 0.046, 0.730) - 0.014, _oval(p - 0.056, y - 0.780, 0.040, 0.050)))
        d = np.minimum(d, _reach(p, y, 0.014, 0.832, 0.014, 0.832) - 0.026)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.045, 0.665, 0.190, 0.740), _reach(p, y, 0.190, 0.740, 0.330, 0.880)) - 0.014)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.015, 0.665, -0.150, 0.730), _reach(p, y, -0.150, 0.730, -0.310, 0.710)) - 0.013)
        t = p / 0.036
        t = t - np.floor(t) - 0.5
        lamp = 0.8 * _past(q, 0.004) * np.exp(-np.abs(t) / 0.13) + 0.45 * np.exp(-np.maximum(_oval(p, y, 0.260, 0.014), 0) / 0.028) + 0.8 * _past(_reach(p, y, 0.030, 0.822, 0.030, 0.822), 0.009)
        return d, lamp
    if kind == 107:                                             # an octopus, up on its arms to look round
        s = np.abs(x)
        d = np.minimum(_oval(x + 0.020, y - 0.720, 0.190, 0.240), _oval(x, y - 0.500, 0.135, 0.110))
        d = np.minimum(d, np.minimum(_reach(s, y, 0.090, 0.480, 0.240, 0.350) - 0.040, np.minimum(_reach(s, y, 0.240, 0.350, 0.400, 0.400) - 0.029, np.minimum(_reach(s, y, 0.400, 0.400, 0.470, 0.540) - 0.020, _reach(s, y, 0.470, 0.540, 0.410, 0.620) - 0.013))))
        d = np.minimum(d, np.minimum(_reach(s, y, 0.070, 0.440, 0.190, 0.210) - 0.040, np.minimum(_reach(s, y, 0.190, 0.210, 0.380, 0.120) - 0.029, np.minimum(_reach(s, y, 0.380, 0.120, 0.520, 0.170) - 0.020, _reach(s, y, 0.520, 0.170, 0.510, 0.260) - 0.013))))
        d = np.minimum(d, np.minimum(_reach(s, y, 0.035, 0.430, 0.070, 0.180) - 0.036, np.minimum(_reach(s, y, 0.070, 0.180, 0.170, 0.030) - 0.027, _reach(s, y, 0.170, 0.030, 0.340, 0.018) - 0.017)))
        q = _oval(s - 0.085, y - 0.560, 0.036, 0.028)
        t = np.minimum(np.minimum(_reach(s, y, 0.240, 0.350, 0.400, 0.400), _reach(s, y, 0.400, 0.400, 0.470, 0.540)), np.minimum(_reach(s, y, 0.190, 0.210, 0.380, 0.120), np.minimum(_reach(s, y, 0.380, 0.120, 0.520, 0.170), _reach(s, y, 0.070, 0.180, 0.170, 0.030))))
        v = (s + 0.35 * y) / 0.032
        v = v - np.floor(v) - 0.5
        lamp = 1.2 * _past(q, 0) * _past(0.006, np.abs(y - 0.560)) + 0.4 * np.exp(-np.maximum(q, 0) / 0.020) + 0.75 * _past(t, 0.011) * _past(np.abs(v), 0.26) + 0.30 * _past(0.80, np.sin(x * 58) * np.sin(y * 58)) * _past(0.640, y) * _past(d, -0.030)
        return d, lamp
    if kind == 108:                                             # somebody looking at the stars, through the proper thing
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(_reach(p, y, 0.010, 0.670, 0.300, 0.890) - 0.034, _reach(p, y, 0.250, 0.852, 0.390, 0.958) - 0.052)
        d = np.minimum(d, _reach(p, y, 0.010, 0.670, -0.055, 0.620) - 0.017)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.130, 0.740, -0.030, 0), np.minimum(_reach(p, y, 0.130, 0.740, 0.150, 0), _reach(p, y, 0.130, 0.740, 0.330, 0))) - 0.011)
        d = np.minimum(d, _reach(p, y, 0.050, 0.350, 0.230, 0.350) - 0.007)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.250, 0.360, -0.340, 0.020), _reach(p, y, -0.230, 0.360, -0.200, 0.020)) - 0.032)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.340, 0.020, -0.290, 0.018), _reach(p, y, -0.200, 0.020, -0.150, 0.018)) - 0.018)
        d = np.minimum(d, _reach(p, y, -0.250, 0.370, -0.215, 0.540) - 0.060 - 0.080 * np.maximum(0.480 - y, 0))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.130, 0.655, -0.130, 0.655) - 0.055, _reach(p, y, -0.200, 0.560, -0.145, 0.630) - 0.022))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.120, 0.712, -0.180, 0.700) - 0.026, _reach(p, y, -0.110, 0.700, -0.055, 0.690) - 0.009))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.190, 0.530, -0.090, 0.450), _reach(p, y, -0.090, 0.450, 0.010, 0.620)) - 0.021)
        q = np.minimum(_reach(p, y, 0.560, 1.020, 0.560, 1.020), np.minimum(_reach(p, y, 0.480, 0.800, 0.480, 0.800), np.minimum(_reach(p, y, 0.360, 1.080, 0.360, 1.080), _reach(p, y, 0.130, 1.040, 0.130, 1.040))))
        t = _reach(p, y, 0.428, 0.930, 0.368, 1.010)
        d = np.minimum(d, q - 0.011)
        lamp = 1.1 * _past(q, 0.012) + 0.55 * np.exp(-np.maximum(q, 0) / 0.022) + 1 * np.exp(-np.maximum(t - 0.004, 0) / 0.008)
        return d, lamp
    if kind == 109:                                             # somebody flying a kite
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(_reach(p, y, -0.400, 0.240, -0.310, 0.130), np.minimum(_reach(p, y, -0.310, 0.130, -0.330, 0.016), _reach(p, y, -0.330, 0.016, -0.280, 0.016))) - 0.024
        d = np.minimum(d, np.minimum(_reach(p, y, -0.410, 0.240, -0.460, 0.120), _reach(p, y, -0.460, 0.120, -0.580, 0.090)) - 0.024)
        d = np.minimum(d, _reach(p, y, -0.405, 0.260, -0.385, 0.390) - 0.048)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.360, 0.500, -0.360, 0.500) - 0.054, _reach(p, y, -0.400, 0.520, -0.480, 0.500) - 0.017))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.370, 0.400, -0.270, 0.430), _reach(p, y, -0.270, 0.430, -0.200, 0.520)) - 0.018)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.400, 0.390, -0.490, 0.340), _reach(p, y, -0.490, 0.340, -0.540, 0.400)) - 0.017)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.200, 0.520, 0.060, 0.660), _reach(p, y, 0.060, 0.660, 0.290, 0.880)) - 0.0045)
        u = 0.707 * (p - 0.330 + y - 0.920)
        v = 0.707 * (y - 0.920 - p + 0.330)
        q = (np.abs(v) * 1.25 + np.maximum(u, -0.62 * u) * 1.25 - 0.165) * 0.62
        d = np.minimum(d, q)
        t = np.minimum(_reach(p, y, 0.200, 0.790, 0.300, 0.680), np.minimum(_reach(p, y, 0.300, 0.680, 0.240, 0.580), np.minimum(_reach(p, y, 0.240, 0.580, 0.350, 0.480), _reach(p, y, 0.350, 0.480, 0.320, 0.390))))
        d = np.minimum(d, t - 0.005)
        t = np.minimum(_reach(p, y, 0.300, 0.680, 0.300, 0.680), np.minimum(_reach(p, y, 0.240, 0.580, 0.240, 0.580), np.minimum(_reach(p, y, 0.350, 0.480, 0.350, 0.480), _reach(p, y, 0.320, 0.390, 0.320, 0.390))))
        d = np.minimum(d, t - 0.024)
        lamp = 0.9 * _past(q, 0) * (np.exp(-np.abs(u) / 0.006) + np.exp(-np.abs(v) / 0.006)) + 0.7 * np.exp(-np.abs(q + 0.006) / 0.005) + 0.9 * _past(t, 0.016)
        return d, lamp
    if kind == 110:                                             # somebody on a swing, at the top of it
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(_reach(p, y, 0.340, 0, 0.310, 0.640) - 0.050 - 0.120 * np.maximum(0.150 - y, 0), _reach(p, y, 0.310, 0.600, -0.260, 0.760) - 0.024)
        d = np.minimum(d, _reach(p, y, 0.310, 0.560, 0.500, 0.760) - 0.026)
        q = np.minimum(np.minimum(_reach(p, y, 0.060, 0.920, 0.060, 0.920) - 0.150, _reach(p, y, 0.300, 0.980, 0.300, 0.980) - 0.170), np.minimum(_reach(p, y, 0.520, 0.850, 0.520, 0.850) - 0.140, _reach(p, y, -0.180, 0.860, -0.180, 0.860) - 0.115))
        q = q + 0.010 * np.sin(p * 60) * np.sin(y * 60)
        d = np.minimum(d, q)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.020, 0.700, -0.265, 0.235), _reach(p, y, -0.110, 0.720, -0.375, 0.255)) - 0.0055)
        d = np.minimum(d, _reach(p, y, -0.240, 0.222, -0.400, 0.252) - 0.014)
        d = np.minimum(d, _reach(p, y, -0.310, 0.290, -0.275, 0.450) - 0.048)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.262, 0.575, -0.262, 0.575) - 0.054, np.minimum(_reach(p, y, -0.225, 0.590, -0.130, 0.560) - 0.022, _reach(p, y, -0.130, 0.560, -0.080, 0.490) - 0.014)))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.330, 0.280, -0.480, 0.300), _reach(p, y, -0.480, 0.300, -0.570, 0.190)) - 0.028)
        d = np.minimum(d, _reach(p, y, -0.570, 0.185, -0.610, 0.215) - 0.018)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.290, 0.440, -0.350, 0.360), _reach(p, y, -0.350, 0.360, -0.290, 0.400)) - 0.018)
        t = np.sin(p * 43 + 1) * np.sin(y * 47)
        lamp = 0.9 * _past(0.86, t) * _past(q, -0.020) + 0.7 * _past(_reach(p, y, -0.200, 0.600, -0.200, 0.600), 0.013) + 0.40 * np.exp(-np.maximum(_reach(p, y, 0.100, 0.660, 0.100, 0.660), 0) / 0.030)
        return d, lamp
    if kind == 111:                                             # somebody fishing, and something on the line
        p = np.where(b < 0.5, x, -x)
        d = np.maximum(np.abs(p + 0.330) - 0.330, np.abs(y - 0.250) - 0.016)
        t = np.minimum(np.abs(p + 0.040), np.minimum(np.abs(p + 0.330), np.abs(p + 0.620)))
        d = np.minimum(d, np.maximum(t - 0.018, np.abs(y - 0.120) - 0.140))
        d = np.minimum(d, _reach(p, y, -0.140, 0.320, -0.170, 0.520) - 0.056)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.130, 0.300, 0.020, 0.300), _reach(p, y, 0.020, 0.300, 0.030, 0.130)) - 0.032)
        d = np.minimum(d, _reach(p, y, 0.030, 0.120, 0.080, 0.110) - 0.022)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.140, 0.635, -0.140, 0.635) - 0.050, np.maximum(np.abs(p + 0.130) - 0.095, np.abs(y - 0.672) - 0.010)))
        d = np.minimum(d, np.maximum(np.abs(p + 0.140) - 0.048, np.abs(y - 0.700) - 0.030))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.150, 0.530, -0.060, 0.430), _reach(p, y, -0.060, 0.430, 0.040, 0.470)) - 0.020)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.010, 0.440, 0.300, 0.800), _reach(p, y, 0.300, 0.800, 0.480, 0.880)) - 0.007)
        d = np.minimum(d, _reach(p, y, 0.480, 0.880, 0.480, 0.560) - 0.004)
        q = np.minimum(_oval(p - 0.480, y - 0.470, 0.044, 0.092), np.maximum(np.abs(p - 0.480) - 0.010 - 0.80 * np.maximum(0.400 - y, 0), np.abs(y - 0.355) - 0.040))
        d = np.minimum(d, q)
        u = np.maximum(np.abs(p + 0.420) - 0.034, np.abs(y - 0.325) - 0.046)
        d = np.minimum(d, np.minimum(u, np.maximum(np.abs(p + 0.420) - 0.018, np.abs(y - 0.385) - 0.018)))
        lamp = 1.2 * _past(u, -0.010) + 0.50 * np.exp(-np.maximum(u, 0) / 0.050) + 0.9 * _past(_reach(p, y, 0.462, 0.520, 0.462, 0.520), 0.009) + 0.45 * _past(0.2, np.sin(y * 150)) * _past(q, -0.008) * _past(y, 0.490)
        return d, lamp
    if kind == 112:                                             # a butterfly, stopped for a moment
        s = np.abs(x)
        q = _reach(s, y, 0.050, 0.580, 0.400, 0.800) - 0.030 - 0.300 * np.minimum(s, 0.440)
        q = q + 0.010 * np.sin(y * 40 + s * 20) * _past(0.300, s)
        t = np.minimum(_reach(s, y, 0.040, 0.500, 0.230, 0.330) - 0.030 - 0.420 * np.minimum(s, 0.240), _reach(s, y, 0.260, 0.260, 0.310, 0.130) - 0.020)
        d = np.minimum(q, t)
        d = np.minimum(d, np.minimum(_reach(x, y, 0, 0.330, 0, 0.640) - 0.024, _reach(x, y, 0, 0.680, 0, 0.680) - 0.030))
        d = np.minimum(d, np.minimum(_reach(s, y, 0.010, 0.700, 0.060, 0.880), _reach(s, y, 0.060, 0.880, 0.130, 0.960)) - 0.006)
        d = np.minimum(d, _reach(s, y, 0.135, 0.965, 0.135, 0.965) - 0.014)
        d = np.minimum(d, _reach(x, y, 0, 0.340, 0.030, 0) - 0.009)
        u = _reach(s, y, 0.370, 0.790, 0.370, 0.790)
        v = _reach(s, y, 0.225, 0.320, 0.225, 0.320)
        lamp = 1.1 * _past(u, 0.028) + 0.8 * np.exp(-np.abs(u - 0.062) / 0.007) + 1 * _past(v, 0.020) + 0.7 * np.exp(-np.abs(v - 0.045) / 0.006) + 0.45 * np.exp(-np.abs(np.minimum(q, t) + 0.016) / 0.005) * _past(0.040, s)
        return d, lamp
    if kind == 113:                                             # a knight, going somewhere on a horse
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(_oval(p + 0.010, y - 0.430, 0.250, 0.105), _oval(p + 0.180, y - 0.450, 0.110, 0.110))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.180, 0.480, 0.310, 0.700) - 0.062, _reach(p, y, 0.320, 0.720, 0.440, 0.610) - 0.038))
        d = np.minimum(d, _reach(p, y, 0.300, 0.760, 0.300, 0.810) - 0.013)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.180, 0.390, 0.310, 0.300), _reach(p, y, 0.310, 0.300, 0.270, 0.170)) - 0.026)
        d = np.minimum(d, _reach(p, y, 0.150, 0.360, 0.150, 0.018) - 0.025)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.210, 0.390, -0.260, 0.200), _reach(p, y, -0.260, 0.200, -0.220, 0.018)) - 0.026)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.180, 0.380, -0.110, 0.210), _reach(p, y, -0.110, 0.210, -0.150, 0.018)) - 0.026)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.270, 0.500, -0.370, 0.440), _reach(p, y, -0.370, 0.440, -0.390, 0.220)) - 0.026)
        d = np.minimum(d, _reach(p, y, -0.020, 0.540, -0.010, 0.730) - 0.055)
        d = np.minimum(d, np.maximum(_oval(p, y - 0.850, 0.052, 0.070), 0.790 - y))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.010, 0.920, -0.080, 0.970) - 0.018, _reach(p, y, -0.080, 0.970, -0.170, 0.900) - 0.024))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.000, 0.540, 0.080, 0.400), _reach(p, y, 0.080, 0.400, 0.050, 0.260)) - 0.030)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.000, 0.720, 0.060, 0.600), _reach(p, y, 0.060, 0.600, 0.140, 0.640)) - 0.022)
        d = np.minimum(d, _reach(p, y, 0.120, 0.340, 0.150, 1.150) - 0.009)
        q = np.maximum(np.maximum(p - 0.145, -p - 0.120), np.abs(y - 1.060 - 0.012 * np.sin(p * 40)) - 0.055 - 0.120 * p)
        d = np.minimum(d, q)
        lamp = 1 * _past(np.maximum(np.abs(p - 0.030) - 0.028, np.abs(y - 0.850) - 0.007), 0) + 0.6 * np.exp(-np.abs(q + 0.012) / 0.006) + 0.40 * np.exp(-np.abs(y - 0.460 - 0.050 * p) / 0.005) * _past(np.abs(p), 0.200) + 0.7 * _past(_reach(p, y, 0.350, 0.710, 0.350, 0.710), 0.009)
        return d, lamp
    if kind == 114:                                             # a sewing machine, half way along a seam
        p = np.where(b < 0.5, x, -x)
        d = np.maximum(np.abs(p) - 0.480, np.abs(y - 0.075) - 0.075)
        d = np.minimum(d, np.maximum(np.abs(p - 0.260) - 0.075 - 0.150 * np.abs(y - 0.380), np.abs(y - 0.340) - 0.220))
        d = np.minimum(d, _reach(p, y, -0.250, 0.620, 0.260, 0.620) - 0.080 - 0.020 * np.sin(p * 6))
        d = np.minimum(d, np.maximum(np.abs(p + 0.270) - 0.062, np.abs(y - 0.500) - 0.120))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.270, 0.400, -0.270, 0.170) - 0.008, _reach(p, y, -0.300, 0.185, -0.235, 0.185) - 0.010))
        q = _reach(p, y, 0.430, 0.620, 0.430, 0.620)
        d = np.minimum(d, np.minimum(np.maximum(q - 0.110, 0.070 - q), np.minimum(q - 0.030, _reach(p, y, 0.330, 0.620, 0.430, 0.620) - 0.018)))
        d = np.minimum(d, np.minimum(np.maximum(np.abs(p - 0.120) - 0.034, np.abs(y - 0.780) - 0.052), np.maximum(np.abs(p - 0.120) - 0.050, np.abs(np.abs(y - 0.780) - 0.056) - 0.008)))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.120, 0.820, -0.200, 0.740), _reach(p, y, -0.200, 0.740, -0.270, 0.400)) - 0.0045)
        t = 0.165 + 0.018 * np.sin(p * 22) - 0.900 * np.maximum(-p - 0.440, 0)
        d = np.minimum(d, np.maximum(np.abs(y - t) - 0.020, np.maximum(p - 0.060, -p - 0.600)))
        v = p / 0.050
        v = v - np.floor(v) - 0.5
        lamp = 0.8 * np.exp(-np.abs(y - 0.620 - 0.026 * np.sin(p * 46)) / 0.007) * _past(np.abs(p), 0.200) + 1 * _past(np.abs(v), 0.28) * np.exp(-np.abs(y - t) / 0.006) * _past(p, 0.050) * _past(-0.590, p) + 0.55 * np.exp(-np.maximum(_reach(p, y, -0.270, 0.220, -0.270, 0.220), 0) / 0.045) + 0.4 * _past(0, np.sin(y * 190)) * _past(np.maximum(np.abs(p - 0.120) - 0.028, np.abs(y - 0.780) - 0.046), 0)
        return d, lamp
    if kind == 115:                                             # a moose, up to its knees in the morning
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(_oval(p + 0.100, y - 0.500, 0.270, 0.135), _oval(p - 0.060, y - 0.560, 0.150, 0.150))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.120, 0.600, 0.310, 0.630) - 0.075, _reach(p, y, 0.330, 0.630, 0.510, 0.500) - 0.046))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.520, 0.490, 0.520, 0.490) - 0.054, _reach(p, y, 0.330, 0.560, 0.330, 0.470) - 0.018))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.120, 0.460, 0.130, 0.220) - 0.034, _reach(p, y, 0.130, 0.220, 0.120, 0) - 0.020))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.030, 0.440, 0.010, 0.220) - 0.032, _reach(p, y, 0.010, 0.220, 0.020, 0) - 0.020))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.280, 0.460, -0.320, 0.230) - 0.038, _reach(p, y, -0.320, 0.230, -0.290, 0) - 0.020))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.220, 0.440, -0.210, 0.230) - 0.034, _reach(p, y, -0.210, 0.230, -0.190, 0) - 0.020))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.350, 0.540, -0.390, 0.480), _reach(p, y, 0.250, 0.700, 0.190, 0.740)) - 0.020)
        u = np.abs(p - 0.310)
        d = np.minimum(d, _reach(u, y, 0.020, 0.690, 0.110, 0.800) - 0.020)
        q = _reach(u, y, 0.130, 0.830, 0.290, 0.940) - 0.052
        d = np.minimum(d, q)
        t = np.minimum(np.minimum(_reach(u, y, 0.110, 0.850, 0.090, 0.980), _reach(u, y, 0.170, 0.890, 0.160, 1.040)), np.minimum(_reach(u, y, 0.230, 0.930, 0.240, 1.080), _reach(u, y, 0.290, 0.950, 0.350, 1.060)))
        d = np.minimum(d, t - 0.015)
        lamp = 0.55 * np.exp(-np.abs(q + 0.010) / 0.007) + 0.75 * np.exp(-np.maximum(t - 0.003, 0) / 0.006) + 0.9 * _past(_reach(p, y, 0.350, 0.655, 0.350, 0.655), 0.011) + 0.35 * np.exp(-np.maximum(y, 0) / 0.050) * _past(np.abs(p + 0.080), 0.450)
        return d, lamp
    if kind == 116:                                             # a unicorn, stopping to listen
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(_oval(p + 0.060, y - 0.460, 0.235, 0.105), _oval(p - 0.110, y - 0.490, 0.115, 0.115))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.140, 0.520, 0.275, 0.760) - 0.058 + 0.050 * np.maximum(y - 0.560, 0), _reach(p, y, 0.290, 0.785, 0.420, 0.690) - 0.034))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.262, 0.810, 0.250, 0.870) - 0.012, _reach(p, y, 0.330, 0.800, 0.450, 1.020) - 0.010 + 0.030 * np.maximum(y - 0.800, 0)))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.140, 0.430, 0.150, 0.210) - 0.026, _reach(p, y, 0.150, 0.210, 0.140, 0) - 0.016))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.170, 0.440, 0.300, 0.320) - 0.024, _reach(p, y, 0.300, 0.320, 0.250, 0.170) - 0.015))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.230, 0.420, -0.270, 0.220) - 0.028, _reach(p, y, -0.270, 0.220, -0.240, 0) - 0.016))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.180, 0.420, -0.170, 0.220) - 0.026, _reach(p, y, -0.170, 0.220, -0.150, 0) - 0.016))
        q = np.minimum(_reach(p, y, -0.280, 0.520, -0.400, 0.430), _reach(p, y, -0.400, 0.430, -0.410, 0.180)) - 0.030 - 0.020 * np.sin(y * 16)
        t = np.minimum(_reach(p, y, 0.235, 0.830, 0.130, 0.680), _reach(p, y, 0.130, 0.680, 0.020, 0.560)) - 0.030 - 0.014 * np.sin(y * 60)
        d = np.minimum(d, np.minimum(q, t))
        v = (y + 0.5 * p) / 0.034
        v = v - np.floor(v) - 0.5
        lamp = 1.2 * np.exp(-np.maximum(_reach(p, y, 0.335, 0.810, 0.450, 1.020) - 0.004, 0) / 0.008) * _past(-0.24, v) + 0.6 * np.exp(-np.abs(q + 0.012) / 0.006) + 0.6 * np.exp(-np.abs(t + 0.012) / 0.006) + 0.9 * _past(_reach(p, y, 0.312, 0.772, 0.312, 0.772), 0.009)
        return d, lamp
    if kind == 117:                                             # a flying saucer, borrowing a cow
        s = np.abs(x)
        q = np.maximum(_oval(x, y - 0.900, 0.420, 0.075), -9)
        d = np.minimum(q, np.maximum(_oval(x, y - 0.930, 0.170, 0.150), 0.930 - y))
        d = np.minimum(d, np.maximum(_oval(x, y - 0.850, 0.170, 0.060), y - 0.860))
        d = np.minimum(d, np.minimum(_reach(s, y, 0, 1.070, 0, 1.140) - 0.006, _reach(x, y, 0, 1.150, 0, 1.150) - 0.016))
        d = np.minimum(d, np.minimum(_oval(x, y - 0.360, 0.120, 0.058), _oval(x - 0.140, y - 0.390, 0.046, 0.036)))
        d = np.minimum(d, np.minimum(np.minimum(_reach(x, y, -0.085, 0.340, -0.120, 0.250), _reach(x, y, -0.060, 0.340, -0.050, 0.240)), np.minimum(_reach(x, y, 0.070, 0.340, 0.050, 0.240), _reach(x, y, 0.090, 0.350, 0.130, 0.260))) - 0.012)
        d = np.minimum(d, _reach(x, y, -0.115, 0.385, -0.190, 0.430) - 0.007)
        t = s - 0.120 - 0.260 * (0.830 - y)
        v = x / 0.120
        v = v - np.floor(v) - 0.5
        lamp = 0.30 * _past(t, 0) * _past(y, 0.820) * _past(0, y) * _past(0, d) + 0.7 * np.exp(-np.abs(t) / 0.008) * _past(y, 0.820) * _past(0, y) + 1.2 * _past(np.maximum(np.abs(v) * 0.120 - 0.018, np.abs(y - 0.900) - 0.018), 0) * _past(s, 0.360) + 0.55 * _past(_oval(x, y - 0.950, 0.130, 0.100), 0) * _past(0.960, y)
        d = np.maximum(d, -9 + 0 * t)
        return d, lamp
    if kind == 118:                                             # a chimney sweep, on the ridge
        p = np.where(b < 0.5, x, -x)
        d = np.maximum(np.abs(y - 0.090) - 0.090, np.abs(p) - 0.460 + 1.2 * y)
        d = np.minimum(d, np.maximum(np.abs(p + 0.230) - 0.070, np.abs(y - 0.230) - 0.190))
        d = np.minimum(d, np.minimum(np.maximum(np.abs(p + 0.230) - 0.085, np.abs(y - 0.420) - 0.018), np.maximum(np.abs(p + 0.230) - 0.036, np.abs(y - 0.470) - 0.050)))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.020, 0.480, -0.020, 0.180) - 0.024, _reach(p, y, 0.050, 0.480, 0.110, 0.180) - 0.024))
        d = np.minimum(d, _reach(p, y, 0.040, 0.500, 0.050, 0.680) - 0.046)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.060, 0.800, 0.060, 0.800) - 0.044, np.maximum(np.abs(p - 0.066) - 0.036, np.abs(y - 0.870) - 0.044)))
        d = np.minimum(d, _reach(p, y, 0.010, 0.840, 0.120, 0.835) - 0.009)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.070, 0.700, 0.190, 0.640), _reach(p, y, 0.190, 0.640, 0.230, 0.760)) - 0.017)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.030, 0.700, -0.060, 0.600), _reach(p, y, -0.060, 0.600, 0.010, 0.520)) - 0.016)
        d = np.minimum(d, _reach(p, y, 0.150, 0.380, 0.350, 1.130) - 0.008)
        q = _reach(p, y, 0.350, 1.130, 0.350, 1.130)
        t = np.minimum(np.minimum(_reach(p, y, 0.210, 1.130, 0.490, 1.130), _reach(p, y, 0.350, 0.990, 0.350, 1.270)), np.minimum(_reach(p, y, 0.250, 1.030, 0.450, 1.230), _reach(p, y, 0.250, 1.230, 0.450, 1.030)))
        d = np.minimum(d, np.minimum(t - 0.010, q - 0.040))
        lamp = 0.9 * _past(0.105, q) * _past(t, 0.014) + 0.8 * np.exp(-np.maximum(np.maximum(np.abs(p + 0.230) - 0.036, np.abs(y - 0.530) - 0.004), 0) / 0.022) + 0.5 * _past(np.maximum(np.abs(p - 0.066) - 0.036, np.abs(y - 0.842) - 0.007), 0) + 0.45 * np.exp(-np.abs(np.abs(y - 0.090) - 0.040) / 0.005) * _past(np.abs(p) - 0.440 + 1.2 * y, 0)
        return d, lamp
    if kind == 119:                                             # a bat, hanging about until dark
        s = np.abs(x)
        d = np.minimum(_reach(x, y, -0.560, 1.060, 0.560, 1.100) - 0.024 - 0.010 * np.sin(x * 9), _reach(x, y, 0.260, 1.090, 0.380, 1.200) - 0.013)
        d = np.minimum(d, np.minimum(_reach(x, y, -0.620, 0, -0.550, 1.060) - 0.034, _reach(x, y, -0.570, 0.900, -0.480, 1.240) - 0.018))
        d = np.minimum(d, np.minimum(_reach(x, y, -0.300, 1.070, -0.360, 0.980) - 0.010, _reach(s, y, 0.035, 1.060, 0.030, 0.940) - 0.011))
        d = np.minimum(d, _oval(x, y - 0.760, 0.086, 0.200))
        q = np.maximum(_oval(s - 0.090, y - 0.700, 0.150, 0.300), 0.440 + 0.060 * np.abs(np.sin(s * 34)) - y)
        d = np.minimum(d, q)
        d = np.minimum(d, np.minimum(_oval(x, y - 0.500, 0.072, 0.080), _oval(s - 0.056, y - 0.410, 0.026 , 0.060)))
        t = np.minimum(_reach(s, y, 0.070, 0.930, 0.150, 0.480), _reach(s, y, 0.080, 0.940, 0.215, 0.560))
        lamp = 0.75 * np.exp(-np.maximum(t - 0.002, 0) / 0.006) * _past(q, 0) + 1.2 * _past(_reach(s, y, 0.030, 0.488, 0.030, 0.488), 0.013) + 0.5 * np.exp(-np.abs(_oval(x, y - 0.760, 0.070, 0.180)) / 0.05) * _past(0.6, np.sin(y * 90)) * _past(_oval(x, y - 0.760, 0.070, 0.180), 0) + 0.4 * _past(np.maximum(s - 0.008, np.abs(y - 0.455) - 0.004), 0)
        return d, lamp
    if kind == 120:                                             # a dragonfly, on the end of a reed
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(_reach(p, y, -0.060, 0, 0.010, 0.640) - 0.010, _reach(p, y, 0.130, 0, 0.220, 0.420) - 0.009)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.224, 0.440, 0.244, 0.560) - 0.024, _reach(p, y, -0.180, 0, -0.300, 0.340) - 0.008))
        d = np.minimum(d, np.minimum(_oval(p - 0.040, y - 0.720, 0.085, 0.052), _reach(p, y, 0.140, 0.735, 0.140, 0.735) - 0.044))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.020, 0.710, -0.260, 0.640), _reach(p, y, -0.260, 0.640, -0.460, 0.560)) - 0.017)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.060, 0.690, 0.010, 0.620), _reach(p, y, 0.090, 0.690, 0.060, 0.600)) - 0.006)
        a = p - 0.030
        b = y - 0.750
        q = np.minimum(_oval(a * 0.500 + b * 0.866 - 0.260, b * 0.500 - a * 0.866, 0.260, 0.052), _oval(-a * 0.500 + b * 0.866 - 0.250, b * 0.500 + a * 0.866, 0.250, 0.056))
        q = np.minimum(q, _oval(b * 0.985 - a * 0.174 - 0.290, a * 0.985 + b * 0.174, 0.270, 0.040))
        d = np.minimum(d, q)
        t = p * 1.3 + y
        v = t / 0.050
        v = v - np.floor(v) - 0.5
        lamp = 0.8 * np.exp(-np.abs(q) / 0.006) + 0.35 * _past(q, 0) * _past(0.38, np.abs(v)) + 1.1 * _past(_reach(p, y, 0.156, 0.745, 0.156, 0.745), 0.020) + 0.7 * _past(np.minimum(_reach(p, y, -0.020, 0.710, -0.260, 0.640), _reach(p, y, -0.260, 0.640, -0.460, 0.560)), 0.010) * _past(0, v)
        return d, lamp
    if kind == 121:                                             # a rhinoceros, who has not seen you
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(_oval(p + 0.120, y - 0.400, 0.330, 0.190), _oval(p - 0.120, y - 0.440, 0.180, 0.180))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.220, 0.470, 0.420, 0.360) - 0.100 + 0.120 * np.maximum(p - 0.300, 0), _oval(p - 0.480, y - 0.300, 0.075, 0.062)))
        d = np.minimum(d, _reach(p, y, 0.500, 0.340, 0.600, 0.620) - 0.042 + 0.130 * np.maximum(y - 0.340, 0))
        d = np.minimum(d, _reach(p, y, 0.420, 0.420, 0.450, 0.560) - 0.030 + 0.150 * np.maximum(y - 0.420, 0))
        d = np.minimum(d, np.minimum(_oval(p - 0.250, y - 0.620, 0.026, 0.066), _oval(p - 0.310, y - 0.610, 0.024, 0.062)))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.140, 0.360, 0.150, 0.030), _reach(p, y, 0.040, 0.330, 0.030, 0.030)) - 0.052)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.340, 0.360, -0.350, 0.030), _reach(p, y, -0.230, 0.330, -0.230, 0.030)) - 0.056)
        d = np.minimum(d, _reach(p, y, -0.440, 0.450, -0.480, 0.260) - 0.013)
        d = np.minimum(d, np.minimum(np.minimum(_oval(p + 0.080, y - 0.640, 0.044, 0.022), _reach(p, y, -0.036, 0.660, -0.036, 0.660) - 0.016), _reach(p, y, -0.020, 0.660, 0.006, 0.650) - 0.005))
        q = np.minimum(np.abs(_reach(p, y, 0.030, 0.560, 0.060, 0.260) - 0.030), np.abs(_reach(p, y, -0.220, 0.560, -0.240, 0.270) - 0.030))
        lamp = 0.45 * np.exp(-q / 0.006) * _past(d, -0.010) + 0.9 * _past(_reach(p, y, 0.375, 0.405, 0.375, 0.405), 0.011) + 0.8 * np.exp(-np.maximum(_reach(p, y, 0.520, 0.390, 0.600, 0.610) - 0.004, 0) / 0.010) + 0.35 * np.exp(-np.maximum(y, 0) / 0.040) * _past(np.abs(p + 0.080), 0.420)
        return d, lamp
    if kind == 122:                                             # a skater, going backwards on purpose
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(_reach(p, y, 0, 0.440, 0.030, 0.240) - 0.034, _reach(p, y, 0.030, 0.240, -0.010, 0.050) - 0.022)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.080, 0.016, 0.080, 0.016) - 0.006, _reach(p, y, -0.010, 0.020, 0, 0.050) - 0.022))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.010, 0.460, -0.250, 0.500) - 0.034, _reach(p, y, -0.250, 0.500, -0.480, 0.620) - 0.021))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.480, 0.620, -0.510, 0.660) - 0.022, _reach(p, y, -0.550, 0.600, -0.500, 0.720) - 0.006))
        q = np.maximum(_oval(p, y - 0.440, 0.150, 0.085), y - 0.480 - 0.4 * p)
        d = np.minimum(d, q)
        d = np.minimum(d, _reach(p, y, 0.010, 0.470, 0.130, 0.660) - 0.046)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.200, 0.790, 0.200, 0.790) - 0.046, _reach(p, y, 0.150, 0.690, 0.180, 0.750) - 0.018))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.140, 0.680, 0.320, 0.640), _reach(p, y, 0.320, 0.640, 0.500, 0.720)) - 0.015)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.110, 0.680, -0.060, 0.780), _reach(p, y, -0.060, 0.780, -0.200, 0.920)) - 0.015)
        t = np.minimum(_reach(p, y, 0.150, 0.730, 0, 0.700), _reach(p, y, 0, 0.700, -0.180, 0.760)) - 0.016 - 0.008 * np.sin(p * 30)
        d = np.minimum(d, t)
        v = p / 0.030
        v = v - np.floor(v) - 0.5
        lamp = 0.8 * _past(t, 0) * _past(0, v) + 0.6 * np.exp(-np.abs(q) / 0.006) + 1 * np.exp(-np.maximum(_reach(p, y, -0.080, 0.016, 0.080, 0.016) - 0.002, 0) / 0.006) + 0.6 * np.exp(-np.abs(_oval(p - 0.200, y - 0, 0.420, 0.016)) / 0.004)
        return d, lamp
    if kind == 123:                                             # a mountain goat, on the only bit there was
        p = np.where(b < 0.5, x, -x)
        d = np.maximum(_reach(p, y, 0, -0.200, 0, 0.300) - 0.170 + 0.260 * (y - 0.050) + 0.016 * np.sin(y * 40 + p * 14), y - 0.400)
        q = y - 0.340
        d = np.minimum(d, np.minimum(_oval(p + 0.010, q - 0.340, 0.180, 0.105), _oval(p - 0.120, q - 0.380, 0.090, 0.110)))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.150, 0.760, 0.210, 0.890) - 0.052, _reach(p, y, 0.225, 0.900, 0.310, 0.850) - 0.034))
        d = np.minimum(d, _reach(p, y, 0.290, 0.820, 0.270, 0.740) - 0.016 + 0.060 * np.maximum(0.800 - y, 0))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.215, 0.940, 0.150, 1.080), _reach(p, y, 0.150, 1.080, 0.020, 1.110)) - 0.019 + 0.050 * np.maximum(0.140 - p, 0))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.110, 0.640, 0.070, 0.410), _reach(p, y, 0.150, 0.640, 0.110, 0.410)) - 0.017)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.120, 0.640, -0.040, 0.410), _reach(p, y, -0.150, 0.640, -0.080, 0.410)) - 0.017)
        d = np.minimum(d, _reach(p, y, -0.180, 0.730, -0.230, 0.780) - 0.016)
        t = np.minimum(_reach(p, y, 0.215, 0.940, 0.150, 1.080), _reach(p, y, 0.150, 1.080, 0.020, 1.110))
        v = (y - p) / 0.034
        v = v - np.floor(v) - 0.5
        lamp = 0.8 * _past(t, 0.012) * _past(0, v) + 0.9 * _past(_reach(p, y, 0.240, 0.910, 0.240, 0.910), 0.009) + 0.5 * np.exp(-np.abs(y - 0.394) / 0.006) * _past(np.abs(p), 0.130) + 0.30 * _past(0.70, np.sin(y * 34 + p * 60)) * _past(d, -0.020) * _past(y, 0.360)
        return d, lamp
    if kind == 124:                                             # a rocking horse, with nobody on it, going
        p = np.where(b < 0.5, x, -x)
        a = y + 0.12 * p
        d = np.minimum(np.abs(_reach(p, a, 0, 0.760, 0, 0.760) - 0.700) - 0.018, 9)
        d = np.maximum(d, np.maximum(np.abs(p) - 0.500, a - 0.300))
        d = np.minimum(d, np.minimum(_oval(p + 0.020, a - 0.440, 0.220, 0.105), _oval(p - 0.130, a - 0.470, 0.090, 0.115)))
        d = np.minimum(d, np.minimum(_reach(p, a, 0.140, 0.500, 0.230, 0.720) - 0.056, _reach(p, a, 0.250, 0.730, 0.350, 0.640) - 0.040))
        d = np.minimum(d, np.minimum(_reach(p, a, 0.215, 0.780, 0.200, 0.840) - 0.014, _reach(p, a, -0.230, 0.480, -0.340, 0.330) - 0.034))
        d = np.minimum(d, np.minimum(_reach(p, a, 0.160, 0.400, 0.370, 0.190), _reach(p, a, 0.120, 0.400, 0.250, 0.130)) - 0.024)
        d = np.minimum(d, np.minimum(_reach(p, a, -0.170, 0.400, -0.350, 0.190), _reach(p, a, -0.130, 0.400, -0.240, 0.130)) - 0.024)
        q = np.maximum(np.abs(p + 0.020) - 0.075, np.abs(a - 0.500) - 0.075)
        d = np.minimum(d, np.minimum(q, _reach(p, a, -0.090, 0.560, -0.110, 0.620) - 0.016))
        t = np.minimum(_reach(p, a, 0.180, 0.800, 0.090, 0.640), _reach(p, a, 0.090, 0.640, 0.080, 0.560)) - 0.026 - 0.012 * np.sin(a * 70)
        d = np.minimum(d, t)
        lamp = 0.7 * np.exp(-np.abs(q + 0.014) / 0.006) + 0.6 * np.exp(-np.abs(t + 0.012) / 0.006) + 0.9 * _past(_reach(p, a, 0.275, 0.725, 0.275, 0.725), 0.010) + 0.7 * _past(np.maximum(np.abs(_reach(p, a, 0, 0.760, 0, 0.760) - 0.700) - 0.006, np.maximum(np.abs(p) - 0.470, a - 0.300)), 0) + 0.5 * _past(0, np.sin(p * 120)) * _past(_reach(p, a, 0.260, 0.650, 0.110, 0.540), 0.006)
        return d, lamp
    if kind == 125:                                             # a herald, about to be very loud
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(_reach(p, y, -0.080, 0.430, -0.110, 0.050) - 0.032, _reach(p, y, -0.010, 0.430, 0.050, 0.050) - 0.032)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.110, 0.030, -0.050, 0.026), _reach(p, y, 0.050, 0.030, 0.110, 0.026)) - 0.024)
        q = np.maximum(np.abs(p + 0.040) - 0.090 - 0.120 * np.maximum(0.620 - y, 0), np.abs(y - 0.540) - 0.160)
        d = np.minimum(d, q)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.020, 0.800, -0.020, 0.800) - 0.052, np.maximum(_oval(p + 0.030, y - 0.850, 0.090, 0.040), 0.838 - y)))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.080, 0.870, -0.170, 0.940), _reach(p, y, -0.170, 0.940, -0.240, 0.900)) - 0.018)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.010, 0.670, 0.130, 0.690), _reach(p, y, 0.130, 0.690, 0.160, 0.810)) - 0.020)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.110, 0.670, -0.180, 0.540), _reach(p, y, -0.180, 0.540, -0.090, 0.460)) - 0.020)
        d = np.minimum(d, _reach(p, y, 0.030, 0.790, 0.560, 0.900) - 0.009 - 0.300 * np.maximum(p - 0.460, 0))
        t = y - 0.795 - 0.207 * (p - 0.050)
        v = np.maximum(np.abs(p - 0.300) - 0.105, np.abs(t + 0.170 + 0.012 * np.sin(p * 40)) - 0.150)
        d = np.minimum(d, v)
        lamp = 0.8 * np.exp(-np.abs(v + 0.014) / 0.006) + 0.9 * _past(_reach(p, t, 0.300, -0.170, 0.300, -0.170), 0.040) + 0.7 * np.exp(-np.maximum(_reach(p, y, 0.050, 0.794, 0.540, 0.896) - 0.002, 0) / 0.005) + 0.6 * _past(np.abs(q + 0.016), 0.004) + 0.6 * _past(np.maximum(np.abs(p + 0.040) - 0.012, np.abs(y - 0.540) - 0.140), 0) + 0.6 * _past(np.maximum(np.abs(y - 0.600) - 0.012, np.abs(p + 0.040) - 0.080), 0)
        return d, lamp
    if kind == 126:                                             # an airship, nosing up to its mast
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(_oval(p + 0.080, y - 0.880, 0.460, 0.150), _oval(p + 0.080, y - 0.880, 0.300, 0.168))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.440, 0.880, -0.580, 1.050) - 0.034, _reach(p, y, -0.440, 0.880, -0.580, 0.710) - 0.034))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.500, 0.880, -0.620, 0.880) - 0.026, np.maximum(np.abs(p + 0.060) - 0.150, np.abs(y - 0.680) - 0.040)))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.180, 0.720, -0.200, 0.760), _reach(p, y, 0.060, 0.720, 0.080, 0.760)) - 0.010)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.520, 0, 0.460, 0.880), _reach(p, y, 0.400, 0, 0.460, 0.880)) - 0.012)
        q = np.abs(y - 0.180 * np.floor(y / 0.180) - 0.090)
        d = np.minimum(d, np.maximum(np.maximum(q - 0.007, np.abs(p - 0.460) - 0.062 * (1.000 - y)), y - 0.800))
        v = (p + 0.060) / 0.050
        v = v - np.floor(v) - 0.5
        t = _oval(p + 0.080, y - 0.880, 0.460, 0.150)
        lamp = 1.2 * _past(np.maximum(np.maximum(np.abs(v) * 0.050 - 0.015, np.abs(y - 0.684) - 0.015), np.abs(p + 0.060) - 0.130), 0) + 0.45 * np.exp(-np.abs(y - 0.880 - 0.090 * np.sqrt(np.maximum(1 - (p + 0.080) * (p + 0.080) / 0.212, 0))) / 0.006) * _past(t, 0) + 0.45 * np.exp(-np.abs(y - 0.880 + 0.050 * np.sqrt(np.maximum(1 - (p + 0.080) * (p + 0.080) / 0.212, 0))) / 0.006) * _past(t, 0) + 1 * np.exp(-_reach(p, y, 0.460, 0.900, 0.460, 0.900) / 0.030)
        return d, lamp
    if kind == 127:                                             # four people having their lunch on a girder
        s = np.abs(x)
        d = np.maximum(np.abs(x) - 0.600, np.abs(np.abs(y - 0.560) - 0.030) - 0.010)
        q = (x + 0.600) / 0.100
        q = np.abs(q - np.floor(q) - 0.5) * 0.100
        d = np.minimum(d, np.maximum(np.maximum(np.abs(q - 0.050 + (y - 0.530) * 0.830) - 0.008, np.abs(y - 0.560) - 0.030), s - 0.600))
        v = np.abs(np.abs(s - 0.280) - 0.140)
        t = np.minimum(_reach(v, y, 0, 0.640, 0, 0.780) - 0.044, _reach(v, y, 0, 0.885, 0, 0.885) - 0.038)
        t = np.minimum(t, np.minimum(np.maximum(v - 0.050, np.abs(y - 0.914) - 0.012), _reach(v, y, 0.040, 0.760, 0.066, 0.660) - 0.015))
        t = np.minimum(t, np.minimum(_reach(v, y, 0.020, 0.620, 0.026, 0.430) - 0.017, _reach(v, y, 0.026, 0.420, 0.044, 0.412) - 0.014))
        d = np.minimum(d, np.minimum(t, np.minimum(_reach(s, y, 0.560, 0.590, 0, 1.220) - 0.006, _reach(x, y, 0, 1.230, 0, 1.230) - 0.024)))
        q = x / 0.110
        v = q - np.floor(q) - 0.5
        q = 0.130 + 0.070 * np.sin(np.floor(q) * 2.300) + 0.040 * np.sin(np.floor(q) * 5.100)
        d = np.minimum(d, np.maximum(np.maximum(np.abs(v) * 0.110 - 0.050, y - q), s - 0.600))
        a = y / 0.036
        a = a - np.floor(a) - 0.5
        v = x / 0.0275
        v = v - np.floor(v) - 0.5
        lamp = 0.9 * _past(np.maximum(np.maximum(np.abs(v) * 0.0275 - 0.006, np.abs(a) * 0.036 - 0.009), y - q + 0.014), 0) * _past(d, 0) * _past(y, 0.300) * _past(0, np.sin(np.floor(x / 0.0275) * 3.700 + np.floor(y / 0.036) * 2.900)) + 0.8 * _past(np.maximum(np.abs(np.abs(np.abs(s - 0.280) - 0.140) - 0.066) - 0.016, np.abs(y - 0.640) - 0.012), 0) + 0.8 * np.exp(-_reach(x, y, 0, 1.230, 0, 1.230) / 0.030)
        return d, lamp
    if kind == 128:                                             # an ape, at the top of a tall building
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(np.maximum(s - 0.200, y - 0.420), np.maximum(s - 0.145, y - 0.640))
        d = np.minimum(d, np.minimum(np.maximum(s - 0.095, y - 0.780), _reach(x, y, 0, 0.780, 0, 1.000) - 0.014))
        q = np.minimum(_oval(p - 0.010, y - 0.920, 0.115, 0.145), np.minimum(_reach(p, y, 0.040, 1.105, 0.040, 1.105) - 0.062, _reach(p, y, 0.070, 1.085, 0.070, 1.085) - 0.044))
        q = np.minimum(q, np.minimum(_reach(p, y, 0.080, 1.010, 0.230, 1.060) - 0.040, _reach(p, y, 0.230, 1.060, 0.250, 1.260) - 0.032))
        q = np.minimum(q, np.minimum(_reach(p, y, -0.070, 1.000, -0.200, 0.880) - 0.040, _reach(p, y, -0.200, 0.880, -0.130, 0.740) - 0.032))
        q = np.minimum(q, np.minimum(_reach(p, y, -0.050, 0.840, -0.110, 0.700) - 0.040, _reach(p, y, 0.060, 0.840, 0.130, 0.700) - 0.040))
        d = np.minimum(d, q)
        t = np.minimum(np.minimum(_reach(p, y, 0.420, 1.120, 0.600, 1.150) - 0.016, _reach(p, y, 0.460, 1.170, 0.480, 1.080) - 0.008), np.minimum(_reach(p, y, 0.600, 1.150, 0.602, 1.200) - 0.010, _reach(p, y, 0.410, 1.160, 0.408, 1.080) - 0.005))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, -0.400, 0.860, -0.560, 0.880) - 0.014, _reach(p, y, -0.430, 0.905, -0.442, 0.825) - 0.007), _reach(p, y, -0.560, 0.880, -0.562, 0.925) - 0.009))
        d = np.minimum(d, t)
        a = y / 0.056
        a = a - np.floor(a) - 0.5
        v = x / 0.047
        v = v - np.floor(v) - 0.5
        lamp = 0.9 * _past(np.maximum(np.abs(v) * 0.047 - 0.011, np.abs(a) * 0.056 - 0.016), 0) * _past(d, -0.008) * _past(0.006, q) * _past(y, 0.760) * _past(-0.300, np.sin(np.floor(x / 0.047) * 3.100 + np.floor(y / 0.056) * 2.300)) + 1.1 * _past(np.minimum(_reach(p, y, 0.046, 1.118, 0.046, 1.118), _reach(p, y, 0.084, 1.116, 0.084, 1.116)), 0.010) + 0.6 * _past(np.abs(_oval(p - 0.050, y - 0.960, 0.060, 0.070)), 0.004) + 0.5 * np.exp(-np.abs(q + 0.010) / 0.005)
        return d, lamp
    if kind == 129:                                             # a sea serpent, three humps of it
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.abs(_reach(p, y, -0.020, -0.020, -0.020, -0.020) - 0.170) - 0.050, np.abs(_reach(p, y, -0.330, -0.030, -0.330, -0.030) - 0.120) - 0.038)
        q = np.minimum(q, np.minimum(_reach(p, y, 0.250, -0.050, 0.235, 0.300) - 0.056, _reach(p, y, 0.235, 0.300, 0.300, 0.600) - 0.050))
        q = np.minimum(q, _reach(p, y, 0.300, 0.600, 0.360, 0.740) - 0.046)
        d = np.minimum(q, np.minimum(_oval(p - 0.450, y - 0.775, 0.130, 0.050), _oval(p - 0.380, y - 0.800, 0.075, 0.062)))
        d = np.minimum(d, _reach(p, y, 0.420, 0.735, 0.550, 0.700) - 0.016)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.350, 0.840, 0.290, 0.930), _reach(p, y, 0.400, 0.850, 0.370, 0.950)) - 0.012)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.500, -0.050, -0.560, 0.190) - 0.020, np.minimum(_reach(p, y, -0.560, 0.190, -0.640, 0.250), _reach(p, y, -0.560, 0.190, -0.520, 0.280)) - 0.018))
        t = 0.024 * np.abs(np.sin(y * 26)) + 0.012
        d = np.minimum(d, np.minimum(_reach(p, y, 0.180, 0.080, 0.165, 0.300), _reach(p, y, 0.165, 0.300, 0.245, 0.640)) - t)
        d = np.minimum(d, np.maximum(np.abs(_reach(p, y, -0.020, -0.020, -0.020, -0.020) - 0.225) - 0.020 * np.abs(np.sin(p * 40)), -y))
        lamp = 1.2 * _past(_reach(p, y, 0.400, 0.812, 0.400, 0.812), 0.013) + 0.6 * _past(0.55, np.sin(y * 48 + 5 * p)) * _past(q, -0.012) + 0.5 * np.exp(-np.abs(q + 0.010) / 0.005) + 0.4 * _past(np.abs(p - 0.500), 0.050) * _past(np.abs(y - 0.745), 0.004)
        return d, lamp
    if kind == 130:                                             # somebody crossing on a wire
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        q = 0.640 + 0.140 * x * x
        d = np.maximum(np.abs(y - q) - 0.006, s - 0.580)
        d = np.minimum(d, np.minimum(_reach(s, y, 0.580, 0, 0.580, 0.760) - 0.018, _reach(s, y, 0.580, 0.690, 0.640, 0) - 0.006))
        d = np.minimum(d, np.maximum(np.abs(s - 0.580) - 0.070, np.abs(y - 0.690) - 0.012))
        d = np.minimum(d, np.minimum(_reach(p, y, 0, 0.840, 0.070, 0.655) - 0.020, _reach(p, y, -0.010, 0.840, -0.070, 0.655) - 0.020))
        d = np.minimum(d, np.minimum(_reach(p, y, 0, 0.850, 0.010, 0.990) - 0.040, _reach(p, y, 0.020, 1.095, 0.020, 1.095) - 0.042))
        d = np.minimum(d, np.maximum(_oval(p, y - 0.850, 0.085, 0.060), 0.830 - y))
        d = np.minimum(d, np.minimum(_reach(s, y, 0.030, 0.990, 0.140, 0.920) - 0.015, _reach(p, y, -0.440, 0.880, 0.440, 0.960) - 0.008))
        t = x / 0.090
        t = (t - np.floor(t) - 0.5) * 0.090
        v = 0.060 + 0.020 * np.sin(np.floor(x / 0.090) * 4.100)
        d = np.minimum(d, np.maximum(np.minimum(_reach(t, y, 0, v + 0.050, 0, v + 0.050) - 0.026, _oval(t, y, 0.042, v + 0.010)), s - 0.560))
        q = x / 0.080
        q = (q - np.floor(q) - 0.5) * 0.080
        lamp = 1.1 * np.exp(-_reach(q, y, 0, 0.612 + 0.140 * x * x, 0, 0.612 + 0.140 * x * x) / 0.012) * _past(s, 0.560) + 1 * np.exp(-_reach(s, y, 0.580, 0.790, 0.580, 0.790) / 0.022) + 0.5 * _past(np.maximum(np.abs(p) - 0.036, np.abs(y - 0.930) - 0.005), 0) + 0.5 * _past(np.maximum(np.abs(p) - 0.036, np.abs(y - 0.960) - 0.005), 0)
        return d, lamp
    if kind == 131:                                             # a pelican, on its own post
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(np.maximum(np.abs(p + 0.020) - 0.044, y - 0.420), np.maximum(np.abs(p + 0.020) - 0.058, np.abs(y - 0.425) - 0.016))
        d = np.minimum(d, np.maximum(np.abs(p - 0.400) - 0.034, y - 0.230))
        d = np.minimum(d, np.maximum(np.abs(p + 0.400) - 0.036, y - 0.300))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.020, 0.440, -0.010, 0.520), _reach(p, y, 0.030, 0.440, 0.020, 0.520)) - 0.012)
        q = np.minimum(_oval(p + 0.030, y - 0.620, 0.180, 0.115), _reach(p, y, -0.160, 0.620, -0.290, 0.560) - 0.030)
        d = np.minimum(d, q)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.100, 0.650, 0.170, 0.780) - 0.044, _reach(p, y, 0.170, 0.780, 0.090, 0.900) - 0.034))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.090, 0.900, 0.130, 0.985) - 0.034, _oval(p - 0.150, y - 0.995, 0.066, 0.052)))
        t = np.minimum(_reach(p, y, 0.180, 1.000, 0.500, 0.830) - 0.014, np.maximum(_oval(p - 0.310, y - 0.880, 0.150, 0.080), y + 0.530 * p - 1.092))
        d = np.minimum(d, np.minimum(t, _reach(p, y, 0.110, 1.030, 0.050, 1.060) - 0.012))
        lamp = 1.2 * _past(_reach(p, y, 0.158, 1.006, 0.158, 1.006), 0.010) + 0.6 * np.exp(-np.abs(y + 0.530 * p - 1.080) / 0.005) * _past(t, 0.004) * _past(0.200, p) + 0.55 * _past(0.45, np.sin(p * 60 + y * 34)) * _past(_oval(p + 0.080, y - 0.610, 0.130, 0.070), 0) + 0.30 * _past(t, -0.008) + 0.9 * np.exp(-_reach(p, y, 0.400, 0.270, 0.400, 0.270) / 0.026)
        return d, lamp
    if kind == 132:                                             # a wooden horse, left outside as a present
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(np.maximum(np.abs(p) - 0.380, np.abs(y - 0.160) - 0.030), np.abs(_reach(s, y, 0.270, 0.085, 0.270, 0.085)) - 0.085)
        d = np.minimum(d, np.maximum(np.abs(np.abs(p + 0.020) - 0.200) - 0.050, np.abs(y - 0.320) - 0.170))
        d = np.minimum(d, np.maximum(np.maximum(np.abs(p + 0.020) - 0.290, np.abs(y - 0.590) - 0.150), np.abs(p + 0.020) + np.abs(y - 0.590) - 0.390))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.180, 0.640, 0.300, 0.940) - 0.080, _reach(p, y, 0.320, 0.990, 0.480, 0.880) - 0.052))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.290, 1.020, 0.275, 1.110) - 0.020, _reach(p, y, 0.330, 1.030, 0.335, 1.115) - 0.018))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.290, 0.680, -0.390, 0.600), _reach(p, y, -0.390, 0.600, -0.410, 0.330)) - 0.030)
        d = np.minimum(d, _reach(p, y, 0.100, 0.780, 0.220, 1.040) - 0.022 - 0.016 * np.sin(y * 62))
        q = np.maximum(np.abs(p + 0.030) - 0.062, np.abs(y - 0.570) - 0.062)
        d = np.minimum(d, np.maximum(np.minimum(np.abs(np.abs(p + 0.030) - 0.034) - 0.005, np.maximum(np.abs(y / 0.056 - np.floor(y / 0.056) - 0.5) * 0.056 - 0.005, np.abs(p + 0.030) - 0.034)), np.abs(y - 0.350) - 0.160))
        v = y / 0.060
        v = np.abs(v - np.floor(v) - 0.5) * 0.060
        lamp = 1.1 * _past(q, 0) * _past(0.016, _reach(p, y, -0.052, 0.560, -0.052, 0.560)) * _past(0.016, _reach(p, y, -0.004, 0.560, -0.004, 0.560)) + 0.45 * _past(0.026, v) * _past(np.maximum(np.abs(p + 0.020) - 0.280, np.abs(y - 0.590) - 0.140), 0) * _past(0.010, q) + 1 * _past(_reach(p, y, 0.350, 0.990, 0.350, 0.990), 0.012) + 0.6 * np.exp(-np.abs(_reach(s, y, 0.270, 0.085, 0.270, 0.085) - 0.052) / 0.006)
        return d, lamp
    if kind == 133:                                             # an ant, with a leaf a good deal bigger than it is
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(_oval(p + 0.300, y - 0.300, 0.150, 0.105), _oval(p + 0.060, y - 0.300, 0.110, 0.052))
        d = np.minimum(d, np.minimum(_oval(p - 0.140, y - 0.330, 0.095, 0.078), _reach(p, y, -0.180, 0.290, -0.120, 0.300) - 0.022))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.130, 0.300, -0.250, 0.470), _reach(p, y, -0.250, 0.470, -0.330, 0)) - 0.013)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.060, 0.290, -0.110, 0.150), _reach(p, y, -0.110, 0.150, -0.140, 0)) - 0.013)
        d = np.minimum(d, np.minimum(_reach(p, y, 0, 0.290, 0.110, 0.180), _reach(p, y, 0.110, 0.180, 0.100, 0)) - 0.013)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.180, 0.390, 0.330, 0.460), _reach(p, y, 0.330, 0.460, 0.440, 0.360)) - 0.009)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.200, 0.300, 0.270, 0.330), _reach(p, y, 0.270, 0.330, 0.250, 0.400)) - 0.014)
        q = np.maximum(_reach(p, y, -0.180, 0.560, -0.180, 0.560) - 0.430, _reach(p, y, 0.060, 1.030, 0.060, 1.030) - 0.430)
        q = q + np.maximum(0.020 * np.sin(p * 60), 0)
        d = np.minimum(d, np.minimum(q, _reach(p, y, 0.220, 0.660, 0.255, 0.390) - 0.012))
        t = _reach(p, y, -0.380, 0.950, 0.240, 0.640)
        v = p * 0.450 + y * 0.900 - 0.690
        v = (v + 1.400 * np.abs(v) + p * 0.900 - y * 0.450) / 0.085
        v = np.abs(v - np.floor(v) - 0.5) * 0.085
        lamp = 0.9 * _past(t, 0.007) * _past(q, 0) + 0.5 * _past(v, 0.005) * _past(q, -0.014) + 0.5 * np.exp(-np.abs(q + 0.010) / 0.005) + 1.1 * _past(_reach(p, y, 0.165, 0.350, 0.165, 0.350), 0.013) + 0.45 * _past(0.60, np.sin(p * 70)) * _past(_oval(p + 0.300, y - 0.300, 0.150, 0.105), -0.012)
        return d, lamp
    if kind == 134:                                             # a panda, with lunch
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(x, y - 0.300, 0.240, 0.290), _oval(x, y - 0.720, 0.185, 0.155))
        d = np.minimum(q, _reach(s, y, 0.145, 0.860, 0.145, 0.860) - 0.056)
        t = np.minimum(_reach(s, y, 0.130, 0.120, 0.290, 0.110) - 0.074, _reach(s, y, 0.320, 0.150, 0.320, 0.150) - 0.070)
        t = np.minimum(t, np.minimum(_reach(p, y, 0.190, 0.460, 0.290, 0.380), _reach(p, y, 0.290, 0.380, 0.200, 0.560)) - 0.050)
        t = np.minimum(t, _reach(p, y, -0.190, 0.460, -0.060, 0.340) - 0.050)
        d = np.minimum(d, t)
        v = np.minimum(_reach(p, y, 0.120, 0.520, 0.360, 0.860) - 0.010, _reach(p, y, 0.300, 0.780, 0.430, 0.790) - 0.014)
        v = np.minimum(v, np.minimum(_reach(p, y, 0.350, 0.850, 0.330, 0.980), _reach(p, y, 0.360, 0.860, 0.480, 0.930)) - 0.013)
        d = np.minimum(d, v)
        v = np.minimum(_reach(p, y, -0.440, 0, -0.420, 1.200), _reach(p, y, 0.560, 0, 0.540, 1.120)) - 0.020
        v = np.minimum(v, np.minimum(_reach(p, y, -0.425, 0.900, -0.560, 1.010), _reach(p, y, -0.425, 0.700, -0.300, 0.790)) - 0.013)
        d = np.minimum(d, np.minimum(v, np.minimum(_reach(p, y, 0.548, 0.700, 0.660, 0.790), _reach(p, y, 0.544, 0.960, 0.430, 1.060)) - 0.013))
        a = y / 0.150
        a = np.abs(a - np.floor(a) - 0.5) * 0.150
        v = np.minimum(_oval(s - 0.075, y - 0.725, 0.046, 0.052), _oval(x, y - 0.660, 0.030, 0.020))
        lamp = 0.62 * _past(q, -0.014) * _past(0.008, t) * _past(0, v) * _past(0.020, np.abs(y - 0.520) - 0.050) + 1.2 * _past(_reach(s, y, 0.070, 0.735, 0.070, 0.735), 0.011) + 0.7 * _past(0.070, a) * _past(0.350, np.abs(p - 0.060)) * _past(d, 0)
        return d, lamp
    if kind == 135:                                             # a cable car, with the mountain a long way down
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        q = 1.080 + 0.140 * p
        d = np.maximum(np.abs(y - q) - 0.007, s - 0.660)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.120, 1.063, -0.120, 0.880) - 0.013, np.maximum(np.abs(p + 0.120) - 0.070, np.abs(y - 1.070) - 0.018)))
        t = np.maximum(np.maximum(np.abs(p + 0.120) - 0.210, np.abs(y - 0.720) - 0.150), np.abs(p + 0.120) + np.abs(y - 0.720) - 0.310)
        d = np.minimum(d, np.minimum(t, np.maximum(np.abs(p + 0.120) - 0.225, np.abs(y - 0.640) - 0.012)))
        v = np.minimum(0.460 - 1.100 * np.abs(p - 0.300), 0.280 - 0.800 * np.abs(p + 0.360))
        v = np.maximum(v, 0.110 + 0.030 * np.sin(p * 14))
        d = np.minimum(d, np.maximum(y - v, s - 0.660))
        d = np.minimum(d, np.maximum(y - 0.460 + 1.100 * np.abs(p - 0.300), s - 0.660))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.420, 0.300, 0.450, 1.143), _reach(p, y, 0.480, 0.240, 0.450, 1.143)) - 0.012)
        d = np.minimum(d, np.maximum(np.abs(p - 0.450) - 0.080, np.abs(y - 1.130) - 0.012))
        a = (p + 0.120) / 0.094
        a = np.abs(a - np.floor(a) - 0.5) * 0.094
        lamp = 1 * _past(np.maximum(a - 0.036, np.abs(y - 0.750) - 0.062), 0) * _past(np.abs(p + 0.120), 0.185) * _past(0.030, _reach(p, y, -0.165, 0.720, -0.165, 0.720)) * _past(0.030, _reach(p, y, 0.020, 0.716, 0.020, 0.716)) + 0.6 * _past(0.320 + 0.030 * np.sin(p * 70), y) * _past(y, 0.460 - 1.100 * np.abs(p - 0.300)) + 0.5 * np.exp(-np.abs(t + 0.008) / 0.004) + 0.8 * np.exp(-_reach(p, y, 0.450, 1.170, 0.450, 1.170) / 0.020)
        return d, lamp
    if kind == 136:                                             # a submarine, up for a look round
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(_oval(p, y - 0.140, 0.600, 0.130), np.maximum(np.maximum(np.abs(p - 0.040) - 0.130 + 0.080 * (y - 0.400), y - 0.440), 0.100 - y))
        d = np.minimum(d, np.minimum(_reach(p, y, 0, 0.420, 0, 0.860) - 0.014, _reach(p, y, 0, 0.860, 0.080, 0.870) - 0.018))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.070, 0.420, 0.070, 0.620) - 0.008, _reach(p, y, -0.060, 0.420, -0.060, 0.700) - 0.006))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.090, 0.340, -0.220, 0.340), _reach(p, y, 0.170, 0.340, 0.280, 0.340)) - 0.016)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.480, 0.160, -0.590, 0.330), _reach(p, y, -0.590, 0.330, -0.540, 0.160)) - 0.020)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.100, 0.470, 0.100, 0.570) - 0.020, _reach(p, y, 0.100, 0.615, 0.100, 0.615) - 0.026))
        q = p / 0.110
        q = (q - np.floor(q) - 0.5) * 0.110
        lamp = 1.1 * _past(_reach(q, y, 0, 0.180, 0, 0.180), 0.018) * _past(np.abs(p), 0.430) + 1.3 * np.exp(-_reach(p, y, 0.086, 0.870, 0.086, 0.870) / 0.020) + 0.5 * _past(np.abs(y - 0.110), 0.005) * _past(np.abs(p), 0.540) + 0.6 * _past(np.maximum(np.abs(p - 0.040) - 0.090, np.abs(y - 0.380) - 0.012), 0)
        return d, lamp
    if kind == 137:                                             # a sandcastle, with the tide on its way
        s = np.abs(x)
        q = np.abs(s - 0.300)
        d = np.minimum(np.maximum(s - 0.300, y - 0.330), np.maximum(q - 0.095 + 0.050 * y, y - 0.500))
        d = np.minimum(d, np.maximum(np.maximum(s - 0.130 + 0.050 * (y - 0.300), y - 0.740), -y))
        v = x / 0.066
        v = np.abs(v - np.floor(v) - 0.5) * 0.066
        d = np.minimum(d, np.minimum(np.maximum(np.maximum(q - 0.085, np.abs(y - 0.520) - 0.026), 0.016 - v), np.maximum(np.maximum(s - 0.122, np.abs(y - 0.760) - 0.028), 0.016 - v)))
        d = np.minimum(d, np.minimum(np.maximum(np.maximum(s - 0.200, np.abs(y - 0.350) - 0.026), 0.016 - v), _reach(x, y, 0, 0.740, 0, 1.060) - 0.009))
        d = np.minimum(d, np.maximum(np.maximum(x - 0.170, -x), np.abs(y - 0.990) - 0.062 * (1 - x / 0.170)))
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.520, 0, 0.590, 0.420) - 0.014, _reach(p, y, 0.560, 0.430, 0.630, 0.418) - 0.014))
        d = np.minimum(d, np.maximum(np.maximum(np.abs(p + 0.540) - 0.055 - 0.120 * y, y - 0.200), -y))
        d = np.minimum(d, np.abs(_oval(p + 0.540, y - 0.200, 0.084, 0.120)) - 0.007)
        t = np.minimum(np.maximum(s - 0.050, y - 0.140), _reach(x, y, 0, 0.140, 0, 0.140) - 0.050)
        lamp = 1 * _past(t, 0) + 0.9 * _past(np.maximum(np.abs(q) - 0.014, np.abs(y - 0.400) - 0.030), 0) + 0.9 * _past(np.maximum(s - 0.016, np.abs(y - 0.600) - 0.036), 0) + 0.45 * _past(0.75, np.sin(x * 90) * np.sin(y * 70)) * _past(d, -0.010) * _past(y, 0.700) + 0.5 * _past(0.35, np.sin(x * 60)) * _past(np.abs(y - 0.990), 0.040) * _past(np.maximum(-x, x - 0.110), 0)
        return d, lamp
    if kind == 138:                                             # somebody going off the high board
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(_reach(p, y, -0.420, 0, -0.420, 1.120) - 0.020, _reach(p, y, -0.300, 0, -0.300, 1.000) - 0.014)
        v = y / 0.080
        v = np.abs(v - np.floor(v) - 0.5) * 0.080
        d = np.minimum(d, np.maximum(np.maximum(0.030 - v - 0.024, np.abs(p + 0.360) - 0.060), y - 0.980))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.440, 1.000, -0.080, 1.010) - 0.014, np.minimum(_reach(p, y, -0.440, 0.620, -0.160, 0.625) - 0.012, _reach(p, y, -0.420, 1.110, -0.250, 1.110) - 0.008)))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.330, 0.840, -0.160, 1.000), _reach(p, y, -0.330, 0.480, -0.200, 0.620)) - 0.008)
        q = np.minimum(_reach(p, y, 0.130, 0.900, 0.230, 0.800) - 0.042, _reach(p, y, 0.230, 0.800, 0.300, 0.640) - 0.036)
        q = np.minimum(q, np.minimum(_reach(p, y, 0.130, 0.910, -0.010, 0.900) - 0.026, _reach(p, y, -0.010, 0.900, -0.120, 0.930) - 0.018))
        q = np.minimum(q, np.minimum(_reach(p, y, 0.330, 0.560, 0.330, 0.560) - 0.042, np.minimum(_reach(p, y, 0.300, 0.650, 0.390, 0.520), _reach(p, y, 0.390, 0.520, 0.410, 0.390)) - 0.018))
        d = np.minimum(d, q)
        d = np.minimum(d, np.maximum(np.maximum(np.abs(p - 0.340) - 0.260, y - 0.110), 0.090 + 0.014 * np.sin(p * 40) - y))
        d = np.minimum(d, np.minimum(np.maximum(np.abs(p - 0.080) - 0.014, y - 0.130), np.maximum(np.abs(p - 0.600) - 0.014, y - 0.130)))
        lamp = 0.9 * _past(np.abs(y - 0.080 - 0.012 * np.sin(p * 40)), 0.006) * _past(np.abs(p - 0.340), 0.250) + 0.5 * _past(np.abs(y - 0.045 - 0.012 * np.sin(p * 40 + 2)), 0.005) * _past(np.abs(p - 0.340), 0.250) + 1 * np.exp(-_reach(p, y, -0.420, 1.150, -0.420, 1.150) / 0.026) + 0.8 * _past(_reach(p, y, 0.200, 0.840, 0.250, 0.760), 0.018)
        return d, lamp
    if kind == 139:                                             # a sphinx, with a question
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(np.maximum(np.maximum(np.abs(p) - 0.580, y - 0.120), -y), np.maximum(_oval(p + 0.250, y - 0.260, 0.270, 0.200), 0.100 - y))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.140, 0.190, 0.500, 0.165) - 0.052, _reach(p, y, -0.420, 0.160, -0.200, 0.160) - 0.056))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.200, 0.360, 0.080, 0.460) - 0.110, _reach(p, y, 0.120, 0.240, 0.140, 0.560) - 0.120))
        q = np.abs(p - 0.160)
        t = np.maximum(np.maximum(q - 0.090 - 0.420 * (1.020 - y), y - 1.000), 0.500 - y)
        t = np.maximum(t, q - 0.210)
        d = np.minimum(d, np.minimum(t, _oval(p - 0.170, y - 0.960, 0.150, 0.100)))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.200, 1.030, 0.270, 1.100) - 0.014, np.maximum(np.abs(p - 0.180) - 0.024, np.abs(y - 0.610) - 0.120)))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.480, 0.240, -0.560, 0.360), _reach(p, y, -0.560, 0.360, -0.500, 0.480)) - 0.018)
        v = (y + 0.55 * q) / 0.050
        v = v - np.floor(v)
        a = np.minimum(_oval(q - 0.044, y - 0.880, 0.024, 0.012), np.maximum(q - 0.040, np.abs(y - 0.765) - 0.007))
        lamp = 0.5 * _past(v, 0.34) * _past(t, -0.006) * _past(0.100, np.maximum(q, np.abs(y - 0.830) * 0.8)) + 1.2 * _past(a, 0) + 0.5 * np.exp(-np.abs(np.maximum(q - 0.100, np.abs(y - 0.830) - 0.125)) / 0.005) * _past(t, 0) + 0.5 * _past(np.abs(y - 0.060), 0.005) * _past(np.abs(p), 0.560)
        return d, lamp
    if kind == 140:                                             # a crab with both claws up
        s = np.abs(x)
        d = _oval(x, y - 0.420, 0.330, 0.190)
        q = np.minimum(_reach(s, y, 0.270, 0.460, 0.440, 0.600) - 0.040, _reach(s, y, 0.440, 0.600, 0.400, 0.760) - 0.034)
        t = np.maximum(_oval(s - 0.400, y - 0.900, 0.130, 0.170), 0.034 - _reach(s, y, 0.400, 0.920, 0.350, 1.120))
        d = np.minimum(d, np.minimum(q, t))
        d = np.minimum(d, np.minimum(_reach(s, y, 0.260, 0.340, 0.470, 0.380), _reach(s, y, 0.470, 0.380, 0.560, 0)) - 0.022)
        d = np.minimum(d, np.minimum(_reach(s, y, 0.240, 0.300, 0.390, 0.280), _reach(s, y, 0.390, 0.280, 0.440, 0)) - 0.020)
        d = np.minimum(d, np.minimum(_reach(s, y, 0.180, 0.270, 0.270, 0.200), _reach(s, y, 0.270, 0.200, 0.300, 0)) - 0.018)
        d = np.minimum(d, np.minimum(_reach(s, y, 0.090, 0.590, 0.100, 0.700) - 0.014, _reach(s, y, 0.100, 0.725, 0.100, 0.725) - 0.034))
        lamp = 1.2 * _past(_reach(s, y, 0.104, 0.728, 0.104, 0.728), 0.016) + 0.6 * np.exp(-np.abs(_oval(x, y - 0.400, 0.260, 0.130)) / 0.006) * _past(0.360, y) + 0.7 * _past(np.abs(y - 0.360 - 1.600 * x * x), 0.007) * _past(s, 0.110) + 0.7 * _past(np.minimum(_reach(s, y, 0.170, 0.470, 0.170, 0.470), _reach(s, y, 0.060, 0.510, 0.060, 0.510)), 0.014) + 0.5 * np.exp(-np.abs(t + 0.016) / 0.005)
        return d, lamp
    if kind == 141:                                             # a cockerel, telling everybody
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(_reach(p, y, -0.060, 0, -0.060, 0.300) - 0.040, np.maximum(np.abs(p + 0.060) - 0.130, np.abs(y - 0.300) - 0.018))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.110, 0.310, -0.090, 0.460), _reach(p, y, 0, 0.310, 0, 0.460)) - 0.014)
        q = np.minimum(_oval(p + 0.040, y - 0.580, 0.220, 0.145), _reach(p, y, 0.090, 0.620, 0.190, 0.860) - 0.075)
        q = np.minimum(q, _reach(p, y, 0.215, 0.940, 0.215, 0.940) - 0.066)
        d = np.minimum(d, q)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.260, 0.960, 0.350, 1.040) - 0.012, _reach(p, y, 0.265, 0.930, 0.360, 0.930) - 0.010))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.150, 1.010, 0.150, 1.010) - 0.034, np.minimum(_reach(p, y, 0.200, 1.034, 0.200, 1.034) - 0.036, _reach(p, y, 0.244, 1.020, 0.244, 1.020) - 0.028)))
        d = np.minimum(d, _oval(p - 0.268, y - 0.860, 0.022, 0.044))
        t = np.minimum(np.abs(_reach(p, y, -0.220, 0.560, -0.220, 0.560) - 0.280), np.minimum(np.abs(_reach(p, y, -0.200, 0.580, -0.200, 0.580) - 0.200), np.abs(_reach(p, y, -0.240, 0.520, -0.240, 0.520) - 0.360))) - 0.024
        d = np.minimum(d, np.maximum(np.maximum(t, p + 0.170), 0.500 - y - 0.300 * (p + 0.170)))
        v = np.minimum(np.minimum(_reach(p, y, 0.430, 1.080, 0.520, 1.150), _reach(p, y, 0.450, 0.985, 0.570, 0.985)), _reach(p, y, 0.430, 0.890, 0.520, 0.830))
        d = np.minimum(d, v - 0.009)
        lamp = 1.2 * _past(_reach(p, y, 0.228, 0.950, 0.228, 0.950), 0.013) + 1 * _past(v, 0.006) + 0.6 * _past(np.abs(_oval(p + 0.060, y - 0.590, 0.130, 0.080)), 0.006) + 0.5 * _past(0.50, np.sin(p * 70 - y * 50)) * _past(_oval(p + 0.060, y - 0.590, 0.120, 0.070), 0) + 0.55 * _past(np.maximum(t + 0.018, p + 0.190), 0) * _past(0.520, y)
        return d, lamp
    if kind == 142:                                             # a hammock, and somebody in it
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        q = 0.300 + 0.620 * x * x
        d = np.maximum(np.maximum(q - y - 0.050, y - q - 0.010), s - 0.440)
        d = np.minimum(d, _reach(s, y, 0.440, 0.420, 0.545, 0.560) - 0.007)
        v = s - 0.560 - 0.060 * np.sin(y * 2.4)
        d = np.minimum(d, np.maximum(np.abs(v) - 0.030 + 0.010 * y, np.abs(y - 0.480) - 0.480))
        t = s - 0.600
        a = y - 0.980
        b = np.minimum(np.minimum(_reach(t, a, 0, 0, -0.170, 0.090), _reach(t, a, -0.170, 0.090, -0.300, -0.030)), np.minimum(_reach(t, a, 0, 0, -0.100, -0.060), _reach(t, a, -0.100, -0.060, -0.180, -0.200)))
        b = np.minimum(b, np.minimum(np.minimum(_reach(t, a, 0, 0, 0.060, 0.160), _reach(t, a, 0.060, 0.160, 0, 0.240)), _reach(t, a, 0, 0, 0.130, -0.080)))
        d = np.minimum(d, b - 0.024 - 0.010 * np.abs(np.sin(70 * (t + a))))
        q = np.minimum(np.maximum(_oval(p + 0.020, y - 0.360, 0.230, 0.085), 0.300 + 0.620 * x * x - y), _reach(p, y, -0.310, 0.440, -0.310, 0.440) - 0.052)
        d = np.minimum(d, np.minimum(q, np.minimum(_reach(p, y, 0.240, 0.360, 0.330, 0.500), _reach(p, y, 0.200, 0.360, 0.270, 0.500)) - 0.018))
        d = np.minimum(d, np.minimum(_oval(p + 0.310, y - 0.478, 0.095, 0.018), _oval(p + 0.310, y - 0.505, 0.048, 0.040)))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.060, 0.480, -0.030, 0.600) - 0.014, np.maximum(np.abs(p + 0.030) - 0.034 - 0.180 * (y - 0.640), np.abs(y - 0.640) - 0.036)))
        lamp = 0.9 * _past(np.maximum(np.abs(p + 0.030) - 0.026 - 0.180 * (y - 0.640), np.abs(y - 0.648) - 0.020), 0) + 0.8 * _past(0.20, np.sin(x * 66)) * _past(np.abs(y - 0.278 - 0.620 * x * x), 0.017) * _past(s, 0.430) + 0.6 * _past(np.abs(p + 0.310), 0.050) * _past(np.abs(y - 0.490), 0.006) + 0.8 * _past(_reach(s, y, 0.560, 0.930, 0.560, 0.930), 0.026)
        return d, lamp
    if kind == 143:                                             # a spider who has nearly finished
        s = np.abs(x)
        q = np.minimum(_reach(s, y, 0.560, 0, 0.540, 1.160), _reach(x, y, -0.560, 1.120, 0.560, 1.090)) - 0.022
        v = np.abs(y - 0.620)
        t = np.maximum(s, v) + 0.41 * np.minimum(s, v)
        b = np.minimum(np.minimum(s, v), np.abs(s - v) * 0.707)
        a = t / 0.086
        a = np.abs(a - np.floor(a) - 0.5) * 0.086
        d = np.minimum(q, np.maximum(np.minimum(b, a) - 0.0055, t - 0.500))
        d = np.minimum(d, np.minimum(np.minimum(_oval(x, y - 0.560, 0.070, 0.090), _reach(x, y, 0, 0.670, 0, 0.670) - 0.044), _reach(s, y, 0.014, 0.715, 0.014, 0.715) - 0.012))
        d = np.minimum(d, np.minimum(np.minimum(_reach(s, y, 0.030, 0.680, 0.130, 0.790), _reach(s, y, 0.130, 0.790, 0.120, 0.920)), np.minimum(_reach(s, y, 0.030, 0.670, 0.160, 0.720), _reach(s, y, 0.160, 0.720, 0.240, 0.800))) - 0.011)
        d = np.minimum(d, np.minimum(np.minimum(_reach(s, y, 0.030, 0.650, 0.150, 0.640), _reach(s, y, 0.150, 0.640, 0.230, 0.520)), np.minimum(_reach(s, y, 0.030, 0.640, 0.120, 0.560), _reach(s, y, 0.120, 0.560, 0.140, 0.390))) - 0.011)
        lamp = 0.8 * _past(np.maximum(np.minimum(b, a) - 0.003, t - 0.500), 0) * _past(0.55, np.sin(x * 47 + 3 * y) * np.sin(y * 53)) + 1.2 * _past(_reach(s, y, 0.016, 0.690, 0.016, 0.690), 0.009) + 0.8 * _past(np.maximum(np.abs(s) - 0.012 - 0.500 * np.abs(y - 0.560), np.abs(y - 0.560) - 0.040), 0)
        return d, lamp
    if kind == 144:                                             # a tortoise, still going
        p = np.where(b < 0.5, x, -x)
        q = np.maximum(_oval(p + 0.040, y - 0.300, 0.420, 0.430), 0.290 - y)
        d = np.minimum(q, np.maximum(np.abs(p + 0.040) - 0.440, np.abs(y - 0.270) - 0.034))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.360, 0.300, 0.500, 0.500) - 0.058, _oval(p - 0.560, y - 0.560, 0.110, 0.078)))
        d = np.minimum(d, np.maximum(np.maximum(np.abs(np.abs(p + 0.040) - 0.290) - 0.074, y - 0.280), -y))
        d = np.minimum(d, np.maximum(np.maximum(np.abs(np.abs(p + 0.040) - 0.310) - 0.100, y - 0.050), -y))
        d = np.minimum(d, _reach(p, y, -0.440, 0.270, -0.580, 0.200) - 0.020)
        t = p + 0.040
        v = np.minimum(np.abs(np.abs(t) - 0.120 - 0.180 * (0.560 - y)), np.maximum(np.abs(y - 0.560), np.abs(t) - 0.260))
        v = np.minimum(v, np.maximum(np.abs(np.abs(t) - 0.250 + 0.300 * (y - 0.400)), y - 0.560))
        lamp = 1 * _past(v, 0.009) * _past(q, -0.020) + 1.2 * _past(_reach(p, y, 0.590, 0.585, 0.590, 0.585), 0.014) + 0.7 * _past(np.abs(y - 0.540 + 0.300 * (p - 0.600)), 0.005) * _past(0.590, p) * _past(p, 0.660) + 0.6 * _past(np.abs(y - 0.268), 0.006) * _past(np.abs(t), 0.430)
        return d, lamp
    if kind == 145:                                             # a fiddler, on the roof
        p = np.where(b < 0.5, x, -x)
        d = np.maximum(np.maximum(np.abs(p) * 0.780 + y - 0.470, y - 0.440), -y)
        d = np.minimum(d, np.maximum(np.maximum(np.abs(p) - 0.360, y - 0.300), -y))
        d = np.minimum(d, np.maximum(np.abs(p - 0.260) - 0.050, np.abs(y - 0.360) - 0.130))
        d = np.minimum(d, np.maximum(np.abs(p - 0.260) - 0.066, np.abs(y - 0.490) - 0.016))
        q = np.minimum(_reach(p, y, -0.050, 0.440, -0.080, 0.640), _reach(p, y, 0.070, 0.420, 0.020, 0.650)) - 0.030
        q = np.minimum(q, np.maximum(np.abs(p + 0.030) - 0.076 - 0.130 * (0.860 - y), np.abs(y - 0.740) - 0.140))
        q = np.minimum(q, np.minimum(_reach(p, y, -0.020, 0.965, -0.020, 0.965) - 0.064, np.maximum(np.abs(p + 0.020) - 0.100, np.abs(y - 1.012) - 0.010)))
        q = np.minimum(q, np.maximum(np.abs(p + 0.020) - 0.058, np.abs(y - 1.045) - 0.036))
        q = np.minimum(q, np.minimum(_reach(p, y, 0.030, 0.860, 0.180, 0.780), _reach(p, y, 0.180, 0.780, 0.240, 0.920)) - 0.024)
        q = np.minimum(q, np.minimum(_reach(p, y, -0.090, 0.850, -0.210, 0.740), _reach(p, y, -0.210, 0.740, -0.080, 0.690)) - 0.024)
        t = np.minimum(_oval(p - 0.090, y - 0.900, 0.080, 0.040), _reach(p, y, 0.100, 0.905, 0.290, 0.950) - 0.012)
        q = np.minimum(q, np.minimum(t, _reach(p, y, -0.110, 0.680, 0.190, 1.060) - 0.007))
        d = np.minimum(d, q)
        v = y / 0.060
        v = v - np.floor(v)
        lamp = 1 * _past(np.maximum(np.abs(np.abs(p) - 0.170) - 0.044, np.abs(y - 0.160) - 0.056), 0) * _past(0.008, np.abs(np.abs(p) - 0.170)) * _past(0.006, np.abs(y - 0.160)) + 0.45 * _past(v, 0.14) * _past(np.abs(p) * 0.780 + y, 0.450) * _past(0.300, y) * _past(0.040, np.abs(p - 0.260)) * _past(q, 0.700) * _past(0.020, q) + 0.9 * _past(np.abs(t + 0.010), 0.004) + 0.7 * _past(np.maximum(np.abs(p) - 0.034, y - 0.130), 0)
        return d, lamp
    if kind == 146:                                             # a fox, sitting down to think
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(_oval(p + 0.080, y - 0.220, 0.215, 0.250), -y), _reach(p, y, -0.040, 0.360, 0.080, 0.600) - 0.105)
        q = np.minimum(q, np.maximum(np.maximum(np.abs(p - 0.130) - 0.046, y - 0.540), -y))
        q = np.minimum(q, np.maximum(np.abs(p - 0.170) - 0.080, np.abs(y - 0.024) - 0.024))
        t = np.minimum(_reach(p, y, 0.110, 0.780, 0.110, 0.780) - 0.118, _reach(p, y, 0.150, 0.770, 0.330, 0.700) - 0.048 + 0.120 * np.maximum(p - 0.180, 0))
        t = np.minimum(t, np.maximum(np.maximum(np.abs(p - 0.030 + 0.160 * (y - 0.860)) - 0.340 * (1.050 - y), y - 1.050), 0.830 - y))
        t = np.minimum(t, np.maximum(np.maximum(np.abs(p - 0.150) - 0.320 * (1.040 - y), y - 1.040), 0.830 - y))
        a = np.minimum(_reach(p, y, -0.200, 0.060, -0.440, 0.090) - 0.060, _reach(p, y, -0.440, 0.110, -0.500, 0.340) - 0.082 + 0.100 * np.maximum(y - 0.300, 0))
        a = np.minimum(a, _reach(p, y, -0.500, 0.340, -0.420, 0.520) - 0.070 + 0.300 * np.maximum(y - 0.340, 0))
        d = np.minimum(np.minimum(q, t), a)
        lamp = 1.2 * _past(_oval(p - 0.170, y - 0.800, 0.026, 0.013), 0) + 1 * _past(_reach(p, y, 0.334, 0.700, 0.334, 0.700), 0.020) + 0.8 * _past(np.abs(y - 0.735 - 0.300 * (p - 0.140)), 0.005) * _past(0.120, p) * _past(p, 0.300) + 0.8 * _past(a, -0.012) * _past(0.420 + 0.020 * np.sin(p * 90), y) + 0.6 * _past(0, 0.060 - np.abs(p - 0.120 - 0.300 * (y - 0.520))) * _past(np.abs(y - 0.520), 0.110) * _past(0.30, np.sin(y * 110 + 30 * p)) + 0.6 * _past(np.maximum(np.abs(p - 0.040 + 0.160 * (y - 0.860)) - 0.200 * (1.020 - y), 0.900 - y), 0)
        return d, lamp
    if kind == 147:                                             # a crow, on a signpost with four ways to go
        p = np.where(b < 0.5, x, -x)
        d = _reach(p, y, 0, 0, 0, 0.820) - 0.026
        d = np.minimum(d, np.maximum(np.maximum(np.abs(p - 0.210) - 0.230, np.abs(y - 0.690) - 0.052), (p - 0.440) + np.abs(y - 0.690)  - 0.010))
        d = np.minimum(d, np.maximum(np.maximum(np.abs(p + 0.190) - 0.220, np.abs(y - 0.550) - 0.050), -(p + 0.410) + np.abs(y - 0.550) - 0.010))
        d = np.minimum(d, np.maximum(np.maximum(np.abs(p - 0.150) - 0.180, np.abs(y - 0.415) - 0.046), (p - 0.330) + np.abs(y - 0.415) - 0.010))
        d = np.minimum(d, np.maximum(np.maximum(np.abs(p) - 0.090 + 0.300 * y, y - 0.110), -y))
        q = np.minimum(_oval(p + 0.010 + 0.500 * (y - 0.940), y - 0.940, 0.165, 0.112), _reach(p, y, 0.130, 1.075, 0.130, 1.075) - 0.080)
        q = np.minimum(q, np.maximum(_reach(p, y, 0.180, 1.080, 0.290, 1.040) - 0.036 + 0.260 * np.maximum(p - 0.190, 0), 0))
        q = np.minimum(q, _reach(p, y, -0.120, 0.900, -0.330, 0.790) - 0.044)
        q = np.minimum(q, np.minimum(_reach(p, y, 0.010, 0.880, 0.020, 0.820), _reach(p, y, 0.050, 0.880, 0.060, 0.750)) - 0.009)
        d = np.minimum(d, q)
        t = np.maximum(np.abs(p - 0.200) - 0.150, np.abs(y - 0.690) - 0.014)
        t = np.minimum(t, np.maximum(np.abs(p + 0.190) - 0.150, np.abs(y - 0.550) - 0.014))
        t = np.minimum(t, np.maximum(np.abs(p - 0.150) - 0.110, np.abs(y - 0.415) - 0.012))
        lamp = 1 * _past(t, 0) * _past(-0.20, np.sin(p * 96) + 0.6 * np.sin(p * 211)) + 1.3 * _past(_reach(p, y, 0.155, 1.092, 0.155, 1.092), 0.015) + 0.6 * _past(np.abs(_oval(p + 0.040 + 0.500 * (y - 0.940), y - 0.930, 0.100, 0.052)), 0.005)
        return d, lamp
    if kind == 148:                                             # a fire engine, with its ladder up
        p = np.where(b < 0.5, x, -x)
        d = np.maximum(np.abs(p) - 0.540, np.abs(y - 0.250) - 0.110)
        d = np.minimum(d, np.maximum(np.maximum(np.abs(p - 0.420) - 0.125, y - 0.520), 0.130 - y))
        d = np.minimum(d, np.maximum(np.abs(p - 0.560) - 0.030, np.abs(y - 0.165) - 0.026))
        q = np.minimum(_reach(p, y, -0.330, 0.110, -0.330, 0.110), _reach(p, y, 0.330, 0.110, 0.330, 0.110))
        d = np.minimum(np.maximum(d, 0.128 - q), q - 0.106)
        t = 0.500 * (p + 0.300) - 0.866 * (y - 0.400)
        a = 0.866 * (p + 0.300) + 0.500 * (y - 0.400)
        a = 0.500 * (y - 0.400) * 1.732 + 0.500 * (p + 0.300)
        t = 0.866 * (p + 0.300) - 0.500 * (y - 0.400)
        v = a / 0.062
        v = np.abs(v - np.floor(v) - 0.5) * 0.062
        d = np.minimum(d, np.maximum(np.maximum(np.minimum(np.abs(np.abs(t) - 0.042) - 0.010, np.maximum(v - 0.007, np.abs(t) - 0.042)), a - 0.780), -a))
        d = np.minimum(d, np.maximum(np.abs(p + 0.300) - 0.080, np.abs(y - 0.385) - 0.034))
        d = np.minimum(d, np.maximum(np.abs(p - 0.420) - 0.040, np.abs(y - 0.540) - 0.030))
        d = np.minimum(d, np.minimum(_reach(t, a, 0, 0.930, 0, 0.930) - 0.040, np.maximum(np.abs(t) - 0.044, np.abs(a - 0.830) - 0.070)))
        d = np.minimum(d, np.maximum(np.abs(t) - 0.075, np.abs(a - 0.770) - 0.016))
        lamp = 1.3 * np.exp(-_reach(p, y, 0.420, 0.590, 0.420, 0.590) / 0.030) + 1 * _past(np.maximum(np.abs(p - 0.440) - 0.070, np.abs(y - 0.430) - 0.050), 0) + 0.8 * _past(np.abs(q - 0.050), 0.008) + 0.8 * _past(np.abs(y - 0.250), 0.008) * _past(np.abs(p + 0.120), 0.400) + 0.8 * _past(np.maximum(np.abs(np.abs(p + 0.120) - 0.100) - 0.070, np.abs(y - 0.310) - 0.022), 0) + 1 * _past(_reach(p, y, 0.540, 0.230, 0.540, 0.230), 0.024)
        return d, lamp
    if kind == 149:                                             # a witch, going over
        p = np.where(b < 0.5, x, -x)
        d = np.minimum(_reach(p, y, -0.420, 0.640, 0.420, 0.760) - 0.012, 9)
        q = np.maximum(np.maximum(np.abs(y - 0.640 - 0.143 * (p + 0.420)) - 0.018 + 0.340 * (p + 0.400), p + 0.400), -0.640 - p)
        d = np.minimum(d, q)
        t = np.maximum(np.maximum(np.abs(p + 0.020 - 0.350 * (y - 0.800)) - 0.055 - 0.260 * (0.960 - y), y - 0.960), 0.690 - y)
        t = np.minimum(t, np.maximum(np.maximum(y - 0.900 - 0.400 * (p + 0.060), 0.710 - 0.120 * (p + 0.300) - y + 0.020 * np.sin(p * 40)), np.maximum(p + 0.040, -0.360 - p)))
        t = np.minimum(t, np.minimum(_reach(p, y, 0.040, 0.720, 0.140, 0.600), _reach(p, y, 0.140, 0.600, 0.090, 0.500)) - 0.026)
        t = np.minimum(t, np.minimum(_reach(p, y, 0.090, 0.500, 0.160, 0.485) - 0.020, _reach(p, y, 0.070, 0.900, 0.230, 0.745) - 0.024))
        a = np.minimum(_reach(p, y, 0.095, 1.010, 0.095, 1.010) - 0.058, _reach(p, y, 0.130, 1.010, 0.185, 0.985) - 0.014)
        a = np.minimum(a, _reach(p, y, -0.020, 1.035, 0.215, 1.070) - 0.013)
        a = np.minimum(a, np.maximum(np.maximum(np.abs(p - 0.080 + 0.420 * (y - 1.060)) - 0.420 * (1.240 - y), y - 1.240), 1.040 - y))
        d = np.minimum(d, np.minimum(t, a))
        v = np.minimum(_oval(p + 0.290, y - 0.735, 0.036, 0.062), _reach(p, y, -0.280, 0.822, -0.280, 0.822) - 0.034)
        v = np.minimum(v, np.minimum(np.maximum(np.abs(p + 0.302) - 0.010, np.abs(y - 0.860) - 0.022), np.maximum(np.abs(p + 0.262) - 0.010, np.abs(y - 0.862) - 0.022)))
        v = np.minimum(v, _reach(p, y, -0.315, 0.700, -0.390, 0.800) - 0.010)
        d = np.minimum(d, v)
        b = _reach(p, y, -0.060, 0.820, -0.060, 0.820)
        lamp = 1.2 * _past(_reach(p, y, 0.120, 1.022, 0.120, 1.022), 0.010) + 1.1 * _past(np.minimum(_reach(p, y, -0.270, 0.828, -0.270, 0.828), _reach(p, y, -0.294, 0.828, -0.294, 0.828)), 0.007) + 0.7 * _past(q, -0.004) * _past(0.30, np.sin((y - 0.143 * p) * 190)) + 1 * _past(np.abs(b - 0.470), 0.007) + 0.35 * _past(b, 0.462) * _past(0, d)
        return d, lamp
    if kind == 150:                                             # a swordfish, right out of the water
        p = np.where(b < 0.5, x, -x)
        t = 0.800 * (p - 0.020) + 0.600 * (y - 0.660)
        a = -0.600 * (p - 0.020) + 0.800 * (y - 0.660) + 0.300 * t * t
        q = _oval(t, a, 0.360, 0.112)
        d = np.minimum(q, _reach(t, a, 0.300, 0.020, 0.680, 0.060) - 0.030 + 0.050 * np.maximum(t - 0.300, 0))
        d = np.minimum(d, np.maximum(np.maximum(a - 0.250 + 0.700 * np.abs(t - 0.150), 0.040 - a), -0.040 - t))
        d = np.minimum(d, _reach(t, a, -0.200, 0, -0.400, -0.020) - 0.044)
        d = np.minimum(d, np.minimum(_reach(t, a, -0.390, -0.010, -0.540, 0.200), _reach(t, a, -0.390, -0.010, -0.560, -0.180)) - 0.034)
        d = np.minimum(d, _reach(t, a, 0.120, -0.080, 0.020, -0.230) - 0.020)
        b = y - 0.090 - 0.030 * np.sin(p * 21)
        d = np.minimum(d, np.maximum(np.maximum(b, -y), np.abs(p) - 0.560))
        v = np.minimum(np.minimum(_reach(p, y, -0.420, 0.120, -0.520, 0.330), _reach(p, y, -0.320, 0.120, -0.310, 0.260)), np.minimum(_reach(p, y, -0.240, 0.110, -0.140, 0.270), _reach(p, y, -0.470, 0.100, -0.640, 0.220)))
        d = np.minimum(d, v - 0.010)
        lamp = 1.2 * _past(_reach(t, a, 0.270, 0.026, 0.270, 0.026), 0.017) + 0.8 * _past(np.abs(a + 0.030), 0.006) * _past(np.abs(t), 0.280) + 0.6 * _past(0.50, np.sin(t * 70)) * _past(_oval(t, a - 0.030, 0.270, 0.050), 0) + 0.9 * _past(np.abs(b), 0.007) * _past(np.abs(p), 0.560) + 1 * _past(v, 0.007) + 0.8 * _past(np.minimum(_reach(p, y, -0.560, 0.390, -0.560, 0.390), np.minimum(_reach(p, y, -0.330, 0.330, -0.330, 0.330), _reach(p, y, -0.110, 0.320, -0.110, 0.320))), 0.012)
        return d, lamp
    if kind == 151:                                             # a tall pole of faces, one on another
        s = np.abs(x)
        d = np.maximum(s - 0.150, np.abs(y - 0.580) - 0.580)
        d = np.minimum(d, np.maximum(np.maximum(s - 0.520, y - 0.960 + 0.140 * s), 0.830 + 0.180 * s - y + 0.030 * np.abs(np.sin(s * 30))))
        d = np.minimum(d, np.maximum(np.maximum(np.abs(s - 0.110) - 0.042, y - 1.230 + 0.400 * np.abs(s - 0.120)), 1.120 - y))
        d = np.minimum(d, np.maximum(np.maximum(np.abs(x) - 0.050, np.abs(y - 1.000) - 0.040), 0))
        v = y / 0.385
        b = np.floor(v)
        v = (v - b - 0.5) * 0.385
        d = np.minimum(d, np.maximum(np.maximum(s - 0.190, np.abs(v - 0.150) - 0.020), y - 1.150))
        q = np.minimum(np.abs(_reach(s, v, 0.068, 0.048, 0.068, 0.048) - 0.038) - 0.009, _reach(s, v, 0.068, 0.048, 0.068, 0.048) - 0.014)
        t = np.maximum(_oval(x, v + 0.082, 0.112, 0.040), 0)
        a = np.maximum(np.maximum(s - 0.030 - 0.200 * (0.030 - v), v - 0.030), -0.030 - v)
        lamp = (1.1 * _past(q, 0) * _past(s, 0.150) + 0.9 * _past(t, 0) * _past(0.010, np.abs(v + 0.082)) * _past(0.20, np.abs(np.sin(x * 60))) + 0.7 * _past(a, 0) + 0.8 * _past(np.abs(v - 0.112 - 0.300 * s), 0.008) * _past(s, 0.130) + 0.7 * _past(np.abs(y - 0.900 + 0.150 * s), 0.007) * _past(np.abs(s - 0.340), 0.150)) * _past(y, 1.150)
        return d, lamp
    if kind == 152:                                             # a racing yacht, leaning on the wind
        p = np.where(b < 0.5, x, -x)
        t = p + 0.200 * (y - 0.150)
        d = np.maximum(np.maximum(y - 0.190 - 0.060 * np.abs(t), 0.050 - y), np.abs(t) - 0.440 - 0.500 * (y - 0.160))
        d = np.minimum(d, _reach(t, y, 0.020, 0.150, 0.020, 1.180) - 0.010)
        q = np.maximum(np.maximum(t - 0.000, 0.260 - y), y - 1.150)
        q = np.maximum(q, -0.380 * np.sqrt(np.maximum(1 - (y - 0.240) / 0.930, 0)) - t)
        a = np.maximum(np.maximum(0.045 - t, 0.240 - y), t - 0.045 - 0.400 * (1.060 - y) * (0.700 + 0.700 * (y - 0.240)))
        d = np.minimum(d, np.minimum(np.abs(q) - 0.007, np.abs(a) - 0.007))
        d = np.minimum(d, _reach(t, y, 0.020, 0.250, -0.380, 0.250) - 0.011)
        v = np.minimum(np.minimum(_reach(t, y, -0.300, 0.290, -0.300, 0.290) - 0.028, _reach(t, y, -0.210, 0.285, -0.210, 0.285) - 0.028), _reach(t, y, -0.120, 0.285, -0.120, 0.285) - 0.028)
        v = np.minimum(v, np.maximum(np.abs(t + 0.210) - 0.140, np.abs(y - 0.230) - 0.036))
        d = np.minimum(d, v)
        b = y / 0.170
        b = np.abs(b - np.floor(b) - 0.5) * 0.170
        lamp = 0.7 * _past(b, 0.004) * _past(q, -0.010) + 0.35 * _past(q, -0.008) * _past(0, np.sin(y * 9)) + 0.6 * _past(np.abs(y - 0.300 - 1.300 * t), 0.006) * _past(a, -0.008) + 0.9 * _past(np.abs(y - 0.140 - 0.040 * np.abs(t)), 0.007) * _past(np.abs(t), 0.420) + 1.2 * _past(_reach(t, y, 0.020, 1.190, 0.020, 1.190), 0.018) + 0.8 * _past(_reach(t, y, -0.180, 0.800, -0.180, 0.800), 0.050) * _past(0.026, _reach(t, y, -0.180, 0.800, -0.180, 0.800))
        return d, lamp
    if kind == 153:                                             # a snake, and somebody playing to it
        p = np.where(b < 0.5, x, -x)
        q = np.maximum(np.maximum(np.abs(p - 0.240) - 0.150 - 0.200 * y * (1 - 2.4 * y), y - 0.330), -y)
        d = np.minimum(q, np.maximum(np.abs(p - 0.240) - 0.150, np.abs(y - 0.335) - 0.016))
        t = 0.240 + 0.085 * np.sin((y - 0.330) * 13)
        a = np.maximum(np.maximum(np.abs(p - t) - 0.038, y - 0.960), 0.320 - y)
        v = np.minimum(_oval(p - 0.215, y - 0.900, 0.105, 0.130), _oval(p - 0.160, y - 1.030, 0.085, 0.048))
        v = np.minimum(v, np.minimum(_reach(p, y, 0.080, 1.020, 0.030, 1.035), _reach(p, y, 0.080, 1.020, 0.030, 0.995)) - 0.006)
        d = np.minimum(d, np.minimum(a, v))
        b = np.minimum(np.maximum(np.maximum(np.abs(p + 0.330) - 0.120 - 0.050 * np.sin(y * 8), y - 0.430), 0.080 - y), _oval(p + 0.310, y - 0.060, 0.260, 0.066))
        b = np.minimum(b, np.minimum(_reach(p, y, -0.300, 0.530, -0.300, 0.530) - 0.072, np.maximum(_oval(p + 0.310, y - 0.600, 0.100, 0.066), 0)))
        b = np.minimum(b, np.minimum(_reach(p, y, -0.290, 0.390, -0.150, 0.310), _reach(p, y, -0.150, 0.310, -0.080, 0.440)) - 0.024)
        b = np.minimum(b, np.minimum(_reach(p, y, -0.230, 0.505, -0.010, 0.420) - 0.012, np.maximum(_reach(p, y, 0.015, 0.410, 0.015, 0.410) - 0.034, 0)))
        b = np.minimum(b, _reach(p, y, -0.120, 0.460, -0.090, 0.490) - 0.024)
        d = np.minimum(d, b)
        lamp = 0.8 * _past(0.35, np.sin(p * 60) * np.sin(y * 60)) * _past(q, -0.012) + 0.8 * _past(0.40, np.sin(y * 80)) * _past(a, -0.014) * _past(y, 0.780) + 1.2 * _past(_reach(p, y, 0.136, 1.042, 0.136, 1.042), 0.013) + 0.8 * _past(np.abs(_oval(p - 0.215, y - 0.900, 0.060, 0.080)), 0.006) + 1.1 * _past(_reach(p, y, -0.290, 0.610, -0.290, 0.610), 0.018) + 0.6 * _past(np.minimum(np.abs(y - 0.590 - 0.300 * (p + 0.310)), np.abs(y - 0.590 + 0.400 * (p + 0.310))), 0.005) * _past(_oval(p + 0.310, y - 0.600, 0.096, 0.062), 0)
        return d, lamp
    if kind == 154:                                             # a rhinoceros, looking for somebody to disagree with
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.100, y - 0.390, 0.420, 0.225), _oval(p - 0.200, y - 0.480, 0.190, 0.170))
        q = np.minimum(q, _reach(p, y, 0.280, 0.440, 0.470, 0.320) - 0.115)
        q = np.minimum(q, _reach(p, y, 0.470, 0.300, 0.600, 0.250) - 0.078)
        d = np.minimum(q, np.maximum(np.maximum(np.minimum(np.abs(p + 0.380), np.abs(p - 0.180)) - 0.072, y - 0.360), -y))
        d = np.minimum(d, np.maximum(np.maximum(np.minimum(np.abs(p + 0.230), np.abs(p - 0.060)) - 0.060, y - 0.360), -y))
        d = np.minimum(d, _reach(p, y, 0.625, 0.290, 0.720, 0.560) - 0.050 + 0.165 * np.maximum(y - 0.290, 0))
        d = np.minimum(d, _reach(p, y, 0.500, 0.380, 0.530, 0.500) - 0.034 + 0.180 * np.maximum(y - 0.380, 0))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.330, 0.520, 0.330, 0.630), _reach(p, y, 0.250, 0.540, 0.220, 0.630)) - 0.030)
        d = np.minimum(d, _reach(p, y, -0.500, 0.440, -0.580, 0.270) - 0.014)
        v = np.minimum(np.abs(p - 0.080 + 0.200 * (y - 0.400)), np.abs(p + 0.260 - 0.160 * (y - 0.400)))
        v = np.minimum(v, np.maximum(np.abs(y - 0.300 + 0.150 * p), np.abs(p + 0.090) - 0.170))
        lamp = 0.9 * _past(v, 0.007) * _past(q, -0.020) + 1.3 * _past(_reach(p, y, 0.455, 0.370, 0.455, 0.370), 0.015) + 0.6 * _past(np.abs(y - 0.235 - 0.100 * (p - 0.560)), 0.005) * _past(0.520, p) * _past(p, 0.640) + 0.8 * _past(np.maximum(d, 0.330 - y), -0.008) * _past(0.600, p)
        return d, lamp
    if kind == 155:                                             # a lion, on the only high place for miles
        p = np.where(b < 0.5, x, -x)
        d = np.maximum(np.maximum(np.maximum(np.abs(p + 0.020) - 0.560 + 0.500 * y, y - 0.330 - 0.120 * p), p - 0.620 + 0.300 * (0.400 - y)), -y)
        q = np.minimum(_reach(p, y, -0.250, 0.610, 0.080, 0.660) - 0.092, _reach(p, y, 0.080, 0.660, 0.150, 0.720) - 0.100)
        q = np.minimum(q, np.minimum(_reach(p, y, -0.310, 0.590, -0.340, 0.330), _reach(p, y, -0.210, 0.590, -0.170, 0.330)) - 0.038)
        q = np.minimum(q, np.minimum(_reach(p, y, 0.070, 0.600, 0.090, 0.350), _reach(p, y, 0.150, 0.620, 0.210, 0.360)) - 0.036)
        q = np.minimum(q, np.minimum(_reach(p, y, -0.330, 0.640, -0.500, 0.560), _reach(p, y, -0.500, 0.560, -0.560, 0.720)) - 0.014)
        q = np.minimum(q, _oval(p + 0.560, y - 0.750, 0.034, 0.050))
        a = np.arctan2(y - 0.850, p - 0.160)
        v = _reach(p, y, 0.160, 0.850, 0.160, 0.850)
        a = v - 0.180 - 0.022 * np.sin(a * 13)
        t = np.minimum(_reach(p, y, 0.220, 0.870, 0.220, 0.870) - 0.095, _reach(p, y, 0.260, 0.835, 0.320, 0.825) - 0.066)
        d = np.minimum(d, np.minimum(np.minimum(q, a), t))
        lamp = 0.8 * _past(np.abs(np.sin(np.arctan2(y - 0.850, p - 0.160) * 13)), 0.16) * _past(a, -0.010) * _past(0.012, t) + 1.3 * _past(_reach(p, y, 0.265, 0.890, 0.265, 0.890), 0.013) + 1 * _past(_oval(p - 0.372, y - 0.850, 0.020, 0.015), 0) + 0.6 * _past(np.abs(y - 0.822), 0.005) * _past(0.280, p) * _past(p, 0.380) + 0.6 * _past(np.abs(np.sin(26 * y + 7 * p + 1.5 * np.sin(9 * p))), 0.10) * _past(y, 0.300 + 0.120 * p) * _past(d, -0.020)
        return d, lamp
    if kind == 156:                                             # a stegosaurus, who has never had a quick thought
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.020, y - 0.360, 0.370, 0.190), _reach(p, y, -0.280, 0.330, -0.560, 0.200) - 0.100 + 0.260 * np.maximum(-p - 0.280, 0))
        q = np.minimum(q, _reach(p, y, -0.560, 0.200, -0.720, 0.200) - 0.026)
        q = np.minimum(q, _reach(p, y, 0.280, 0.320, 0.480, 0.210) - 0.085 + 0.160 * np.maximum(p - 0.280, 0))
        q = np.minimum(q, _reach(p, y, 0.480, 0.215, 0.600, 0.195) - 0.052)
        d = np.minimum(q, np.maximum(np.maximum(np.minimum(np.abs(p + 0.170), np.abs(p + 0.030)) - 0.060, y - 0.330), -y))
        d = np.minimum(d, np.maximum(np.maximum(np.minimum(np.abs(p - 0.180), np.abs(p - 0.280)) - 0.045, y - 0.300), -y))
        v = (p + 0.560) / 0.180
        a = (v - np.floor(v) - 0.5) * 0.180
        v = np.floor(v) * 0.180 - 0.470
        t = 0.590 - 1.500 * (v + 0.020) * (v + 0.020)
        b = 0.260 - 0.700 * (v + 0.020) * (v + 0.020)
        b = np.maximum(np.abs(a) + 0.380 * np.abs(y - t) - 0.360 * b - 0.012, np.maximum(p - 0.480, -0.560 - p))
        d = np.minimum(d, b)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.600, 0.200, -0.660, 0.360), _reach(p, y, -0.680, 0.200, -0.750, 0.340)) - 0.014)
        lamp = 0.9 * _past(np.abs(b + 0.026), 0.005) * _past(0.010, q) + 0.7 * _past(np.abs(a), 0.004) * _past(b, -0.026) * _past(0.010, q) + 1.3 * _past(_reach(p, y, 0.560, 0.222, 0.560, 0.222), 0.012) + 0.7 * _past(np.abs(y - 0.180), 0.004) * _past(0.560, p) * _past(p, 0.650) + 0.7 * _past(_reach(a, y, 0, 0.350 - 0.300 * v * v, 0, 0.350 - 0.300 * v * v), 0.022) * _past(q, -0.020)
        return d, lamp
    if kind == 157:                                             # a crocodile, open
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.180, y - 0.150, 0.360, 0.120), _reach(p, y, -0.440, 0.140, -0.780, 0.060) - 0.090 + 0.200 * np.maximum(-p - 0.440, 0))
        q = np.minimum(q, _reach(p, y, 0.120, 0.170, 0.260, 0.190) - 0.100)
        q = np.minimum(q, _reach(p, y, 0.260, 0.130, 0.720, 0.090) - 0.052 + 0.040 * np.maximum(p - 0.260, 0))
        t = _reach(p, y, 0.240, 0.250, 0.600, 0.580) - 0.062 + 0.045 * np.maximum(p - 0.240, 0)
        q = np.minimum(q, np.minimum(t, _reach(p, y, 0.600, 0.610, 0.600, 0.610) - 0.052))
        q = np.minimum(q, _reach(p, y, 0.240, 0.320, 0.240, 0.320) - 0.066)
        v = p / 0.076
        a = (v - np.floor(v) - 0.5) * 0.076
        b = np.maximum(np.abs(a) - 0.030 + 0.600 * (y - 0.130), np.maximum(np.abs(p - 0.500) - 0.190, 0.120 - y))
        v = (0.737 * (p - 0.240) + 0.676 * (y - 0.250)) / 0.076
        s = 0.737 * (y - 0.250) - 0.676 * (p - 0.240)
        v = np.maximum(np.abs((v - np.floor(v) - 0.5) * 0.076) - 0.030 - 0.600 * (s + 0.050), np.maximum(np.abs(v * 0.076 - 0.280) - 0.190, s + 0.040))
        b = np.minimum(b, v)
        v = p / 0.090
        v = np.abs(v - np.floor(v) - 0.5) * 0.090
        v = np.maximum(v + 0.700 * (y - 0.330 + 0.450 * np.abs(p + 0.180)), np.maximum(np.abs(p + 0.260) - 0.300, 0.130 - y))
        d = np.minimum(np.minimum(q, b), np.minimum(v, np.maximum(np.maximum(np.minimum(np.abs(p + 0.400), np.abs(p - 0.050)) - 0.050, y - 0.120), -y)))
        lamp = 1 * _past(b, -0.004) * _past(0, q) + 1.4 * _past(_reach(p, y, 0.245, 0.335, 0.245, 0.335), 0.024) + 0.6 * _past(np.abs(np.sin(p * 40)), 0.20) * _past(np.abs(np.sin(y * 40)), 0.30) * _past(_oval(p + 0.180, y - 0.150, 0.330, 0.090), 0)
        return d, lamp
    if kind == 158:                                             # an ostrich, running
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.080, y - 0.560, 0.250, 0.150), _oval(p + 0.300, y - 0.620, 0.150, 0.105))
        t = np.minimum(_reach(p, y, 0.120, 0.600, 0.230, 0.740), _reach(p, y, 0.230, 0.740, 0.200, 0.980)) - 0.030
        t = np.minimum(t, np.minimum(_reach(p, y, 0.215, 1.010, 0.215, 1.010) - 0.052, _reach(p, y, 0.240, 1.010, 0.340, 0.990) - 0.022))
        a = np.minimum(_reach(p, y, -0.020, 0.460, 0.200, 0.360), _reach(p, y, 0.200, 0.360, 0.330, 0.140)) - 0.028
        a = np.minimum(a, _reach(p, y, 0.330, 0.140, 0.420, 0.160) - 0.020)
        a = np.minimum(a, np.minimum(_reach(p, y, -0.120, 0.460, -0.140, 0.260), _reach(p, y, -0.140, 0.260, -0.360, 0.100)) - 0.028)
        a = np.minimum(a, _reach(p, y, -0.360, 0.100, -0.400, 0.010) - 0.020)
        d = np.minimum(np.minimum(q, t), a)
        v = np.abs(np.sin(34 * p + 18 * y))
        lamp = 0.8 * _past(v, 0.14) * _past(q, -0.020) * _past(p, 0.060) + 1.4 * _past(_reach(p, y, 0.235, 1.022, 0.235, 1.022), 0.014) + 0.8 * _past(np.abs(p - 0.215 + 0.080 * (y - 0.860)), 0.030) * _past(np.abs(np.sin(y * 90)), 0.30) * _past(np.abs(y - 0.840), 0.080)
        return d, lamp
    if kind == 159:                                             # a polar bear, on what is left
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_reach(p, y, -0.260, 0.480, 0.120, 0.450) - 0.150, _reach(p, y, 0.120, 0.470, 0.340, 0.420) - 0.100)
        q = np.minimum(q, np.minimum(_reach(p, y, 0.340, 0.420, 0.420, 0.400) - 0.085, _reach(p, y, 0.420, 0.390, 0.530, 0.360) - 0.045))
        q = np.minimum(q, _reach(p, y, 0.330, 0.510, 0.330, 0.510) - 0.034)
        q = np.minimum(q, np.minimum(_reach(p, y, -0.330, 0.420, -0.340, 0.200), _reach(p, y, -0.200, 0.420, -0.170, 0.200)) - 0.062)
        q = np.minimum(q, np.minimum(_reach(p, y, 0.030, 0.400, 0.020, 0.200), _reach(p, y, 0.150, 0.420, 0.200, 0.200)) - 0.056)
        d = np.maximum(q, 0.150 - y)
        t = np.maximum(np.maximum(np.abs(p) - 0.600 + 0.450 * np.abs(y - 0.100), y - 0.160), -y)
        d = np.minimum(d, t)
        lamp = 1.3 * _past(_reach(p, y, 0.430, 0.420, 0.430, 0.420), 0.013) + 1.2 * _past(_reach(p, y, 0.565, 0.372, 0.565, 0.372), 0.022) + 0.8 * _past(np.abs(y - 0.100 - 0.012 * np.sin(p * 22)), 0.006) * _past(np.abs(p), 0.540) + 0.5 * _past(np.abs(p + 0.120 + 0.300 * np.sin(np.floor(y * 30))), 0.050) * _past(np.abs(y - 0.050), 0.004)
        return d, lamp
    if kind == 160:                                             # a piper, on a hill, in the wind
        p = np.where(b < 0.5, x, -x)
        d = np.maximum(y - 0.200 * np.cos(1.900 * p) , -y)
        q = np.minimum(_reach(p, y, -0.060, 0.180, -0.050, 0.420), _reach(p, y, 0.080, 0.180, 0.050, 0.420)) - 0.030
        q = np.minimum(q, np.maximum(np.abs(p) - 0.070 - 0.260 * (0.620 - y), np.abs(y - 0.520) - 0.110))
        q = np.minimum(q, np.maximum(np.abs(p) - 0.085, np.abs(y - 0.700) - 0.110))
        q = np.minimum(q, np.minimum(_reach(p, y, 0.020, 0.900, 0.020, 0.900) - 0.066, np.maximum(np.abs(p - 0.010) - 0.085, np.abs(y - 0.950) - 0.024)))
        t = _oval(p - 0.170, y - 0.700, 0.150, 0.092)
        t = np.minimum(t, _reach(p, y, 0.060, 0.870, 0.150, 0.770) - 0.012)
        t = np.minimum(t, np.minimum(_reach(p, y, 0.220, 0.640, 0.300, 0.430), _reach(p, y, -0.060, 0.770, 0.200, 0.600)) - 0.016)
        b = np.minimum(_reach(p, y, 0.130, 0.760, -0.120, 1.180), np.minimum(_reach(p, y, 0.120, 0.760, -0.210, 1.060), _reach(p, y, 0.150, 0.760, -0.010, 1.140))) - 0.012
        b = np.minimum(b, np.minimum(_reach(p, y, -0.080, 1.110, -0.120, 1.180), np.minimum(_reach(p, y, -0.150, 0.998, -0.210, 1.060), _reach(p, y, 0.018, 1.070, -0.010, 1.140))) - 0.024)
        a = np.maximum(np.abs(y - 0.640 - 0.040 * np.sin(16 * p)) - 0.030, np.abs(p + 0.190) - 0.130)
        d = np.minimum(np.minimum(np.minimum(d, q), np.minimum(t, b)), a)
        v = np.maximum(np.abs(p) - 0.070 - 0.260 * (0.620 - y), np.abs(y - 0.520) - 0.100)
        lamp = 0.9 * _past(v, 0) * np.maximum(_past(np.abs(np.sin(p * 60)), 0.18), _past(np.abs(np.sin(y * 60)), 0.18)) + 0.8 * _past(np.abs(_oval(p - 0.170, y - 0.700, 0.120, 0.066)), 0.006) + 1 * _past(np.minimum(_reach(p, y, -0.125, 1.190, -0.125, 1.190), np.minimum(_reach(p, y, -0.216, 1.066, -0.216, 1.066), _reach(p, y, -0.013, 1.150, -0.013, 1.150))), 0.018) + 0.8 * _past(np.abs(y - 0.940), 0.008) * _past(np.abs(p - 0.010), 0.080)
        return d, lamp
    if kind == 161:                                             # a tractor, with the plough down
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_reach(p, y, -0.180, 0.240, -0.180, 0.240) - 0.240, _reach(p, y, 0.340, 0.130, 0.340, 0.130) - 0.130)
        d = np.maximum(np.abs(p - 0.180) - 0.260, np.abs(y - 0.370) - 0.090)
        d = np.minimum(d, np.maximum(np.abs(p + 0.160) - 0.200, np.abs(y - 0.480) - 0.060))
        t = np.maximum(np.maximum(np.abs(p + 0.160 + 0.040 * (y - 0.600)) - 0.180, y - 0.860), 0.460 - y)
        v = np.maximum(np.abs(p + 0.160) - 0.140, np.abs(y - 0.680) - 0.120)
        d = np.minimum(d, np.minimum(np.maximum(t, -v), np.maximum(np.abs(p + 0.160) - 0.215, np.abs(y - 0.860) - 0.024)))
        d = np.minimum(d, _reach(p, y, 0.300, 0.440, 0.300, 0.720) - 0.020)
        d = np.minimum(np.maximum(d, 0.024 - q), q)
        b = np.minimum(_reach(p, y, -0.140, 0.720, -0.140, 0.720) - 0.052, _reach(p, y, -0.150, 0.520, -0.140, 0.640) - 0.046)
        b = np.minimum(b, _reach(p, y, -0.110, 0.620, 0.000, 0.600) - 0.014)
        a = np.minimum(_reach(p, y, -0.380, 0.300, -0.720, 0.220) - 0.018, np.minimum(_reach(p, y, -0.520, 0.270, -0.600, 0.020), _reach(p, y, -0.660, 0.240, -0.740, 0.020)) - 0.024)
        d = np.minimum(d, np.minimum(a, b))
        v = np.arctan2(y - 0.240, p + 0.180)
        lamp = 0.9 * _past(np.abs(_reach(p, y, -0.180, 0.240, -0.180, 0.240) - 0.130), 0.007) + 0.9 * _past(np.abs(_reach(p, y, 0.340, 0.130, 0.340, 0.130) - 0.068), 0.006) + 0.8 * _past(np.abs(np.sin(v * 8)), 0.30) * _past(np.abs(_reach(p, y, -0.180, 0.240, -0.180, 0.240) - 0.210), 0.022) + 1.4 * _past(_reach(p, y, 0.425, 0.390, 0.425, 0.390), 0.024) + 0.8 * _past(np.abs(p - 0.210), 0.110) * _past(np.abs(np.sin(p * 90)), 0.30) * _past(np.abs(y - 0.370), 0.050)
        return d, lamp
    if kind == 162:                                             # a seal, with everybody's ball
        p = np.where(b < 0.5, x, -x)
        d = np.maximum(np.maximum(np.abs(p) - 0.300 + 0.300 * y, y - 0.230), -y)
        d = np.minimum(d, np.maximum(np.abs(p) - 0.270, np.abs(y - 0.230) - 0.022))
        q = np.minimum(_reach(p, y, -0.200, 0.330, 0.060, 0.360) - 0.090, _reach(p, y, 0.060, 0.370, 0.140, 0.580) - 0.098 + 0.080 * np.maximum(y - 0.370, 0))
        q = np.minimum(q, np.minimum(_reach(p, y, 0.140, 0.580, 0.130, 0.720) - 0.078, _reach(p, y, 0.130, 0.730, 0.200, 0.840) - 0.046))
        q = np.minimum(q, np.minimum(_reach(p, y, -0.220, 0.330, -0.360, 0.420) - 0.040, np.minimum(_reach(p, y, -0.360, 0.420, -0.480, 0.400), _reach(p, y, -0.360, 0.420, -0.420, 0.540)) - 0.030))
        q = np.minimum(q, _reach(p, y, 0.110, 0.400, 0.300, 0.280) - 0.034)
        t = _reach(p, y, 0.240, 1.000, 0.240, 1.000) - 0.122
        d = np.minimum(d, np.minimum(q, t))
        v = np.abs(p - 0.240) - 0.090 * np.sqrt(np.maximum(1 - (y - 1.000) * (y - 1.000) / 0.0149, 0))
        lamp = 1 * _past(t, -0.008) * np.maximum(_past(np.abs(v), 0.005), np.maximum(_past(np.abs(p - 0.240), 0.005), _past(np.abs(t + 0.008), 0.005))) + 1.3 * _past(_reach(p, y, 0.155, 0.765, 0.155, 0.765), 0.014) + 0.9 * _past(np.abs(np.abs(p) - 0.300 + 0.300 * y + 0.040), 0.006) * _past(y, 0.200) + 0.9 * _past(np.abs(p) + np.abs(y - 0.110), 0.070) + 0.7 * _past(np.minimum(np.abs(y - 0.790 - 0.300 * (p - 0.200)), np.abs(y - 0.800 + 0.100 * (p - 0.200))), 0.003) * _past(0.200, p) * _past(p, 0.330)
        return d, lamp
    if kind == 163:                                             # a rocking horse, going nowhere at a good speed
        p = np.where(b < 0.5, x, -x)
        t = _reach(p, y, 0, 0.900, 0, 0.900)
        d = np.maximum(np.maximum(np.abs(t - 0.860) - 0.026, np.abs(p) - 0.560), y - 0.500)
        q = np.minimum(_reach(p, y, -0.190, 0.530, 0.170, 0.530) - 0.112, _reach(p, y, 0.190, 0.560, 0.300, 0.800) - 0.082 + 0.040 * np.maximum(y - 0.600, 0))
        q = np.minimum(q, _reach(p, y, 0.290, 0.850, 0.430, 0.740) - 0.056)
        q = np.minimum(q, np.maximum(np.maximum(np.abs(p - 0.270) - 0.024, y - 0.980 + 0.500 * np.abs(p - 0.270)), 0.860 - y))
        q = np.minimum(q, np.minimum(_reach(p, y, -0.240, 0.480, -0.300, 0.300), _reach(p, y, -0.300, 0.300, -0.420, 0.150)) - 0.036)
        q = np.minimum(q, np.minimum(_reach(p, y, 0.220, 0.480, 0.340, 0.340), _reach(p, y, 0.340, 0.340, 0.420, 0.150)) - 0.036)
        q = np.minimum(q, np.minimum(_reach(p, y, -0.290, 0.600, -0.410, 0.560), _reach(p, y, -0.410, 0.560, -0.460, 0.360)) - 0.038)
        a = _reach(p, y, 0.140, 0.640, 0.215, 0.890) - 0.040 - 0.016 * np.sin(60 * y)
        b = np.maximum(np.abs(p + 0.030) - 0.130, np.abs(y - 0.640 - 1.600 * (p + 0.030) * (p + 0.030)) - 0.026)
        d = np.minimum(d, np.minimum(np.minimum(q, a), b))
        v = _reach(np.abs(p + 0.030), y, 0.080, 0.500, 0.080, 0.500)
        lamp = 1.3 * _past(_reach(p, y, 0.320, 0.850, 0.320, 0.850), 0.015) + 0.9 * _past(np.abs(y - 0.790 - 0.900 * (p - 0.370)), 0.007) * _past(q, -0.006) * _past(0.300, p) + 0.8 * _past(np.abs(b + 0.012), 0.004) + 0.8 * _past(np.abs(v - 0.030), 0.006) + 0.8 * _past(np.abs(t - 0.860), 0.007) * _past(np.abs(p), 0.530) * _past(y, 0.500) + 0.7 * _past(np.abs(p + 0.030), 0.020) * _past(y, 0.620) * _past(0.424, y)
        return d, lamp
    if kind == 164:                                             # a rubber duck, very large, and at sea
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.060, y - 0.250, 0.460, 0.230), _oval(p - 0.210, y - 0.630, 0.205, 0.200))
        q = np.minimum(q, _reach(p, y, 0.120, 0.380, 0.200, 0.520) - 0.130)
        q = np.minimum(q, _reach(p, y, -0.360, 0.330, -0.560, 0.480) - 0.090 + 0.240 * np.maximum(-p - 0.360, 0))
        d = np.maximum(q, -y)
        v = _oval(p - 0.440, y - 0.590, 0.110, 0.042)
        d = np.minimum(d, v)
        v = np.minimum(v, _oval(p - 0.430, y - 0.555, 0.085, 0.030))
        a = _oval(p + 0.110, y - 0.290, 0.240, 0.125)
        lamp = 0.9 * _past(np.abs(a), 0.006) * _past(p, 0.060) + 0.5 * _past(np.abs(a + 0.040), 0.005) * _past(p, 0.000) + 1.4 * _past(_reach(p, y, 0.285, 0.680, 0.285, 0.680), 0.024) + 0.8 * _past(np.abs(y - 0.582), 0.005) * _past(v, -0.004) * _past(0.330, p) + 0.6 * _past(np.abs(q + 0.030), 0.004) * _past(0.560, y)
        return d, lamp
    if kind == 165:                                             # a hippopotamus, yawning, and not because it is tired
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.180, y - 0.330, 0.440, 0.240), _reach(p, y, 0.100, 0.420, 0.300, 0.430) - 0.165)
        t = _reach(p, y, 0.300, 0.460, 0.520, 0.760) - 0.092 - 0.050 * _past(0.660, y)
        v = _reach(p, y, 0.300, 0.330, 0.620, 0.330) - 0.078
        d = np.minimum(np.minimum(q, t), v)
        d = np.minimum(d, np.maximum(np.maximum(np.minimum(np.abs(p + 0.480), np.abs(p + 0.180)) - 0.085, y - 0.300), -y))
        d = np.minimum(d, np.maximum(np.maximum(np.minimum(np.abs(p + 0.330), np.abs(p - 0.060)) - 0.075, y - 0.300), -y))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.270, 0.600, 0.230, 0.670), _reach(p, y, 0.350, 0.640, 0.300, 0.710)) - 0.028)
        d = np.minimum(d, _reach(p, y, -0.610, 0.400, -0.660, 0.260) - 0.016)
        a = np.minimum(_reach(p, y, 0.600, 0.400, 0.610, 0.490), _reach(p, y, 0.500, 0.400, 0.505, 0.460)) - 0.020
        a = np.minimum(a, np.minimum(_reach(p, y, 0.610, 0.700, 0.640, 0.620), _reach(p, y, 0.530, 0.620, 0.560, 0.560)) - 0.018)
        d = np.minimum(d, a)
        lamp = 1.1 * _past(a, 0) + 1.3 * _past(_reach(p, y, 0.385, 0.620, 0.385, 0.620), 0.014) + 0.8 * _past(_reach(p, y, 0.560, 0.830, 0.560, 0.830), 0.014) + 0.7 * _past(np.abs(v + 0.036), 0.005) * _past(0.340, p) + 0.6 * _past(np.abs(_oval(p + 0.180, y - 0.330, 0.330, 0.160)), 0.005) * _past(p, -0.100)
        return d, lamp
    if kind == 166:                                             # a mammoth, who was told that it would be warmer by now
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.130, y - 0.480, 0.420, 0.240), _oval(p - 0.080, y - 0.620, 0.200, 0.200))
        q = np.minimum(q, _oval(p - 0.310, y - 0.670, 0.160, 0.210))
        a = 0.040 * np.abs(np.sin(24 * p))
        d = np.minimum(q, np.maximum(np.maximum(np.abs(p + 0.120) - 0.400, y - 0.450), 0.250 + a - y))
        d = np.minimum(d, np.maximum(np.maximum(np.minimum(np.abs(p + 0.440), np.abs(p + 0.220)) - 0.070, y - 0.420), -y))
        d = np.minimum(d, np.maximum(np.maximum(np.minimum(np.abs(p + 0.030), np.abs(p - 0.170)) - 0.070, y - 0.420), -y))
        t = np.minimum(_reach(p, y, 0.410, 0.600, 0.470, 0.350) - 0.056, _reach(p, y, 0.470, 0.350, 0.500, 0.130) - 0.040)
        t = np.minimum(t, _reach(p, y, 0.500, 0.130, 0.580, 0.110) - 0.034)
        v = np.minimum(_reach(p, y, 0.380, 0.540, 0.500, 0.300), _reach(p, y, 0.500, 0.300, 0.680, 0.270))
        v = np.minimum(v, np.minimum(_reach(p, y, 0.680, 0.270, 0.760, 0.380), _reach(p, y, 0.760, 0.380, 0.720, 0.490))) - 0.024
        d = np.minimum(d, np.minimum(t, v))
        d = np.minimum(d, _reach(p, y, -0.530, 0.500, -0.590, 0.300) - 0.020)
        b = _oval(p - 0.200, y - 0.620, 0.070, 0.110)
        lamp = 1.2 * _past(v, -0.002) + 1.3 * _past(_reach(p, y, 0.360, 0.680, 0.360, 0.680), 0.013) + 0.8 * _past(np.abs(b), 0.006) + 0.6 * _past(np.abs(np.sin(24 * p + 7 * y)), 0.140) * _past(y, 0.420) * _past(0.290 + a, y) * _past(np.abs(p + 0.120), 0.390)
        return d, lamp
    if kind == 167:                                             # a walrus on a rock, who can remember when it was all ice
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_reach(p, y, 0.060, 0.260, 0.190, 0.560) - 0.180, _reach(p, y, 0.000, 0.250, -0.350, 0.180) - 0.160 + 0.200 * np.maximum(-p, 0))
        q = np.minimum(q, _oval(p - 0.240, y - 0.700, 0.165, 0.150))
        t = _oval(p - 0.350, y - 0.640, 0.105, 0.080)
        q = np.minimum(q, t)
        d = np.minimum(q, np.minimum(_reach(p, y, -0.350, 0.160, -0.560, 0.260), _reach(p, y, -0.350, 0.160, -0.570, 0.120)) - 0.040)
        d = np.minimum(d, _reach(p, y, 0.200, 0.300, 0.420, 0.080) - 0.060)
        v = np.minimum(_reach(p, y, 0.330, 0.590, 0.350, 0.330), _reach(p, y, 0.420, 0.590, 0.445, 0.350)) - 0.022 + 0.030 * np.maximum(0.590 - y, 0)
        d = np.minimum(d, v)
        d = np.minimum(d, np.maximum(_oval(p, y, 0.640, 0.105), -y))
        a = np.abs(np.sin(46 * p + 9 * y))
        lamp = 1.3 * _past(v, -0.003) * _past(y, 0.590) + 1.3 * _past(_reach(p, y, 0.300, 0.755, 0.300, 0.755), 0.014) + 0.7 * _past(a, 0.180) * _past(t, -0.012) * _past(y, 0.660) + 0.6 * _past(np.abs(np.sin(22 * (y - 0.500 * p))), 0.090) * _past(_reach(p, y, 0.060, 0.260, 0.160, 0.500) - 0.150, 0) * _past(p, 0.120)
        return d, lamp
    if kind == 168:                                             # a hedgehog, on the way to somewhere, all points
        p = np.where(b < 0.5, x, -x)
        a = np.arctan2(y - 0.160, p + 0.080)
        v = _reach(p, y, -0.080, 0.160, -0.080, 0.160)
        t = v - 0.440 - 0.055 * np.abs(np.sin(a * 11))
        t = np.maximum(t, 0.110 + 0.400 * np.maximum(p - 0.180, 0) - y)
        q = np.minimum(_reach(p, y, 0.240, 0.230, 0.480, 0.170) - 0.130 + 0.260 * np.maximum(p - 0.240, 0), _reach(p, y, 0.480, 0.170, 0.590, 0.165) - 0.036)
        q = np.minimum(q, np.maximum(_oval(p + 0.030, y - 0.150, 0.370, 0.095), 0.040 - y))
        d = np.minimum(t, q)
        d = np.minimum(d, np.maximum(np.maximum(np.minimum(np.minimum(np.abs(p + 0.300), np.abs(p + 0.140)), np.minimum(np.abs(p - 0.120), np.abs(p - 0.260))) - 0.032, y - 0.130), -y))
        d = np.minimum(d, _reach(p, y, 0.610, 0.180, 0.610, 0.180) - 0.034)
        b = _oval(p - 0.265, y - 0.330, 0.050, 0.056)
        lamp = 0.8 * _past(np.abs(np.sin(a * 11)), 0.120) * _past(t, -0.006) * _past(0.012, q) * _past(0.160, v) + 1.3 * _past(_reach(p, y, 0.420, 0.225, 0.420, 0.225), 0.017) + 1 * _past(_reach(p, y, 0.610, 0.180, 0.610, 0.180), 0.022) + 0.8 * _past(np.abs(b), 0.007)
        return d, lamp
    if kind == 169:                                             # a chameleon on a bough, looking at two things
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.020, y - 0.500, 0.330, 0.150), _reach(p, y, 0.220, 0.540, 0.400, 0.560) - 0.115)
        q = np.minimum(q, _reach(p, y, 0.400, 0.550, 0.540, 0.510) - 0.062)
        q = np.minimum(q, _reach(p, y, 0.220, 0.630, 0.300, 0.760) - 0.060 + 0.180 * np.maximum(y - 0.630, 0))
        t = _reach(p, y, -0.480, 0.330, -0.480, 0.330)
        a = np.arctan2(y - 0.330, p + 0.480)
        v = np.abs(t - 0.150 + 0.018 * a) - 0.034
        v = np.minimum(v, np.abs(t - 0.055 + 0.010 * a) - 0.022)
        d = np.minimum(q, np.minimum(v, _reach(p, y, -0.300, 0.480, -0.440, 0.480) - 0.050))
        d = np.minimum(d, np.minimum(_reach(p, y, -0.180, 0.420, -0.230, 0.300), _reach(p, y, -0.230, 0.300, -0.170, 0.200)) - 0.030)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.140, 0.420, 0.210, 0.300), _reach(p, y, 0.210, 0.300, 0.150, 0.200)) - 0.030)
        d = np.minimum(d, np.abs(y - 0.170 - 0.030 * np.sin(5 * p)) - 0.036 + 0.500 * np.maximum(np.abs(p) - 0.700, 0))
        d = np.minimum(d, np.maximum(np.abs(p + 0.640 - 0.250 * y) - 0.040, y - 0.180))
        b = _reach(p, y, 0.390, 0.600, 0.390, 0.600)
        lamp = 1 * _past(np.abs(b - 0.052), 0.006) + 1.4 * _past(b, 0.016) + 0.7 * _past(np.abs(np.sin(17 * (p + 0.250 * y))), 0.110) * _past(_oval(p + 0.020, y - 0.500, 0.290, 0.115), 0) + 0.7 * _past(np.abs(y - 0.505 + 0.100 * (p - 0.400)), 0.005) * _past(0.360, p) * _past(p, 0.560) + 0.6 * _past(np.abs(t - 0.150 + 0.018 * a), 0.005)
        return d, lamp
    if kind == 170:                                             # a galleon with everything up
        p = np.where(b < 0.5, x, -x)
        q = np.maximum(np.maximum(y - 0.250 - 0.300 * p * p - 0.120 * _past(p, -0.360) - 0.060 * _past(0.420, p), 0.020 - y), np.abs(p + 0.020) - 0.480 - 0.300 * y)
        d = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.360, 0.250, -0.360, 0.760), _reach(p, y, 0.000, 0.250, 0.000, 0.980)), _reach(p, y, 0.330, 0.250, 0.330, 0.820)) - 0.013)
        d = np.minimum(d, _reach(p, y, 0.500, 0.300, 0.760, 0.430) - 0.014)
        a = np.minimum(np.abs(p + 0.330) - 0.115 + 0.100 * (y - 0.520), np.abs(p - 0.360) - 0.120 + 0.100 * (y - 0.520))
        v = np.maximum(a, np.maximum(0.370 - y + 0.500 * np.abs(p) * 0.100, y - 0.700))
        t = np.maximum(np.abs(p - 0.030) - 0.170 + 0.160 * (y - 0.500), np.maximum(0.360 - y, y - 0.880))
        d = np.minimum(d, np.minimum(v, t))
        b = np.minimum(np.abs(y - 0.540), np.abs(y - 0.710))
        d = np.maximum(d, 0.010 - b - 1.000 * _past(y, 0.300))
        d = np.minimum(d, np.maximum(np.maximum(p - 0.130, -p), np.abs(y - 0.950) - 0.030 + 0.200 * p))
        lamp = 1.2 * _past(np.maximum(np.abs(y - 0.150), np.abs(np.abs(np.abs(p + 0.020) - 0.200) - 0.100) - 0.022), 0.020) * _past(q, -0.010) + 0.7 * _past(np.abs(y - 0.215 - 0.300 * p * p), 0.005) * _past(q, -0.004) + 0.5 * _past(np.abs(v + 0.018), 0.004) + 0.5 * _past(np.abs(t + 0.018), 0.004) + 1.3 * _past(_reach(p, y, -0.560, 0.480, -0.560, 0.480), 0.020)
        return d, lamp
    if kind == 171:                                             # a digger at the end of the day, with its bucket in the air
        p = np.where(b < 0.5, x, -x)
        q = np.maximum(np.abs(y - 0.085) - 0.085, np.abs(p + 0.160) - 0.300 + 0.400 * np.abs(y - 0.085))
        d = np.minimum(q, np.maximum(np.abs(y - 0.260) - 0.085, np.abs(p + 0.200) - 0.260))
        t = np.maximum(np.maximum(y - 0.540, 0.300 - y), np.maximum(p - 0.060 + 0.350 * (y - 0.400), -0.160 - p))
        d = np.minimum(d, t)
        v = np.minimum(_reach(p, y, 0.040, 0.300, 0.300, 0.760) - 0.046, _reach(p, y, 0.300, 0.760, 0.620, 0.480) - 0.036)
        d = np.minimum(d, v)
        a = np.maximum(_reach(p, y, 0.620, 0.400, 0.620, 0.400) - 0.125, 0.250 * (p - 0.620) + y - 0.440)
        d = np.minimum(d, a)
        d = np.minimum(d, np.minimum(np.minimum(_reach(p, y, 0.520, 0.360, 0.500, 0.290), _reach(p, y, 0.580, 0.300, 0.575, 0.230)), _reach(p, y, 0.660, 0.290, 0.670, 0.220)) - 0.013)
        b = np.abs(p + 0.160)
        lamp = 0.9 * _past(np.abs(np.abs(b - 0.090) - 0.090), 0.030) * _past(np.abs(y - 0.085), 0.030) + 0.6 * _past(np.abs(np.abs(y - 0.085) - 0.066), 0.005) * _past(b, 0.250) + 1 * _past(np.maximum(np.maximum(y - 0.510, 0.400 - y), np.maximum(p - 0.020 + 0.350 * (y - 0.400), -0.120 - p)), 0) + 0.7 * _past(np.abs(v + 0.020), 0.004) + 1.2 * _past(_reach(p, y, 0.300, 0.760, 0.300, 0.760), 0.018) + 0.8 * _past(np.abs(np.abs(y - 0.260) - 0.020), 0.005) * _past(p, -0.200) * _past(-0.420, p)
        return d, lamp
    if kind == 172:                                             # somebody very strong, who would like it noted
        p = np.abs(x)
        q = np.minimum(_oval(p, y - 0.560, 0.125, 0.170), _reach(p, y, 0.000, 0.440, 0.000, 0.360) - 0.092)
        q = np.minimum(q, np.minimum(_reach(p, y, 0.055, 0.350, 0.130, 0.190), _reach(p, y, 0.130, 0.190, 0.120, 0.030)) - 0.058)
        q = np.minimum(q, _reach(p, y, 0.120, 0.022, 0.180, 0.022) - 0.024)
        q = np.minimum(q, np.minimum(_reach(p, y, 0.100, 0.640, 0.230, 0.650), _reach(p, y, 0.230, 0.650, 0.240, 0.860)) - 0.044)
        t = _oval(p, y - 0.790, 0.066, 0.078)
        v = np.maximum(p - 0.620, np.abs(y - 0.890) - 0.014)
        a = _oval(p - 0.480, y - 0.890, 0.135, 0.135)
        d = np.minimum(np.minimum(q, t), np.minimum(v, a))
        b = _oval(p - 0.036, y - 0.768, 0.034, 0.011)
        lamp = 0.9 * _past(np.abs(a + 0.030), 0.005) + 0.8 * _past(np.abs(np.sin(26 * (x + 0.040 * y))), 0.200) * _past(np.maximum(q, np.abs(y - 0.480) - 0.110), -0.010) * _past(p, 0.110) + 1 * _past(b, 0) + 1.1 * _past(_reach(p, y, 0.026, 0.805, 0.026, 0.805), 0.009) + 0.7 * _past(np.abs(y - 0.355), 0.010) * _past(p, 0.080)
        return d, lamp
    if kind == 173:                                             # a toucan, with the end of it in the next county
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.080, y - 0.500, 0.165, 0.250), _oval(p - 0.040, y - 0.740, 0.130, 0.130))
        q = np.minimum(q, _reach(p, y, -0.140, 0.340, -0.250, 0.060) - 0.056)
        v = np.minimum(_reach(p, y, 0.120, 0.755, 0.340, 0.775) - 0.075, _reach(p, y, 0.340, 0.775, 0.520, 0.680) - 0.062 + 0.200 * np.maximum(p - 0.360, 0))
        v = np.maximum(v, 0.670 - y - 0.400 * np.maximum(p - 0.460, 0))
        d = np.minimum(q, v)
        d = np.minimum(d, np.abs(y - 0.230 - 0.025 * np.sin(6 * p)) - 0.034 + 0.500 * np.maximum(np.abs(p) - 0.640, 0))
        d = np.minimum(d, np.maximum(np.abs(p - 0.480 + 0.200 * y) - 0.040, y - 0.230))
        d = np.minimum(d, np.minimum(_reach(p, y, 0.560, 0.250, 0.640, 0.340), _reach(p, y, -0.460, 0.240, -0.540, 0.330)) - 0.018)
        a = _oval(p - 0.090, y - 0.590, 0.085, 0.110)
        b = _reach(p, y, 0.070, 0.775, 0.070, 0.775)
        lamp = 0.8 * _past(np.abs(a), 0.006) * _past(q, -0.006) + 1 * _past(np.abs(b - 0.036), 0.006) + 1.3 * _past(b, 0.014) + 0.9 * _past(np.abs(y - 0.735 + 0.500 * np.maximum(p - 0.340, 0)), 0.005) * _past(v, -0.008) + 0.8 * _past(np.abs(np.sin(17 * p)), 0.140) * _past(v, -0.010) * _past(0.735 - 0.500 * np.maximum(p - 0.340, 0), y) * _past(0.200, p)
        return d, lamp
    if kind == 174:                                             # a pig, flying, which settles a number of arguments
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p, y - 0.520, 0.360, 0.215), _oval(p - 0.340, y - 0.600, 0.165, 0.160))
        q = np.minimum(q, _reach(p, y, 0.420, 0.580, 0.530, 0.570) - 0.062)
        v = np.minimum(_reach(p, y, -0.240, 0.420, -0.420, 0.270), _reach(p, y, -0.120, 0.380, -0.260, 0.200))
        v = np.minimum(v, np.minimum(_reach(p, y, 0.200, 0.400, 0.360, 0.260), _reach(p, y, 0.290, 0.440, 0.470, 0.330)))
        d = np.minimum(q, v - 0.046)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.300, 0.720, 0.260, 0.820), _reach(p, y, 0.380, 0.730, 0.390, 0.830)) - 0.034)
        d = np.minimum(d, np.abs(_reach(p, y, -0.400, 0.600, -0.400, 0.600) - 0.046) - 0.014)
        t = np.minimum(np.minimum(_reach(p, y, 0.040, 0.640, -0.340, 1.020), _reach(p, y, 0.000, 0.640, -0.420, 0.920)), _reach(p, y, -0.040, 0.630, -0.440, 0.810)) - 0.044
        d = np.minimum(d, t)
        a = np.minimum(np.minimum(_reach(p, y, 0.030, 0.620, -0.320, 0.970), _reach(p, y, 0.000, 0.620, -0.390, 0.880)), _reach(p, y, -0.040, 0.610, -0.410, 0.780))
        lamp = 0.8 * _past(a, 0.006) + 1.3 * _past(_reach(p, y, 0.390, 0.650, 0.390, 0.650), 0.016) + 1 * _past(np.minimum(_reach(p, y, 0.560, 0.585, 0.560, 0.585), _reach(p, y, 0.560, 0.550, 0.560, 0.550)), 0.010) + 0.7 * _past(np.abs(p - 0.470), 0.005) * _past(np.abs(y - 0.575), 0.056) + 0.6 * _past(np.abs(_oval(p + 0.020, y - 0.500, 0.250, 0.130)), 0.005) * _past(y, 0.460)
        return d, lamp
    if kind == 175:                                             # a pirate, with most of himself
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p, y - 0.500, 0.130, 0.170), np.maximum(np.abs(p) - 0.120 - 0.300 * np.maximum(0.520 - y, 0), np.abs(y - 0.400) - 0.130))
        q = np.minimum(q, np.minimum(_reach(p, y, 0.070, 0.300, 0.090, 0.040) - 0.056, _reach(p, y, 0.080, 0.028, 0.160, 0.028) - 0.028))
        d = np.minimum(q, np.minimum(_reach(p, y, -0.070, 0.300, -0.080, 0.180) - 0.056, _reach(p, y, -0.080, 0.180, -0.085, 0.000) - 0.020))
        t = _oval(p, y - 0.760, 0.090, 0.100)
        d = np.minimum(d, t)
        v = np.maximum(_oval(p, y - 0.830, 0.260, 0.140), 0.830 - y)
        d = np.minimum(d, v)
        d = np.minimum(d, _reach(p, y, 0.110, 0.590, 0.300, 0.560) - 0.042)
        d = np.minimum(d, _reach(p, y, 0.300, 0.500, 0.520, 0.860) - 0.018)
        d = np.minimum(d, _reach(p, y, 0.250, 0.600, 0.350, 0.530) - 0.018)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.110, 0.590, -0.260, 0.440), _reach(p, y, -0.260, 0.440, -0.160, 0.360)) - 0.040)
        d = np.minimum(d, np.minimum(_oval(p + 0.190, y - 0.720, 0.046, 0.080), np.minimum(_oval(p + 0.180, y - 0.810, 0.036, 0.036), _reach(p, y, -0.200, 0.680, -0.250, 0.570) - 0.016)))
        b = np.minimum(_oval(p, y - 0.895, 0.034, 0.030), np.maximum(np.abs(p) - 0.016, np.abs(y - 0.862) - 0.010))
        b = np.minimum(b, np.minimum(_reach(p, y, -0.052, 0.842, 0.052, 0.878), _reach(p, y, -0.052, 0.878, 0.052, 0.842)) - 0.004)
        lamp = 1 * _past(b, 0) + 0.9 * _past(_reach(p, y, 0.040, 0.780, 0.040, 0.780), 0.022) + 0.8 * _past(_reach(p, y, -0.080, 0.790, 0.080, 0.780), 0.005) + 1.2 * _past(_reach(p, y, -0.170, 0.820, -0.170, 0.820), 0.009) + 0.8 * _past(np.abs(y - 0.390), 0.020) * _past(np.abs(p), 0.150) + 0.7 * _past(np.minimum(np.minimum(_reach(p, y, 0, 0.590, 0, 0.590), _reach(p, y, 0, 0.530, 0, 0.530)), _reach(p, y, 0, 0.470, 0, 0.470)), 0.011)
        return d, lamp
    if kind == 176:                                             # a koala, up a gum tree, not coming down
        p = np.where(b < 0.5, x, -x)
        v = np.abs(p + 0.180 - 0.050 * np.sin(4 * y)) - 0.085
        v = np.minimum(v, _reach(p, y, -0.150, 0.640, 0.320, 0.960) - 0.042)
        v = np.minimum(v, _reach(p, y, -0.180, 0.800, -0.520, 1.000) - 0.038)
        v = np.maximum(v, y - 1.040)
        v = np.minimum(v, np.minimum(_oval(p - 0.420, y - 0.990, 0.190, 0.080), _oval(p + 0.560, y - 1.010, 0.180, 0.080)))
        q = np.minimum(_oval(p - 0.060, y - 0.440, 0.165, 0.210), _oval(p - 0.050, y - 0.690, 0.150, 0.130))
        q = np.minimum(q, np.minimum(_oval(p + 0.095, y - 0.775, 0.078, 0.080), _oval(p - 0.200, y - 0.770, 0.078, 0.080)))
        q = np.minimum(q, np.minimum(_reach(p, y, 0.020, 0.530, -0.200, 0.580), _reach(p, y, 0.030, 0.320, -0.200, 0.300)) - 0.054)
        d = np.minimum(v, q)
        a = _oval(p - 0.056, y - 0.665, 0.030, 0.052)
        b = np.minimum(_reach(p, y, -0.010, 0.710, -0.010, 0.710), _reach(p, y, 0.120, 0.710, 0.120, 0.710))
        lamp = 1.1 * _past(a, 0) + 1.2 * _past(b, 0.016) + 0.8 * _past(np.abs(q + 0.018), 0.005) + 0.7 * _past(np.abs(np.minimum(_oval(p + 0.095, y - 0.775, 0.040, 0.042), _oval(p - 0.200, y - 0.770, 0.040, 0.042))), 0.005)
        return d, lamp
    if kind == 177:                                             # somebody coming down slowly, and looking at the farm
        p = np.where(b < 0.5, x, -x)
        q = np.maximum(_oval(p, y - 0.740, 0.480, 0.330), 0.740 - y + 0.030 * np.abs(np.cos(13 * p)))
        v = np.minimum(np.minimum(_reach(np.abs(p), y, 0.460, 0.750, 0.040, 0.330), _reach(np.abs(p), y, 0.240, 0.740, 0.036, 0.330)), np.maximum(np.abs(p), np.abs(y - 0.540) - 0.200))
        d = np.minimum(q, v - 0.007)
        t = np.minimum(_oval(p, y - 0.330, 0.052, 0.056), _reach(p, y, 0.000, 0.260, 0.000, 0.170) - 0.050)
        t = np.minimum(t, _reach(np.abs(p), y, 0.040, 0.250, 0.060, 0.370) - 0.022)
        t = np.minimum(t, np.minimum(_reach(np.abs(p), y, 0.026, 0.150, 0.080, 0.080), _reach(np.abs(p), y, 0.080, 0.080, 0.070, 0.000)) - 0.028)
        d = np.minimum(d, t)
        a = np.minimum(np.abs(np.abs(p) - 0.240 * np.sqrt(np.maximum(1 - 9.2 * (y - 0.740) * (y - 0.740), 0))), np.abs(p))
        lamp = 1 * _past(a, 0.007) * _past(q, -0.008) + 0.7 * _past(np.abs(q + 0.024), 0.005) + 0.9 * _past(np.abs(y - 0.215), 0.006) * _past(np.abs(p), 0.050) + 0.9 * _past(np.abs(y - 0.335), 0.010) * _past(np.abs(p), 0.040)
        return d, lamp
    if kind == 178:                                             # a bus with an upstairs, and somebody running
        p = np.where(b < 0.5, x, -x)
        q = np.maximum(np.abs(p + 0.080) - 0.420, np.abs(y - 0.500) - 0.400) - 0.030
        q = np.maximum(q, 0.110 - y)
        t = np.minimum(_reach(p, y, -0.300, 0.110, -0.300, 0.110), _reach(p, y, 0.170, 0.110, 0.170, 0.110))
        d = np.minimum(q, t - 0.092)
        v = np.minimum(_oval(p - 0.600, y - 0.330, 0.040, 0.046), _reach(p, y, 0.590, 0.260, 0.570, 0.170) - 0.036)
        v = np.minimum(v, np.minimum(_reach(p, y, 0.570, 0.170, 0.640, 0.020), _reach(p, y, 0.570, 0.150, 0.500, 0.060)) - 0.022)
        v = np.minimum(v, _reach(p, y, 0.590, 0.260, 0.480, 0.350) - 0.018)
        d = np.minimum(d, v)
        a = np.maximum(np.abs(np.abs(y - 0.560) - 0.170) - 0.075, np.abs(p + 0.080) - 0.390)
        a = np.maximum(a, 0.012 - np.abs(np.sin(22.4 * (p + 0.080))) * 0.050)
        b = np.maximum(np.abs(p - 0.250) - 0.070, np.abs(y - 0.250) - 0.110)
        lamp = 1.1 * _past(a, 0) + 0.9 * _past(np.abs(y - 0.560), 0.014) * _past(np.abs(p + 0.080), 0.430) + 0.8 * _past(np.abs(t - 0.046), 0.008) + 1.4 * _past(_reach(p, y, -0.500, 0.230, -0.500, 0.230), 0.020) + 0.7 * _past(np.abs(b), 0.006)
        return d, lamp
    if kind == 179:                                             # a skeleton, having the time of its life
        p = np.where(b < 0.5, x, -x)
        t = np.minimum(_oval(p, y - 0.850, 0.100, 0.095), np.maximum(np.abs(p) - 0.056, np.abs(y - 0.745) - 0.034))
        v = _reach(p, y, 0.000, 0.720, 0.000, 0.360) - 0.018
        v = np.minimum(v, np.maximum(0.040 - 0.040 * np.abs(np.sin(38 * (y - 0.530 - 0.300 * np.abs(p)))) - 0.012, np.maximum(_oval(p, y - 0.570, 0.135, 0.125), np.abs(p) - 0.128)))
        v = np.minimum(v, _reach(p, y, -0.150, 0.690, 0.150, 0.690) - 0.018)
        v = np.minimum(v, _oval(p, y - 0.370, 0.110, 0.050))
        q = np.minimum(np.minimum(_reach(p, y, 0.150, 0.690, 0.330, 0.620), _reach(p, y, 0.330, 0.620, 0.400, 0.840)), np.minimum(_reach(p, y, -0.150, 0.690, -0.320, 0.760), _reach(p, y, -0.320, 0.760, -0.300, 0.980)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.070, 0.350, 0.260, 0.260), _reach(p, y, 0.260, 0.260, 0.180, 0.050)), np.minimum(_reach(p, y, -0.070, 0.350, -0.110, 0.180), _reach(p, y, -0.110, 0.180, -0.090, 0.010))))
        q = np.minimum(q, np.minimum(_reach(p, y, 0.180, 0.050, 0.270, 0.040), _reach(p, y, -0.090, 0.010, -0.180, 0.010)))
        b = np.minimum(np.minimum(_reach(p, y, 0.330, 0.620, 0.330, 0.620), _reach(p, y, -0.320, 0.760, -0.320, 0.760)), np.minimum(_reach(p, y, 0.260, 0.260, 0.260, 0.260), _reach(p, y, -0.110, 0.180, -0.110, 0.180)))
        b = np.minimum(b, np.minimum(_reach(p, y, 0.400, 0.850, 0.400, 0.850), _reach(p, y, -0.300, 0.990, -0.300, 0.990)))
        d = np.minimum(np.minimum(t, v), np.minimum(q - 0.018, b - 0.036))
        a = np.minimum(_oval(np.abs(p) - 0.040, y - 0.860, 0.026, 0.030), _oval(p, y - 0.812, 0.010, 0.016))
        lamp = 1.2 * _past(a, 0) + 0.9 * _past(np.abs(y - 0.752), 0.005) * _past(np.abs(p), 0.048) + 0.7 * _past(np.abs(np.sin(90 * p)), 0.250) * _past(np.abs(y - 0.752), 0.022) * _past(np.abs(p), 0.046) + 0.5 * _past(b, 0.012)
        return d, lamp
    if kind == 180:                                             # a kingfisher on a post, that has got one
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.020, y - 0.560, 0.135, 0.200), _oval(p - 0.050, y - 0.790, 0.130, 0.115))
        q = np.minimum(q, _reach(p, y, -0.080, 0.440, -0.180, 0.270) - 0.044)
        v = np.maximum(_reach(p, y, 0.140, 0.790, 0.420, 0.760) - 0.046 + 0.110 * np.maximum(p - 0.140, 0), np.abs(y - 0.775) - 0.050)
        t = np.minimum(_oval(p - 0.420, y - 0.740, 0.046, 0.135), _reach(np.abs(p - 0.420), y, 0.000, 0.620, 0.055, 0.540) - 0.016)
        d = np.minimum(np.minimum(q, v), t)
        d = np.minimum(d, np.maximum(np.abs(p) - 0.075 - 0.010 * np.sin(30 * y), y - 0.370))
        d = np.minimum(d, np.maximum(np.abs(y - 0.060 - 0.016 * np.sin(9 * p)) - 0.014, np.abs(p) - 0.560))
        a = _oval(p + 0.070, y - 0.540, 0.066, 0.150)
        lamp = 0.9 * _past(np.abs(a), 0.006) + 0.7 * _past(np.abs(np.sin(60 * (y - 0.400 * p))), 0.300) * _past(a, -0.012) + 1.3 * _past(_reach(p, y, 0.085, 0.815, 0.085, 0.815), 0.018) + 0.8 * _past(np.abs(y - 0.776), 0.004) * _past(0.150, p) * _past(v, 0) + 1 * _past(_reach(p, y, 0.425, 0.820, 0.425, 0.820), 0.010) + 0.7 * _past(np.abs(_oval(p - 0.040, y - 0.720, 0.080, 0.036)), 0.005)
        return d, lamp
    if kind == 181:                                             # a small car with everything they own on it
        p = np.where(b < 0.5, x, -x)
        q = np.maximum(np.abs(p) - 0.440, np.abs(y - 0.230) - 0.095) - 0.026
        q = np.minimum(q, np.maximum(np.maximum(np.abs(y - 0.400) - 0.130, np.abs(p + 0.040) - 0.330 + 0.700 * np.maximum(y - 0.300, 0)), 0.270 - y))
        t = np.minimum(_reach(p, y, -0.280, 0.110, -0.280, 0.110), _reach(p, y, 0.290, 0.110, 0.290, 0.110))
        d = np.minimum(np.minimum(q, t - 0.100), np.maximum(np.abs(y - 0.545) - 0.012, np.abs(p + 0.040) - 0.250))
        v = np.maximum(np.abs(p + 0.040) - 0.230, np.abs(y - 0.620) - 0.060)
        v = np.minimum(v, np.maximum(np.abs(p + 0.080) - 0.150, np.abs(y - 0.735) - 0.046))
        v = np.minimum(v, np.maximum(np.abs(p - 0.120) - 0.040, np.abs(y - 0.750) - 0.066))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.200, 0.790, 0.040, 0.800) - 0.030, _reach(p, y, 0.030, 0.800, 0.080, 0.990) - 0.012))
        v = np.minimum(v, np.abs(_reach(p, y, -0.110, 0.930, -0.110, 0.930) - 0.090) - 0.014)
        v = np.minimum(v, np.minimum(_reach(p, y, -0.110, 0.840, -0.110, 1.020), _reach(p, y, -0.200, 0.930, -0.020, 0.930)) - 0.007)
        d = np.minimum(d, v)
        a = np.maximum(np.maximum(np.abs(y - 0.425) - 0.066, np.abs(p + 0.040) - 0.250 + 0.700 * np.maximum(y - 0.360, 0)), 0.018 - np.abs(p + 0.050))
        lamp = 1.1 * _past(a, 0) + 0.8 * _past(np.abs(t - 0.046), 0.008) + 1.4 * _past(_reach(p, y, 0.450, 0.260, 0.450, 0.260), 0.026) + 0.8 * _past(np.abs(np.abs(p + 0.040) - 0.120), 0.008) * _past(np.abs(y - 0.620), 0.062) + 0.7 * _past(np.abs(p + 0.080), 0.008) * _past(np.abs(y - 0.735), 0.046) + 0.6 * _past(np.abs(y - 0.230), 0.005) * _past(np.abs(p), 0.440)
        return d, lamp
    if kind == 182:                                             # a grasshopper, about to be somewhere else
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_reach(p, y, -0.480, 0.300, 0.160, 0.460) - 0.066, _reach(p, y, 0.120, 0.450, 0.270, 0.500) - 0.092)
        q = np.minimum(q, _oval(p - 0.390, y - 0.540, 0.082, 0.120))
        v = np.minimum(_reach(p, y, 0.020, 0.420, -0.300, 0.860) - 0.052 - 0.060 * np.maximum(0.200 - _reach(p, y, -0.060, 0.530, -0.060, 0.530), 0), _reach(p, y, -0.300, 0.860, -0.400, 0.030) - 0.020)
        v = np.minimum(v, _reach(p, y, -0.400, 0.030, -0.270, 0.020) - 0.016)
        d = np.minimum(q, v)
        d = np.minimum(d, np.minimum(np.minimum(_reach(p, y, 0.220, 0.440, 0.330, 0.260), _reach(p, y, 0.330, 0.260, 0.300, 0.020)), np.minimum(_reach(p, y, 0.100, 0.400, 0.040, 0.230), _reach(p, y, 0.040, 0.230, 0.090, 0.020))) - 0.017)
        d = np.minimum(d, np.minimum(np.minimum(_reach(p, y, 0.410, 0.640, 0.520, 0.840), _reach(p, y, 0.520, 0.840, 0.700, 0.940)), np.minimum(_reach(p, y, 0.390, 0.640, 0.400, 0.860), _reach(p, y, 0.400, 0.860, 0.500, 1.020))) - 0.009)
        a = _reach(p, y, -0.440, 0.350, 0.080, 0.480)
        lamp = 0.8 * _past(np.abs(a - 0.020), 0.005) + 0.8 * _past(np.abs(np.sin(34 * p)), 0.160) * _past(q, -0.010) * _past(p, 0.040) + 1.4 * _past(_oval(p - 0.415, y - 0.585, 0.026, 0.036), 0) + 0.9 * _past(np.abs(np.sin(44 * y)), 0.240) * _past(_reach(p, y, 0.000, 0.450, -0.250, 0.790), 0.028)
        return d, lamp
    if kind == 183:                                             # somebody with a book, a lamp and no intention of getting up
        p = np.where(b < 0.5, x, -x)
        q = np.maximum(np.abs(p + 0.060) - 0.300, np.abs(y - 0.250) - 0.130) - 0.030
        q = np.minimum(q, _reach(p, y, -0.320, 0.200, -0.360, 0.700) - 0.092)
        q = np.minimum(q, np.minimum(_reach(p, y, -0.300, 0.070, -0.310, 0.000), _reach(p, y, 0.200, 0.070, 0.210, 0.000)) - 0.022)
        v = np.minimum(_oval(p + 0.150, y - 0.730, 0.080, 0.090), _reach(p, y, -0.180, 0.580, -0.140, 0.420) - 0.096)
        v = np.minimum(v, np.minimum(_reach(p, y, -0.120, 0.420, 0.190, 0.440) - 0.056, _reach(p, y, 0.190, 0.440, 0.240, 0.060) - 0.046))
        v = np.minimum(v, _reach(p, y, 0.240, 0.040, 0.330, 0.040) - 0.036)
        v = np.minimum(v, np.minimum(_reach(p, y, -0.150, 0.600, -0.020, 0.500), _reach(p, y, -0.020, 0.500, 0.100, 0.590)) - 0.034)
        v = np.minimum(v, np.minimum(_reach(p, y, 0.090, 0.560, 0.060, 0.710), _reach(p, y, 0.090, 0.560, 0.190, 0.690)) - 0.016)
        d = np.minimum(q, v)
        t = np.maximum(np.abs(y - 0.900) - 0.080, np.abs(p - 0.470) - 0.080 - 0.600 * (0.980 - y))
        d = np.minimum(d, np.minimum(t, np.minimum(_reach(p, y, 0.470, 0.820, 0.470, 0.020) - 0.012, _reach(p, y, 0.400, 0.014, 0.540, 0.014) - 0.016)))
        lamp = 1.2 * _past(t, -0.008) + 0.5 * _past(np.abs(p - 0.400 + 0.200 * (y - 0.600)), 0.160 + 0.500 * (0.820 - y)) * _past(y, 0.810) * _past(0.380, y) * _past(d, 0) + 1 * _past(np.minimum(_reach(p, y, 0.110, 0.590, 0.085, 0.700), _reach(p, y, 0.110, 0.590, 0.180, 0.680)), 0.006) + 0.9 * _past(np.abs(_reach(p, y, -0.110, 0.745, -0.110, 0.745) - 0.024), 0.005) + 0.7 * _past(np.abs(q + 0.026), 0.005)
        return d, lamp
    if kind == 184:                                             # a rabbit out of a hat, which is not where it was put
        p = np.where(b < 0.5, x, -x)
        q = np.maximum(np.abs(p) - 0.250 + 0.100 * (0.440 - y), np.abs(y - 0.220) - 0.215)
        q = np.minimum(q, _oval(p, y - 0.420, 0.410, 0.046))
        v = np.minimum(_oval(p, y - 0.520, 0.150, 0.190), _oval(p, y - 0.740, 0.125, 0.115))
        v = np.minimum(v, np.minimum(_oval(p + 0.065 + 0.100 * (y - 0.960), y - 0.970, 0.044, 0.165), _oval(p - 0.075 - 0.260 * (y - 0.960), y - 0.950, 0.044, 0.150)))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.110, 0.560, -0.215, 0.460), _reach(p, y, 0.110, 0.560, 0.215, 0.460)) - 0.046)
        v = np.maximum(v, 0.440 - y)
        d = np.minimum(q, v)
        d = np.minimum(d, _reach(p, y, 0.420, 0.180, 0.620, 0.560) - 0.014)
        b = np.minimum(_oval(p + 0.065 + 0.100 * (y - 0.960), y - 0.970, 0.018, 0.110), _oval(p - 0.075 - 0.260 * (y - 0.960), y - 0.950, 0.018, 0.100))
        lamp = 0.9 * _past(b, 0) + 1.3 * _past(_reach(np.abs(p), y, 0.048, 0.765, 0.048, 0.765), 0.017) + 1.1 * _past(_reach(p, y, 0.000, 0.715, 0.000, 0.715), 0.013) + 0.7 * _past(np.minimum(_reach(np.abs(p), y, 0.040, 0.705, 0.160, 0.725), _reach(np.abs(p), y, 0.040, 0.695, 0.160, 0.680)), 0.004) + 0.8 * _past(np.abs(y - 0.325), 0.030) * _past(np.abs(p), 0.226) + 0.7 * _past(np.abs(_oval(p, y - 0.420, 0.370, 0.028)), 0.004) * _past(y, 0.424) + 1.3 * _past(_reach(p, y, 0.590, 0.500, 0.620, 0.560), 0.012)
        return d, lamp
    if kind == 185:                                             # a scorpion, with a point to make
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p - 0.100, y - 0.200, 0.200, 0.085), _oval(p + 0.110, y - 0.230, 0.190, 0.095))
        t = np.minimum(np.minimum(_reach(p, y, -0.250, 0.260, -0.450, 0.400) - 0.062, _reach(p, y, -0.450, 0.400, -0.500, 0.620) - 0.054), np.minimum(_reach(p, y, -0.500, 0.620, -0.380, 0.830) - 0.047, _reach(p, y, -0.380, 0.830, -0.180, 0.900) - 0.042))
        t = np.minimum(t, _oval(p + 0.110, y - 0.880, 0.075, 0.060))
        t = np.minimum(t, _reach(p, y, -0.080, 0.860, -0.030, 0.740) - 0.018)
        v = np.minimum(_reach(p, y, 0.240, 0.220, 0.420, 0.340), _reach(p, y, 0.420, 0.340, 0.500, 0.450)) - 0.026
        v = np.minimum(v, np.maximum(_oval(p - 0.560, y - 0.550, 0.100, 0.130), 0.018 + 0.250 * (y - 0.660) - np.abs(p - 0.570 - 0.100 * (y - 0.550)) - 0.300 * np.maximum(0.580 - y, 0)))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.200, 0.180, -0.330, 0.200), _reach(p, y, -0.330, 0.200, -0.400, 0.010)), np.minimum(_reach(p, y, -0.060, 0.160, -0.150, 0.150), _reach(p, y, -0.150, 0.150, -0.200, 0.010))) - 0.015)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.060, 0.150, 0.080, 0.160), _reach(p, y, 0.080, 0.160, 0.030, 0.010)), np.minimum(_reach(p, y, 0.190, 0.170, 0.280, 0.160), _reach(p, y, 0.280, 0.160, 0.300, 0.010))) - 0.015)
        d = np.minimum(np.minimum(q, t), v)
        a = np.minimum(np.minimum(_reach(p, y, -0.350, 0.330, -0.350, 0.330), _reach(p, y, -0.475, 0.510, -0.475, 0.510)), np.minimum(_reach(p, y, -0.440, 0.725, -0.440, 0.725), _reach(p, y, -0.280, 0.865, -0.280, 0.865)))
        lamp = 0.9 * _past(np.abs(a - 0.034), 0.006) + 0.8 * _past(np.abs(np.sin(42 * p)), 0.200) * _past(q, -0.014) + 1.3 * _past(np.minimum(_reach(p, y, 0.230, 0.245, 0.230, 0.245), _reach(p, y, 0.190, 0.255, 0.190, 0.255)), 0.012) + 1.4 * _past(_reach(p, y, -0.060, 0.820, -0.030, 0.740), 0.010) + 0.8 * _past(np.abs(_oval(p - 0.560, y - 0.520, 0.060, 0.070)), 0.005)
        return d, lamp
    if kind == 186:                                             # a helicopter, that has come for somebody
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p - 0.090, y - 0.590, 0.270, 0.165), np.maximum(np.abs(p + 0.030) - 0.170, np.abs(y - 0.700) - 0.060) - 0.020)
        q = np.minimum(q, _reach(p, y, -0.120, 0.630, -0.600, 0.690) - 0.034)
        q = np.minimum(q, _reach(p, y, -0.590, 0.690, -0.670, 0.850) - 0.030)
        v = np.minimum(np.maximum(np.abs(p + 0.020) - 0.022, np.abs(y - 0.815) - 0.050), np.maximum(np.abs(y - 0.870) - 0.012, np.abs(p + 0.020) - 0.620))
        v = np.minimum(v, np.abs(_reach(p, y, -0.640, 0.800, -0.640, 0.800) - 0.090) - 0.008)
        v = np.minimum(v, _reach(p, y, -0.100, 0.360, 0.330, 0.360) - 0.014)
        v = np.minimum(v, np.minimum(_reach(p, y, 0.000, 0.450, -0.020, 0.360), _reach(p, y, 0.190, 0.450, 0.210, 0.360)) - 0.011)
        t = np.minimum(_reach(p, y, 0.090, 0.450, 0.090, 0.190) - 0.007, np.minimum(_oval(p - 0.090, y - 0.175, 0.040, 0.042), _reach(p, y, 0.090, 0.130, 0.090, 0.040) - 0.036))
        t = np.minimum(t, np.minimum(_reach(p, y, 0.080, 0.040, 0.050, -0.060), _reach(p, y, 0.100, 0.040, 0.140, -0.050)) - 0.018)
        d = np.minimum(np.minimum(q, v), t)
        a = np.maximum(_oval(p - 0.150, y - 0.610, 0.185, 0.115), np.maximum(0.150 - p, 0.560 - y))
        b = np.maximum(np.abs(p + 0.020) - 0.060, np.abs(y - 0.620) - 0.058)
        lamp = 1.2 * _past(a, 0) + 1 * _past(b, 0) + 1.4 * _past(_reach(p, y, -0.670, 0.880, -0.670, 0.880), 0.018) + 0.8 * _past(np.abs(y - 0.520), 0.007) * _past(q, -0.010) + 0.7 * _past(_reach(p, y, -0.180, 0.640, -0.560, 0.690), 0.007) + 0.8 * _past(np.abs(y - 0.120), 0.012) * _past(np.abs(p - 0.090), 0.034)
        return d, lamp
    if kind == 187:                                             # an ice cream, a big one, with everything
        p = np.where(b < 0.5, x, -x)
        q = np.maximum(np.abs(p) - 0.300 * y / 0.560, y - 0.560)
        v = np.minimum(_oval(p + 0.150, y - 0.640, 0.185, 0.165), np.minimum(_oval(p - 0.160, y - 0.640, 0.185, 0.165), _oval(p, y - 0.840, 0.190, 0.170)))
        v = np.minimum(v, np.maximum(np.abs(y - 0.560) - 0.030 - 0.022 * np.sin(38 * p), np.abs(p) - 0.310))
        d = np.minimum(q, v)
        d = np.minimum(d, np.maximum(np.abs(p - 0.200 - 0.420 * (y - 0.900)) - 0.034, np.abs(y - 0.960) - 0.180))
        d = np.minimum(d, _reach(p, y, -0.020, 1.040, -0.020, 1.040) - 0.052)
        d = np.minimum(d, _reach(p, y, -0.020, 1.080, 0.060, 1.170) - 0.008)
        d = np.minimum(d, _reach(p, y, -0.310, 0.400, -0.310, 0.350) - 0.018)
        a = np.minimum(np.abs(np.sin(17 * (p + 0.560 * y))), np.abs(np.sin(17 * (p - 0.560 * y))))
        b = np.abs(np.sin(31 * p + 9 * np.sin(23 * y))) + np.abs(np.sin(29 * y + 7 * np.sin(19 * p)))
        lamp = 0.8 * _past(a, 0.130) * _past(q, -0.012) + 1 * _past(b, 0.260) * _past(v, -0.020) * _past(0.600, y) + 0.7 * _past(np.abs(v + 0.018), 0.005) * _past(0.590, y) + 1.4 * _past(_reach(p, y, -0.036, 1.055, -0.036, 1.055), 0.016) + 0.8 * _past(np.abs(p - 0.200 - 0.420 * (y - 0.900)), 0.006) * _past(np.abs(y - 0.960), 0.170)
        return d, lamp
    if kind == 188:                                             # a dachshund, most of it here already
        p = np.where(b < 0.5, x, -x)
        q = _reach(p, y, -0.440, 0.300, 0.330, 0.320) - 0.112
        q = np.minimum(q, _reach(p, y, 0.340, 0.350, 0.470, 0.560) - 0.074)
        q = np.minimum(q, _oval(p - 0.490, y - 0.620, 0.105, 0.090))
        q = np.minimum(q, _reach(p, y, 0.520, 0.610, 0.700, 0.570) - 0.040)
        v = np.minimum(np.minimum(_reach(p, y, -0.470, 0.240, -0.500, 0.030), _reach(p, y, -0.360, 0.220, -0.350, 0.030)), np.minimum(_reach(p, y, 0.240, 0.240, 0.230, 0.030), _reach(p, y, 0.350, 0.240, 0.390, 0.040))) - 0.038
        v = np.minimum(v, np.minimum(_reach(p, y, -0.500, 0.022, -0.455, 0.022), np.minimum(_reach(p, y, -0.350, 0.022, -0.305, 0.022), np.minimum(_reach(p, y, 0.230, 0.022, 0.275, 0.022), _reach(p, y, 0.390, 0.032, 0.435, 0.032)))) - 0.022)
        v = np.minimum(v, np.minimum(_reach(p, y, -0.530, 0.360, -0.640, 0.480), _reach(p, y, -0.640, 0.480, -0.640, 0.640)) - 0.020)
        d = np.minimum(q, v)
        a = _oval(p - 0.415 + 0.250 * (y - 0.560), y - 0.560, 0.052, 0.120)
        lamp = 0.9 * _past(np.abs(a), 0.006) + 1.4 * _past(_reach(p, y, 0.530, 0.645, 0.530, 0.645), 0.015) + 1.2 * _past(_reach(p, y, 0.725, 0.580, 0.725, 0.580), 0.018) + 0.9 * _past(np.abs(_reach(p, y, 0.330, 0.470, 0.500, 0.430)), 0.013) * _past(q, 0) + 1.2 * _past(_reach(p, y, 0.462, 0.395, 0.462, 0.395), 0.017) + 0.8 * _past(np.maximum(np.abs(p + 0.060) - 0.280, np.abs(y - 0.330) - 0.075), 0) * _past(np.abs(np.sin(22 * p)), 0.400) + 0.6 * _past(np.abs(np.maximum(np.abs(p + 0.060) - 0.280, np.abs(y - 0.330) - 0.075)), 0.006)
        return d, lamp
    if kind == 189:                                             # somebody on a motorcycle, leaving town
        p = np.where(b < 0.5, x, -x)
        t = np.minimum(_reach(p, y, -0.400, 0.170, -0.400, 0.170), _reach(p, y, 0.430, 0.170, 0.430, 0.170))
        d = np.abs(t - 0.140) - 0.028
        q = np.minimum(_oval(p - 0.090, y - 0.420, 0.170, 0.070), _reach(p, y, -0.400, 0.360, -0.100, 0.360) - 0.036)
        q = np.minimum(q, np.maximum(np.abs(p - 0.020) - 0.140, np.abs(y - 0.230) - 0.090) - 0.020)
        q = np.minimum(q, np.minimum(_reach(p, y, -0.400, 0.170, -0.060, 0.200), _reach(p, y, -0.120, 0.120, -0.560, 0.110)) - 0.022)
        q = np.minimum(q, np.minimum(_reach(p, y, 0.430, 0.170, 0.290, 0.560), _reach(p, y, 0.290, 0.560, 0.180, 0.600)) - 0.016)
        v = np.minimum(_reach(p, y, -0.180, 0.450, -0.110, 0.700) - 0.080, _oval(p + 0.040, y - 0.880, 0.090, 0.095))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.080, 0.720, 0.060, 0.570), _reach(p, y, 0.060, 0.570, 0.200, 0.610)) - 0.032)
        v = np.minimum(v, np.minimum(_reach(p, y, -0.170, 0.420, 0.090, 0.370), _reach(p, y, 0.090, 0.370, 0.040, 0.130)) - 0.046)
        v = np.minimum(v, _reach(p, y, 0.040, 0.110, 0.130, 0.110) - 0.026)
        v = np.minimum(v, np.maximum(np.maximum(-0.140 - p, p + 0.560), np.abs(y - 0.760 - 0.030 * np.sin(16 * p)) - 0.028))
        d = np.minimum(d, np.minimum(q, v))
        d = np.minimum(d, _reach(p, y, 0.350, 0.500, 0.350, 0.500) - 0.046)
        a = np.maximum(_oval(p + 0.020, y - 0.885, 0.076, 0.040), -0.020 - p)
        lamp = 1.4 * _past(_reach(p, y, 0.365, 0.500, 0.365, 0.500), 0.026) + 0.8 * _past(np.abs(t - 0.095), 0.006) + 0.6 * _past(t, 0.026) + 1.2 * _past(a, 0) + 0.8 * _past(np.abs(np.sin(48 * y)), 0.350) * _past(np.maximum(np.abs(p - 0.020) - 0.100, np.abs(y - 0.230) - 0.070), 0) + 0.7 * _past(np.abs(_oval(p - 0.090, y - 0.420, 0.130, 0.040)), 0.006) + 1 * _past(_reach(p, y, -0.560, 0.360, -0.560, 0.360), 0.016)
        return d, lamp
    if kind == 190:                                             # the one with the big drum, who sets the pace
        p = np.where(b < 0.5, x, -x)
        t = _oval(p - 0.200, y - 0.560, 0.265, 0.270)
        q = np.minimum(_oval(p + 0.170, y - 0.880, 0.076, 0.086), _reach(p, y, -0.170, 0.740, -0.160, 0.440) - 0.090)
        q = np.minimum(q, np.maximum(np.abs(p + 0.170) - 0.076, np.abs(y - 1.010) - 0.080))
        q = np.minimum(q, _reach(p, y, -0.170, 1.090, -0.150, 1.190) - 0.022)
        v = np.minimum(np.minimum(_reach(p, y, -0.140, 0.420, 0.040, 0.300), _reach(p, y, 0.040, 0.300, 0.060, 0.080)) - 0.046, _reach(p, y, -0.180, 0.420, -0.220, 0.060) - 0.050)
        v = np.minimum(v, np.minimum(_reach(p, y, 0.060, 0.060, 0.150, 0.080), _reach(p, y, -0.220, 0.040, -0.120, 0.030)) - 0.032)
        v = np.minimum(v, np.minimum(_reach(p, y, -0.210, 0.720, -0.390, 0.620), _reach(p, y, -0.390, 0.620, -0.460, 0.820)) - 0.034)
        v = np.minimum(v, _reach(p, y, -0.460, 0.820, -0.310, 1.020) - 0.010)
        v = np.minimum(v, _reach(p, y, -0.300, 1.035, -0.300, 1.035) - 0.044)
        d = np.minimum(np.minimum(t, q), v)
        a = _oval(p - 0.200, y - 0.560, 0.195, 0.200)
        lamp = 0.9 * _past(np.abs(a), 0.007) + 0.8 * _past(np.abs(np.sin(6 * np.arctan2(y - 0.560, p - 0.200))), 0.240) * _past(0.012, a) * _past(t, -0.012) + 1 * _past(_oval(p - 0.200, y - 0.560, 0.070, 0.074), 0) + 0.9 * _past(np.abs(y - 0.950), 0.012) * _past(np.abs(p + 0.170), 0.076) + 1 * _past(_reach(p, y, -0.135, 0.890, -0.135, 0.890), 0.011) + 0.7 * _past(np.abs(np.sin(44 * y)), 0.220) * _past(np.abs(p + 0.190), 0.040) * _past(np.abs(y - 0.600), 0.130) + 1.1 * _past(_reach(p, y, -0.300, 1.035, -0.300, 1.035), 0.020)
        return d, lamp
    if kind == 191:                                             # a mouse, who has seen the cheese and is not a fool
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.260, y - 0.260, 0.215, 0.230), _reach(p, y, -0.180, 0.400, -0.120, 0.560) - 0.100)
        q = np.minimum(q, _oval(p + 0.080, y - 0.610, 0.135, 0.105))
        q = np.minimum(q, _reach(p, y, -0.020, 0.590, 0.090, 0.550) - 0.036)
        q = np.minimum(q, np.minimum(_reach(p, y, -0.190, 0.780, -0.190, 0.780) - 0.115, _reach(p, y, -0.020, 0.770, -0.020, 0.770) - 0.090))
        v = np.minimum(np.minimum(_reach(p, y, -0.460, 0.100, -0.640, 0.080), _reach(p, y, -0.640, 0.080, -0.680, 0.260)), _reach(p, y, -0.680, 0.260, -0.560, 0.360)) - 0.013
        v = np.minimum(v, _reach(p, y, -0.200, 0.030, -0.020, 0.030) - 0.032)
        v = np.minimum(v, np.minimum(_reach(p, y, -0.130, 0.430, 0.010, 0.380), _reach(p, y, 0.010, 0.380, 0.060, 0.430)) - 0.026)
        t = np.maximum(np.maximum(0.140 - p, p - 0.640), np.maximum(-y, y - 0.110 - 0.480 * (p - 0.140)))
        t = np.maximum(t, 0.050 - _reach(p, y, 0.430, 0.255, 0.430, 0.255))
        d = np.minimum(np.minimum(q, v), t)
        a = np.minimum(np.minimum(_reach(p, y, 0.300, 0.080, 0.300, 0.080) - 0.030, _reach(p, y, 0.540, 0.090, 0.540, 0.090) - 0.046), np.minimum(_reach(p, y, 0.560, 0.230, 0.560, 0.230) - 0.026, _reach(p, y, 0.420, 0.110, 0.420, 0.110) - 0.018))
        b = np.minimum(np.abs(_reach(p, y, -0.190, 0.780, -0.190, 0.780) - 0.074), np.abs(_reach(p, y, -0.020, 0.770, -0.020, 0.770) - 0.056))
        lamp = 1 * _past(a, 0) + 0.8 * _past(np.abs(t + 0.016), 0.005) + 0.8 * _past(b, 0.006) + 1.4 * _past(_reach(p, y, -0.045, 0.645, -0.045, 0.645), 0.018) + 1.2 * _past(_reach(p, y, 0.120, 0.555, 0.120, 0.555), 0.016) + 0.6 * _past(np.minimum(_reach(p, y, 0.070, 0.560, 0.180, 0.620), _reach(p, y, 0.070, 0.545, 0.190, 0.530)), 0.004) + 0.7 * _past(np.abs(_oval(p + 0.250, y - 0.240, 0.130, 0.150)), 0.005)
        return d, lamp
    if kind == 192:                                             # three wishes, and somebody with his arms folded
        p = np.where(b < 0.5, x, -x)
        t = np.minimum(_oval(p + 0.080, y - 0.110, 0.230, 0.085), _reach(p, y, 0.100, 0.110, 0.380, 0.210) - 0.026 - 0.060 * np.maximum(0.380 - p, 0))
        t = np.minimum(t, np.abs(_reach(p, y, -0.340, 0.140, -0.340, 0.140) - 0.070) - 0.015)
        t = np.minimum(t, np.maximum(np.abs(p + 0.080) - 0.110 + 0.500 * (0.020 - y), np.abs(y - 0.016) - 0.016))
        v = np.minimum(_reach(p, y, 0.385, 0.220, 0.460, 0.330) - 0.022, _reach(p, y, 0.460, 0.330, 0.330, 0.430) - 0.044)
        v = np.minimum(v, _reach(p, y, 0.330, 0.430, 0.110, 0.500) - 0.080)
        q = np.maximum(np.abs(p - 0.050) - 0.110 - 0.420 * np.maximum(y - 0.520, 0), np.abs(y - 0.650) - 0.160)
        q = np.minimum(q, np.minimum(_oval(p - 0.050, y - 0.900, 0.098, 0.105), _reach(p, y, 0.050, 1.050, 0.050, 1.050) - 0.040))
        q = np.minimum(q, np.minimum(_reach(p, y, -0.120, 0.770, -0.150, 0.620), _reach(p, y, 0.220, 0.770, 0.250, 0.620)) - 0.056)
        q = np.minimum(q, np.minimum(_reach(p, y, -0.150, 0.610, 0.170, 0.690), _reach(p, y, 0.250, 0.610, -0.070, 0.690)) - 0.046)
        d = np.minimum(np.minimum(t, v), q)
        a = np.minimum(_reach(p, y, -0.130, 0.600, 0.170, 0.690), _reach(p, y, 0.230, 0.600, -0.070, 0.690))
        lamp = 0.8 * _past(np.abs(a - 0.034), 0.005) * _past(np.abs(y - 0.640), 0.090) + 1.3 * _past(_reach(np.abs(p - 0.050), y, 0.036, 0.915, 0.036, 0.915), 0.013) + 0.9 * _past(_oval(p - 0.050, y - 0.835, 0.012, 0.040), 0) + 1.1 * _past(_reach(np.abs(p - 0.050), y, 0.104, 0.870, 0.104, 0.870), 0.015) + 0.9 * _past(np.abs(y - 1.008), 0.010) * _past(np.abs(p - 0.050), 0.040) + 0.9 * _past(np.abs(y - 0.120), 0.012) * _past(np.abs(p + 0.080), 0.190) + 0.6 * _past(np.abs(np.sin(30 * (y - 0.500 * p))), 0.200) * _past(v, -0.016) + 1.3 * _past(_reach(p, y, -0.080, 0.215, -0.080, 0.215), 0.020)
        return d, lamp
    if kind == 193:                                             # a bee, who should not be able to, and a flower that is counting on it
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.170, y - 0.720, 0.245, 0.150), _oval(p - 0.090, y - 0.740, 0.095, 0.095))
        q = np.minimum(q, _reach(p, y, -0.400, 0.700, -0.480, 0.680) - 0.014)
        q = np.minimum(q, np.minimum(_reach(p, y, 0.120, 0.810, 0.200, 0.910), _reach(p, y, 0.080, 0.820, 0.110, 0.930)) - 0.010)
        v = np.minimum(_oval(p + 0.260 + 0.450 * (y - 0.960), y - 0.960, 0.090, 0.175), _oval(p + 0.110 - 0.150 * (y - 0.940), y - 0.940, 0.080, 0.160))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.080, 0.600, -0.050, 0.510), _reach(p, y, -0.180, 0.590, -0.170, 0.490)), _reach(p, y, -0.280, 0.590, -0.300, 0.500)) - 0.012)
        t = np.minimum(_reach(p, y, 0.420, 0.000, 0.380, 0.330) - 0.018, _oval(p - 0.500 + 0.500 * (y - 0.130), y - 0.130, 0.110, 0.040))
        t = np.minimum(t, np.minimum(_oval(p - 0.280 - 0.500 * (y - 0.180), y - 0.180, 0.110, 0.040), 9))
        b = np.maximum(np.abs(_reach(p, y, 0.370, 0.440, 0.370, 0.440) - 0.100), 0)
        t = np.minimum(t, _reach(p, y, 0.370, 0.440, 0.370, 0.440) - 0.120 - 0.050 * np.sin(8 * np.arctan2(y - 0.440, p - 0.370)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1 * _past(np.abs(np.sin(17 * (p + 0.170))), 0.420) * _past(_oval(p + 0.170, y - 0.720, 0.225, 0.132), 0) + 1.4 * _past(_reach(p, y, 0.125, 0.760, 0.125, 0.760), 0.018) + 0.6 * _past(np.abs(_oval(p + 0.110 - 0.150 * (y - 0.940), y - 0.940, 0.050, 0.120)), 0.005) + 0.6 * _past(np.abs(_oval(p + 0.260 + 0.450 * (y - 0.960), y - 0.960, 0.058, 0.130)), 0.005) + 1.2 * _past(_reach(p, y, 0.370, 0.440, 0.370, 0.440), 0.052) + 0.6 * _past(np.abs(b), 0.005)
        return d, lamp
    if kind == 194:                                             # two on the trapeze, and nobody holding either of them just now
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_reach(p, y, -0.620, 1.180, -0.520, 0.860), _reach(p, y, -0.380, 1.180, -0.330, 0.860)) - 0.009
        q = np.minimum(q, _reach(p, y, -0.545, 0.850, -0.305, 0.850) - 0.015)
        v = np.minimum(np.minimum(_reach(p, y, -0.490, 0.860, -0.440, 0.760), _reach(p, y, -0.360, 0.860, -0.390, 0.760)) - 0.034, _reach(p, y, -0.415, 0.780, -0.330, 0.560) - 0.062)
        v = np.minimum(v, _oval(p + 0.290, y - 0.455, 0.056, 0.064))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.330, 0.540, -0.200, 0.500), _reach(p, y, -0.200, 0.500, -0.080, 0.540)) - 0.021)
        t = np.minimum(_reach(p, y, 0.200, 0.560, 0.380, 0.490) - 0.060, _oval(p - 0.105, y - 0.600, 0.054, 0.060))
        t = np.minimum(t, np.minimum(_reach(p, y, 0.200, 0.590, 0.110, 0.690), _reach(p, y, 0.110, 0.690, 0.000, 0.660)) - 0.020)
        t = np.minimum(t, np.minimum(_reach(p, y, 0.380, 0.490, 0.500, 0.400), np.minimum(_reach(p, y, 0.500, 0.400, 0.660, 0.420), _reach(p, y, 0.400, 0.480, 0.620, 0.520))) - 0.030)
        d = np.minimum(np.minimum(q, v), t)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.520, 1.180, 0.640, 0.900), _reach(p, y, 0.330, 1.180, 0.470, 0.850)) - 0.008)
        d = np.minimum(d, _reach(p, y, 0.450, 0.838, 0.660, 0.912) - 0.014)
        d = np.minimum(d, np.minimum(np.maximum(np.abs(y - 0.170 - 0.090 * p * p) - 0.012, np.abs(p) - 0.560), np.minimum(_reach(np.abs(p), y, 0.560, 0.000, 0.560, 0.260), _reach(np.abs(p), y, 0.560, 0.190, 0.640, 0.000)) - 0.012))
        lamp = 0.9 * _past(np.abs(np.sin(60 * (y + 0.390 * p))), 0.350) * _past(np.minimum(v + 0.020, t + 0.018), 0) + 1 * _past(np.abs(np.sin(48 * p)), 0.200) * _past(np.abs(y - 0.120), 0.042) * _past(np.abs(p), 0.550) + 1.3 * _past(np.minimum(_reach(p, y, -0.620, 1.190, -0.620, 1.190), np.minimum(_reach(p, y, -0.380, 1.190, -0.380, 1.190), np.minimum(_reach(p, y, 0.330, 1.190, 0.330, 1.190), _reach(p, y, 0.520, 1.190, 0.520, 1.190)))), 0.020)
        return d, lamp
    if kind == 195:                                             # a caterpillar on a toadstool, with a question
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(_oval(p, y - 0.400, 0.560, 0.260), 0.400 - y), np.maximum(np.abs(p - 0.050 * np.sin(6 * y)) - 0.085 - 0.120 * np.maximum(0.120 - y, 0), np.abs(y - 0.200) - 0.210))
        v = np.minimum(_oval(p + 0.310, y - 0.690, 0.110, 0.100), np.minimum(_oval(p + 0.150, y - 0.735, 0.110, 0.105), np.minimum(_oval(p - 0.010, y - 0.755, 0.110, 0.110), _oval(p - 0.160, y - 0.790, 0.105, 0.110))))
        v = np.minimum(v, np.minimum(_oval(p - 0.240, y - 0.900, 0.095, 0.100), _oval(p - 0.250, y - 1.040, 0.118, 0.110)))
        v = np.minimum(v, np.minimum(_reach(p, y, 0.210, 1.120, 0.140, 1.230), _reach(p, y, 0.290, 1.130, 0.320, 1.245)) - 0.011)
        v = np.minimum(v, np.minimum(_reach(p, y, 0.140, 1.235, 0.140, 1.235), _reach(p, y, 0.320, 1.250, 0.320, 1.250)) - 0.024)
        t = np.minimum(_reach(p, y, 0.330, 0.980, 0.520, 0.900) - 0.013, np.maximum(np.abs(p - 0.545) - 0.042, np.abs(y - 0.915) - 0.052))
        t = np.minimum(t, _reach(p, y, 0.300, 0.880, 0.440, 0.920) - 0.017)
        t = np.minimum(t, np.minimum(_oval(p - 0.550, y - 1.060, 0.045, 0.036), np.minimum(_oval(p - 0.600, y - 1.160, 0.062, 0.046), _oval(p - 0.530, y - 1.270, 0.085, 0.056))))
        d = np.minimum(np.minimum(q, v), t)
        a = np.minimum(np.minimum(_oval(p + 0.330, y - 0.510, 0.070, 0.050), _oval(p + 0.110, y - 0.560, 0.080, 0.055)), np.minimum(_oval(p - 0.140, y - 0.500, 0.070, 0.048), _oval(p - 0.360, y - 0.500, 0.056, 0.040)))
        b = np.minimum(np.minimum(_reach(p, y, -0.310, 0.690, -0.310, 0.690), _reach(p, y, -0.150, 0.735, -0.150, 0.735)), np.minimum(_reach(p, y, 0.010, 0.755, 0.010, 0.755), np.minimum(_reach(p, y, 0.160, 0.790, 0.160, 0.790), _reach(p, y, 0.240, 0.900, 0.240, 0.900))))
        lamp = 1.2 * _past(a, 0) + 0.9 * _past(np.abs(b - 0.052), 0.010) + 1.3 * _past(np.minimum(_reach(p, y, 0.290, 1.060, 0.290, 1.060), _reach(p, y, 0.215, 1.065, 0.215, 1.065)), 0.020) + 0.9 * _past(_reach(p, y, 0.225, 0.995, 0.310, 1.000), 0.007) + 1.5 * _past(np.abs(y - 0.958), 0.012) * _past(np.abs(p - 0.545), 0.036) + 0.7 * _past(np.abs(np.sin(44 * p)), 0.220) * _past(np.abs(y - 0.424), 0.018) * _past(np.abs(p), 0.500)
        return d, lamp
    if kind == 196:                                             # somebody taking a photograph, who would like you to hold still
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p - 0.130) - 0.130, np.abs(y - 0.760) - 0.130), np.maximum(np.abs(p - 0.330) - 0.080, np.abs(y - 0.760) - 0.105 + 0.012 * np.abs(np.sin(70 * p))))
        q = np.minimum(q, np.maximum(np.abs(p - 0.440) - 0.036, np.abs(y - 0.760) - 0.070))
        q = np.minimum(q, np.minimum(_reach(p, y, 0.150, 0.630, 0.150, 0.000), np.minimum(_reach(p, y, 0.120, 0.630, -0.060, 0.000), _reach(p, y, 0.180, 0.630, 0.380, 0.000))) - 0.016)
        v = np.maximum(np.maximum(-0.360 - 0.140 * np.maximum(0.800 - y, 0) - p, p - 0.080), np.maximum(y - 0.900 + 1.400 * np.maximum(-0.150 - p, 0) * np.maximum(-0.150 - p, 0), 0.500 + 0.100 * np.sin(26 * p) * 0.300 - y))
        v = np.minimum(v, _reach(p, y, -0.330, 0.540, -0.390, 0.330) - 0.075)
        v = np.minimum(v, np.minimum(_reach(p, y, -0.360, 0.330, -0.240, 0.170), np.minimum(_reach(p, y, -0.240, 0.170, -0.280, 0.020), _reach(p, y, -0.430, 0.330, -0.500, 0.020))) - 0.042)
        v = np.minimum(v, np.minimum(_oval(p + 0.235, y - 0.018, 0.075, 0.030), _oval(p + 0.455, y - 0.018, 0.075, 0.030)))
        t = np.minimum(_reach(p, y, -0.200, 0.700, -0.120, 1.060) - 0.024, np.maximum(np.abs(y - 1.090) - 0.018, np.abs(p + 0.110) - 0.150))
        d = np.minimum(np.minimum(q, v), t)
        b = 0.090 + 0.050 * np.abs(np.sin(4 * np.arctan2(y - 1.150, p + 0.110)))
        lamp = 1.4 * _past(_reach(p, y, -0.110, 1.150, -0.110, 1.150), b) * _past(1.106, y) + 1.4 * _past(np.abs(p - 0.462), 0.010) * _past(np.abs(y - 0.760), 0.050) + 0.7 * _past(np.abs(np.sin(75 * p)), 0.240) * _past(np.abs(p - 0.330), 0.070) * _past(np.abs(y - 0.760), 0.084) + 0.7 * _past(np.abs(np.maximum(np.abs(p - 0.130) - 0.100, np.abs(y - 0.760) - 0.100)), 0.005)
        return d, lamp
    if kind == 197:                                             # a fish with a lamp, and all its own teeth
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        q = _oval(p + 0.080, y - 0.520, 0.440, 0.340)
        q = np.maximum(q, 0.620 * (p - 0.050) - np.abs(y - 0.480 - 0.100 * p))
        v = np.minimum(_oval(p + 0.560, y - 0.520, 0.110, 0.060), np.maximum(np.maximum(-0.700 - p, p + 0.540), np.abs(y - 0.520) - 0.080 + 1.050 * np.minimum(p + 0.540, 0)))
        v = np.minimum(v, np.maximum(_oval(p + 0.170, y - 0.850, 0.250, 0.150), 0.040 * np.abs(np.sin(22 * p)) + y - 0.950))
        v = np.minimum(v, np.maximum(_oval(p + 0.100, y - 0.180, 0.150, 0.100), 0.100 + 0.030 * np.abs(np.sin(26 * p)) - y))
        t = np.minimum(_reach(p, y, 0.060, 0.840, 0.120, 1.060), np.minimum(_reach(p, y, 0.120, 1.060, 0.300, 1.160), np.minimum(_reach(p, y, 0.300, 1.160, 0.470, 1.080), _reach(p, y, 0.470, 1.080, 0.510, 0.940)))) - 0.014
        t = np.minimum(t, _reach(p, y, 0.515, 0.880, 0.515, 0.880) - 0.070)
        a = 0.480 + 0.100 * p
        b = np.abs(np.sin(38 * p))
        s = 0.620 * (p - 0.050)
        t = np.minimum(t, np.maximum(np.maximum(np.abs(p - 0.230) - 0.130, _oval(p + 0.080, y - 0.520, 0.440, 0.340)), np.abs(np.abs(y - a) - s) - 0.052 * b))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.6 * _past(_reach(p, y, 0.515, 0.880, 0.515, 0.880), 0.056) + 1.2 * _past(_reach(p, y, 0.090, 0.690, 0.090, 0.690), 0.046) - 1.2 * _past(_reach(p, y, 0.105, 0.690, 0.105, 0.690), 0.020) + 0.8 * _past(np.maximum(np.maximum(np.abs(p - 0.230) - 0.130, _oval(p + 0.080, y - 0.520, 0.440, 0.340)), np.abs(np.abs(y - a) - s) - 0.040 * b), -0.006) + 0.8 * _past(np.minimum(_reach(p, y, -0.080, 0.480, -0.080, 0.480), np.minimum(_reach(p, y, -0.200, 0.500, -0.200, 0.500), np.minimum(_reach(p, y, -0.320, 0.515, -0.320, 0.515), _reach(p, y, -0.430, 0.520, -0.430, 0.520)))), 0.016)
        return d, lamp
    if kind == 198:                                             # a toaster, and two that are done
        p = np.where(b < 0.5, x, -x)
        q = np.maximum(np.maximum(np.abs(p) - 0.420, np.abs(y - 0.350) - 0.250), np.minimum(1, np.abs(p) - 0.420 + np.maximum(y - 0.480, 0) * 0.800))
        q = np.minimum(q, np.maximum(np.abs(p) - 0.460, np.abs(y - 0.080) - 0.038))
        q = np.minimum(q, np.minimum(_oval(np.abs(p) - 0.330, y - 0.020, 0.060, 0.034), np.maximum(np.abs(p - 0.470) - 0.050, np.abs(y - 0.430) - 0.026)))
        v = np.minimum(np.maximum(np.abs(p + 0.170 - 0.100 * (y - 0.900)) - 0.150, np.abs(y - 0.830) - 0.160), np.minimum(_oval(p + 0.235 - 0.100 * (y - 0.900), y - 0.980, 0.110, 0.078), _oval(p + 0.080 - 0.100 * (y - 0.900), y - 0.980, 0.110, 0.078)))
        t = np.minimum(np.maximum(np.abs(p - 0.195 + 0.140 * (y - 1.000)) - 0.150, np.abs(y - 0.990) - 0.150), np.minimum(_oval(p - 0.120 + 0.140 * (y - 1.000), y - 1.130, 0.110, 0.078), _oval(p - 0.270 + 0.140 * (y - 1.000), y - 1.130, 0.110, 0.078)))
        d = np.minimum(np.minimum(q, v), t)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.450, 0.090, -0.580, 0.040), _reach(p, y, -0.580, 0.040, -0.700, 0.110)) - 0.013)
        a = np.maximum(np.abs(p) - 0.290, np.abs(y - 0.330) - 0.130)
        b = np.minimum(np.maximum(np.abs(p - 0.150 + 0.140 * (y - 1.000)) - 0.012, np.abs(y - 0.720) - 0.050), np.maximum(np.abs(p - 0.240 + 0.140 * (y - 1.000)) - 0.012, np.abs(y - 0.720) - 0.050))
        d = np.minimum(d, b)
        lamp = 1.4 * _past(np.abs(y - 0.612), 0.012) * _past(np.abs(np.abs(p) - 0.185), 0.135) + 0.8 * _past(np.abs(a), 0.006) + 0.9 * _past(np.abs(np.sin(16 * (p + y))), 0.150) * _past(a, -0.020) + 0.9 * _past(np.abs(v + 0.030), 0.006) + 0.9 * _past(np.abs(t + 0.030), 0.006) + 1.1 * _past(_oval(p + 0.150, y - 0.870, 0.056, 0.036), 0) + 1 * _past(b, -0.004)
        return d, lamp
    if kind == 199:                                             # a flytrap, being very patient, and a fly, being very interested
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_reach(p, y, 0.000, 0.000, -0.080, 0.300), np.minimum(_reach(p, y, -0.080, 0.300, -0.030, 0.560), _reach(p, y, 0.000, 0.060, 0.260, 0.260))) - 0.028
        q = np.minimum(q, np.minimum(_reach(p, y, 0.260, 0.260, 0.400, 0.460), _reach(p, y, 0.000, 0.060, -0.360, 0.230)) - 0.024)
        q = np.minimum(q, np.minimum(_oval(p + 0.230, y - 0.080, 0.260, 0.050), _oval(p - 0.230, y - 0.070, 0.260, 0.046)))
        v = np.maximum(_oval(p + 0.020, y - 0.780, 0.310, 0.250), 0.640 * (p + 0.170) - np.abs(y - 0.780 + 0.250 * p))
        t = np.maximum(_oval(p - 0.440, y - 0.560, 0.150, 0.130), 0.020 + 0.300 * (p - 0.380) - np.abs(y - 0.560))
        t = np.minimum(t, np.maximum(_oval(p + 0.440, y - 0.310, 0.130, 0.110), 0.020 + 0.300 * (-0.390 - p) - np.abs(y - 0.310)))
        a = 0.780 - 0.250 * p
        b = 0.640 * (p + 0.170)
        s = np.maximum(np.abs(p - 0.120) - 0.150, np.abs(np.abs(y - a) - b + 0.020) - 0.070 * np.abs(np.sin(27 * p)))
        d = np.minimum(np.minimum(q, v), np.minimum(t, s))
        d = np.minimum(d, np.minimum(_oval(p - 0.460, y - 0.900, 0.052, 0.036), np.minimum(_oval(p - 0.430, y - 0.955, 0.024, 0.044), _oval(p - 0.490, y - 0.955, 0.024, 0.044))))
        lamp = 1 * _past(s, -0.008) + 0.7 * _past(np.abs(v + 0.026), 0.005) + 1 * _past(np.minimum(_reach(p, y, -0.130, 0.890, -0.130, 0.890), np.minimum(_reach(p, y, -0.200, 0.800, -0.200, 0.800), np.minimum(_reach(p, y, -0.150, 0.690, -0.150, 0.690), _reach(p, y, -0.020, 0.930, -0.020, 0.930)))), 0.018) + 1.2 * _past(np.minimum(_oval(p - 0.430, y - 0.960, 0.014, 0.032), _oval(p - 0.490, y - 0.960, 0.014, 0.032)), 0) + 0.7 * _past(np.abs(t + 0.022), 0.005)
        return d, lamp
    if kind == 200:                                             # a chest with the lid up, that was buried and is not now
        p = np.where(b < 0.5, x, -x)
        q = np.maximum(np.abs(p) - 0.440, np.abs(y - 0.230) - 0.170)
        v = np.maximum(_oval(p, y - 0.560, 0.480, 0.270), 0.560 + 0.080 * p - y)
        v = np.minimum(v, np.minimum(_reach(p, y, -0.440, 0.400, -0.450, 0.580), _reach(p, y, 0.440, 0.400, 0.440, 0.540)) - 0.014)
        t = np.minimum(_oval(p + 0.180, y - 0.400, 0.220, 0.085), np.minimum(_oval(p - 0.160, y - 0.400, 0.240, 0.100), _oval(p, y - 0.430, 0.150, 0.085)))
        t = np.minimum(t, np.minimum(_oval(p - 0.560, y - 0.050, 0.200, 0.075), _oval(p + 0.580, y - 0.040, 0.150, 0.060)))
        t = np.minimum(t, np.minimum(_reach(p, y, -0.640, 0.060, -0.560, 0.620) - 0.017, np.minimum(_reach(p, y, -0.620, 0.630, -0.500, 0.610) - 0.017, np.maximum(np.abs(p + 0.655 - 0.140 * (y - 0.060)) - 0.070 - 0.200 * np.minimum(y, 0), np.abs(y - 0.080) - 0.090))))
        d = np.minimum(np.minimum(q, v), t)
        a = np.abs(np.sin(34 * p)) + np.abs(np.sin(41 * y + 5 * p))
        lamp = 1.2 * _past(a, 0.900) * _past(np.minimum(_oval(p + 0.180, y - 0.400, 0.210, 0.078), np.minimum(_oval(p - 0.160, y - 0.400, 0.230, 0.092), _oval(p, y - 0.430, 0.140, 0.078))), 0) * _past(0.400, y) + 0.9 * _past(np.abs(np.abs(p) - 0.290), 0.020) * _past(q, -0.008) + 0.9 * _past(np.abs(np.abs(p) - 0.290), 0.020) * _past(v, -0.012) + 1.4 * _past(np.maximum(np.abs(p) - 0.055, np.abs(y - 0.340) - 0.055), 0) - 1.4 * _past(np.minimum(_reach(p, y, 0.000, 0.350, 0.000, 0.350) - 0.006, np.maximum(np.abs(p) - 0.007, np.abs(y - 0.325) - 0.020)), 0.010) + 0.8 * _past(np.abs(v + 0.026), 0.006) * _past(0.590, y) + 1.2 * _past(np.minimum(_reach(p, y, 0.500, 0.105, 0.500, 0.105), np.minimum(_reach(p, y, 0.600, 0.090, 0.600, 0.090), _reach(p, y, -0.500, 0.075, -0.500, 0.075))), 0.022)
        return d, lamp
    if kind == 201:                                             # somebody at sea in the bath, with a sail up
        p = np.where(b < 0.5, x, -x)
        q = np.maximum(_oval(p, y - 0.390, 0.530, 0.330), y - 0.390)
        q = np.minimum(q, np.maximum(np.abs(y - 0.395) - 0.026, np.abs(p) - 0.580))
        q = np.minimum(q, np.minimum(_reach(np.abs(p), y, 0.290, 0.130, 0.350, 0.040) - 0.026, _oval(np.abs(p) - 0.385, y - 0.018, 0.060, 0.030)))
        q = np.minimum(q, np.minimum(_reach(p, y, -0.540, 0.390, -0.540, 0.900), np.minimum(_reach(p, y, -0.540, 0.900, -0.480, 0.950), _reach(p, y, -0.480, 0.950, -0.400, 0.900))) - 0.014)
        q = np.minimum(q, np.maximum(np.abs(p + 0.385 + 0.300 * (y - 0.880)) - 0.060 - 0.700 * (0.900 - y), np.abs(y - 0.870) - 0.028))
        v = _reach(p, y, 0.100, 0.340, 0.100, 1.200) - 0.015
        v = np.minimum(v, np.maximum(np.maximum(p - 0.080, 0.540 - y), np.maximum(y - 1.150 - 0.900 * p, 0.050 * np.sin(5 * (y - 0.480)) - 0.270 - p)))
        t = np.minimum(_oval(p - 0.360, y - 0.560, 0.075, 0.085), np.minimum(_reach(p, y, 0.360, 0.500, 0.370, 0.360) - 0.066, np.maximum(np.abs(p - 0.350) - 0.100, np.abs(y - 0.650) - 0.020)))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p - 0.360) - 0.066, np.abs(y - 0.690) - 0.040), _reach(p, y, 0.330, 0.460, 0.180, 0.480) - 0.020))
        d = np.minimum(np.minimum(q, v), t)
        d = np.minimum(d, np.minimum(np.minimum(_reach(p, y, -0.200, 0.440, -0.200, 0.440) - 0.070, _reach(p, y, -0.300, 0.440, -0.300, 0.440) - 0.055), np.minimum(_reach(p, y, -0.110, 0.450, -0.110, 0.450) - 0.050, np.minimum(_reach(p, y, 0.200, 0.440, 0.200, 0.440) - 0.055, _reach(p, y, 0.500, 0.450, 0.500, 0.450) - 0.056))))
        a = np.maximum(np.maximum(p - 0.080, 0.540 - y), np.maximum(y - 1.150 - 0.900 * p, 0.050 * np.sin(5 * (y - 0.480)) - 0.270 - p))
        lamp = 0.9 * _past(np.abs(np.sin(17 * y)), 0.240) * _past(a, -0.014) + 0.8 * _past(np.abs(y - 0.345), 0.007) * _past(np.abs(p), 0.500) + 1 * _past(np.abs(y - 0.665), 0.008) * _past(np.abs(p - 0.360), 0.064) + 1.2 * _past(_reach(p, y, 0.330, 0.570, 0.330, 0.570), 0.012) + 0.9 * _past(np.minimum(np.abs(_reach(p, y, -0.200, 0.440, -0.200, 0.440) - 0.054), np.minimum(np.abs(_reach(p, y, -0.300, 0.440, -0.300, 0.440) - 0.040), np.minimum(np.abs(_reach(p, y, 0.200, 0.440, 0.200, 0.440) - 0.040), np.abs(_reach(p, y, 0.500, 0.450, 0.500, 0.450) - 0.041)))), 0.005) + 0.8 * _past(np.abs(np.sin(26 * y + 3 * p)), 0.300) * _past(np.abs(np.abs(p + 0.385 + 0.200 * (y - 0.800)) - 0.030), 0.005) * _past(np.abs(y - 0.680), 0.140)
        return d, lamp
    if kind == 202:                                             # a mole in a hat with a lamp on it, up for a moment
        p = np.where(b < 0.5, x, -x)
        q = np.maximum(_oval(p, y, 0.620, 0.260) - 0.012 * np.sin(40 * p), 0 - y)
        v = np.minimum(_oval(p, y - 0.400, 0.230, 0.300), _oval(p - 0.030, y - 0.680, 0.190, 0.165))
        v = np.minimum(v, np.minimum(_reach(p, y, 0.100, 0.670, 0.300, 0.640) - 0.060 + 0.120 * np.maximum(p - 0.150, 0), _oval(p - 0.310, y - 0.645, 0.036, 0.032)))
        v = np.minimum(v, np.maximum(_oval(p, y - 0.765, 0.200, 0.165), 0.765 - y))
        v = np.minimum(v, np.maximum(np.abs(y - 0.770) - 0.018, np.abs(p - 0.030) - 0.245))
        v = np.minimum(v, np.maximum(np.abs(p - 0.180) - 0.034, np.abs(y - 0.850) - 0.042))
        t = np.minimum(_reach(p, y, -0.180, 0.480, -0.330, 0.560), _reach(p, y, -0.330, 0.560, -0.380, 0.700)) - 0.044
        t = np.minimum(t, _reach(p, y, -0.330, 0.380, -0.450, 1.080) - 0.016)
        t = np.minimum(t, np.maximum(np.abs(y - 1.060 - 0.160 * (p + 0.450) + 1.300 * (p + 0.450) * (p + 0.450)) - 0.026 + 0.050 * np.abs(p + 0.450), np.abs(p + 0.450) - 0.230))
        t = np.minimum(t, np.minimum(_reach(p, y, 0.170, 0.440, 0.330, 0.330) - 0.040, np.minimum(_oval(p - 0.400, y - 0.300, 0.040, 0.024), np.minimum(_oval(p - 0.390, y - 0.340, 0.040, 0.022), _oval(p - 0.370, y - 0.270, 0.026, 0.034)))))
        d = np.minimum(np.minimum(q, v), t)
        b = np.maximum(np.abs(y - 0.850 + 0.120 * (p - 0.220)) - 0.020 - 0.190 * (p - 0.210), np.maximum(0.225 - p, p - 0.700))
        lamp = 1.5 * _past(np.maximum(np.abs(p - 0.205) - 0.010, np.abs(y - 0.850) - 0.036), 0) + 0.35 * _past(b, 0) + 1.1 * _past(np.abs(_reach(p, y, 0.130, 0.700, 0.130, 0.700) - 0.034), 0.006) + 0.8 * _past(_reach(p, y, 0.060, 0.705, -0.100, 0.720), 0.006) + 1 * _past(np.abs(np.sin(37 * p + 9 * y)) + np.abs(np.sin(43 * y + 5 * p)), 0.260) * _past(q, -0.020) + 0.8 * _past(np.abs(y - 0.770), 0.006) * _past(np.abs(p - 0.030), 0.230)
        return d, lamp
    if kind == 203:                                             # a dolphin going through a hoop, out over the water
        p = np.where(b < 0.5, x, -x)
        a = p + 0.020
        q = y - 0.720 + 1.050 * a * a
        v = np.maximum(np.abs(q) - 0.135 * np.sqrt(np.maximum(1 - a * a / 0.250, 0)) - 0.004, np.abs(a) - 0.500)
        v = np.minimum(v, _reach(p, y, 0.430, 0.500, 0.580, 0.330) - 0.034)
        v = np.minimum(v, np.maximum(np.maximum(q - 0.170 + 0.900 * (a + 0.050), 0.080 - q), np.maximum(-0.160 - a, a - 0.040)))
        v = np.minimum(v, np.minimum(_reach(p, y, 0.140, 0.590, 0.050, 0.430), _reach(p, y, 0.180, 0.580, 0.070, 0.440)) - 0.026)
        v = np.minimum(v, np.minimum(_reach(p, y, -0.490, 0.460, -0.560, 0.330) - 0.030, np.minimum(_reach(p, y, -0.560, 0.330, -0.700, 0.330), _reach(p, y, -0.560, 0.330, -0.560, 0.170)) - 0.027))
        t = np.abs(_oval(p - 0.040, y - 0.700, 0.120, 0.400)) - 0.016
        t = np.maximum(t, 0 - v + 0.020 - 9 * np.maximum(0.040 - p, 0))
        t = np.minimum(t, _reach(p, y, 0.040, 1.090, 0.040, 1.250) - 0.010)
        d = np.minimum(v, t)
        d = np.minimum(d, np.minimum(_reach(p, y, -0.560, 0.080, -0.560, 0.080) - 0.024, np.minimum(_reach(p, y, -0.660, 0.140, -0.660, 0.140) - 0.018, np.minimum(_reach(p, y, -0.480, 0.110, -0.480, 0.110) - 0.018, _reach(p, y, -0.600, 0.020, -0.600, 0.020) - 0.028))))
        b = np.abs(np.sin(6 * np.arctan2((y - 0.700) / 0.400, (p - 0.040) / 0.120)))
        lamp = 1.2 * _past(b, 0.450) * _past(np.abs(_oval(p - 0.040, y - 0.700, 0.120, 0.400)), 0.010) * _past(t, 0) + 1.3 * _past(_reach(p, y, 0.365, 0.600, 0.365, 0.600), 0.015) + 0.8 * _past(np.abs(q + 0.050), 0.006) * _past(np.abs(a - 0.020), 0.380) + 0.8 * _past(_reach(p, y, 0.430, 0.480, 0.560, 0.335), 0.006) + 1 * _past(np.minimum(_reach(p, y, -0.560, 0.080, -0.560, 0.080), np.minimum(_reach(p, y, -0.660, 0.140, -0.660, 0.140), _reach(p, y, -0.480, 0.110, -0.480, 0.110))), 0.012)
        return d, lamp
    if kind == 204:                                             # somebody in the curl of a wave, for as long as it lasts
        p = np.where(b < 0.5, x, -x)
        q = np.maximum(_oval(p + 0.060, y - 0.360, 0.720, 0.660), 0 - np.minimum(_oval(p + 0.200, y - 0.420, 0.500, 0.460), np.maximum(0 - p - 0.120, y - 0.520 + 0.500 * p) + 0.020))
        q = np.maximum(q, 0 - y)
        q = np.minimum(q, np.maximum(y - 0.100 - 0.050 * np.sin(9 * p), np.abs(p) - 0.700))
        v = np.minimum(_reach(p, y, -0.300, 0.150, 0.180, 0.250) - 0.026, np.maximum(_reach(p, y, 0.160, 0.246, 0.250, 0.300) - 0.022, 0 - 1))
        t = np.minimum(_oval(p + 0.030, y - 0.780, 0.062, 0.068), _reach(p, y, -0.040, 0.690, -0.090, 0.480) - 0.060)
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, -0.080, 0.460, 0.040, 0.380), _reach(p, y, 0.040, 0.380, 0.020, 0.230)), np.minimum(_reach(p, y, -0.110, 0.460, -0.200, 0.340), _reach(p, y, -0.200, 0.340, -0.160, 0.190))) - 0.038)
        t = np.minimum(t, np.minimum(_reach(p, y, -0.050, 0.660, 0.200, 0.640), _reach(p, y, -0.060, 0.660, -0.280, 0.600)) - 0.024)
        d = np.minimum(np.minimum(q, v), t)
        a = _oval(p + 0.060, y - 0.360, 0.720, 0.660)
        lamp = 0.9 * _past(np.abs(a + 0.040), 0.007) * _past(0.300, y) + 0.8 * _past(np.abs(a + 0.090), 0.006) * _past(q, -0.010) * _past(0.180, y) + 0.7 * _past(np.abs(a + 0.140), 0.005) * _past(q, -0.010) * _past(0.180, y) + 1.2 * _past(_reach(p, y, -0.280, 0.154, 0.180, 0.250), 0.007) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -0.440, 0.900, -0.440, 0.900), _reach(p, y, -0.520, 0.780, -0.520, 0.780)), np.minimum(_reach(p, y, -0.340, 0.960, -0.340, 0.960), np.minimum(_reach(p, y, -0.500, 0.690, -0.500, 0.690), _reach(p, y, -0.420, 0.840, -0.420, 0.840)))), 0.018) + 1 * _past(np.abs(y - 0.540), 0.010) * _past(t, -0.008)
        return d, lamp
    if kind == 205:                                             # somebody leaving a cannon, as agreed
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_reach(p, y, -0.420, 0.300, -0.050, 0.560) - 0.130 - 0.040 * _past(0.480, y), _oval(p + 0.440, y - 0.290, 0.170, 0.170))
        q = np.minimum(q, np.abs(_reach(p, y, -0.300, 0.200, -0.300, 0.200) - 0.170) - 0.030)
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.300, 0.370, -0.300, 0.030), _reach(p, y, -0.470, 0.200, -0.130, 0.200)), np.minimum(_reach(p, y, -0.420, 0.320, -0.180, 0.080), _reach(p, y, -0.420, 0.080, -0.180, 0.320))) - 0.012)
        q = np.minimum(q, _reach(p, y, -0.300, 0.150, -0.700, 0.030) - 0.040)
        v = np.minimum(_reach(p, y, 0.300, 0.840, 0.460, 0.950) - 0.062, _oval(p - 0.565, y - 1.035, 0.070, 0.070))
        v = np.minimum(v, np.minimum(_reach(p, y, 0.480, 0.980, 0.700, 1.060), _reach(p, y, 0.480, 0.940, 0.660, 0.900)) - 0.024)
        v = np.minimum(v, np.minimum(_reach(p, y, 0.290, 0.850, 0.080, 0.740), _reach(p, y, 0.310, 0.810, 0.130, 0.660)) - 0.034)
        v = np.minimum(v, np.maximum(np.maximum(_reach(p, y, 0.420, 0.960, 0.200, 0.930) - 0.016 - 0.250 * np.maximum(0.420 - p, 0), 0.160 - p), p - 0.440))
        d = np.minimum(q, v)
        b = np.abs(np.sin(5 * np.arctan2(y - 0.640, p - 0.080)))
        t = _reach(p, y, 0.080, 0.640, 0.080, 0.640)
        d = np.minimum(d, np.minimum(_reach(p, y, 0.010, 0.760, 0.010, 0.760) - 0.060, np.minimum(_reach(p, y, 0.130, 0.540, 0.130, 0.540) - 0.054, _reach(p, y, 0.210, 0.600, 0.210, 0.600) - 0.036)))
        lamp = 1.3 * _past(t, 0.070 + 0.070 * b) * _past(0.050, t) + 1 * _past(np.abs(p + 0.710 * (y - 0.640) + 0.020), 0.016) * _past(_reach(p, y, -0.420, 0.300, -0.050, 0.560), 0.140) + 0.9 * _past(np.abs(p + 0.710 * (y - 0.440) + 0.230), 0.014) * _past(_reach(p, y, -0.420, 0.300, -0.050, 0.560), 0.120) + 1.2 * _past(np.maximum(np.abs(_reach(p, y, 0.565, 1.035, 0.565, 1.035) - 0.040), 0), 0.007) + 0.9 * _past(np.abs(np.sin(40 * (p + 0.7 * y))), 0.300) * _past(_reach(p, y, 0.300, 0.840, 0.460, 0.950), 0.050) + 0.8 * _past(np.abs(_reach(p, y, -0.300, 0.200, -0.300, 0.200) - 0.170), 0.008)
        return d, lamp
    if kind == 206:                                             # a lady in a helmet with horns on, who has not finished
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p) - 0.190 - 0.260 * np.maximum(0.560 - y, 0), np.abs(y - 0.290) - 0.290), _oval(p, y - 0.640, 0.240, 0.170))
        v = np.minimum(_oval(p, y - 0.900, 0.112, 0.122), np.abs(p) - 0.060 + 10 * np.maximum(np.abs(y - 0.780) - 0.060, 0))
        v = np.minimum(v, np.maximum(_oval(p, y - 0.960, 0.135, 0.120), 0.955 - y))
        v = np.minimum(v, np.maximum(np.abs(y - 0.960) - 0.018, np.abs(p) - 0.150))
        v = np.minimum(v, np.minimum(_reach(np.abs(p), y, 0.120, 1.000, 0.230, 1.020) - 0.034, _reach(np.abs(p), y, 0.230, 1.020, 0.290, 1.170) - 0.024))
        v = np.minimum(v, _reach(np.abs(p), y, 0.130, 0.900, 0.190, 0.560) - 0.028)
        t = np.minimum(_reach(p, y, -0.200, 0.700, -0.420, 0.760), _reach(p, y, -0.420, 0.760, -0.560, 0.960)) - 0.040
        t = np.minimum(t, np.minimum(_reach(p, y, 0.200, 0.700, 0.360, 0.560), _reach(p, y, 0.360, 0.560, 0.480, 0.720)) - 0.040)
        t = np.minimum(t, _reach(p, y, 0.480, 0.000, 0.480, 1.180) - 0.013)
        t = np.minimum(t, np.maximum(np.abs(p - 0.480) - 0.040 * (1.300 - y) / 0.130, np.abs(y - 1.230) - 0.066))
        t = np.minimum(t, _oval(p - 0.270, y - 0.360, 0.150, 0.150))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.3 * _past(_oval(p, y - 0.855, 0.040, 0.050), 0) + 1 * _past(np.minimum(_reach(np.abs(p), y, 0.045, 0.920, 0.045, 0.920), _reach(np.abs(p), y, 0.045, 0.920, 0.045, 0.920)), 0.013) + 0.9 * _past(np.abs(y - 0.960), 0.008) * _past(np.abs(p), 0.140) + 1 * _past(np.abs(_reach(np.abs(p), y, 0.105, 0.640, 0.105, 0.640) - 0.066), 0.008) + 0.8 * _past(np.abs(_reach(np.abs(p), y, 0.105, 0.640, 0.105, 0.640) - 0.030), 0.007) + 0.9 * _past(np.abs(_reach(p, y, 0.270, 0.360, 0.270, 0.360) - 0.110), 0.009) + 1.1 * _past(_reach(p, y, 0.270, 0.360, 0.270, 0.360), 0.034) + 0.7 * _past(np.abs(np.sin(26 * p / (1 + 1.2 * np.maximum(0.560 - y, 0)))), 0.150) * _past(y, 0.420) * _past(q, -0.012) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -0.280, 1.060, -0.280, 1.060), _reach(p, y, -0.440, 1.160, -0.440, 1.160)), _reach(p, y, 0.300, 0.960, 0.300, 0.960)), 0.026) + 1 * _past(np.minimum(np.minimum(_reach(p, y, -0.258, 1.060, -0.258, 1.180), _reach(p, y, -0.418, 1.160, -0.418, 1.270)), _reach(p, y, 0.322, 0.960, 0.322, 1.080)), 0.007)
        return d, lamp
    if kind == 207:                                             # a centaur, with his bow pulled right back
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_reach(p, y, -0.360, 0.500, 0.060, 0.500) - 0.115, _reach(p, y, 0.060, 0.520, 0.100, 0.780) - 0.078)
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.420, 0.470, -0.380, 0.260), _reach(p, y, -0.380, 0.260, -0.440, 0.020)), np.minimum(_reach(p, y, -0.330, 0.440, -0.260, 0.240), _reach(p, y, -0.260, 0.240, -0.300, 0.020))) - 0.034)
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.080, 0.440, 0.260, 0.370), _reach(p, y, 0.260, 0.370, 0.200, 0.180)), np.minimum(_reach(p, y, 0.030, 0.420, 0.050, 0.220), _reach(p, y, 0.050, 0.220, 0.030, 0.020))) - 0.031)
        q = np.minimum(q, np.minimum(_reach(p, y, -0.450, 0.560, -0.600, 0.520), _reach(p, y, -0.600, 0.520, -0.640, 0.260)) - 0.034)
        v = np.minimum(_oval(p - 0.120, y - 0.985, 0.068, 0.076), _reach(p, y, 0.110, 0.800, 0.115, 0.920) - 0.034)
        v = np.minimum(v, np.minimum(_reach(p, y, 0.060, 1.040, -0.030, 0.960), _reach(p, y, -0.030, 0.960, -0.050, 0.840)) - 0.030)
        v = np.minimum(v, np.minimum(_reach(p, y, 0.130, 0.840, 0.480, 0.900) - 0.027, np.minimum(_reach(p, y, 0.070, 0.840, -0.130, 0.900), _reach(p, y, -0.130, 0.900, 0.060, 0.905)) - 0.026))
        t = np.maximum(np.abs(_oval(p - 0.330, y - 0.900, 0.190, 0.370)) - 0.014, 0.360 - p)
        t = np.minimum(t, np.minimum(_reach(p, y, 0.365, 1.262, 0.050, 0.905), _reach(p, y, 0.365, 0.538, 0.050, 0.905)) - 0.005)
        t = np.minimum(t, _reach(p, y, 0.040, 0.905, 0.640, 0.905) - 0.009)
        t = np.minimum(t, np.maximum(0.630 - p, np.abs(y - 0.905) - 0.034 + 0.500 * (p - 0.630)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.2 * _past(_reach(p, y, 0.040, 0.905, 0.640, 0.905), 0.006) + 1.3 * _past(np.maximum(0.632 - p, np.abs(y - 0.905) - 0.028 + 0.500 * (p - 0.632)), 0) + 0.9 * _past(np.abs(_oval(p - 0.330, y - 0.900, 0.190, 0.370)), 0.006) * _past(0.366, p) + 1.1 * _past(_reach(p, y, 0.150, 1.000, 0.150, 1.000), 0.011) + 0.8 * _past(np.abs(y - 0.610 - 0.300 * p), 0.012) * _past(np.abs(p - 0.070), 0.075) + 1 * _past(np.minimum(np.minimum(_reach(p, y, -0.300, 0.540, -0.300, 0.540), _reach(p, y, -0.200, 0.500, -0.200, 0.500)), np.minimum(_reach(p, y, -0.380, 0.480, -0.380, 0.480), np.minimum(_reach(p, y, -0.120, 0.550, -0.120, 0.550), _reach(p, y, -0.280, 0.450, -0.280, 0.450)))), 0.018)
        return d, lamp
    if kind == 208:                                             # a lobster, standing up, with something to say about the menu
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        s = np.abs(p)
        q = np.minimum(_oval(p, y - 0.720, 0.140, 0.230), np.maximum(np.abs(p) - 0.120 + 0.110 * np.maximum(0.560 - y, 0) - 0.014 * np.abs(np.sin(30 * y)), np.abs(y - 0.360) - 0.220))
        q = np.minimum(q, np.minimum(_oval(p, y - 0.090, 0.060, 0.090), np.minimum(_reach(s, y, 0.040, 0.150, 0.130, 0.060), _reach(s, y, 0.050, 0.150, 0.210, 0.110)) - 0.038))
        v = np.minimum(_reach(s, y, 0.110, 0.800, 0.300, 0.720), _reach(s, y, 0.300, 0.720, 0.380, 0.860)) - 0.028
        v = np.minimum(v, np.maximum(_oval(s - 0.420, y - 1.020, 0.130, 0.190), 0.020 + 0.300 * (y - 1.000) - np.abs(s - 0.420 - 0.250 * (y - 1.000)) - 3 * np.maximum(1.030 - y, 0)))
        v = np.minimum(v, np.minimum(np.minimum(_reach(s, y, 0.110, 0.680, 0.300, 0.600), _reach(s, y, 0.300, 0.600, 0.360, 0.460)), np.minimum(_reach(s, y, 0.110, 0.620, 0.270, 0.500), _reach(s, y, 0.270, 0.500, 0.310, 0.340))) - 0.014)
        v = np.minimum(v, _reach(s, y, 0.090, 0.560, 0.210, 0.400) - 0.013)
        t = np.minimum(np.minimum(_reach(s, y, 0.050, 0.920, 0.110, 1.120), _reach(s, y, 0.110, 1.120, 0.250, 1.280)) - 0.009, _reach(s, y, 0.050, 0.900, 0.070, 0.985) - 0.012)
        t = np.minimum(t, _reach(s, y, 0.072, 1.000, 0.072, 1.000) - 0.028)
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.3 * _past(_reach(s, y, 0.072, 1.000, 0.072, 1.000), 0.018) + 0.9 * _past(np.abs(np.sin(30 * y)), 0.240) * _past(q, -0.016) * _past(np.abs(y - 0.350), 0.200) + 0.8 * _past(np.abs(_oval(p, y - 0.720, 0.095, 0.175)), 0.007) + 0.9 * _past(np.maximum(_oval(s - 0.420, y - 1.020, 0.085, 0.135), 0.060 + 0.300 * (y - 1.000) - np.abs(s - 0.420 - 0.250 * (y - 1.000)) - 3 * np.maximum(1.030 - y, 0)), 0) + 1.1 * _past(np.maximum(s - 0.050, np.abs(y - 0.830) - 0.026 * s / 0.050), 0)
        return d, lamp
    if kind == 209:                                             # a sloth, half way along, since Thursday
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_reach(p, y, -0.760, 1.020, 0.760, 1.100) - 0.040, np.minimum(_reach(p, y, 0.420, 1.080, 0.600, 1.260), _reach(p, y, -0.560, 1.030, -0.660, 1.200)) - 0.022)
        q = np.minimum(q, np.minimum(np.minimum(_oval(p - 0.640, y - 1.270, 0.100, 0.046), _oval(p + 0.700, y - 1.220, 0.090, 0.046)), np.minimum(_oval(p - 0.560, y - 0.980, 0.044, 0.090), _oval(p + 0.460, y - 0.930, 0.040, 0.090))))
        v = np.minimum(_oval(p, y - 0.560 - 0.300 * p * p, 0.360, 0.190), _oval(p - 0.370, y - 0.640, 0.140, 0.130))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.220, 0.600, 0.260, 0.840), _reach(p, y, 0.260, 0.840, 0.200, 1.080)), np.minimum(_reach(p, y, 0.130, 0.560, 0.080, 0.820), _reach(p, y, 0.080, 0.820, 0.060, 1.070))) - 0.044)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.240, 0.560, -0.330, 0.800), _reach(p, y, -0.330, 0.800, -0.260, 1.050)), np.minimum(_reach(p, y, -0.160, 0.540, -0.170, 0.800), _reach(p, y, -0.170, 0.800, -0.110, 1.060))) - 0.044)
        t = np.minimum(np.minimum(_reach(p, y, 0.200, 1.120, 0.200, 1.120), _reach(p, y, 0.060, 1.110, 0.060, 1.110)), np.minimum(_reach(p, y, -0.260, 1.090, -0.260, 1.090), _reach(p, y, -0.110, 1.100, -0.110, 1.100))) - 0.046
        d = np.minimum(np.minimum(q, v), t)
        a = np.abs(np.sin(26 * p + 9 * y))
        lamp = 1.1 * _past(np.abs(_oval(p - 0.390, y - 0.640, 0.100, 0.090)), 0.007) + 1 * _past(np.minimum(_reach(p, y, 0.350, 0.655, 0.350, 0.655), _reach(p, y, 0.430, 0.655, 0.430, 0.655)), 0.013) + 1 * _past(np.maximum(np.abs(y - 0.590 - 3 * (p - 0.390) * (p - 0.390)) - 0.007, np.abs(p - 0.390) - 0.050), 0) + 0.7 * _past(a, 0.160) * _past(np.abs(_oval(p, y - 0.560 - 0.300 * p * p, 0.360, 0.190) + 0.060), 0.030) * _past(p, 0.200) + 1 * _past(np.abs(np.sin(90 * p)), 0.400) * _past(t, -0.012) * _past(1.085, y) + 0.8 * _past(np.minimum(np.abs(_oval(p - 0.560, y - 0.980, 0.024, 0.066)), np.abs(_oval(p + 0.460, y - 0.930, 0.022, 0.066))), 0.005)
        return d, lamp
    if kind == 210:                                             # somebody who has just invented the wheel, and somebody who asked what it is for
        p = np.where(b < 0.5, x, -x)
        q = np.abs(_reach(p, y, 0.240, 0.340, 0.240, 0.340) - 0.260) - 0.070
        q = np.minimum(q, _reach(p, y, 0.240, 0.340, 0.240, 0.340) - 0.070)
        q = np.minimum(q, np.minimum(_reach(p, y, 0.000, 0.340, 0.480, 0.340), _reach(p, y, 0.240, 0.100, 0.240, 0.580)) - 0.026)
        v = np.minimum(_reach(p, y, -0.340, 0.660, -0.300, 0.400) - 0.092, _oval(p + 0.310, y - 0.850, 0.082, 0.088))
        v = np.minimum(v, np.minimum(_oval(p + 0.330, y - 0.900, 0.130, 0.090), _oval(p + 0.290, y - 0.780, 0.080, 0.066)))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.310, 0.690, -0.120, 0.740), _reach(p, y, -0.120, 0.740, 0.060, 0.660)) - 0.034)
        v = np.minimum(v, np.minimum(_reach(p, y, -0.390, 0.690, -0.560, 0.780), _reach(p, y, -0.560, 0.780, -0.500, 0.980)) - 0.034)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.330, 0.340, -0.240, 0.200), _reach(p, y, -0.240, 0.200, -0.270, 0.030)), np.minimum(_reach(p, y, -0.340, 0.340, -0.420, 0.180), _reach(p, y, -0.420, 0.180, -0.460, 0.030))) - 0.044)
        v = np.minimum(v, np.maximum(np.maximum(np.abs(p + 0.310) - 0.120 - 0.240 * np.maximum(0.460 - y, 0), np.abs(y - 0.360) - 0.120), 0.262 + 0.034 * np.abs(np.sin(24 * p)) - y))
        t = np.minimum(_reach(p, y, -0.500, 0.960, -0.600, 1.220) - 0.030 - 0.180 * np.maximum(y - 1.060, 0), np.minimum(_reach(p, y, 0.560, 0.000, 0.560, 0.130), 1) - 0.030)
        t = np.minimum(t, np.minimum(_oval(p - 0.620, y - 0.160, 0.110, 0.150), _oval(p - 0.600, y - 0.360, 0.068, 0.074)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 0.9 * _past(np.abs(_reach(p, y, 0.240, 0.340, 0.240, 0.340) - 0.260), 0.008) + 1.2 * _past(_reach(p, y, 0.240, 0.340, 0.240, 0.340), 0.026) + 1.1 * _past(_reach(p, y, -0.275, 0.870, -0.275, 0.870), 0.012) + 0.9 * _past(np.minimum(np.minimum(_reach(p, y, -0.330, 0.560, -0.330, 0.560), _reach(p, y, -0.280, 0.480, -0.280, 0.480)), np.minimum(_reach(p, y, -0.370, 0.440, -0.370, 0.440), np.minimum(_reach(p, y, -0.300, 0.380, -0.300, 0.380), _reach(p, y, -0.350, 0.640, -0.350, 0.640)))), 0.016) + 1.1 * _past(np.minimum(_reach(p, y, 0.575, 0.375, 0.575, 0.375), _reach(p, y, 0.620, 0.375, 0.620, 0.375)), 0.011) + 0.8 * _past(np.minimum(np.minimum(np.abs(_reach(p, y, 0.240, 0.700, 0.240, 0.700) - 0), _reach(p, y, 0.160, 0.740, 0.130, 0.820)), np.minimum(_reach(p, y, 0.240, 0.750, 0.240, 0.850), _reach(p, y, 0.320, 0.740, 0.350, 0.820))), 0.008)
        return d, lamp
    if kind == 211:                                             # a stork with a delivery, looking for the number
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.080, y - 0.800, 0.260, 0.110), _reach(p, y, 0.120, 0.840, 0.300, 0.960) - 0.045)
        q = np.minimum(q, np.minimum(_oval(p - 0.330, y - 0.985, 0.064, 0.058), np.maximum(_reach(p, y, 0.360, 0.990, 0.640, 0.930) - 0.024 + 0.040 * (p - 0.360), 0 - 1)))
        q = np.minimum(q, np.minimum(_reach(p, y, -0.300, 0.780, -0.680, 0.640), _reach(p, y, -0.300, 0.760, -0.640, 0.590)) - 0.013)
        v = np.maximum(np.maximum(_oval(p + 0.180, y - 1.030, 0.200, 0.300), 0.800 - y), 0.022 * np.abs(np.sin(34 * (p + 0.3 * y))) + p - 0.040 - 0.100 * (y - 0.800))
        v = np.minimum(v, np.maximum(_oval(p + 0.020, y - 1.000, 0.110, 0.260), 0.820 - y))
        t = np.minimum(_reach(p, y, 0.600, 0.930, 0.560, 0.640), np.minimum(_reach(p, y, 0.610, 0.930, 0.660, 0.640), _reach(p, y, 0.600, 0.930, 0.620, 0.860))) - 0.010
        t = np.minimum(t, np.maximum(_oval(p - 0.610, y - 0.560, 0.130, 0.140), y - 0.640))
        t = np.minimum(t, np.minimum(_oval(p - 0.610, y - 0.660, 0.058, 0.056), _reach(p, y, 0.560, 0.640, 0.500, 0.730) - 0.016))
        d = np.minimum(np.minimum(q, v), t)
        b = np.minimum(np.maximum(np.abs(p + 0.400) - 0.160, np.abs(y - 0.130) - 0.130), np.maximum(np.maximum(np.abs(p + 0.400) - 0.210, 0.250 - y), y - 0.420 + 0.800 * np.abs(p + 0.400)))
        b = np.minimum(b, np.minimum(np.maximum(np.abs(p - 0.080) - 0.130, np.abs(y - 0.180) - 0.180), np.maximum(np.maximum(np.abs(p - 0.080) - 0.170, 0.350 - y), y - 0.500 + 0.900 * np.abs(p - 0.080))))
        b = np.minimum(b, np.maximum(np.abs(p + 0.300) - 0.030, np.abs(y - 0.380) - 0.080))
        d = np.minimum(d, b)
        lamp = 1.2 * _past(_reach(p, y, 0.350, 0.995, 0.350, 0.995), 0.012) + 1 * _past(_reach(p, y, 0.380, 0.984, 0.620, 0.932), 0.007) + 0.8 * _past(np.abs(np.sin(30 * (p + 0.3 * y))), 0.200) * _past(v, -0.016) * _past(0.900, y) + 1.1 * _past(np.minimum(_reach(p, y, 0.592, 0.670, 0.592, 0.670), _reach(p, y, 0.630, 0.670, 0.630, 0.670)), 0.009) + 0.9 * _past(np.abs(np.abs(p - 0.610) - 0.050 - 0.200 * (y - 0.560)), 0.006) * _past(t, -0.010) * _past(y, 0.610) + 1.2 * _past(np.minimum(np.maximum(np.abs(np.abs(p + 0.400) - 0.080) - 0.032, np.abs(y - 0.150) - 0.040), np.maximum(np.abs(np.abs(p - 0.080) - 0.056) - 0.026, np.abs(y - 0.250) - 0.040)), 0) + 0.9 * _past(np.maximum(np.abs(p - 0.080) - 0.026, np.abs(y - 0.060) - 0.060), 0)
        return d, lamp
    if kind == 212:                                             # a cook, with the pan on fire, who is very nearly calm
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.260) - 0.170 - 0.060 * (0.500 - y), np.abs(y - 0.480) - 0.230), np.minimum(_reach(np.abs(p + 0.260), y, 0.080, 0.260, 0.090, 0.040) - 0.062, _oval(np.abs(p + 0.260) - 0.110, y - 0.030, 0.090, 0.034)))
        q = np.minimum(q, _reach(p, y, -0.330, 0.700, -0.190, 0.700) - 0.066)
        v = np.minimum(_oval(p + 0.250, y - 0.850, 0.090, 0.098), np.minimum(np.maximum(np.abs(p + 0.250) - 0.090, np.abs(y - 0.970) - 0.060), np.minimum(_oval(p + 0.330, y - 1.080, 0.090, 0.080), np.minimum(_oval(p + 0.170, y - 1.080, 0.090, 0.080), _oval(p + 0.250, y - 1.130, 0.100, 0.090)))))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.150, 0.690, 0.010, 0.560), _reach(p, y, 0.010, 0.560, 0.170, 0.640)) - 0.040)
        v = np.minimum(v, np.minimum(_reach(p, y, -0.370, 0.690, -0.500, 0.540), _reach(p, y, -0.500, 0.540, -0.400, 0.440)) - 0.040)
        t = np.minimum(_reach(p, y, 0.140, 0.630, 0.330, 0.650) - 0.015, np.maximum(_oval(p - 0.500, y - 0.690, 0.190, 0.095), y - 0.690))
        t = np.minimum(t, np.maximum(np.abs(y - 0.692) - 0.012, np.abs(p - 0.500) - 0.200))
        d = np.minimum(np.minimum(q, v), t)
        a = p - 0.500 + 0.030 * np.sin(14 * y)
        b = np.maximum(np.maximum(np.abs(a) - 0.170 * (1 - (y - 0.700) / 0.480) - 0.024 * np.abs(np.sin(11 * y)), 0.705 - y), y - 1.180)
        d = np.minimum(d, np.maximum(b, 0 - b - 0.030))
        d = np.minimum(d, np.minimum(np.maximum(np.abs(p - 0.500) - 0.180, np.abs(y - 0.200) - 0.200), np.maximum(np.abs(p - 0.500) - 0.210, np.abs(y - 0.405) - 0.018)))
        lamp = 1.5 * _past(np.maximum(np.maximum(np.abs(a) - 0.100 * (1 - (y - 0.700) / 0.340), 0.715 - y), y - 1.040), 0) + 1.1 * _past(np.abs(b), 0.010) + 1 * _past(np.minimum(_reach(p, y, -0.210, 0.870, -0.210, 0.870), _reach(p, y, -0.280, 0.870, -0.280, 0.870)), 0.012) + 1 * _past(np.maximum(np.abs(y - 0.815 - 0.010 * np.abs(np.sin(50 * p))) - 0.011, np.abs(p + 0.240) - 0.056), 0) + 0.9 * _past(np.minimum(np.minimum(_reach(np.abs(p + 0.260), y, 0.050, 0.620, 0.050, 0.620), _reach(np.abs(p + 0.260), y, 0.050, 0.520, 0.050, 0.520)), _reach(np.abs(p + 0.260), y, 0.050, 0.420, 0.050, 0.420)), 0.013) + 0.8 * _past(np.abs(np.maximum(np.abs(p - 0.500) - 0.120, np.abs(y - 0.180) - 0.110)), 0.007) + 0.9 * _past(np.minimum(_reach(p, y, 0.420, 0.350, 0.420, 0.350), np.minimum(_reach(p, y, 0.500, 0.350, 0.500, 0.350), _reach(p, y, 0.580, 0.350, 0.580, 0.350))), 0.014)
        return d, lamp
    if kind == 213:                                             # somebody on stilts, stepping over everybody else
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(_reach(p, y, -0.060, 0.780, -0.300, 0.040), _reach(p, y, 0.040, 0.780, 0.180, 0.460)), _reach(p, y, 0.180, 0.460, 0.420, 0.120)) - 0.050
        q = np.minimum(q, np.minimum(_oval(p + 0.330, y - 0.024, 0.090, 0.034), _oval(p - 0.470, y - 0.105, 0.085, 0.034)))
        v = np.minimum(np.maximum(np.abs(p + 0.010) - 0.092, np.abs(y - 0.870) - 0.110), _oval(p - 0.005, y - 1.055, 0.062, 0.068))
        v = np.minimum(v, np.minimum(np.maximum(np.abs(p - 0.005) - 0.110, np.abs(y - 1.108) - 0.013), np.maximum(np.abs(p - 0.005) - 0.062, np.abs(y - 1.180) - 0.075)))
        v = np.minimum(v, np.minimum(_reach(p, y, 0.070, 0.940, 0.260, 0.900), _reach(p, y, 0.260, 0.900, 0.380, 1.040)) - 0.028)
        v = np.minimum(v, np.minimum(_reach(p, y, -0.090, 0.940, -0.280, 0.960), _reach(p, y, -0.280, 0.960, -0.400, 0.840)) - 0.028)
        v = np.minimum(v, np.minimum(np.maximum(0 - 0.080 - p, 1), 9) + 9)
        t = np.minimum(_reach(p, y, 0.400, 1.140, 0.400, 1.140), np.minimum(_reach(p, y, 0.480, 1.230, 0.480, 1.230), _reach(p, y, 0.330, 1.250, 0.330, 1.250))) - 0.050
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.390, 1.050, 0.400, 1.100), _reach(p, y, 0.390, 1.050, 0.470, 1.190)), _reach(p, y, 0.390, 1.050, 0.340, 1.200)) - 0.006)
        a = np.minimum(np.minimum(_oval(p, y - 0.300, 0.036, 0.040), np.maximum(np.abs(p) - 0.040, np.abs(y - 0.170) - 0.095)), np.minimum(_oval(p - 0.140, y - 0.250, 0.034, 0.038), np.maximum(np.abs(p - 0.140) - 0.038, np.abs(y - 0.120) - 0.095)))
        a = np.minimum(a, np.minimum(_oval(p + 0.560, y - 0.290, 0.036, 0.040), np.maximum(np.abs(p + 0.560) - 0.040, np.abs(y - 0.160) - 0.095)))
        a = np.minimum(a, np.minimum(_reach(np.abs(p), y, 0.020, 0.090, 0.026, 0.010), np.minimum(_reach(np.abs(p - 0.140), y, 0.020, 0.050, 0.024, 0.010), _reach(np.abs(p + 0.560), y, 0.020, 0.080, 0.026, 0.010))) - 0.014)
        a = np.minimum(a, np.minimum(_reach(p, y, 0.030, 0.240, 0.080, 0.340), _reach(p, y, -0.530, 0.230, -0.470, 0.330)) - 0.014)
        d = np.minimum(np.minimum(q, v), np.minimum(t, a))
        lamp = 0.9 * _past(np.abs(np.sin(26 * y)), 0.320) * _past(q, -0.010) * _past(0.080, y) + 1 * _past(np.minimum(_reach(p, y, -0.010, 0.930, -0.010, 0.930), np.minimum(_reach(p, y, -0.010, 0.870, -0.010, 0.870), _reach(p, y, -0.010, 0.810, -0.010, 0.810))), 0.013) + 1 * _past(np.abs(y - 1.140), 0.012) * _past(np.abs(p - 0.005), 0.056) + 1.1 * _past(_reach(p, y, 0.030, 1.060, 0.030, 1.060), 0.010) + 1.2 * _past(np.abs(t + 0.014), 0.006) + 0.9 * _past(np.minimum(np.minimum(_reach(p, y, 0.000, 0.300, 0.000, 0.300), _reach(p, y, 0.140, 0.250, 0.140, 0.250)), _reach(p, y, -0.560, 0.290, -0.560, 0.290)), 0.014)
        return d, lamp
    if kind == 214:                                             # a conductor, in tails, asking the brass for less
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p) - 0.120 - 0.050 * np.maximum(0.640 - y, 0), np.abs(y - 0.640) - 0.200), _oval(p, y - 0.965, 0.074, 0.084))
        q = np.minimum(q, np.minimum(_reach(np.abs(p), y, 0.060, 0.460, 0.080, 0.180) - 0.050, _oval(np.abs(p) - 0.100, y - 0.160, 0.076, 0.030)))
        q = np.minimum(q, np.minimum(np.maximum(np.abs(p) - 0.030, np.abs(y - 0.870) - 0.050), _oval(p + 0.030, y - 1.030, 0.110, 0.060)))
        q = np.minimum(q, np.maximum(np.maximum(np.abs(p) - 0.150, y - 0.520), 0.230 + 1.6 * np.abs(np.abs(p) - 0.110) - y))
        v = np.minimum(_reach(p, y, 0.110, 0.800, 0.330, 0.720), _reach(p, y, 0.330, 0.720, 0.420, 0.980)) - 0.036
        v = np.minimum(v, np.minimum(_reach(p, y, -0.110, 0.800, -0.330, 0.800), _reach(p, y, -0.330, 0.800, -0.440, 0.640)) - 0.036)
        v = np.minimum(v, np.minimum(_reach(p, y, 0.425, 1.005, 0.425, 1.005) - 0.040, _oval(p + 0.460, y - 0.610, 0.060, 0.034)))
        t = np.minimum(np.maximum(np.abs(p) - 0.260, np.abs(y - 0.065) - 0.065), _reach(p, y, 0.430, 1.010, 0.290, 1.230) - 0.011)
        t = np.minimum(t, np.minimum(_reach(p, y, -0.560, 0.000, -0.560, 0.440) - 0.012, np.maximum(np.abs(y - 0.500 - 0.250 * (p + 0.560)) - 0.060, np.abs(p + 0.560) - 0.120)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.430, 1.010, 0.290, 1.230), 0.008) + 1 * _past(np.maximum(np.abs(p) - 0.060 * (y - 0.600) / 0.220, np.abs(y - 0.710) - 0.110), 0) + 1.1 * _past(np.maximum(np.abs(p) - 0.050, np.abs(y - 0.836) - 0.024 * np.abs(p) / 0.050), 0) + 1 * _past(_reach(np.abs(p), y, 0.030, 0.975, 0.030, 0.975), 0.011) + 0.9 * _past(np.abs(np.abs(y - 0.500 - 0.250 * (p + 0.560)) - 0.024), 0.007) * _past(np.abs(p + 0.560), 0.095) + 0.9 * _past(np.abs(y - 0.100), 0.008) * _past(np.abs(p), 0.240) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, 0.560, 0.760, 0.560, 0.760), _reach(p, y, 0.640, 0.920, 0.640, 0.920)), np.minimum(_reach(p, y, -0.600, 0.860, -0.600, 0.860), _reach(p, y, -0.500, 1.020, -0.500, 1.020))), 0.024) + 1 * _past(np.minimum(np.minimum(_reach(p, y, 0.580, 0.760, 0.580, 0.870), _reach(p, y, 0.660, 0.920, 0.660, 1.030)), np.minimum(_reach(p, y, -0.580, 0.860, -0.580, 0.970), _reach(p, y, -0.480, 1.020, -0.480, 1.130))), 0.007)
        return d, lamp
    if kind == 215:                                             # a painter, with a thumb up, and what the painting has come out like
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.280) - 0.140 - 0.080 * np.maximum(0.560 - y, 0), np.abs(y - 0.470) - 0.270), _oval(p + 0.270, y - 0.850, 0.080, 0.090))
        q = np.minimum(q, np.minimum(_oval(p + 0.290, y - 0.950, 0.150, 0.054), _reach(p, y, -0.280, 1.006, -0.280, 1.006) - 0.016))
        q = np.minimum(q, np.minimum(_reach(np.abs(p + 0.280), y, 0.080, 0.230, 0.090, 0.040) - 0.050, _oval(np.abs(p + 0.280) - 0.105, y - 0.028, 0.080, 0.030)))
        v = np.minimum(_reach(p, y, -0.180, 0.690, 0.000, 0.600), _reach(p, y, 0.000, 0.600, 0.130, 0.730)) - 0.034
        v = np.minimum(v, np.minimum(_reach(p, y, 0.130, 0.730, 0.210, 0.810) - 0.012, np.minimum(_reach(p, y, -0.380, 0.690, -0.560, 0.600), _reach(p, y, -0.560, 0.600, -0.500, 0.480)) - 0.034))
        v = np.minimum(v, _oval(p + 0.500, y - 0.460, 0.130, 0.076))
        t = np.maximum(np.abs(p - 0.450) - 0.230, np.abs(y - 0.780) - 0.250)
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.330, 0.560, 0.240, 0.000), _reach(p, y, 0.570, 0.560, 0.660, 0.000)), np.minimum(_reach(p, y, 0.450, 1.140, 0.450, 1.000), _reach(p, y, 0.200, 0.510, 0.700, 0.510))) - 0.018)
        d = np.minimum(np.minimum(q, v), t)
        a = np.abs(np.maximum(np.abs(p - 0.450) - 0.190, np.abs(y - 0.780) - 0.210))
        lamp = 0.9 * _past(a, 0.008) + 1.2 * _past(np.abs(_oval(p - 0.450, y - 0.800, 0.090, 0.110)), 0.009) + 1.2 * _past(np.minimum(_reach(p, y, 0.420, 0.850, 0.420, 0.850), _reach(p, y, 0.500, 0.780, 0.500, 0.780)), 0.015) + 1 * _past(_reach(p, y, 0.450, 0.830, 0.480, 0.750), 0.008) + 1 * _past(np.maximum(np.abs(y - 0.735 + 0.300 * (p - 0.450)) - 0.008, np.abs(p - 0.440) - 0.036), 0) + 1 * _past(_reach(p, y, 0.330, 0.620, 0.570, 0.620), 0.007) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -0.570, 0.480, -0.570, 0.480), _reach(p, y, -0.500, 0.500, -0.500, 0.500)), np.minimum(_reach(p, y, -0.430, 0.480, -0.430, 0.480), _reach(p, y, -0.530, 0.430, -0.530, 0.430))), 0.015) + 1.1 * _past(_reach(p, y, -0.235, 0.870, -0.235, 0.870), 0.012) + 1 * _past(np.maximum(np.abs(y - 0.810 - 0.010 * np.abs(np.sin(50 * p))) - 0.010, np.abs(p + 0.225) - 0.040), 0) + 0.8 * _past(np.abs(np.sin(26 * y)), 0.240) * _past(q, -0.014) * _past(y, 0.700) * _past(0.260, y) + 1.3 * _past(_reach(p, y, 0.190, 0.790, 0.215, 0.815), 0.014)
        return d, lamp
    if kind == 216:                                             # a triceratops, all frill
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.200, y - 0.500, 0.400, 0.250), _oval(p + 0.420, y - 0.440, 0.260, 0.200))
        q = np.minimum(q, np.maximum(np.abs(y - 0.420 + 0.550 * (p + 0.600) * (p + 0.600) - 0.300 * (p + 0.600)) - 0.110 * (p + 0.960) / 0.420, np.maximum(p + 0.440, 0 - 0.960 - p)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.480, 0.380, -0.440, 0.060), _reach(p, y, -0.320, 0.360, -0.290, 0.060)), np.minimum(_reach(p, y, 0.000, 0.360, 0.030, 0.060), _reach(p, y, 0.140, 0.380, 0.180, 0.060))) - 0.062)
        v = _oval(p - 0.220, y - 0.720, 0.180, 0.270) - 0.012 * np.abs(np.sin(7 * np.arctan2(y - 0.720, p - 0.220)))
        v = np.minimum(v, np.minimum(_oval(p - 0.360, y - 0.560, 0.200, 0.130), _reach(p, y, 0.440, 0.540, 0.620, 0.460) - 0.060 + 0.120 * np.maximum(p - 0.560, 0)))
        t = np.minimum(np.maximum(_reach(p, y, 0.340, 0.660, 0.740, 0.940) - 0.040 + 0.076 * (p - 0.340), 0.330 - p), np.maximum(_reach(p, y, 0.290, 0.680, 0.600, 1.050) - 0.036 + 0.090 * (p - 0.290), 0.280 - p))
        t = np.minimum(t, np.maximum(_reach(p, y, 0.540, 0.570, 0.600, 0.690) - 0.030 + 0.200 * (y - 0.570), 0.550 - y))
        d = np.minimum(np.minimum(q, v), t)
        a = np.arctan2(y - 0.720, p - 0.220)
        lamp = 1 * _past(np.abs(_oval(p - 0.220, y - 0.720, 0.135, 0.215)), 0.008) * _past(0, _oval(p - 0.360, y - 0.560, 0.200, 0.130)) + 1.2 * _past(_reach(p, y, 0.420, 0.610, 0.420, 0.610), 0.016) + 1 * _past(_reach(p, y, 0.480, 0.470, 0.610, 0.440), 0.007) + 0.9 * _past(np.abs(_oval(p - 0.220, y - 0.720, 0.158, 0.243)), 0.010) * _past(0.800, np.abs(np.sin(8 * a))) * _past(0.700, y) + 0.8 * _past(np.minimum(np.minimum(np.abs(_reach(p, y, -0.250, 0.600, -0.250, 0.600) - 0.050), np.abs(_reach(p, y, -0.060, 0.580, -0.060, 0.580) - 0.040)), np.minimum(np.abs(_reach(p, y, -0.420, 0.540, -0.420, 0.540) - 0.044), np.abs(_reach(p, y, -0.180, 0.440, -0.180, 0.440) - 0.036))), 0.007) + 1 * _past(np.minimum(np.minimum(_reach(np.abs(p + 0.440), y, 0.030, 0.018, 0.030, 0.018), _reach(np.abs(p + 0.290), y, 0.030, 0.018, 0.030, 0.018)), np.minimum(_reach(np.abs(p - 0.030), y, 0.030, 0.018, 0.030, 0.018), _reach(np.abs(p - 0.180), y, 0.030, 0.018, 0.030, 0.018))), 0.012)
        return d, lamp
    if kind == 217:                                             # a jellyfish, going up very slowly
        p = np.where(b < 0.5, x, -x)
        q = np.maximum(_oval(p, y - 0.780, 0.340, 0.320), 0.720 - y + 0.030 * np.sin(26 * p))
        v = 9
        v = np.maximum(np.abs(np.abs(p) - 0.290 + 0.040 * np.sin(12 * y)) - 0.011, np.maximum(0.240 - y, y - 0.760))
        v = np.minimum(v, np.maximum(np.abs(np.abs(p) - 0.200 - 0.034 * np.sin(11 * y + 1)) - 0.011, np.maximum(0.100 - y, y - 0.760)))
        v = np.minimum(v, np.maximum(np.abs(p - 0.060 - 0.050 * np.sin(9 * y)) - 0.050 * (y - 0.140) / 0.500 - 0.010 * np.sin(40 * y), np.maximum(0.160 - y, y - 0.760)))
        v = np.minimum(v, np.maximum(np.abs(p + 0.080 - 0.040 * np.sin(9 * y + 2)) - 0.046 * (y - 0.040) / 0.600 - 0.010 * np.sin(42 * y), np.maximum(0.060 - y, y - 0.760)))
        t = np.minimum(np.maximum(_oval(p - 0.560, y - 0.420, 0.100, 0.096), 0.400 - y), np.maximum(np.maximum(np.abs(np.abs(p - 0.560) - 0.050 + 0.014 * np.sin(24 * y)) - 0.007, 0.250 - y), y - 0.410))
        t = np.minimum(t, np.minimum(np.maximum(_oval(p + 0.560, y - 0.960, 0.080, 0.076), 0.940 - y), np.maximum(np.maximum(np.abs(np.abs(p + 0.560) - 0.040 + 0.012 * np.sin(26 * y)) - 0.006, 0.810 - y), y - 0.950)))
        d = np.minimum(np.minimum(q, v), t)
        a = np.abs(np.abs(p) / (0.340 * np.sqrt(np.maximum(1 - (y - 0.780) * (y - 0.780) / 0.1024, 0.010))) - 0.480)
        lamp = 1 * _past(a, 0.022) * _past(q, -0.012) * _past(y, 1.060) + 1 * _past(np.abs(p), 0.008) * _past(q, -0.020) + 1.1 * _past(np.abs(y - 0.750 - 0.030 * np.sin(26 * p)), 0.008) * _past(np.abs(p), 0.300) + 1.2 * _past(np.minimum(_reach(np.abs(p), y, 0.090, 0.870, 0.090, 0.870), _reach(np.abs(p), y, 0.090, 0.870, 0.090, 0.870)), 0.036) + 0.9 * _past(np.abs(np.sin(30 * y)), 0.300) * _past(np.maximum(np.abs(p - 0.060 - 0.050 * np.sin(9 * y)) - 0.014, np.maximum(0.180 - y, y - 0.700)), 0) + 0.9 * _past(np.abs(np.sin(30 * y + 1)), 0.300) * _past(np.maximum(np.abs(p + 0.080 - 0.040 * np.sin(9 * y + 2)) - 0.013, np.maximum(0.100 - y, y - 0.700)), 0) + 1 * _past(np.minimum(np.abs(_oval(p - 0.560, y - 0.420, 0.064, 0.062)) + 9 * _past(y, 0.415), np.abs(_oval(p + 0.560, y - 0.960, 0.050, 0.048)) + 9 * _past(y, 0.950)), 0.006)
        return d, lamp
    if kind == 218:                                             # a raccoon in a dustbin, and what it would like to know is what you are doing there
        p = np.where(b < 0.5, x, -x)
        q = np.maximum(np.abs(p) - 0.230 - 0.060 * y / 0.480, np.abs(y - 0.240) - 0.240)
        q = np.minimum(q, np.minimum(np.maximum(np.abs(p) - 0.310, np.abs(y - 0.480) - 0.024), np.abs(_oval(np.abs(p) - 0.300, y - 0.300, 0.050, 0.070)) - 0.012))
        v = np.minimum(_oval(p, y - 0.780, 0.210, 0.170), _oval(p, y - 0.560, 0.190, 0.140))
        v = np.minimum(v, np.minimum(_oval(np.abs(p) - 0.150, y - 0.930, 0.062, 0.074), _oval(p, y - 0.710, 0.086, 0.066)))
        v = np.minimum(v, _reach(np.abs(p), y, 0.150, 0.590, 0.230, 0.510) - 0.044)
        t = np.maximum(_reach(p, y, 0.460, 0.060, 0.560, 0.700) - 0.080 + 0.080 * np.abs(2 * y - 0.700), 0 - 1)
        t = np.minimum(t, np.minimum(np.maximum(_oval(p + 0.560, y - 0.030, 0.280, 0.120), 0.028 - y), _oval(p + 0.560, y - 0.170, 0.040, 0.030)))
        t = np.minimum(t, np.minimum(_reach(p, y, 0.200, 0.540, 0.320, 0.640) - 0.013, np.minimum(np.maximum(_oval(p - 0.350, y - 0.670, 0.050, 0.034), 0 - 1), np.maximum(np.abs(p - 0.360 - 0.200 * (y - 0.700)) - 0.044, np.abs(y - 0.720) - 0.040))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(np.abs(p), y, 0.082, 0.790, 0.082, 0.790), 0.024) + 1 * _past(np.abs(_oval(np.abs(p) - 0.092, y - 0.785, 0.084, 0.058)), 0.008) + 1 * _past(_oval(p, y - 0.730, 0.024, 0.018), 0) + 0.9 * _past(np.abs(_oval(np.abs(p) - 0.150, y - 0.935, 0.034, 0.042)), 0.007) + 0.9 * _past(np.abs(np.sin(26 * p / (1 + 0.260 * y / 0.480))), 0.150) * _past(np.maximum(np.abs(p) - 0.230, np.abs(y - 0.230) - 0.190), 0) + 1 * _past(np.abs(y - 0.480), 0.009) * _past(np.abs(p), 0.290) + 1 * _past(np.abs(np.sin(15 * y + 1)), 0.360) * _past(_reach(p, y, 0.460, 0.060, 0.560, 0.700), 0.050 - 0.050 * np.abs(2 * y - 0.700)) + 0.9 * _past(np.abs(_oval(p + 0.560, y - 0.030, 0.220, 0.080)), 0.006) * _past(0.040, y)
        return d, lamp
    if kind == 219:                                             # a goose, and the postman it was waiting for
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.360, y - 0.330, 0.230, 0.150), _reach(p, y, -0.560, 0.360, -0.640, 0.440) - 0.040)
        q = np.minimum(q, np.minimum(_reach(p, y, -0.200, 0.380, -0.100, 0.540), _reach(p, y, -0.100, 0.540, 0.060, 0.600)) - 0.046)
        q = np.minimum(q, np.minimum(_oval(p - 0.090, y - 0.610, 0.066, 0.052), np.minimum(_reach(p, y, 0.130, 0.625, 0.210, 0.650), _reach(p, y, 0.130, 0.600, 0.200, 0.575)) - 0.013))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.400, 0.210, -0.480, 0.030), _reach(p, y, -0.320, 0.210, -0.220, 0.050)), np.minimum(_reach(p, y, -0.480, 0.020, -0.400, 0.020), _reach(p, y, -0.220, 0.040, -0.150, 0.070))) - 0.017)
        q = np.minimum(q, np.maximum(_oval(p + 0.430, y - 0.590, 0.150, 0.250), 0.400 - y - 0.300 * (p + 0.430)))
        v = np.minimum(_reach(p, y, 0.420, 0.440, 0.480, 0.680) - 0.080, _oval(p - 0.530, y - 0.845, 0.064, 0.072))
        v = np.minimum(v, np.minimum(np.maximum(np.abs(p - 0.535) - 0.070, np.abs(y - 0.910) - 0.034), np.maximum(np.abs(p - 0.580) - 0.080, np.abs(y - 0.884) - 0.011)))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.420, 0.420, 0.560, 0.280), _reach(p, y, 0.560, 0.280, 0.560, 0.060)), np.minimum(_reach(p, y, 0.400, 0.420, 0.320, 0.240), _reach(p, y, 0.320, 0.240, 0.200, 0.260))) - 0.040)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.500, 0.680, 0.640, 0.600), _reach(p, y, 0.640, 0.600, 0.740, 0.700)), np.minimum(_reach(p, y, 0.450, 0.680, 0.330, 0.760), _reach(p, y, 0.330, 0.760, 0.260, 0.880))) - 0.027)
        t = np.minimum(np.maximum(np.abs(p - 0.360) - 0.080, np.abs(y - 0.460) - 0.060), _oval(p - 0.600, y - 0.040, 0.070, 0.028))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p - 0.300 - 0.4 * (y - 1.000)) - 0.050, np.abs(y - 1.000 + 0.3 * (p - 0.300)) - 0.034), np.maximum(np.abs(p - 0.080 + 0.4 * (y - 0.860)) - 0.050, np.abs(y - 0.860 - 0.4 * (p - 0.080)) - 0.034)))
        t = np.minimum(t, np.maximum(np.abs(p - 0.140 - 0.5 * (y - 1.120)) - 0.046, np.abs(y - 1.120 + 0.5 * (p - 0.140)) - 0.032))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.2 * _past(_reach(p, y, 0.105, 0.622, 0.105, 0.622), 0.012) + 1.1 * _past(np.minimum(_reach(p, y, 0.150, 0.630, 0.205, 0.648), _reach(p, y, 0.150, 0.597, 0.195, 0.577)), 0.007) + 0.9 * _past(np.abs(np.sin(26 * (p + 0.4 * y))), 0.200) * _past(_oval(p + 0.430, y - 0.590, 0.115, 0.210), 0) * _past(0.480, y) + 1 * _past(np.minimum(_reach(p, y, 0.260, 1.018, 0.300, 0.992), _reach(p, y, 0.340, 0.990, 0.300, 0.992)), 0.006) + 1 * _past(np.minimum(_reach(p, y, 0.040, 0.858, 0.080, 0.850), _reach(p, y, 0.120, 0.890, 0.080, 0.850)), 0.006) + 1 * _past(np.maximum(np.abs(p - 0.360) - 0.056, np.abs(y - 0.480) - 0.008), 0) + 1.1 * _past(_reach(p, y, 0.565, 0.855, 0.565, 0.855), 0.010) + 1 * _past(np.abs(y - 0.890), 0.007) * _past(np.abs(p - 0.535), 0.060) + 1 * _past(np.minimum(np.minimum(_reach(p, y, 0.240, 0.720, 0.280, 0.750), _reach(p, y, 0.250, 0.610, 0.310, 0.610)), _reach(p, y, 0.240, 0.500, 0.270, 0.470)), 0.006)
        return d, lamp
    if kind == 220:                                             # two people and a cat with nothing on worth watching
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.160) - 0.460, np.abs(y - 0.250) - 0.130), np.maximum(np.abs(p + 0.160) - 0.420, np.abs(y - 0.460) - 0.150))
        q = np.minimum(q, np.minimum(_oval(np.abs(p + 0.160) - 0.470, y - 0.330, 0.090, 0.170), np.maximum(np.abs(np.abs(p + 0.160) - 0.400) - 0.022, np.abs(y - 0.060) - 0.060)))
        v = np.minimum(np.maximum(_oval(p + 0.340, y - 0.560, 0.140, 0.180), 0.400 - y), _oval(p + 0.340, y - 0.790, 0.082, 0.092))
        v = np.minimum(v, np.minimum(np.maximum(_oval(p + 0.020, y - 0.540, 0.150, 0.170), 0.400 - y), _oval(p + 0.020, y - 0.770, 0.080, 0.088)))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.300, 0.390, -0.240, 0.360), _reach(p, y, -0.240, 0.360, -0.240, 0.050)), np.minimum(_reach(p, y, 0.000, 0.390, 0.080, 0.360), _reach(p, y, 0.080, 0.360, 0.080, 0.050))) - 0.048)
        v = np.minimum(v, np.minimum(_oval(p + 0.340, y - 0.850, 0.096, 0.062), np.minimum(_oval(p + 0.020, y - 0.830, 0.100, 0.060), _oval(p - 0.090, y - 0.740, 0.040, 0.110))))
        t = np.minimum(_oval(p + 0.180, y - 0.670, 0.070, 0.090), np.minimum(_oval(p + 0.180, y - 0.780, 0.052, 0.048), np.maximum(np.abs(np.abs(p + 0.180) - 0.032) - 0.018 + 0.450 * (y - 0.800), 0.790 - y)))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p - 0.560) - 0.160, np.abs(y - 0.480) - 0.130), np.minimum(_reach(p, y, 0.520, 0.620, 0.440, 0.800), _reach(p, y, 0.580, 0.620, 0.680, 0.780)) - 0.009))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p - 0.560) - 0.180, np.abs(y - 0.330) - 0.018), _reach(np.abs(p - 0.560), y, 0.130, 0.320, 0.150, 0.000) - 0.016))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.maximum(np.abs(p - 0.540) - 0.108, np.abs(y - 0.480) - 0.092), 0) + 1 * _past(np.minimum(_reach(p, y, 0.692, 0.530, 0.692, 0.530), _reach(p, y, 0.692, 0.480, 0.692, 0.480)), 0.014) + 1 * _past(np.minimum(np.minimum(_reach(p, y, -0.315, 0.800, -0.315, 0.800), _reach(p, y, -0.365, 0.800, -0.365, 0.800)), np.minimum(_reach(p, y, 0.045, 0.775, 0.045, 0.775), _reach(p, y, -0.005, 0.775, -0.005, 0.775))), 0.011) + 1.2 * _past(np.minimum(_reach(p, y, -0.198, 0.785, -0.198, 0.785), _reach(p, y, -0.162, 0.785, -0.162, 0.785)), 0.010) + 0.8 * _past(np.abs(np.abs(p + 0.160) - 0.150), 0.006) * _past(np.abs(y - 0.300), 0.070) + 0.8 * _past(np.abs(y - 0.375), 0.007) * _past(np.abs(p + 0.160), 0.370) + 0.9 * _past(np.abs(np.sin(24 * y)), 0.220) * _past(np.maximum(_oval(p + 0.340, y - 0.560, 0.100, 0.150), 0.430 - y), 0) + 0.9 * _past(np.minimum(_reach(p, y, 0.020, 0.560, 0.020, 0.560), np.minimum(_reach(p, y, -0.050, 0.500, -0.050, 0.500), _reach(p, y, 0.080, 0.480, 0.080, 0.480))), 0.017)
        return d, lamp
    if kind == 221:                                             # two on a rope, neither of them letting go
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        s = np.abs(p)
        q = np.minimum(_reach(s, y, 0.500, 0.420, 0.620, 0.720) - 0.086, _oval(s - 0.660, y - 0.900, 0.072, 0.080))
        q = np.minimum(q, np.minimum(np.minimum(_reach(s, y, 0.500, 0.400, 0.360, 0.280), _reach(s, y, 0.360, 0.280, 0.330, 0.050)), np.minimum(_reach(s, y, 0.500, 0.400, 0.480, 0.220), _reach(s, y, 0.480, 0.220, 0.400, 0.040))) - 0.044)
        q = np.minimum(q, np.minimum(_oval(s - 0.300, y - 0.034, 0.066, 0.030), _oval(s - 0.370, y - 0.030, 0.066, 0.028)))
        v = np.minimum(np.minimum(_reach(s, y, 0.600, 0.730, 0.440, 0.660), _reach(s, y, 0.440, 0.660, 0.320, 0.560)), np.minimum(_reach(s, y, 0.580, 0.690, 0.500, 0.560), _reach(s, y, 0.500, 0.560, 0.400, 0.550))) - 0.030
        t = np.minimum(np.maximum(np.abs(y - 0.560) - 0.013, s - 0.500), _reach(s, y, 0.500, 0.560, 0.700, 0.330) - 0.013)
        t = np.minimum(t, np.maximum(s - 0.050, np.abs(y - 0.480) - 0.090 + 1.200 * s))
        t = np.minimum(t, np.maximum(_oval(p, y - 0.020, 0.260, 0.050), 0 - y))
        b = np.minimum(np.maximum(p - 0.640 - 9 * np.maximum(0.940 - y, 0), np.maximum(0.560 - p, np.abs(y - 0.985) - 0.050)), np.maximum(np.maximum(np.abs(p + 0.660) - 0.090, 0.930 - y), y - 1.000 - 0.040 * np.abs(np.sin(34 * p))))
        b = np.minimum(b, np.maximum(np.maximum(np.abs(p - 0.660) - 0.090, 0.940 - y), y - 0.990))
        d = np.minimum(np.minimum(q, v), np.minimum(t, b))
        lamp = 1 * _past(np.abs(np.sin(50 * p)), 0.500) * _past(np.maximum(np.abs(y - 0.560) - 0.008, s - 0.300), 0) + 1.3 * _past(np.maximum(s - 0.040, np.abs(y - 0.480) - 0.066 + 1.200 * s), 0) + 1.1 * _past(_reach(s, y, 0.630, 0.915, 0.630, 0.915), 0.012) + 1 * _past(np.maximum(np.abs(y - 0.862) - 0.009, np.abs(s - 0.620) - 0.026), 0) + 0.9 * _past(np.abs(np.sin(24 * (y - 0.4 * s))), 0.240) * _past(_reach(s, y, 0.500, 0.420, 0.620, 0.720), 0.068) * _past(p, 0) + 0.9 * _past(np.abs(np.sin(26 * (s + 0.4 * y))), 0.200) * _past(_reach(s, y, 0.500, 0.420, 0.620, 0.720), 0.068) * _past(0, p) + 1 * _past(np.minimum(_reach(s, y, 0.760, 0.960, 0.820, 1.010), _reach(s, y, 0.780, 0.900, 0.850, 0.910)), 0.007)
        return d, lamp
    if kind == 222:                                             # a smith at the anvil, and the horse who is next
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.300 - 0.120 * (y - 0.500)) - 0.130, np.abs(y - 0.560) - 0.180), _oval(p + 0.250, y - 0.850, 0.080, 0.090))
        q = np.minimum(q, np.minimum(_reach(p, y, -0.370, 0.400, -0.420, 0.050), _reach(p, y, -0.280, 0.400, -0.220, 0.050)) - 0.056)
        q = np.minimum(q, np.minimum(_oval(p + 0.390, y - 0.030, 0.090, 0.034), _oval(p + 0.190, y - 0.030, 0.090, 0.034)))
        v = np.minimum(np.minimum(_reach(p, y, -0.320, 0.700, -0.520, 0.860), _reach(p, y, -0.520, 0.860, -0.400, 1.050)), np.minimum(_reach(p, y, -0.200, 0.690, -0.080, 0.520), _reach(p, y, -0.080, 0.520, 0.060, 0.550))) - 0.044
        v = np.minimum(v, np.minimum(_reach(p, y, -0.440, 1.010, -0.240, 1.150) - 0.015, _reach(p, y, -0.290, 1.200, -0.190, 1.060) - 0.048))
        t = np.maximum(np.abs(p - 0.180) - 0.170 + 0.400 * np.maximum(0.460 - y, 0) * _past(0.300, y), np.abs(y - 0.440) - 0.050)
        t = np.minimum(t, np.minimum(np.maximum(np.maximum(np.abs(y - 0.470) - 0.030 + 0.160 * (p - 0.340), 0.340 - p), p - 0.500), np.maximum(np.abs(p - 0.180) - 0.070 - 1.6 * np.maximum(0.240 - y, 0) * _past(0.180, y), np.abs(y - 0.280) - 0.110)))
        t = np.minimum(t, np.maximum(np.abs(p - 0.180) - 0.140, np.abs(y - 0.100) - 0.100))
        t = np.minimum(t, _reach(p, y, 0.060, 0.540, 0.270, 0.512) - 0.018)
        b = np.minimum(_reach(p, y, 0.740, 0.700, 0.660, 0.930) - 0.090, np.minimum(_reach(p, y, 0.640, 0.970, 0.510, 0.840) - 0.062, np.maximum(np.abs(p - 0.690) - 0.022, np.abs(y - 1.050) - 0.050 + 0.9 * np.abs(p - 0.690))))
        b = np.minimum(b, np.minimum(np.maximum(np.abs(p - 0.740) - 0.060, 0 - 1) + 9 * np.maximum(y - 0.700, 0), _reach(p, y, 0.700, 0.400, 0.700, 0.030) - 0.044))
        d = np.minimum(np.minimum(q, v), np.minimum(t, b))
        lamp = 1.5 * _past(_reach(p, y, 0.150, 0.528, 0.270, 0.512), 0.013) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, 0.200, 0.590, 0.180, 0.680), _reach(p, y, 0.260, 0.580, 0.320, 0.660)), np.minimum(_reach(p, y, 0.130, 0.590, 0.070, 0.660), np.minimum(_reach(p, y, 0.310, 0.550, 0.400, 0.580), _reach(p, y, 0.230, 0.690, 0.240, 0.750)))), 0.008) + 1 * _past(_reach(p, y, -0.215, 0.865, -0.215, 0.865), 0.012) + 1 * _past(np.maximum(np.abs(y - 0.800 - 0.014 * np.abs(np.sin(40 * p))) - 0.022, np.abs(p + 0.225) - 0.050), 0) + 0.9 * _past(np.abs(np.maximum(np.abs(p + 0.290) - 0.080, np.abs(y - 0.500) - 0.120)), 0.007) + 1.1 * _past(_reach(p, y, 0.625, 0.935, 0.625, 0.935), 0.013) + 0.9 * _past(np.abs(p - 0.180), 0.110) * _past(np.minimum(np.abs(y - 0.150), np.abs(y - 0.060)), 0.008) + 0.9 * _past(np.abs(np.sin(30 * (y - 0.6 * p))), 0.280) * _past(_reach(p, y, 0.800, 0.760, 0.740, 0.980), 0.036)
        return d, lamp
    if kind == 223:                                             # a pterodactyl, passing over with something in its beak that is not a fish
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.020, y - 0.760, 0.150, 0.080), np.minimum(_reach(p, y, 0.110, 0.790, 0.250, 0.900) - 0.036, _oval(p - 0.290, y - 0.920, 0.070, 0.050)))
        q = np.minimum(q, np.maximum(np.maximum(_reach(p, y, 0.320, 0.925, 0.620, 0.850) - 0.034 + 0.070 * (p - 0.320), 0 - 1), 0 - np.maximum(0.007 - np.abs(y - 0.905 + 0.260 * (p - 0.320)), 0.400 - p)))
        q = np.minimum(q, np.maximum(_reach(p, y, 0.270, 0.950, 0.080, 1.060) - 0.040 + 0.130 * (0.270 - p), p - 0.290))
        q = np.minimum(q, np.minimum(_reach(p, y, -0.140, 0.740, -0.340, 0.640), _reach(p, y, -0.130, 0.720, -0.300, 0.580)) - 0.014)
        v = np.maximum(np.maximum(y - 1.180 + 0.900 * np.abs(p + 0.420), 0.760 - y + 0.500 * np.abs(p + 0.020)), p - 0.090 - 0.300 * (y - 0.760))
        v = np.minimum(v, np.maximum(np.maximum(y - 0.800 - 0.500 * (0.100 - p), 0.800 + 0.750 * (p - 0.020) - y - 0.400), np.maximum(0 - p - 0.040, p - 0.340)) + 9)
        t = np.minimum(_reach(p, y, 0.060, 0.790, -0.420, 1.190), _reach(p, y, -0.420, 1.190, -0.760, 0.900)) - 0.020
        v = np.minimum(t, np.maximum(np.maximum(np.maximum(_reach(p, y, 0.060, 0.790, -0.420, 1.190) - 0.330, y - 0.790 + 0.833 * (p - 0.060)), y - 1.190 - 0.853 * (p + 0.420)), 0.700 - y + 0.070 * np.abs(np.sin(9 * p)) - 0.300 * (p + 0.100)))
        t = np.minimum(_reach(p, y, 0.560, 0.840, 0.560, 0.700) - 0.011, np.maximum(np.maximum(np.abs(p - 0.560) - 0.120, np.abs(y - 0.600) - 0.090), 0 - 1))
        t = np.minimum(t, np.minimum(np.abs(_oval(p - 0.560, y - 0.710, 0.040, 0.040)) - 0.010, np.maximum(np.abs(p - 0.560) - 0.030, np.abs(y - 0.690) - 0.012)))
        b = np.minimum(np.maximum(np.maximum(np.abs(p + 0.300) - 0.260 * (0.360 - y) / 0.300 - 0.050, 0 - y), y - 0.360), np.maximum(np.maximum(np.abs(p - 0.300) - 0.220 * (0.240 - y) / 0.200 - 0.040, 0 - y), y - 0.240))
        d = np.minimum(np.minimum(q, v), np.minimum(t, b))
        lamp = 1.2 * _past(_reach(p, y, 0.305, 0.935, 0.305, 0.935), 0.013) + 0.9 * _past(np.minimum(np.minimum(_reach(p, y, -0.420, 1.170, -0.330, 0.830), _reach(p, y, -0.420, 1.170, -0.180, 0.820)), _reach(p, y, -0.420, 1.170, -0.520, 0.850)), 0.006) + 1 * _past(np.abs(np.abs(p - 0.560) - 0.070), 0.007) * _past(np.abs(y - 0.600), 0.080) + 1.2 * _past(np.maximum(np.abs(p - 0.560) - 0.022, np.abs(y - 0.600) - 0.018), 0) + 1.2 * _past(np.maximum(np.abs(p + 0.300) - 0.050, np.abs(y - 0.350) - 0.012), 0) + 1 * _past(np.minimum(_reach(p, y, -0.300, 0.400, -0.270, 0.470), _reach(p, y, -0.340, 0.400, -0.390, 0.460)), 0.007) + 0.9 * _past(np.minimum(_reach(p, y, -0.280, 0.330, -0.230, 0.200), _reach(p, y, -0.230, 0.200, -0.250, 0.080)), 0.008)
        return d, lamp
    if kind == 224:                                             # a golfer, in the sand, on the fourth attempt
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_reach(p, y, -0.140, 0.420, -0.060, 0.720) - 0.092, _oval(p - 0.010, y - 0.900, 0.074, 0.084))
        q = np.minimum(q, np.minimum(np.maximum(_oval(p - 0.010, y - 0.950, 0.096, 0.060), 0.945 - y), _oval(p - 0.090, y - 0.945, 0.070, 0.014)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.170, 0.400, -0.260, 0.230), _reach(p, y, -0.260, 0.230, -0.270, 0.080)), np.minimum(_reach(p, y, -0.110, 0.400, 0.020, 0.250), _reach(p, y, 0.020, 0.250, 0.010, 0.080))) - 0.050)
        q = np.minimum(q, np.minimum(_oval(p + 0.240, y - 0.060, 0.080, 0.032), _oval(p - 0.040, y - 0.060, 0.080, 0.032)))
        v = np.minimum(_reach(p, y, -0.040, 0.700, -0.210, 0.860), _reach(p, y, -0.210, 0.860, -0.300, 1.020)) - 0.036
        v = np.minimum(v, _reach(p, y, -0.090, 0.710, -0.290, 1.010) - 0.036)
        v = np.minimum(v, np.minimum(_reach(p, y, -0.300, 1.020, -0.020, 1.180) - 0.011, _reach(p, y, -0.010, 1.186, 0.040, 1.130) - 0.026))
        t = np.maximum(_oval(p + 0.020, y - 0.200, 0.620, 0.240), y - 0.060 - 0.040 * np.abs(np.sin(4 * p)))
        t = np.minimum(t, np.minimum(_reach(p, y, 0.720, 0.000, 0.720, 0.820) - 0.011, np.maximum(np.maximum(1.000 * p + 0.000 * y - 0.720, 0 - 0.447 * p - 0.894 * y + 0.894), 0 - 0.447 * p + 0.894 * y - 0.411)))
        t = np.minimum(t, np.minimum(_reach(p, y, 0.340, 0.560, 0.340, 0.560) - 0.026, np.maximum(np.abs(p + 0.640) - 0.066 - 0.020 * y, np.abs(y - 0.230) - 0.230)))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, -0.660, 0.440, -0.700, 0.640), _reach(p, y, -0.630, 0.440, -0.620, 0.700)), np.minimum(_reach(p, y, -0.700, 0.650, -0.700, 0.650), _reach(p, y, -0.610, 0.710, -0.610, 0.710)) - 0.020) - 0.011)
        d = np.minimum(np.minimum(q, v), t)
        a = np.abs(np.sin(20 * (p + y)))
        lamp = 0.9 * _past(a, 0.220) * _past(_reach(p, y, -0.140, 0.420, -0.060, 0.720), 0.070) + 0.9 * _past(np.abs(np.sin(20 * (p - y))), 0.160) * _past(_reach(p, y, -0.140, 0.420, -0.060, 0.720), 0.070) + 1.2 * _past(_reach(p, y, 0.045, 0.905, 0.045, 0.905), 0.012) + 1.4 * _past(_reach(p, y, 0.340, 0.560, 0.340, 0.560), 0.018) + 1 * _past(np.maximum(np.abs(p - 0.045) - 0.030, np.abs(y - 0.862) - 0.008), 0) + 0.9 * _past(np.minimum(np.minimum(_reach(p, y, 0.180, 0.300, 0.180, 0.300), _reach(p, y, 0.240, 0.390, 0.240, 0.390)), np.minimum(_reach(p, y, 0.130, 0.200, 0.130, 0.200), np.minimum(_reach(p, y, 0.290, 0.290, 0.290, 0.290), _reach(p, y, 0.200, 0.460, 0.200, 0.460)))), 0.012) + 1 * _past(np.maximum(np.maximum(1.000 * p + 0.000 * y - 0.695, 0 - 0.496 * p - 0.868 * y + 0.927), 0 - 0.496 * p + 0.868 * y - 0.341), 0) + 0.9 * _past(np.abs(np.abs(p + 0.640) - 0.040), 0.007) * _past(np.abs(y - 0.230), 0.180)
        return d, lamp
    if kind == 225:                                             # a count, who has mislaid his invitation and will have to be asked in
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p, y - 0.900, 0.084, 0.106), np.maximum(np.abs(p) - 0.060, np.abs(y - 0.780) - 0.060))
        q = np.minimum(q, np.minimum(np.maximum(np.maximum(0.217 * p - 0.976 * y + 0.976, 0 - 0.514 * p + 0.857 * y - 0.887), 0.243 * p + 0.970 * y - 0.970), _oval(np.abs(p) - 0.086, y - 0.900, 0.020, 0.040)))
        v = np.maximum(np.abs(p) - 0.190 - 0.330 * np.maximum(0.760 - y, 0) - 0.030 * np.sin(9 * y), np.maximum(y - 0.760, 0.050 + 0.040 * np.abs(np.sin(11 * p)) - y))
        v = np.minimum(v, np.maximum(np.maximum(np.abs(np.abs(p) - 0.150) - 0.090, 0.700 - y), y - 0.700 - 1.500 * np.abs(np.abs(p) - 0.060)))
        v = np.minimum(v, np.maximum(np.maximum(0.140 - np.abs(p), np.abs(p) - 0.240), np.maximum(0.720 - y, y - 0.760 - 1.900 * (np.abs(p) - 0.140))))
        t = np.minimum(_reach(p, y, 0.150, 0.640, 0.420, 0.720) - 0.044, _reach(p, y, 0.420, 0.720, 0.500, 0.880) - 0.034)
        t = np.minimum(t, np.minimum(_oval(p - 0.520, y - 0.940, 0.050, 0.050), np.minimum(np.minimum(_reach(p, y, 0.500, 0.960, 0.470, 1.040), _reach(p, y, 0.520, 0.970, 0.525, 1.060)), _reach(p, y, 0.545, 0.960, 0.585, 1.035)) - 0.013))
        t = np.minimum(t, np.minimum(np.maximum(_oval(np.abs(p) - 0.090, y - 0.020, 0.090, 0.040), 0 - y), np.minimum(np.maximum(np.abs(p + 0.660) - 0.130, np.abs(y - 0.400) - 0.400), np.maximum(_oval(p + 0.660, y - 0.800, 0.130, 0.130), 0.790 - y))))
        b = np.minimum(_oval(p - 0.720, y - 0.560, 0.030, 0.044), np.maximum(np.abs(y - 0.590 - 0.060 * np.abs(np.sin(22 * (p - 0.720)))) - 0.018, np.abs(p - 0.720) - 0.140))
        b = np.minimum(b, np.minimum(_oval(p + 0.330, y - 1.050, 0.026, 0.038), np.maximum(np.abs(y - 1.075 - 0.050 * np.abs(np.sin(26 * (p + 0.330)))) - 0.015, np.abs(p + 0.330) - 0.118)))
        d = np.minimum(np.minimum(q, v), np.minimum(t, b))
        lamp = 1.3 * _past(_reach(np.abs(p), y, 0.034, 0.915, 0.034, 0.915), 0.013) + 1 * _past(np.maximum(np.abs(p) - 0.036, np.abs(y - 0.852) - 0.007), 0) + 1.3 * _past(np.maximum(np.maximum(0.000 * np.abs(p) + 1.000 * y - 0.850, 0.954 * np.abs(p) - 0.298 * y + 0.221), 0 - 0.954 * np.abs(p) - 0.298 * y + 0.267), 0) + 1 * _past(np.maximum(np.abs(p) - 0.070 * (y - 0.480) / 0.280, np.abs(y - 0.620) - 0.140), 0) + 1 * _past(np.abs(np.abs(p) - 0.080 - 0.230 * np.maximum(0.760 - y, 0)), 0.007) * _past(np.abs(y - 0.420), 0.300) + 0.9 * _past(np.abs(np.abs(p + 0.660) - 0.090), 0.007) * _past(np.abs(y - 0.400), 0.360) + 1.4 * _past(_reach(p, y, -0.570, 0.420, -0.570, 0.420), 0.018) + 1.1 * _past(_reach(p, y, -0.660, 0.620, -0.660, 0.620), 0.034)
        return d, lamp
    if kind == 226:                                             # a cat, and a goldfish in a bowl, who are both being very reasonable
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.260, y - 0.280, 0.200, 0.290), _oval(p + 0.180, y - 0.690, 0.140, 0.124))
        q = np.minimum(q, np.minimum(np.maximum(np.maximum(0.371 * p - 0.928 * y + 0.817, 0.800 * p + 0.600 * y - 0.320), 0 - 0.998 * p + 0.062 * y - 0.347), np.maximum(np.maximum(0 - 0.371 * p - 0.928 * y + 0.683, 0.998 * p + 0.062 * y + 0.012), 0 - 0.800 * p + 0.600 * y - 0.608)))
        q = np.minimum(q, np.minimum(_oval(p + 0.160, y - 0.040, 0.130, 0.044), _reach(p, y, -0.120, 0.420, 0.080, 0.640) - 0.040))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.420, 0.060, -0.640, 0.070), _reach(p, y, -0.640, 0.070, -0.720, 0.240)), _reach(p, y, -0.720, 0.240, -0.640, 0.380)) - 0.036)
        v = np.minimum(np.maximum(np.abs(p - 0.440) - 0.260, np.abs(y - 0.330) - 0.022), np.minimum(_reach(np.abs(p - 0.440), y, 0.200, 0.320, 0.220, 0.000), _reach(np.abs(p - 0.440), y, 0.090, 0.320, 0.100, 0.000)) - 0.018)
        t = np.maximum(_oval(p - 0.440, y - 0.570, 0.230, 0.220), np.maximum(y - 0.740, 0.350 - y))
        t = np.minimum(t, np.maximum(np.abs(p - 0.440) - 0.170, np.abs(y - 0.745) - 0.016))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.2 * _past(np.minimum(_reach(p, y, -0.120, 0.720, -0.120, 0.720), _reach(p, y, -0.216, 0.720, -0.216, 0.720)), 0.024) + 1 * _past(np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.672, 0.774 * p - 0.633 * y + 0.542), 0 - 0.774 * p - 0.633 * y + 0.282), 0) + 0.9 * _past(np.minimum(np.minimum(_reach(p, y, -0.110, 0.660, 0.020, 0.690), _reach(p, y, -0.110, 0.645, 0.020, 0.640)), np.minimum(_reach(p, y, -0.226, 0.660, -0.356, 0.690), _reach(p, y, -0.226, 0.645, -0.356, 0.640))), 0.005) + 0.9 * _past(np.abs(np.sin(17 * y)), 0.200) * _past(_oval(p + 0.360, y - 0.340, 0.080, 0.170), 0) + 1 * _past(np.abs(np.maximum(_oval(p - 0.440, y - 0.570, 0.206, 0.196), np.maximum(y - 0.690 - 0.008 * np.sin(40 * p), 0.380 - y))), 0.007) + 1.5 * _past(np.minimum(_oval(p - 0.420, y - 0.570, 0.076, 0.044), np.maximum(np.maximum(0 - 0.530 * p + 0.848 * y - 0.229, 1.000 * p + 0.000 * y - 0.560), 0 - 0.530 * p - 0.848 * y + 0.738)), 0) + 0.9 * _past(np.minimum(_reach(p, y, 0.340, 0.630, 0.340, 0.630), np.minimum(_reach(p, y, 0.325, 0.660, 0.325, 0.660), _reach(p, y, 0.560, 0.450, 0.560, 0.450))), 0.010) + 0.9 * _past(np.minimum(_reach(p, y, 0.560, 0.390, 0.550, 0.480), _reach(p, y, 0.300, 0.400, 0.320, 0.470)), 0.007)
        return d, lamp
    if kind == 227:                                             # somebody asleep, in a bed, with the window open
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p) - 0.600, np.abs(y - 0.220) - 0.070), np.minimum(np.maximum(np.abs(p + 0.620) - 0.030, np.abs(y - 0.360) - 0.360), np.maximum(np.abs(p - 0.620) - 0.030, np.abs(y - 0.250) - 0.250)))
        q = np.minimum(q, np.minimum(_reach(p, y, -0.620, 0.750, -0.620, 0.750) - 0.044, _reach(p, y, 0.620, 0.530, 0.620, 0.530) - 0.040))
        v = np.minimum(_oval(p + 0.440, y - 0.340, 0.170, 0.080), _oval(p + 0.420, y - 0.450, 0.090, 0.080))
        v = np.minimum(v, np.maximum(np.maximum(np.abs(p - 0.120) - 0.480, 0.270 - y), y - 0.420 - 0.080 * np.exp(0 - 60 * (p - 0.050) * (p - 0.050)) - 0.030 * np.sin(9 * p)))
        v = np.minimum(v, np.minimum(_oval(p - 0.480, y - 0.500, 0.034, 0.090), _oval(p - 0.560, y - 0.500, 0.034, 0.090)))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.430, 0.520, -0.330, 0.640), _reach(p, y, -0.330, 0.640, -0.220, 0.560)) - 0.026, _reach(p, y, -0.210, 0.545, -0.210, 0.545) - 0.030))
        t = np.minimum(_oval(p - 0.120, y - 0.490, 0.100, 0.050), np.minimum(_oval(p - 0.030, y - 0.520, 0.044, 0.040), np.minimum(np.maximum(np.maximum(0.447 * p - 0.894 * y + 0.483, 0.759 * p + 0.651 * y - 0.384), 0 - 1.000 * p + 0.000 * y - 0.000), np.maximum(np.maximum(0 - 0.298 * p - 0.954 * y + 0.539, 0.999 * p + 0.044 * y - 0.086), 0 - 0.759 * p + 0.651 * y - 0.338))))
        t = np.minimum(t, _reach(p, y, 0.210, 0.480, 0.300, 0.500) - 0.015)
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1 * _past(np.maximum(np.abs(p + 0.400) - 0.022, np.abs(y - 0.455) - 0.007), 0) + 0.9 * _past(_oval(p + 0.440, y - 0.420, 0.014, 0.012), 0) + 0.9 * _past(np.abs(np.sin(17 * (p + 0.010))), 0.150) * _past(np.maximum(np.abs(p - 0.120) - 0.450, np.abs(y - 0.350) - 0.060), 0) + 0.9 * _past(np.abs(y - 0.350), 0.007) * _past(np.abs(p - 0.120), 0.450) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, -0.280, 0.780, -0.200, 0.780), _reach(p, y, -0.200, 0.780, -0.280, 0.700)), _reach(p, y, -0.280, 0.700, -0.200, 0.700)), 0.008) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, -0.150, 0.920, -0.040, 0.920), _reach(p, y, -0.040, 0.920, -0.150, 0.810)), _reach(p, y, -0.150, 0.810, -0.040, 0.810)), 0.009) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, 0.030, 1.090, 0.170, 1.090), _reach(p, y, 0.170, 1.090, 0.030, 0.950)), _reach(p, y, 0.030, 0.950, 0.170, 0.950)), 0.011) + 1 * _past(np.abs(_reach(p, y, -0.620, 0.750, -0.620, 0.750) - 0.024), 0.006) + 0.9 * _past(np.abs(p + 0.620), 0.008) * _past(np.abs(y - 0.360), 0.300) + 0.8 * _past(np.abs(p - 0.620), 0.008) * _past(np.abs(y - 0.250), 0.200)
        return d, lamp
    if kind == 228:                                             # somebody on a bouncing thing with ears
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p, y - 0.440, 0.290, 0.270), np.minimum(_reach(p, y, 0.160, 0.660, 0.240, 0.850) - 0.034, _reach(p, y, 0.070, 0.690, 0.110, 0.890) - 0.034))
        v = np.minimum(_reach(p, y, -0.080, 0.700, -0.120, 0.930) - 0.096, _oval(p + 0.110, y - 1.100, 0.084, 0.092))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.080, 0.960, 0.060, 0.900), _reach(p, y, 0.060, 0.900, 0.200, 0.850)), np.minimum(_reach(p, y, -0.060, 0.700, 0.160, 0.700), _reach(p, y, 0.160, 0.700, 0.340, 0.560))) - 0.038)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.340, 0.560, 0.450, 0.600) - 0.036, _reach(p, y, -0.180, 1.120, -0.360, 1.180) - 0.024), _reach(p, y, -0.180, 1.090, -0.340, 1.080) - 0.020))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.180, 1.130, -0.180, 1.130) - 0.028, np.maximum(_oval(p + 0.110, y - 1.130, 0.094, 0.086), 1.120 - y)))
        t = np.maximum(_oval(p, y - 0.020, 0.260, 0.030), 0 - y)
        t = np.minimum(t, np.minimum(_reach(p, y, -0.720, 0.000, -0.720, 0.360) - 0.018, _oval(p + 0.720, y - 0.440, 0.130, 0.120)))
        t = np.minimum(t, np.minimum(_oval(p - 0.660, y - 0.120, 0.090, 0.080), np.minimum(_oval(p - 0.740, y - 0.200, 0.050, 0.046), _oval(p - 0.560, y - 0.060, 0.050, 0.030))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, -0.080, 0.530, -0.080, 0.530), _reach(p, y, 0.100, 0.530, 0.100, 0.530)), 0.036) + 1.1 * _past(np.maximum(np.abs(_oval(p - 0.010, y - 0.440, 0.170, 0.140)) - 0.010, y - 0.410), 0) + 1 * _past(np.abs(np.sin(18 * y + 1)), 0.300) * _past(_reach(p, y, -0.080, 0.720, -0.120, 0.930), 0.074) + 1.1 * _past(_reach(p, y, -0.076, 1.104, -0.076, 1.104), 0.012) + 1 * _past(np.maximum(np.abs(p + 0.070) - 0.026, np.abs(y - 1.062) - 0.010), 0) + 1 * _past(np.minimum(_reach(p, y, -0.260, 0.120, -0.330, 0.200), np.minimum(_reach(p, y, 0.260, 0.120, 0.330, 0.200), np.minimum(_reach(p, y, -0.200, 0.070, -0.300, 0.080), _reach(p, y, 0.200, 0.070, 0.300, 0.080)))), 0.008) + 1 * _past(_reach(p, y, 0.762, 0.210, 0.762, 0.210), 0.010)
        return d, lamp
    if kind == 229:                                             # a gnome, fishing, in something that was meant for the birds
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.260) - 0.150 - 0.060 * np.maximum(0.400 - y, 0) / 0.200, np.abs(y - 0.420) - 0.150), _oval(p + 0.250, y - 0.650, 0.110, 0.100))
        q = np.minimum(q, np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.700, 0.886 * p + 0.464 * y - 0.227), 0 - 0.990 * p + 0.141 * y - 0.485), np.maximum(_oval(p + 0.230, y - 0.560, 0.120, 0.170), y - 0.620)))
        q = np.minimum(q, np.minimum(_reach(p, y, -0.200, 0.300, 0.020, 0.310) - 0.054, np.minimum(_reach(p, y, 0.020, 0.310, 0.050, 0.140) - 0.050, _oval(p - 0.090, y - 0.100, 0.090, 0.044))))
        v = np.minimum(np.maximum(_oval(p + 0.280, y - 0.200, 0.260, 0.120), 0.150 - y), np.maximum(np.abs(p + 0.280) - 0.070 - 0.100 * np.maximum(0.060 - y, 0), np.abs(y - 0.080) - 0.090))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.160, 0.500, 0.020, 0.480), _reach(p, y, 0.020, 0.480, 0.090, 0.540)) - 0.036)
        t = np.minimum(_reach(p, y, 0.040, 0.500, 0.480, 0.900) - 0.012, _reach(p, y, 0.480, 0.900, 0.500, 0.380) - 0.006)
        t = np.minimum(t, np.minimum(np.maximum(_oval(p - 0.500, y - 0.260, 0.260, 0.070), y - 0.280), np.minimum(np.maximum(np.abs(p - 0.500) - 0.044 - 0.300 * np.maximum(0.060 - y, 0), np.abs(y - 0.110) - 0.120), np.maximum(np.abs(p - 0.500) - 0.110, np.abs(y - 0.020) - 0.020))))
        t = np.minimum(t, np.minimum(_oval(p - 0.660, y - 0.360, 0.070, 0.046), np.minimum(_reach(p, y, 0.610, 0.420, 0.610, 0.420) - 0.034, np.maximum(np.maximum(0 - 0.625 * p + 0.781 * y + 0.150, 0.819 * p - 0.573 * y - 0.395), 0 - 0.992 * p - 0.124 * y + 0.757))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.2 * _past(np.minimum(_reach(p, y, -0.200, 0.680, -0.200, 0.680), _reach(p, y, -0.280, 0.680, -0.280, 0.680)), 0.014) + 1 * _past(_oval(p + 0.225, y - 0.640, 0.028, 0.024), 0) + 0.9 * _past(np.abs(np.abs(y - 0.550 + 0.8 * np.abs(p + 0.230)) - 0.020), 0.006) * _past(np.abs(p + 0.230), 0.070) + 1 * _past(np.abs(y - 0.722), 0.012) * _past(np.abs(p + 0.250), 0.120) + 1 * _past(np.maximum(np.abs(y - 0.350) - 0.014, np.abs(p + 0.260) - 0.150), 0) + 1.2 * _past(np.maximum(np.abs(np.abs(p + 0.260) - 0.030) - 0.006, np.abs(y - 0.350) - 0.028), 0) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -0.420, 0.250, -0.420, 0.250), _reach(p, y, -0.280, 0.270, -0.280, 0.270)), _reach(p, y, -0.150, 0.240, -0.150, 0.240)), 0.022) + 1.2 * _past(_reach(p, y, 0.500, 0.370, 0.500, 0.370), 0.016) + 1 * _past(np.abs(y - 0.272), 0.007) * _past(np.abs(p - 0.500), 0.220) + 1.1 * _past(_reach(p, y, 0.600, 0.428, 0.600, 0.428), 0.009)
        return d, lamp
    if kind == 230:                                             # a llama, who has heard about you
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.120, y - 0.460, 0.330, 0.190), _reach(p, y, 0.120, 0.540, 0.210, 0.920) - 0.080)
        q = np.minimum(q, np.minimum(_oval(p - 0.250, y - 0.970, 0.110, 0.084), _oval(p - 0.350, y - 0.945, 0.080, 0.052)))
        q = np.minimum(q, np.minimum(np.maximum(np.maximum(0.164 * p - 0.986 * y + 0.981, 0.919 * p + 0.394 * y - 0.599), 0 - 1.000 * p + 0.000 * y + 0.150), np.maximum(np.maximum(0 - 0.164 * p - 0.986 * y + 1.053, 0.995 * p + 0.100 * y - 0.385), 0 - 0.952 * p + 0.306 * y - 0.101)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.360, 0.360, -0.370, 0.030), _reach(p, y, -0.260, 0.340, -0.250, 0.030)), np.minimum(_reach(p, y, 0.040, 0.340, 0.030, 0.030), _reach(p, y, 0.130, 0.360, 0.150, 0.030))) - 0.042)
        q = np.minimum(q, np.minimum(_oval(p + 0.450, y - 0.540, 0.060, 0.090), _oval(p + 0.120, y - 0.370, 0.300, 0.130) - 0.012 * np.abs(np.sin(34 * p))))
        v = np.maximum(np.maximum(np.abs(p + 0.120) - 0.170, np.abs(y - 0.560) - 0.130), 0.450 - y + 0.020 * np.abs(np.sin(50 * p)))
        v = np.minimum(v, np.minimum(_oval(p + 0.120, y - 0.740, 0.110, 0.100), np.maximum(np.abs(p + 0.120) - 0.140, np.abs(y - 0.820) - 0.030)))
        t = np.minimum(np.maximum(np.abs(p - 0.640) - 0.020, np.abs(y - 0.350) - 0.350), np.maximum(np.maximum(np.abs(y - 0.640) - 0.050, 0.500 - p), p - 0.780))
        t = np.minimum(t, np.maximum(np.maximum(0.600 * p + 0.800 * y - 1.028, 0.600 * p - 0.800 * y - 0.004), 0 - 1.000 * p + 0.000 * y + 0.780))
        t = np.minimum(t, np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.000, 0.817 * p + 0.577 * y + 0.408), 0 - 0.905 * p + 0.426 * y - 0.814), np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.000, 0.819 * p + 0.573 * y + 0.344), 0 - 0.781 * p + 0.625 * y - 0.562)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.2 * _past(_reach(p, y, 0.270, 0.990, 0.270, 0.990), 0.015) + 1 * _past(_reach(p, y, 0.235, 1.018, 0.300, 1.008), 0.007) + 1 * _past(np.maximum(np.abs(y - 0.925 - 0.2 * (p - 0.370)) - 0.006, np.abs(p - 0.375) - 0.044), 0) + 1.2 * _past(np.minimum(_reach(p, y, 0.135, 1.060, 0.135, 1.060), np.minimum(_reach(p, y, 0.300, 1.066, 0.300, 1.066), _reach(p, y, 0.130, 0.700, 0.130, 0.700))), 0.022) + 1 * _past(np.abs(np.sin(26 * y)), 0.300) * _past(np.maximum(np.abs(p + 0.120) - 0.140, np.abs(y - 0.570) - 0.090), 0) + 1 * _past(np.abs(np.abs(p + 0.120) + 0.6 * np.abs(y - 0.750) - 0.060), 0.010) * _past(np.abs(y - 0.750), 0.090) + 1 * _past(np.maximum(np.abs(p - 0.640) - 0.100, np.abs(y - 0.640) - 0.010), 0) + 1 * _past(np.minimum(_reach(p, y, 0.460, 0.930, 0.460, 0.930), np.minimum(_reach(p, y, 0.500, 0.916, 0.500, 0.916), _reach(p, y, 0.540, 0.890, 0.540, 0.890))), 0.011) + 0.9 * _past(np.abs(y - 0.700 + 0.1 * np.abs(p - 0.180)), 0.010) * _past(np.abs(p - 0.160), 0.080)
        return d, lamp
    if kind == 231:                                             # a lookout, at the top of the mast, with a telescope pointed at a gull
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p) - 0.024 - 0.010 * (1 - y), np.abs(y - 0.480) - 0.480), np.maximum(np.abs(p) - 0.130 - 0.120 * (y - 0.520), np.abs(y - 0.590) - 0.080))
        q = np.minimum(q, np.maximum(np.abs(p) - 0.170, np.abs(y - 0.672) - 0.013))
        q = np.minimum(q, np.minimum(np.maximum(np.abs(p) - 0.420, np.abs(y - 0.420) - 0.016), np.maximum(np.maximum(np.abs(p) - 0.380 + 0.120 * np.sin(3.14159 * (y - 0.120) / 0.290), y - 0.410), 0.120 - y + 0.050 * np.cos(4 * p))))
        q = np.minimum(q, np.minimum(_reach(np.abs(p), y, 0.130, 0.540, 0.700, 0.000), _reach(np.abs(p), y, 0.090, 0.540, 0.560, 0.000)) - 0.007)
        v = np.minimum(np.maximum(np.abs(p) - 0.080, np.abs(y - 0.760) - 0.110), _oval(p - 0.010, y - 0.950, 0.068, 0.076))
        v = np.minimum(v, np.minimum(np.maximum(np.abs(p - 0.005) - 0.080, np.abs(y - 1.010) - 0.026), np.minimum(_reach(p, y, -0.070, 1.000, -0.170, 0.960), _reach(p, y, -0.070, 1.000, -0.160, 1.010)) - 0.011))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.060, 0.830, 0.170, 0.840), _reach(p, y, 0.170, 0.840, 0.190, 0.930)), np.minimum(_reach(p, y, -0.060, 0.830, -0.190, 0.720), _reach(p, y, -0.190, 0.720, -0.150, 0.660))) - 0.030)
        t = np.minimum(_reach(p, y, 0.080, 0.950, 0.230, 0.980) - 0.024, _reach(p, y, 0.220, 0.978, 0.400, 1.012) - 0.034)
        t = np.minimum(t, np.minimum(np.maximum(np.abs(y - 1.060 - 0.050 * np.abs(np.sin(15 * (p - 0.640)))) - 0.018, np.abs(p - 0.640) - 0.200), _oval(p - 0.640, y - 1.050, 0.070, 0.026)))
        t = np.minimum(t, np.minimum(_reach(p, y, 0.700, 1.055, 0.750, 1.050) - 0.010, np.maximum(_oval(p, y + 0.040, 0.760, 0.110), 0 - y)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.2 * _past(_reach(p, y, 0.045, 0.960, 0.045, 0.960), 0.011) + 1 * _past(np.abs(np.sin(26 * y)), 0.300) * _past(np.maximum(np.abs(p) - 0.066, np.abs(y - 0.790) - 0.080), 0) + 0.9 * _past(np.abs(np.sin(26 * p)), 0.160) * _past(np.maximum(np.abs(p) - 0.120, np.abs(y - 0.590) - 0.064), 0) + 1.2 * _past(np.maximum(np.abs(p - 0.402) - 0.010, np.abs(y - 1.012) - 0.028), 0) + 1 * _past(np.abs(_reach(np.abs(p), y, 0, 0.290, 0, 0.290) - 0.090), 0.009) + 1.1 * _past(np.minimum(_reach(np.abs(p), y, 0.032, 0.304, 0.032, 0.304), _reach(p, y, 0, 0.262, 0, 0.262)), 0.017) + 1 * _past(_reach(p, y, 0.692, 1.062, 0.692, 1.062), 0.008)
        return d, lamp
    if kind == 232:                                             # a mantis, saying grace
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_reach(p, y, -0.460, 0.300, -0.040, 0.500) - 0.070 - 0.040 * np.exp(0 - 14 * (p + 0.280) * (p + 0.280)), _reach(p, y, -0.040, 0.500, 0.120, 0.880) - 0.040)
        q = np.minimum(q, np.maximum(np.maximum(0.087 * p + 0.996 * y - 0.998, 0.852 * p - 0.524 * y + 0.301), 0 - 0.707 * p - 0.707 * y + 0.721) - 0.014)
        q = np.minimum(q, np.minimum(_reach(p, y, 0.030, 0.995, 0.030, 0.995), _reach(p, y, 0.245, 0.980, 0.245, 0.980)) - 0.036)
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.090, 1.010, 0.060, 1.130), _reach(p, y, 0.060, 1.130, -0.060, 1.190)), np.minimum(_reach(p, y, 0.180, 1.005, 0.240, 1.130), _reach(p, y, 0.240, 1.130, 0.370, 1.170))) - 0.007)
        v = np.minimum(np.minimum(_reach(p, y, 0.080, 0.760, 0.270, 0.620) - 0.030, _reach(p, y, 0.270, 0.620, 0.400, 0.860) - 0.040), _reach(p, y, 0.400, 0.860, 0.330, 0.660) - 0.018)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.070, 0.730, 0.200, 0.560) - 0.026, _reach(p, y, 0.200, 0.560, 0.330, 0.780) - 0.034), _reach(p, y, 0.330, 0.780, 0.270, 0.590) - 0.015))
        t = np.minimum(np.minimum(_reach(p, y, -0.080, 0.480, 0.040, 0.360), _reach(p, y, 0.040, 0.360, 0.100, 0.040)), np.minimum(_reach(p, y, -0.160, 0.440, -0.180, 0.260), _reach(p, y, -0.180, 0.260, -0.100, 0.040)))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, -0.200, 0.440, -0.320, 0.520), _reach(p, y, -0.320, 0.520, -0.440, 0.040)), np.minimum(_reach(p, y, -0.120, 0.480, -0.240, 0.620), _reach(p, y, -0.240, 0.620, -0.600, 0.040)))) - 0.015
        b = np.minimum(np.maximum(np.abs(p) - 0.760, np.abs(y - 0.022) - 0.022), np.minimum(_oval(p - 0.560, y - 0.044, 0.150, 0.030), np.minimum(_oval(p - 0.560, y - 0.110, 0.080, 0.050), _reach(p, y, 0.650, 0.130, 0.650, 0.130) - 0.034)))
        b = np.minimum(b, _reach(p, y, 0.560, 0.150, 0.490, 0.220) - 0.020)
        d = np.minimum(np.minimum(q, v), np.minimum(t, b))
        lamp = 1.4 * _past(np.minimum(_reach(p, y, 0.030, 0.995, 0.030, 0.995), _reach(p, y, 0.245, 0.980, 0.245, 0.980)), 0.022) + 1 * _past(_reach(p, y, 0.130, 0.892, 0.180, 0.888), 0.007) + 0.9 * _past(np.abs(np.sin(30 * y)), 0.300) * _past(_reach(p, y, 0.290, 0.660, 0.390, 0.840), 0.018) + 1 * _past(_reach(p, y, -0.440, 0.330, -0.080, 0.510), 0.007) + 0.9 * _past(np.abs(np.sin(24 * p)), 0.160) * _past(_reach(p, y, -0.440, 0.290, -0.120, 0.440), 0.038) + 1 * _past(_reach(p, y, 0.662, 0.138, 0.662, 0.138), 0.010) + 0.9 * _past(np.abs(np.abs(p - 0.560) - 0.030), 0.006) * _past(np.abs(y - 0.115), 0.034)
        return d, lamp
    if kind == 233:                                             # a dodo, in no danger at all
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.100, y - 0.480, 0.300, 0.250), _reach(p, y, 0.080, 0.600, 0.180, 0.860) - 0.080)
        q = np.minimum(q, np.minimum(_oval(p - 0.200, y - 0.920, 0.120, 0.110), np.minimum(_reach(p, y, 0.280, 0.920, 0.430, 0.900) - 0.048, _reach(p, y, 0.430, 0.900, 0.500, 0.810) - 0.042)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.170, 0.260, -0.180, 0.050), _reach(p, y, -0.020, 0.260, 0.000, 0.050)) - 0.034, np.minimum(np.minimum(_reach(p, y, -0.180, 0.040, -0.070, 0.020), _reach(p, y, 0.000, 0.040, 0.110, 0.020)), np.minimum(_reach(p, y, -0.180, 0.040, -0.260, 0.020), _reach(p, y, 0.000, 0.040, -0.070, 0.020))) - 0.020))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.420, 0.660, -0.420, 0.660), _reach(p, y, -0.470, 0.580, -0.470, 0.580)), np.minimum(_reach(p, y, -0.360, 0.720, -0.360, 0.720), _reach(p, y, -0.440, 0.500, -0.440, 0.500))) - 0.054)
        v = np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y - 0.000, 0.625 * p + 0.781 * y - 0.537), 0 - 0.625 * p + 0.781 * y + 0.350), np.maximum(np.abs(p - 0.710) - 0.016, np.abs(y - 0.250) - 0.250))
        v = np.minimum(v, np.maximum(np.abs(p - 0.710) - 0.160, np.abs(y - 0.520) - 0.090))
        t = np.minimum(np.maximum(_oval(p + 0.700, y - 0.030, 0.170, 0.070), 0 - y), np.minimum(_oval(p + 0.750, y - 0.120, 0.044, 0.056), _oval(p + 0.660, y - 0.124, 0.044, 0.056)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.3 * _past(_reach(p, y, 0.226, 0.950, 0.226, 0.950), 0.020) + 1 * _past(np.abs(_oval(p - 0.226, y - 0.945, 0.050, 0.046)), 0.007) + 1 * _past(_reach(p, y, 0.300, 0.885, 0.450, 0.858), 0.006) + 1 * _past(_reach(p, y, 0.420, 0.922, 0.420, 0.922), 0.009) + 0.9 * _past(np.abs(np.abs(_oval(p + 0.170, y - 0.500, 0.150, 0.110)) - 0.030), 0.007) * _past(p, 0.010) + 1 * _past(np.minimum(_reach(p, y, -0.420, 0.660, -0.420, 0.660), _reach(p, y, -0.470, 0.580, -0.470, 0.580)), 0.020) + 1.2 * _past(np.maximum(np.abs(p - 0.690) - 0.090, np.abs(y - 0.520) - 0.012), 0) + 1.2 * _past(np.maximum(np.maximum(0.656 * p + 0.755 * y - 0.948, 0.656 * p - 0.755 * y - 0.163), 0 - 1.000 * p + 0.000 * y + 0.800), 0) + 0.9 * _past(np.minimum(_reach(p, y, -0.750, 0.130, -0.750, 0.130), _reach(p, y, -0.660, 0.134, -0.660, 0.134)), 0.013)
        return d, lamp
    if kind == 234:                                             # the last one, waiting for the last bus
        p = np.where(b < 0.5, x, -x)
        q = np.maximum(np.abs(p) - 0.100 - 0.200 * np.maximum(0.800 - y, 0) - 0.020 * np.sin(8 * y), np.maximum(y - 0.800, 0.030 + 0.034 * np.abs(np.sin(13 * p)) - y))
        q = np.minimum(q, np.minimum(_oval(p - 0.010, y - 0.890, 0.110, 0.140), np.maximum(np.maximum(0.707 * p - 0.707 * y + 0.700, 0 - 0.492 * p + 0.871 * y - 0.877), 0 - 0.243 * p - 0.970 * y + 0.827)))
        v = np.minimum(_reach(p, y, 0.060, 0.700, 0.220, 0.560) - 0.052, _reach(p, y, 0.220, 0.560, 0.330, 0.620) - 0.036)
        v = np.minimum(v, np.minimum(_reach(p, y, -0.060, 0.700, -0.240, 0.620) - 0.050, _reach(p, y, -0.240, 0.620, -0.320, 0.640) - 0.034))
        t = np.minimum(_reach(p, y, -0.330, 0.020, -0.330, 1.130) - 0.013, np.maximum(np.maximum(_oval(p + 0.130, y - 0.960, 0.330, 0.230), 0 - _oval(p + 0.110, y - 0.900, 0.330, 0.200)), 0 - p - 0.330))
        t = np.minimum(t, np.minimum(_reach(p, y, 0.640, 0.000, 0.640, 0.900) - 0.014, np.minimum(_reach(p, y, 0.640, 0.940, 0.640, 0.940) - 0.076, np.maximum(np.abs(p - 0.640) - 0.070, np.abs(y - 0.640) - 0.090))))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p - 0.360) - 0.040, np.abs(y - 0.680) - 0.052), np.maximum(np.abs(p + 0.660) - 0.160, np.abs(y - 0.170) - 0.016)))
        t = np.minimum(t, np.minimum(_reach(np.abs(p + 0.660), y, 0.130, 0.170, 0.140, 0.000) - 0.013, np.minimum(np.maximum(np.abs(p + 0.660) - 0.070, np.abs(y - 0.240) - 0.056), np.maximum(np.abs(_oval(p + 0.660, y - 0.300, 0.036, 0.040)) - 0.008, 0.290 - y))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, 0.034, 0.900, 0.034, 0.900), _reach(p, y, -0.036, 0.900, -0.036, 0.900)), 0.017) + 0.9 * _past(np.abs(_oval(p, y - 0.880, 0.076, 0.100)), 0.006) + 1 * _past(np.maximum(np.abs(p) - 0.036, np.abs(y - 0.830) - 0.006), 0) + 0.9 * _past(np.abs(np.abs(p) - 0.040 - 0.090 * np.maximum(0.700 - y, 0)), 0.006) * _past(np.abs(y - 0.380), 0.290) + 1.2 * _past(np.abs(_reach(p, y, 0.640, 0.940, 0.640, 0.940) - 0.052), 0.009) + 1.2 * _past(np.maximum(np.abs(p - 0.640) - 0.036, np.abs(y - 0.940) - 0.010), 0) + 0.9 * _past(np.abs(np.sin(60 * y)), 0.360) * _past(np.maximum(np.abs(p - 0.640) - 0.050, np.abs(y - 0.640) - 0.068), 0) + 1 * _past(np.abs(np.abs(y - 0.680) - np.abs(p - 0.360)), 0.008) * _past(np.maximum(np.abs(p - 0.360) - 0.036, np.abs(y - 0.680) - 0.040), 0) + 1 * _past(np.maximum(np.abs(p + 0.660) - 0.050, np.abs(y - 0.240) - 0.007), 0)
        return d, lamp
    if kind == 235:                                             # a beaver, and a tree that has nearly made up its mind
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p - 0.120, y - 0.320, 0.190, 0.290), _oval(p - 0.030, y - 0.660, 0.140, 0.120))
        q = np.minimum(q, np.minimum(_oval(p + 0.090, y - 0.620, 0.080, 0.064), np.minimum(_reach(p, y, 0.100, 0.770, 0.100, 0.770) - 0.036, _oval(p + 0.030, y - 0.040, 0.130, 0.044))))
        q = np.minimum(q, np.minimum(_oval(p - 0.440, y - 0.090, 0.270, 0.076), np.minimum(_reach(p, y, 0.030, 0.450, -0.120, 0.420), _reach(p, y, 0.040, 0.360, -0.100, 0.320)) - 0.040))
        v = np.maximum(np.maximum(np.abs(p + 0.330) - 0.024 - 0.60 * np.abs(y - 0.480), np.abs(y - 0.480) - 0.170), np.abs(p + 0.330) - 0.110)
        v = np.minimum(v, np.minimum(np.maximum(np.abs(p + 0.330) - 0.110 - 0.200 * np.maximum(0.080 - y, 0), np.abs(y - 0.160) - 0.160), _reach(p, y, -0.330, 0.640, -0.430, 1.020) - 0.100))
        v = np.minimum(v, np.minimum(_oval(p + 0.440, y - 1.030, 0.300, 0.170), _oval(p + 0.200, y - 0.920, 0.170, 0.110)))
        t = np.minimum(np.minimum(_reach(p, y, 0.740, 0.050, 0.740, 0.050), _reach(p, y, 0.800, 0.050, 0.800, 0.050)), np.minimum(_reach(p, y, 0.860, 0.050, 0.860, 0.050), np.minimum(_reach(p, y, 0.770, 0.130, 0.770, 0.130), _reach(p, y, 0.830, 0.130, 0.830, 0.130)))) - 0.046
        t = np.minimum(t, np.minimum(_oval(p + 0.760, y - 0.030, 0.110, 0.036), np.minimum(_oval(p - 0.800, y - 0.250, 0.050, 0.070), _reach(p, y, 0.800, 0.340, 0.800, 0.340) - 0.036)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.020, 0.700, -0.020, 0.700), 0.020) + 1.3 * _past(np.maximum(np.abs(p + 0.120) - 0.022, np.abs(y - 0.560) - 0.034), 0) * _past(0.004, np.abs(p + 0.120)) + 0.9 * _past(np.abs(np.sin(17 * (p + y))), 0.160) * _past(_oval(p - 0.440, y - 0.090, 0.240, 0.056), 0) + 0.9 * _past(np.abs(np.sin(17 * (p - y))), 0.160) * _past(_oval(p - 0.440, y - 0.090, 0.240, 0.056), 0) + 1 * _past(np.abs(np.abs(y - 0.480) - 0.120), 0.007) * _past(np.abs(p + 0.330), 0.084) + 1 * _past(_oval(p - 0.120, y - 0.300, 0.100, 0.180), 0) * _past(np.abs(np.sin(26 * y)), 0.160) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, 0.740, 0.050, 0.740, 0.050), _reach(p, y, 0.800, 0.050, 0.800, 0.050)), np.minimum(_reach(p, y, 0.860, 0.050, 0.860, 0.050), np.minimum(_reach(p, y, 0.770, 0.130, 0.770, 0.130), _reach(p, y, 0.830, 0.130, 0.830, 0.130)))), 0.018) + 0.9 * _past(np.minimum(np.minimum(_reach(p, y, -0.200, 0.340, -0.200, 0.340), _reach(p, y, -0.170, 0.250, -0.170, 0.250)), _reach(p, y, -0.190, 0.440, -0.190, 0.440)), 0.013) + 1 * _past(_reach(p, y, 0.788, 0.350, 0.788, 0.350), 0.010)
        return d, lamp
    if kind == 236:                                             # two people walking ten paces, each of whom has remembered something
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        s = np.abs(p)
        q = np.minimum(_oval(s - 0.300, y - 0.960, 0.066, 0.076), _reach(s, y, 0.260, 0.840, 0.230, 0.540) - 0.080)
        q = np.minimum(q, np.minimum(np.maximum(np.abs(s - 0.300) - 0.060, np.abs(y - 1.090) - 0.076), np.maximum(np.abs(s - 0.300) - 0.110, np.abs(y - 1.016) - 0.012)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(s, y, 0.250, 0.500, 0.390, 0.280), _reach(s, y, 0.390, 0.280, 0.420, 0.040)), np.minimum(_reach(s, y, 0.230, 0.500, 0.190, 0.270), _reach(s, y, 0.190, 0.270, 0.060, 0.080))) - 0.044)
        q = np.minimum(q, np.minimum(_oval(s - 0.460, y - 0.030, 0.070, 0.030), np.maximum(np.maximum(0 - 0.778 * s + 0.628 * y - 0.150, 0.730 * s - 0.684 * y + 0.169), 0.857 * s - 0.514 * y + 0.065)))
        v = np.minimum(_reach(s, y, 0.290, 0.800, 0.430, 0.720), _reach(s, y, 0.430, 0.720, 0.400, 0.880)) - 0.036
        v = np.minimum(v, np.minimum(_reach(s, y, 0.400, 0.900, 0.420, 1.060) - 0.018, _reach(s, y, 0.392, 0.880, 0.440, 0.900) - 0.018))
        t = np.minimum(np.maximum(np.abs(p - 0.760) - 0.020, np.abs(y - 0.330) - 0.330), _oval(p - 0.760, y - 0.720, 0.160, 0.170))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p + 0.760) - 0.020, np.abs(y - 0.300) - 0.300), _oval(p + 0.760, y - 0.660, 0.150, 0.150)))
        t = np.minimum(t, np.minimum(_oval(p, y - 0.090, 0.064, 0.090), np.minimum(_reach(p, y, 0, 0.210, 0, 0.210) - 0.050, np.minimum(np.maximum(np.maximum(0.507 * p - 0.862 * y + 0.221, 0.928 * p + 0.371 * y - 0.084), 0 - 0.992 * p + 0.124 * y - 0.072), np.maximum(np.maximum(0 - 0.507 * p - 0.862 * y + 0.221, 0.992 * p + 0.124 * y - 0.072), 0 - 0.928 * p + 0.371 * y - 0.084)))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.2 * _past(_reach(s, y, 0.336, 0.970, 0.336, 0.970), 0.011) + 1 * _past(np.maximum(np.abs(s - 0.300) - 0.058, np.abs(y - 1.036) - 0.010), 0) + 1 * _past(np.abs(s - 0.290 - 0.10 * (y - 0.700)), 0.006) * _past(np.abs(y - 0.700), 0.140) + 1.1 * _past(np.minimum(np.minimum(_reach(s, y, 0.260, 0.780, 0.260, 0.780), _reach(s, y, 0.254, 0.710, 0.254, 0.710)), _reach(s, y, 0.248, 0.640, 0.248, 0.640)), 0.011) + 1 * _past(_reach(s, y, 0.410, 0.930, 0.420, 1.050), 0.006) + 1 * _past(np.maximum(np.abs(s - 0.346) - 0.018, np.abs(y - 0.930) - 0.006), 0) + 1.3 * _past(_reach(s, y, 0.019, 0.220, 0.019, 0.220), 0.009) + 0.8 * _past(np.abs(_oval(p - 0.760, y - 0.720, 0.110, 0.120)), 0.006) + 0.8 * _past(np.abs(_oval(p + 0.760, y - 0.660, 0.100, 0.104)), 0.006)
        return d, lamp
    if kind == 237:                                             # somebody's washing, and all of it is his
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(np.abs(p) - 0.800) - 0.018, np.abs(y - 0.470) - 0.470), np.maximum(np.abs(np.abs(p) - 0.800) - 0.080, np.abs(y - 0.900) - 0.013))
        q = np.minimum(q, np.maximum(np.abs(y - 0.760 - 0.200 * p * p) - 0.007, np.abs(p) - 0.800))
        v = np.maximum(np.maximum(np.abs(p + 0.420) - 0.120 - 0.040 * np.sin(5 * y), np.abs(y - 0.560) - 0.230), 0 - np.maximum(np.abs(p + 0.420) - 0.030, y - 0.500 + 1.2 * np.abs(p + 0.420)))
        v = np.minimum(v, np.minimum(_reach(np.abs(p + 0.420), y, 0.110, 0.760, 0.200, 0.600) - 0.038, _reach(np.abs(p + 0.420), y, 0.080, 0.380, 0.090, 0.240) - 0.046))
        v = np.minimum(v, np.maximum(np.abs(p - 0.020) - 0.140 - 0.050 * np.maximum(0.700 - y, 0), np.abs(y - 0.600 - 0.020 * np.sin(16 * p)) - 0.160))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.270, 0.760, 0.280, 0.580), _reach(p, y, 0.280, 0.580, 0.350, 0.560)), np.minimum(_reach(p, y, 0.400, 0.780, 0.410, 0.600), _reach(p, y, 0.410, 0.600, 0.480, 0.580))) - 0.034)
        v = np.minimum(v, np.maximum(np.maximum(np.abs(p - 0.640) - 0.100, np.abs(y - 0.750) - 0.080), 0.740 - y - 0.9 * np.abs(np.abs(p - 0.640) - 0.050)))
        t = np.minimum(np.maximum(np.abs(p - 0.140) - 0.150 - 0.100 * (y - 0.100), np.abs(y - 0.110) - 0.110), np.minimum(_oval(p - 0.090, y - 0.230, 0.090, 0.056), _oval(p - 0.210, y - 0.230, 0.080, 0.044)))
        t = np.minimum(t, np.minimum(_oval(p + 0.180, y - 0.130, 0.070, 0.130), np.minimum(_reach(p, y, -0.170, 0.300, -0.170, 0.300) - 0.056, np.minimum(np.maximum(np.maximum(0.600 * p - 0.800 * y + 0.388, 0.894 * p + 0.447 * y + 0.004), 0 - 0.994 * p + 0.110 * y - 0.254), np.maximum(np.maximum(0 - 0.600 * p - 0.800 * y + 0.184, 0.994 * p + 0.110 * y + 0.084), 0 - 0.894 * p + 0.447 * y - 0.300)))))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.560, 0.360, 0.540, 0.100), _reach(p, y, 0.560, 0.360, 0.600, 0.100)) - 0.032, np.minimum(_oval(p - 0.560, y - 0.490, 0.050, 0.056), np.maximum(np.abs(p - 0.570) - 0.090 - 0.100 * np.maximum(0.400 - y, 0), np.abs(y - 0.310) - 0.120))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.1 * _past(np.minimum(np.minimum(_reach(p, y, -0.420, 0.720, -0.420, 0.720), _reach(p, y, -0.420, 0.660, -0.420, 0.660)), np.minimum(_reach(p, y, -0.420, 0.600, -0.420, 0.600), _reach(p, y, -0.420, 0.540, -0.420, 0.540))), 0.011) + 1 * _past(np.abs(np.sin(24 * (p - 0.020))), 0.300) * _past(np.maximum(np.abs(p - 0.020) - 0.120, np.abs(y - 0.600) - 0.130), 0) + 1 * _past(np.abs(np.sin(30 * y)), 0.300) * _past(np.minimum(_reach(p, y, 0.270, 0.760, 0.280, 0.580), _reach(p, y, 0.400, 0.780, 0.410, 0.600)), 0.026) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, 0.590, 0.780, 0.590, 0.780), _reach(p, y, 0.640, 0.770, 0.640, 0.770)), _reach(p, y, 0.690, 0.780, 0.690, 0.780)), 0.013) + 1 * _past(np.abs(np.sin(22 * p)), 0.160) * _past(np.maximum(np.abs(p - 0.140) - 0.130, np.abs(y - 0.110) - 0.090), 0) + 1 * _past(np.abs(y - 0.110), 0.006) * _past(np.abs(p - 0.140), 0.130) + 1.2 * _past(np.minimum(_reach(p, y, -0.190, 0.310, -0.190, 0.310), _reach(p, y, -0.150, 0.310, -0.150, 0.310)), 0.009) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -0.530, 0.800, -0.530, 0.800), _reach(p, y, -0.310, 0.780, -0.310, 0.780)), np.minimum(_reach(p, y, -0.110, 0.766, -0.110, 0.766), _reach(p, y, 0.140, 0.766, 0.140, 0.766))), 0.012)
        return d, lamp
    if kind == 238:                                             # a beetle going home with the shopping
        p = np.where(b < 0.5, x, -x)
        q = _reach(p, y, -0.330, 0.420, -0.330, 0.420) - 0.400
        v = np.minimum(_oval(p - 0.330, y - 0.520, 0.250, 0.130), _oval(p - 0.330, y - 0.560, 0.200, 0.120))
        v = np.minimum(v, np.minimum(_oval(p - 0.560, y - 0.360, 0.100, 0.090), np.maximum(np.maximum(0 - 0.486 * p + 0.874 * y + 0.027, 0.923 * p + 0.385 * y - 0.727), 0 - 0.447 * p - 0.894 * y + 0.501)))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.240, 0.480, 0.160, 0.640), _reach(p, y, 0.160, 0.640, 0.020, 0.560)), np.minimum(_reach(p, y, 0.330, 0.430, 0.200, 0.320), _reach(p, y, 0.200, 0.320, 0.080, 0.360))) - 0.026)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.440, 0.410, 0.500, 0.200), _reach(p, y, 0.500, 0.200, 0.440, 0.010)), np.minimum(_reach(p, y, 0.540, 0.380, 0.660, 0.200), _reach(p, y, 0.660, 0.200, 0.620, 0.010))) - 0.024)
        t = np.minimum(np.minimum(_reach(p, y, 0.880, 0.000, 0.860, 0.300), _reach(p, y, 0.820, 0.000, 0.790, 0.200)), _reach(p, y, 0.910, 0.000, 0.940, 0.220)) - 0.013
        t = np.minimum(t, np.minimum(_reach(p, y, 0.856, 0.340, 0.856, 0.340) - 0.050, _oval(p + 0.830, y - 0.050, 0.070, 0.050)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 0.9 * _past(np.abs(_reach(p, y, -0.330, 0.420, -0.330, 0.420) - 0.330), 0.006) * _past(0, np.sin(5 * np.arctan2(y - 0.420, p + 0.330))) + 0.9 * _past(np.abs(_reach(p, y, -0.330, 0.420, -0.330, 0.420) - 0.230), 0.006) * _past(0.200, np.sin(4 * np.arctan2(y - 0.420, p + 0.330) + 1)) + 0.9 * _past(np.abs(_reach(p, y, -0.330, 0.420, -0.330, 0.420) - 0.130), 0.006) * _past(0, np.sin(3 * np.arctan2(y - 0.420, p + 0.330) + 2)) + 1 * _past(np.minimum(np.maximum(np.maximum(0 - 0.316 * p - 0.949 * y + 0.379, 0.970 * p + 0.243 * y + 0.276), 0 - 0.832 * p + 0.555 * y - 0.710), np.minimum(_reach(p, y, -0.200, 0.300, -0.200, 0.300) - 0.022, _reach(p, y, -0.500, 0.300, -0.500, 0.300) - 0.026)), 0) + 1 * _past(np.abs(p - 0.330 - 0.2 * (y - 0.560)), 0.006) * _past(np.abs(y - 0.590), 0.080) + 0.9 * _past(np.abs(_oval(p - 0.330, y - 0.530, 0.200, 0.096)), 0.006) * _past(0.500, y) + 1.4 * _past(_reach(p, y, 0.590, 0.370, 0.590, 0.370), 0.017) + 1.1 * _past(_reach(p, y, 0.856, 0.340, 0.856, 0.340), 0.022) + 1 * _past(_reach(p, y, -0.870, 0.066, -0.870, 0.066), 0.009)
        return d, lamp
    if kind == 239:                                             # somebody who has been asleep for a very long time and wants the bathroom
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p, y - 0.960, 0.090, 0.106), _reach(p, y, 0, 0.790, 0.010, 0.520) - 0.116)
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.050, 0.500, 0.140, 0.270), _reach(p, y, 0.140, 0.270, 0.130, 0.050)), np.minimum(_reach(p, y, -0.040, 0.500, -0.130, 0.280), _reach(p, y, -0.130, 0.280, -0.220, 0.060))) - 0.060)
        q = np.minimum(q, np.minimum(_oval(p - 0.180, y - 0.034, 0.090, 0.034), _oval(p + 0.170, y - 0.044, 0.090, 0.034)))
        v = np.minimum(_reach(p, y, 0.060, 0.800, 0.400, 0.810) - 0.044, _reach(p, y, 0.040, 0.740, 0.360, 0.700) - 0.044)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.420, 0.810, 0.490, 0.840), _reach(p, y, 0.420, 0.810, 0.500, 0.800)), np.minimum(_reach(p, y, 0.380, 0.700, 0.450, 0.730), _reach(p, y, 0.380, 0.700, 0.460, 0.690))) - 0.015)
        v = np.minimum(v, np.minimum(_reach(p, y, 0.360, 0.770, 0.350, 0.540), np.minimum(_reach(p, y, 0.350, 0.540, 0.390, 0.440), _reach(p, y, 0.390, 0.440, 0.350, 0.360))) - 0.014)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.080, 0.940, -0.240, 0.980), _reach(p, y, -0.240, 0.980, -0.360, 0.900)), np.minimum(_reach(p, y, -0.220, 0.060, -0.420, 0.020), _reach(p, y, -0.420, 0.020, -0.560, 0.050))) - 0.014)
        t = np.maximum(np.abs(p + 0.660) - 0.120 - 0.120 * np.exp(0 - 14 * (y - 0.700) * (y - 0.700)) + 0.040 * _past(0.860, y), np.abs(y - 0.480) - 0.480)
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p - 0.740) - 0.130, np.abs(y - 0.370) - 0.370), np.maximum(np.abs(p - 0.740) - 0.160, np.abs(y - 0.750) - 0.018)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.036, 0.980, 0.036, 0.980), 0.017) + 0.9 * _past(np.abs(np.sin(26 * y + 5 * p)), 0.170) * _past(np.minimum(_reach(p, y, 0, 0.800, 0.010, 0.520) - 0.092, np.minimum(_oval(p, y - 0.960, 0.066, 0.084), np.minimum(np.minimum(_reach(p, y, 0.050, 0.500, 0.140, 0.270), _reach(p, y, 0.140, 0.270, 0.130, 0.090)), np.minimum(_reach(p, y, -0.040, 0.500, -0.130, 0.280), _reach(p, y, -0.130, 0.280, -0.220, 0.100))) - 0.036)), 0) * _past(0.034, _reach(p, y, 0.036, 0.980, 0.036, 0.980)) + 0.9 * _past(np.abs(np.sin(24 * p + 3 * y)), 0.200) * _past(np.minimum(_reach(p, y, 0.120, 0.806, 0.390, 0.810), _reach(p, y, 0.140, 0.730, 0.350, 0.700)), 0.024) + 1.2 * _past(np.minimum(_reach(p, y, -0.700, 0.830, -0.700, 0.830), _reach(p, y, -0.620, 0.830, -0.620, 0.830)), 0.016) + 1 * _past(np.abs(np.sin(22 * y)), 0.200) * _past(np.maximum(np.abs(p + 0.660) - 0.090, np.abs(y - 0.420) - 0.240), 0) + 1 * _past(np.maximum(np.abs(p + 0.660) - 0.036, np.abs(y - 0.770) - 0.008), 0) + 1 * _past(np.abs(np.maximum(np.abs(p - 0.740) - 0.096, np.abs(y - 0.360) - 0.320)), 0.006) + 1.3 * _past(_reach(p, y, 0.670, 0.360, 0.670, 0.360), 0.014) + 1.2 * _past(np.maximum(np.abs(p - 0.740) - 0.050, np.abs(y - 0.560) - 0.012), 0)
        return d, lamp
    if kind == 240:                                             # a vulture, who has all day
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.060, y - 0.680, 0.150, 0.210), np.minimum(_reach(p, y, 0.000, 0.830, 0.100, 0.900) - 0.056, _reach(p, y, 0.100, 0.900, 0.150, 0.840) - 0.044))
        q = np.minimum(q, np.minimum(_oval(p - 0.170, y - 0.820, 0.066, 0.058), np.minimum(_reach(p, y, 0.210, 0.820, 0.290, 0.790) - 0.026, _reach(p, y, 0.290, 0.790, 0.296, 0.740) - 0.018)))
        q = np.minimum(q, np.minimum(_oval(p - 0.010, y - 0.820, 0.110, 0.050) - 0.014 * np.abs(np.sin(40 * p)), np.minimum(np.maximum(np.maximum(0.496 * p + 0.868 * y - 0.466, 0.725 * p - 0.689 * y + 0.415), 0 - 0.984 * p + 0.176 * y - 0.290), _reach(p, y, -0.030, 0.500, -0.020, 0.430) - 0.022)))
        v = np.minimum(np.minimum(_reach(p, y, -0.500, 0.000, -0.440, 0.300), _reach(p, y, -0.440, 0.300, -0.480, 0.600)) - 0.046, np.minimum(_reach(p, y, -0.450, 0.340, -0.160, 0.420), _reach(p, y, -0.160, 0.420, 0.340, 0.400)) - 0.026)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.480, 0.580, -0.640, 0.820), _reach(p, y, -0.480, 0.580, -0.420, 0.880)), np.minimum(_reach(p, y, -0.560, 0.700, -0.720, 0.700), np.minimum(_reach(p, y, -0.440, 0.740, -0.330, 0.900), _reach(p, y, -0.450, 0.200, -0.680, 0.340)))) - 0.018)
        v = np.minimum(v, np.minimum(_reach(p, y, 0.200, 0.400, 0.300, 0.520), np.minimum(_reach(p, y, 0.340, 0.400, 0.420, 0.340), _reach(p, y, -0.680, 0.340, -0.740, 0.460))) - 0.014)
        t = np.maximum(np.abs(_oval(p - 0.540, y - 0.020, 0.210, 0.210)) - 0.022, 0 - y)
        t = np.minimum(t, np.maximum(np.abs(_oval(p - 0.540, y - 0.020, 0.110, 0.140)) - 0.018, 0 - y))
        t = np.minimum(t, np.minimum(np.minimum(_oval(p - 0.800, y - 0.070, 0.066, 0.056), np.maximum(np.abs(p - 0.800) - 0.034, np.abs(y - 0.024) - 0.024)), np.minimum(_reach(p, y, 0.330, 0.050, 0.760, 0.050) - 0.013, _oval(p - 0.500, y - 0.950, 0.140, 0.140))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.184, 0.836, 0.184, 0.836), 0.014) + 1 * _past(np.abs(np.sin(30 * p)), 0.300) * _past(np.abs(y - 0.822), 0.020) * _past(np.abs(p), 0.090) + 0.9 * _past(np.abs(np.sin(15 * (y - 0.3 * p))), 0.120) * _past(_oval(p + 0.080, y - 0.650, 0.100, 0.150), 0) + 1.2 * _past(np.minimum(_reach(p, y, 0.824, 0.080, 0.824, 0.080), _reach(p, y, 0.776, 0.080, 0.776, 0.080)), 0.014) + 1 * _past(np.abs(_oval(p - 0.500, y - 0.950, 0.112, 0.112)), 0.007) + 0.9 * _past(np.maximum(np.abs(p - 0.270) - 0.028, np.abs(y - 0.800) - 0.005), 0)
        return d, lamp
    if kind == 241:                                             # the beach, which is open, and which they say is perfectly safe
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.480) - 0.150, np.abs(y - 0.560) - 0.022), np.maximum(np.abs(p + 0.610) - 0.018, np.abs(y - 0.700) - 0.160))
        q = np.minimum(q, np.minimum(_reach(np.abs(p + 0.480), y, 0.120, 0.550, 0.190, -0.050), np.maximum(np.abs(p + 0.480) - 0.150, np.minimum(np.abs(y - 0.180), np.abs(y - 0.360)))) - 0.014)
        v = np.minimum(_reach(p, y, -0.500, 0.640, -0.520, 0.820) - 0.066, _oval(p + 0.500, y - 0.940, 0.056, 0.064))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.480, 0.620, -0.330, 0.620), _reach(p, y, -0.330, 0.620, -0.320, 0.440)) - 0.036, np.maximum(_oval(p + 0.500, y - 0.990, 0.110, 0.026), 0.970 - y)))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.480, 0.830, -0.380, 0.900), _reach(p, y, -0.380, 0.900, -0.440, 0.950)) - 0.024, np.maximum(np.maximum(np.abs(p + 0.480) - 0.260, y - 1.200 + 2 * (p + 0.480) * (p + 0.480)), 1.080 - y + 0.030 * np.abs(np.sin(24 * p)))))
        v = np.minimum(v, _reach(p, y, -0.600, 0.600, -0.560, 1.160) - 0.011)
        t = np.maximum(np.maximum(np.maximum(0.000 * p - 1.000 * y - 0.020, 0.982 * p + 0.187 * y - 0.370), 0 - 0.759 * p + 0.651 * y - 0.033), 0.200 - _reach(p, y, 0.440, 0.220, 0.440, 0.220))
        t = np.minimum(t, np.minimum(np.maximum(_oval(p - 0.720, y - 0.010, 0.080, 0.080), 0 - y), np.minimum(_reach(p, y, 0.720, 0.130, 0.720, 0.130) - 0.050, _reach(p, y, 0.760, 0.040, 0.830, 0.240) - 0.026)))
        t = np.minimum(t, np.maximum(np.abs(y - 0.010 - 0.014 * np.sin(14 * p)) - 0.014, np.abs(p) - 0.900))
        b = np.minimum(np.maximum(np.abs(y - 0.780 - 0.050 * np.abs(np.sin(14 * (p - 0.440)))) - 0.016, np.abs(p - 0.440) - 0.200), np.maximum(np.abs(y - 0.950 - 0.040 * np.abs(np.sin(18 * (p - 0.660)))) - 0.014, np.abs(p - 0.660) - 0.160))
        d = np.minimum(np.minimum(q, v), np.minimum(t, b))
        lamp = 1.2 * _past(np.minimum(np.maximum(np.abs(p + 0.506) - 0.036, np.abs(y - 0.740) - 0.011), np.maximum(np.abs(p + 0.506) - 0.011, np.abs(y - 0.740) - 0.036)), 0) + 1.2 * _past(np.maximum(np.abs(p + 0.480) - 0.032, np.abs(y - 0.950) - 0.010), 0) + 1 * _past(np.abs(np.sin(22 * p + 0.6)), 0.350) * _past(np.maximum(np.abs(p + 0.480) - 0.200, y - 1.180 + 2.4 * (p + 0.480) * (p + 0.480)), 0) * _past(1.100, y) + 1.3 * _past(np.minimum(_reach(p, y, 0.704, 0.140, 0.704, 0.140), _reach(p, y, 0.740, 0.140, 0.740, 0.140)), 0.009) + 0.9 * _past(np.abs(p - 0.140 - 0.4 * (y - 0.140)), 0.006) * _past(np.abs(y - 0.130), 0.080) + 1 * _past(np.abs(np.maximum(np.abs(p + 0.480) - 0.120, np.abs(y - 0.270) - 0.060)), 0.005) + 1 * _past(np.maximum(np.abs(p + 0.480) - 0.080, np.abs(y - 0.270) - 0.010), 0)
        return d, lamp
    if kind == 242:                                             # a policeman, holding up everything for five small ones and their mother
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.040) - 0.110 - 0.060 * np.maximum(0.560 - y, 0), np.abs(y - 0.600) - 0.200), _oval(p + 0.040, y - 0.900, 0.076, 0.086))
        q = np.minimum(q, np.minimum(np.maximum(_oval(p + 0.040, y - 0.950, 0.088, 0.140), 0.940 - y), np.maximum(np.abs(p + 0.040) - 0.112, np.abs(y - 0.944) - 0.012)))
        q = np.minimum(q, np.minimum(_reach(np.abs(p + 0.040), y, 0.060, 0.420, 0.070, 0.050) - 0.052, _oval(np.abs(p + 0.040) - 0.100, y - 0.034, 0.080, 0.034)))
        v = np.minimum(np.minimum(_reach(p, y, 0.050, 0.750, 0.240, 0.780), _reach(p, y, 0.240, 0.780, 0.290, 0.940)) - 0.042, np.minimum(_oval(p - 0.300, y - 1.020, 0.050, 0.060), np.minimum(_reach(p, y, 0.280, 1.050, 0.270, 1.110), np.minimum(_reach(p, y, 0.300, 1.060, 0.302, 1.126), _reach(p, y, 0.322, 1.050, 0.334, 1.110))) - 0.012))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.130, 0.750, -0.330, 0.720) - 0.042, _oval(p + 0.390, y - 0.720, 0.056, 0.036)))
        t = np.minimum(_oval(p + 0.400, y - 0.120, 0.110, 0.070), np.minimum(_reach(p, y, -0.480, 0.150, -0.500, 0.260) - 0.030, np.minimum(_reach(p, y, -0.510, 0.290, -0.510, 0.290) - 0.044, _reach(p, y, -0.550, 0.284, -0.600, 0.274) - 0.014)))
        t = np.minimum(t, np.minimum(np.maximum(np.maximum(0 - 1.000 * p + 0.000 * y - 0.310, 0.781 * p - 0.625 * y + 0.298), 0 - 0.447 * p + 0.894 * y - 0.273), _reach(np.abs(p + 0.400), y, 0.030, 0.060, 0.034, 0.000) - 0.011))
        b = np.maximum(np.minimum(_oval(p - 0.375 - 0.150 * np.floor((p - 0.300) / 0.150), y - 0.050, 0.050, 0.036), np.minimum(_reach(p - 0.150 * np.floor((p - 0.300) / 0.150), y, 0.340, 0.104, 0.340, 0.104) - 0.026, _reach(p - 0.150 * np.floor((p - 0.300) / 0.150), y, 0.320, 0.100, 0.304, 0.096) - 0.008)), np.abs(p - 0.600) - 0.300)
        d = np.minimum(np.minimum(q, v), np.minimum(t, b))
        lamp = 1.2 * _past(_reach(np.abs(p + 0.040), y, 0.028, 0.906, 0.028, 0.906), 0.011) + 1 * _past(np.maximum(np.abs(p + 0.040) - 0.030, np.abs(y - 0.864) - 0.007), 0) + 1.3 * _past(_reach(p, y, -0.040, 1.010, -0.040, 1.010), 0.024) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, -0.040, 0.740, -0.040, 0.740), _reach(p, y, -0.040, 0.660, -0.040, 0.660)), np.minimum(_reach(p, y, -0.040, 0.580, -0.040, 0.580), _reach(p, y, -0.040, 0.500, -0.040, 0.500))), 0.012) + 1 * _past(np.maximum(np.abs(p + 0.040) - 0.120, np.abs(y - 0.540) - 0.012), 0) + 1.2 * _past(np.maximum(np.abs(p - 0.262) - 0.036, np.abs(y - 0.880) - 0.024), 0) + 1.2 * _past(np.maximum(np.abs(p + 0.300) - 0.022, np.abs(y - 0.726) - 0.036), 0) + 1.2 * _past(_reach(p, y, -0.518, 0.300, -0.518, 0.300), 0.009) + 0.9 * _past(np.abs(_oval(p + 0.380, y - 0.126, 0.056, 0.030)), 0.006) + 1.1 * _past(_reach(p - 0.150 * np.floor((p - 0.300) / 0.150), y, 0.334, 0.108, 0.334, 0.108), 0.007) * _past(np.abs(p - 0.600), 0.300)
        return d, lamp
    if kind == 243:                                             # a trombone, and the people who sit in front of it
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_reach(p, y, -0.330, 0.700, -0.360, 0.420) - 0.106, _oval(p + 0.300, y - 0.910, 0.080, 0.090))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.350, 0.380, -0.290, 0.200), _reach(p, y, -0.290, 0.200, -0.290, 0.040)), np.minimum(_reach(p, y, -0.390, 0.380, -0.440, 0.200), _reach(p, y, -0.440, 0.200, -0.450, 0.040))) - 0.052)
        q = np.minimum(q, np.minimum(_oval(p + 0.250, y - 0.032, 0.080, 0.032), np.minimum(_oval(p + 0.420, y - 0.032, 0.080, 0.032), np.maximum(_oval(p + 0.310, y - 0.980, 0.090, 0.050), 0.970 - y))))
        v = np.minimum(np.maximum(np.abs(y - 0.860) - 0.013, np.maximum(p - 0.560, 0 - p - 0.230)), np.maximum(np.abs(y - 0.760) - 0.013, np.maximum(p - 0.560, 0 - p - 0.060)))
        v = np.minimum(v, np.minimum(np.maximum(np.abs(_reach(p, y, 0.560, 0.810, 0.560, 0.810) - 0.050) - 0.014, 0.550 - p), np.maximum(np.abs(_reach(p, y, -0.060, 0.810, -0.060, 0.810) - 0.050) - 0.014, p + 0.050)))
        v = np.minimum(v, np.maximum(np.maximum(np.abs(y - 0.960) - 0.012 - 0.100 * np.exp(9 * (p - 0.330)), p - 0.330), 0 - p - 0.500))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.310, 0.720, -0.180, 0.660), _reach(p, y, -0.180, 0.660, -0.110, 0.800)), np.minimum(_reach(p, y, -0.300, 0.750, 0.000, 0.660), _reach(p, y, 0.000, 0.660, 0.180, 0.780))) - 0.036)
        t = np.minimum(np.minimum(_oval(p - 0.340, y - 0.300, 0.070, 0.080), _oval(p - 0.340, y - 0.110, 0.100, 0.140)), np.minimum(_oval(p - 0.560, y - 0.340, 0.070, 0.080), _oval(p - 0.560, y - 0.130, 0.100, 0.160)))
        t = np.minimum(t, np.minimum(np.minimum(_oval(p - 0.780, y - 0.290, 0.070, 0.080), _oval(p - 0.780, y - 0.100, 0.100, 0.130)), np.minimum(_reach(np.abs(p - 0.560), y, 0.070, 0.220, 0.130, 0.400), np.minimum(_reach(np.abs(p - 0.340), y, 0.070, 0.180, 0.110, 0.340), _reach(np.abs(p - 0.780), y, 0.070, 0.170, 0.110, 0.330))) - 0.022))
        t = np.minimum(t, np.minimum(_reach(p, y, -0.740, 0.000, -0.740, 0.520) - 0.012, np.maximum(np.abs(p + 0.740) - 0.110, np.abs(y - 0.600) - 0.080)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.2 * _past(_reach(p, y, -0.262, 0.930, -0.262, 0.930), 0.012) + 1 * _past(np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.780, 0.991 * p - 0.135 * y + 0.373), 0 - 0.987 * p - 0.161 * y - 0.206), 0) + 1.2 * _past(np.maximum(np.abs(p - 0.316) - 0.010, np.abs(y - 0.960) - 0.076), 0) + 0.9 * _past(np.abs(y - 0.860), 0.005) * _past(np.abs(p - 0.180), 0.360) + 0.9 * _past(np.abs(y - 0.760), 0.005) * _past(np.abs(p - 0.260), 0.280) + 1.2 * _past(np.minimum(np.minimum(_reach(np.abs(p - 0.340), y, 0.026, 0.310, 0.026, 0.310), _reach(np.abs(p - 0.560), y, 0.026, 0.350, 0.026, 0.350)), _reach(np.abs(p - 0.780), y, 0.026, 0.300, 0.026, 0.300)), 0.010) + 1 * _past(np.abs(np.sin(40 * y)), 0.300) * _past(np.maximum(np.abs(p + 0.740) - 0.086, np.abs(y - 0.600) - 0.058), 0) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, 0.420, 0.980, 0.520, 1.010), _reach(p, y, 0.420, 0.940, 0.530, 0.940)), _reach(p, y, 0.410, 1.020, 0.480, 1.080)), 0.008)
        return d, lamp
    if kind == 244:                                             # a sheep half way over a gate, being counted
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.160, y - 0.800, 0.260, 0.170), np.minimum(np.minimum(_oval(p + 0.360, y - 0.820, 0.110, 0.110), _oval(p + 0.200, y - 0.930, 0.130, 0.080)), np.minimum(_oval(p - 0.040, y - 0.860, 0.110, 0.110), _oval(p + 0.120, y - 0.680, 0.150, 0.080))))
        q = np.minimum(q, np.minimum(_oval(p - 0.180, y - 0.950, 0.100, 0.070), np.minimum(_oval(p - 0.120, y - 1.020, 0.070, 0.050), _reach(p, y, 0.110, 0.990, 0.030, 0.930) - 0.026)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.000, 0.740, 0.170, 0.680), _reach(p, y, 0.030, 0.780, 0.220, 0.760)), np.minimum(_reach(p, y, -0.330, 0.700, -0.480, 0.560), _reach(p, y, -0.270, 0.670, -0.420, 0.500))) - 0.026)
        v = np.minimum(np.maximum(np.abs(p) - 0.440, np.minimum(np.minimum(np.abs(y - 0.480), np.abs(y - 0.350)), np.minimum(np.abs(y - 0.220), np.abs(y - 0.090))) - 0.018), np.maximum(np.abs(np.abs(p) - 0.440) - 0.034, np.abs(y - 0.280) - 0.280))
        v = np.minimum(v, np.maximum(_reach(p, y, -0.440, 0.090, 0.440, 0.480) - 0.016, np.abs(p) - 0.440))
        t = np.minimum(_oval(p - 0.780, y - 0.270, 0.170, 0.130), np.minimum(_oval(p - 0.860, y - 0.340, 0.080, 0.080), _oval(p - 0.640, y - 0.350, 0.070, 0.056)))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.680, 0.200, 0.680, 0.000), _reach(p, y, 0.740, 0.180, 0.740, 0.000)), np.minimum(_reach(p, y, 0.840, 0.200, 0.840, 0.000), _reach(p, y, 0.890, 0.200, 0.890, 0.000))) - 0.018)
        t = np.minimum(t, np.minimum(_oval(p + 0.790, y - 0.240, 0.160, 0.120), _oval(p + 0.640, y - 0.300, 0.070, 0.056)))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, -0.880, 0.160, -0.880, 0.000), _reach(p, y, -0.820, 0.150, -0.820, 0.000)), np.minimum(_reach(p, y, -0.740, 0.160, -0.740, 0.000), _reach(p, y, -0.690, 0.160, -0.690, 0.000))) - 0.018)
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.190, 0.970, 0.190, 0.970), 0.013) + 1.1 * _past(np.abs(_reach(p, y, -0.330, 0.830, -0.330, 0.830) - 0.050), 0.007) + 1.1 * _past(np.abs(_reach(p, y, -0.180, 0.880, -0.180, 0.880) - 0.050), 0.007) + 1.1 * _past(np.abs(_reach(p, y, -0.040, 0.820, -0.040, 0.820) - 0.050), 0.007) + 1.1 * _past(np.abs(_reach(p, y, -0.200, 0.740, -0.200, 0.740) - 0.050), 0.007) + 1.3 * _past(_reach(p, y, 0.650, 0.360, 0.650, 0.360), 0.012) + 1.3 * _past(_reach(p, y, -0.630, 0.310, -0.630, 0.310), 0.012) + 1 * _past(np.abs(_reach(p, y, 0.780, 0.280, 0.780, 0.280) - 0.056), 0.007) + 1 * _past(np.abs(_reach(p, y, -0.800, 0.240, -0.800, 0.240) - 0.052), 0.007) + 0.8 * _past(np.abs(y - 0.480), 0.007) * _past(np.abs(p), 0.390) + 0.8 * _past(np.abs(y - 0.220), 0.007) * _past(np.abs(p), 0.390)
        return d, lamp
    if kind == 245:                                             # somebody with a metal detector, and what is under the sand
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.260, y - 0.930, 0.090, 0.100), np.maximum(np.maximum(np.abs(p + 0.250) - 0.120, np.abs(y - 0.980) - 0.014), np.maximum(np.abs(p + 0.260) - 0.090, np.abs(y - 1.010) - 0.040)))
        q = np.minimum(q, np.minimum(_reach(p, y, -0.280, 0.760, -0.320, 0.500) - 0.110, _oval(p + 0.420, y - 0.660, 0.100, 0.140)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.270, 0.440, -0.160, 0.240), _reach(p, y, -0.160, 0.240, -0.180, 0.030)), np.minimum(_reach(p, y, -0.350, 0.440, -0.420, 0.230), _reach(p, y, -0.420, 0.230, -0.530, 0.040))) - 0.050)
        q = np.minimum(q, np.minimum(_oval(p + 0.130, y - 0.030, 0.090, 0.034), _oval(p + 0.490, y - 0.030, 0.090, 0.034)))
        q = np.minimum(q, np.maximum(np.abs(_oval(p + 0.260, y - 0.960, 0.110, 0.120)) - 0.016, 0.960 - y))
        v = np.minimum(_reach(p, y, -0.220, 0.780, -0.080, 0.620), _reach(p, y, -0.080, 0.620, 0.100, 0.660)) - 0.038
        v = np.minimum(v, np.minimum(_reach(p, y, 0.020, 0.740, 0.520, 0.110) - 0.018, _oval(p - 0.540, y - 0.070, 0.170, 0.044)))
        v = np.minimum(v, np.minimum(np.maximum(np.abs(p - 0.090) - 0.044, np.abs(y - 0.690) - 0.040), _oval(p + 0.280, y - 0.910, 0.034, 0.050)))
        t = np.minimum(np.maximum(np.abs(p - 0.820) - 0.080, np.abs(y - 0.080) - 0.080), _oval(p - 0.820, y - 0.170, 0.080, 0.044))
        t = np.minimum(t, np.minimum(_reach(p, y, -0.800, 0.020, -0.740, 0.420) - 0.014, np.minimum(_reach(p, y, -0.780, 0.440, -0.690, 0.424) - 0.016, _oval(p + 0.800, y - 0.040, 0.054, 0.090))))
        t = np.minimum(t, _oval(p + 0.780, y + 0.010, 0.170, 0.060))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.220, 0.930, -0.220, 0.930), 0.013) + 1 * _past(np.abs(y - 0.976), 0.007) * _past(np.abs(p + 0.260), 0.084) + 1 * _past(np.maximum(np.abs(p + 0.400) - 0.040, np.abs(np.abs(y - 0.660) - 0.050) - 0.007), 0) + 1.4 * _past(np.maximum(np.abs(p - 0.090) - 0.024, np.abs(y - 0.700) - 0.018), 0) + 1.1 * _past(np.abs(_oval(p - 0.540, y - 0.070, 0.120, 0.024)), 0.007) + 1.2 * _past(np.abs(np.sin(30 * _reach(p, y, 0.540, 0.080, 0.540, 0.080))), 0.240) * _past(np.abs(_reach(p, y, 0.540, 0.080, 0.540, 0.080) - 0.280), 0.070) * _past(0.110, y) * _past(np.abs(p - 0.540), 0.300 * np.maximum(y, 0) + 0.060) + 1.1 * _past(np.maximum(np.abs(p - 0.820) - 0.050, np.abs(y - 0.120) - 0.006), 0) + 1.3 * _past(np.maximum(np.abs(p - 0.820) - 0.016, np.abs(y - 0.100) - 0.022), 0)
        return d, lamp
    if kind == 246:                                             # an anteater, and what it has come for
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.130, y - 0.520, 0.350, 0.200), _oval(p + 0.280, y - 0.480, 0.210, 0.200))
        q = np.minimum(q, np.minimum(_reach(p, y, 0.130, 0.560, 0.330, 0.560) - 0.100, np.minimum(np.maximum(np.maximum(0 - 1.000 * p + 0.000 * y + 0.300, 0 - 0.415 * p - 0.910 * y + 0.543), 0.665 * p + 0.747 * y - 0.692), _reach(p, y, 0.560, 0.390, 0.780, 0.240) - 0.030)))
        q = np.minimum(q, np.minimum(_oval(p - 0.260, y - 0.660, 0.040, 0.044), np.minimum(_reach(p, y, 0.080, 0.440, 0.120, 0.060), _reach(p, y, -0.020, 0.420, -0.060, 0.060)) - 0.062))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.300, 0.400, -0.260, 0.060), _reach(p, y, -0.400, 0.400, -0.440, 0.060)) - 0.066, np.minimum(np.minimum(_oval(p - 0.150, y - 0.034, 0.090, 0.036), _oval(p + 0.030, y - 0.034, 0.090, 0.036)), np.minimum(_oval(p + 0.230, y - 0.034, 0.090, 0.036), _oval(p + 0.410, y - 0.034, 0.090, 0.036)))))
        v = np.minimum(_oval(p + 0.680, y - 0.520, 0.260, 0.170), np.minimum(np.maximum(np.maximum(0 - 0.029 * p + 1.000 * y - 0.666, 0 - 0.996 * p - 0.091 * y - 0.838), 0.832 * p - 0.555 * y + 0.827), np.maximum(np.maximum(0 - 0.196 * p + 0.981 * y - 0.588, 0 - 0.876 * p - 0.483 * y - 0.585), 0.839 * p - 0.544 * y + 0.692)))
        t = np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y - 0.000, 0.923 * p + 0.385 * y - 0.905), 0 - 0.832 * p + 0.555 * y + 0.599), np.minimum(_reach(p, y, 0.780, 0.240, 0.850, 0.200) - 0.010, _oval(p - 0.850, y - 0.040, 0.140, 0.070)))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.560, 0.050, 0.560, 0.050), _reach(p, y, 0.600, 0.056, 0.600, 0.056)), np.minimum(_reach(p, y, 0.640, 0.046, 0.640, 0.046), np.minimum(_reach(p, y, 0.420, 0.050, 0.420, 0.050), np.minimum(_reach(p, y, 0.460, 0.056, 0.460, 0.056), _reach(p, y, 0.500, 0.046, 0.500, 0.046))))) - 0.024)
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.380, 0.560, 0.380, 0.560), 0.015) + 1.1 * _past(np.abs(p + 0.10 - 0.900 * (y - 0.560)), 0.014) * _past(np.abs(y - 0.560), 0.120) + 1.1 * _past(np.abs(p + 0.03 - 0.900 * (y - 0.560)), 0.009) * _past(np.abs(y - 0.540), 0.120) + 0.9 * _past(np.abs(np.sin(26 * (y + 0.25 * p))), 0.170) * _past(_oval(p + 0.690, y - 0.500, 0.200, 0.120), 0) + 1 * _past(_reach(p, y, 0.780, 0.236, 0.846, 0.200), 0.007) + 1.3 * _past(np.minimum(np.minimum(_reach(p, y, 0.560, 0.050, 0.560, 0.050), _reach(p, y, 0.600, 0.056, 0.600, 0.056)), np.minimum(_reach(p, y, 0.420, 0.050, 0.420, 0.050), _reach(p, y, 0.460, 0.056, 0.460, 0.056))), 0.010) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, 0.880, 0.150, 0.880, 0.150), _reach(p, y, 0.840, 0.100, 0.840, 0.100)), np.minimum(_reach(p, y, 0.910, 0.090, 0.910, 0.090), _reach(p, y, 0.870, 0.050, 0.870, 0.050))), 0.012)
        return d, lamp
    if kind == 247:                                             # a bull, being careful, with a shelf of china at either end of him
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.060, y - 0.520, 0.360, 0.200), np.minimum(_oval(p - 0.180, y - 0.620, 0.220, 0.200), _oval(p + 0.280, y - 0.510, 0.170, 0.180)))
        q = np.minimum(q, np.minimum(_oval(p - 0.470, y - 0.620, 0.120, 0.150), _oval(p - 0.500, y - 0.490, 0.084, 0.070)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.560, 0.720, 0.680, 0.760), _reach(p, y, 0.680, 0.760, 0.700, 0.900)), np.minimum(_reach(p, y, 0.380, 0.730, 0.280, 0.800), _reach(p, y, 0.280, 0.800, 0.290, 0.930))) - 0.026)
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.240, 0.440, 0.260, 0.050), _reach(p, y, 0.100, 0.420, 0.080, 0.050)), np.minimum(_reach(p, y, -0.300, 0.440, -0.290, 0.050), _reach(p, y, -0.400, 0.440, -0.430, 0.050))) - 0.056)
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.430, 0.600, -0.540, 0.700), _reach(p, y, -0.540, 0.700, -0.520, 0.860)) - 0.018, _oval(p + 0.510, y - 0.890, 0.040, 0.056)))
        v = np.minimum(np.maximum(np.abs(p - 0.830) - 0.170, np.minimum(np.abs(y - 0.240), np.minimum(np.abs(y - 0.520), np.abs(y - 0.020))) - 0.018), np.maximum(np.abs(np.abs(p - 0.830) - 0.160) - 0.014, np.abs(y - 0.260) - 0.260))
        v = np.minimum(v, np.minimum(np.maximum(np.abs(p + 0.800) - 0.180, np.minimum(np.abs(y - 0.240), np.minimum(np.abs(y - 0.520), np.abs(y - 0.020))) - 0.018), np.maximum(np.abs(np.abs(p + 0.800) - 0.170) - 0.014, np.abs(y - 0.260) - 0.260)))
        t = np.minimum(np.minimum(_oval(p - 0.760, y - 0.580, 0.050, 0.050), _oval(p - 0.900, y - 0.600, 0.056, 0.070)), np.minimum(_oval(p - 0.780, y - 0.310, 0.050, 0.060), _oval(p - 0.900, y - 0.300, 0.050, 0.050)))
        t = np.minimum(t, np.minimum(np.minimum(_oval(p + 0.740, y - 0.590, 0.056, 0.060), _oval(p + 0.880, y - 0.580, 0.050, 0.050)), np.minimum(_oval(p + 0.860, y - 0.310, 0.060, 0.060), _oval(p + 0.720, y - 0.300, 0.046, 0.050))))
        t = np.minimum(t, np.minimum(_oval(p + 0.020, y - 0.760, 0.080, 0.056), np.maximum(np.abs(p + 0.020) - 0.130, np.abs(y - 0.716) - 0.012)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, 0.430, 0.650, 0.430, 0.650), _reach(p, y, 0.530, 0.650, 0.530, 0.650)), 0.015) + 1.2 * _past(np.abs(_reach(p, y, 0.500, 0.440, 0.500, 0.440) - 0.036), 0.009) * _past(y, 0.460) + 1.1 * _past(np.maximum(np.abs(p + 0.020) - 0.050, np.abs(y - 0.760) - 0.007), 0) + 1.1 * _past(np.abs(y - 0.580), 0.008) * _past(np.minimum(np.abs(p - 0.760), np.minimum(np.abs(p - 0.900), np.minimum(np.abs(p + 0.740), np.abs(p + 0.880)))), 0.036) + 1.1 * _past(np.abs(y - 0.310), 0.008) * _past(np.minimum(np.abs(p - 0.780), np.minimum(np.abs(p - 0.900), np.minimum(np.abs(p + 0.860), np.abs(p + 0.720)))), 0.034) + 0.8 * _past(np.abs(y - 0.236), 0.006) * _past(np.minimum(np.abs(p - 0.830), np.abs(p + 0.800)), 0.150) + 0.8 * _past(np.abs(y - 0.516), 0.006) * _past(np.minimum(np.abs(p - 0.830), np.abs(p + 0.800)), 0.150)
        return d, lamp
    if kind == 248:                                             # somebody on a spring, out of a box
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p) - 0.260, np.abs(y - 0.210) - 0.210), np.maximum(np.maximum(0.707 * p + 0.707 * y - 0.099, 0.610 * p + 0.793 * y - 0.166), 0 - 0.625 * p - 0.781 * y + 0.150))
        q = np.minimum(q, _reach(p, y, -0.270, 0.420, -0.560, 0.660) - 0.026)
        v = np.maximum(np.abs(p - 0.040 * np.sin(9 * y)) - 0.120, np.abs(y - 0.560) - 0.160) + 0.030 * np.abs(np.sin(38 * y))
        v = np.minimum(v, np.minimum(np.maximum(np.abs(p - 0.020) - 0.150 + 0.300 * (y - 0.700), np.abs(y - 0.760) - 0.080), _oval(p - 0.020, y - 0.940, 0.130, 0.140)))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.080, 0.780, -0.290, 0.720), _reach(p, y, -0.290, 0.720, -0.400, 0.900)), np.minimum(_reach(p, y, 0.120, 0.780, 0.320, 0.740), _reach(p, y, 0.320, 0.740, 0.430, 0.920))) - 0.040)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.410, 0.930, -0.410, 0.930), _reach(p, y, 0.440, 0.950, 0.440, 0.950)) - 0.050, np.minimum(np.maximum(np.maximum(0.447 * p - 0.894 * y + 0.944, 0.460 * p + 0.888 * y - 0.946), 0 - 0.800 * p - 0.600 * y + 0.512), np.maximum(np.maximum(0 - 0.447 * p - 0.894 * y + 0.962, 0 - 0.460 * p + 0.888 * y - 0.927), 0.800 * p - 0.600 * y + 0.480))))
        v = np.minimum(v, np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 1.040, 0.953 * p + 0.303 * y - 0.411), 0 - 0.926 * p + 0.379 * y - 0.449), np.minimum(_reach(p, y, -0.270, 1.200, -0.270, 1.200), np.minimum(_reach(p, y, 0.310, 1.200, 0.310, 1.200), _reach(p, y, 0.030, 1.270, 0.030, 1.270))) - 0.030))
        t = np.minimum(np.minimum(np.maximum(np.abs(p - 0.620) - 0.080, np.abs(y - 0.080) - 0.080), np.maximum(np.abs(p - 0.790) - 0.080, np.abs(y - 0.080) - 0.080)), np.maximum(np.abs(p - 0.700) - 0.080, np.abs(y - 0.250) - 0.080))
        t = np.minimum(t, np.minimum(_oval(p + 0.720, y - 0.160, 0.110, 0.130), np.minimum(_reach(p, y, -0.720, 0.360, -0.720, 0.360) - 0.090, np.minimum(_reach(p, y, -0.800, 0.440, -0.800, 0.440), _reach(p, y, -0.640, 0.440, -0.640, 0.440)) - 0.036)))
        t = np.minimum(t, np.minimum(_reach(p, y, -0.640, 0.240, -0.560, 0.330), np.minimum(_reach(p, y, -0.780, 0.060, -0.840, 0.030), _reach(p, y, -0.660, 0.060, -0.600, 0.030))) - 0.036)
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, -0.030, 0.970, -0.030, 0.970), _reach(p, y, 0.070, 0.970, 0.070, 0.970)), 0.016) + 1.2 * _past(np.abs(_oval(p - 0.020, y - 0.900, 0.070, 0.046)), 0.007) * _past(y, 0.900) + 1.3 * _past(_reach(p, y, 0.020, 0.930, 0.020, 0.930), 0.014) + 1.2 * _past(np.abs(np.abs(p) + np.abs(y - 0.210) - 0.120), 0.010) + 1 * _past(np.abs(np.maximum(np.abs(p), np.abs(y - 0.210)) - 0.176), 0.007) + 0.9 * _past(np.abs(np.sin(19 * y)), 0.170) * _past(np.abs(y - 0.560), 0.130) * _past(np.abs(p - 0.040 * np.sin(9 * y)), 0.090) + 1.2 * _past(np.maximum(np.abs(p - 0.620) - 0.026, np.abs(y - 0.080) - 0.030), 0) + 1.2 * _past(_reach(p, y, 0.790, 0.080, 0.790, 0.080), 0.030) + 1.2 * _past(np.abs(np.abs(p - 0.700) + np.abs(y - 0.250) - 0.034), 0.008) + 1.3 * _past(np.minimum(_reach(p, y, -0.750, 0.376, -0.750, 0.376), _reach(p, y, -0.690, 0.376, -0.690, 0.376)), 0.011) + 1.2 * _past(np.minimum(_reach(p, y, 0.020, 0.800, 0.020, 0.800), _reach(p, y, 0.020, 0.740, 0.020, 0.740)), 0.012)
        return d, lamp
    if kind == 249:                                             # a clock with somebody in, coming out to say so
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p) - 0.270, np.abs(y - 0.660) - 0.200), np.maximum(np.maximum(0.740 * np.abs(p) + 0.670 * (y - 1.130), 0.830 - y), np.abs(p) - 0.420))
        q = np.minimum(q, np.minimum(_oval(p + 0.220, y - 0.480, 0.110, 0.070), np.minimum(_oval(p - 0.220, y - 0.480, 0.110, 0.070), _oval(p, y - 0.450, 0.120, 0.070))))
        q = np.minimum(q, np.minimum(np.minimum(_oval(p, y - 1.170, 0.080, 0.070), _oval(p + 0.110, y - 1.110, 0.090, 0.046)), _oval(p - 0.110, y - 1.110, 0.090, 0.046)))
        v = np.minimum(np.minimum(_reach(p, y, -0.120, 0.460, -0.120, 0.180), _reach(p, y, 0.120, 0.460, 0.120, 0.060)), _reach(p, y, 0.000, 0.460, 0.030, 0.250)) - 0.010
        v = np.minimum(v, np.minimum(_oval(p + 0.120, y - 0.140, 0.036, 0.080), np.minimum(_oval(p - 0.120, y - 0.030, 0.036, 0.080), _reach(p, y, 0.034, 0.220, 0.034, 0.220) - 0.056)))
        t = np.minimum(_reach(p, y, 0.100, 0.870, 0.480, 0.870) - 0.014, np.minimum(_oval(p - 0.500, y - 0.940, 0.110, 0.070), np.minimum(_reach(p, y, 0.590, 1.000, 0.590, 1.000) - 0.052, np.maximum(np.maximum(0 - 1.000 * p + 0.000 * y + 0.620, 0.179 * p - 0.984 * y + 0.853), 0.263 * p + 0.965 * y - 1.157))))
        t = np.minimum(t, np.minimum(np.maximum(np.maximum(0.359 * p + 0.933 * y - 1.050, 0 - 0.940 * p - 0.342 * y + 0.627), 0.555 * p - 0.832 * y + 0.560), np.minimum(_reach(p, y, -0.660, 0.000, -0.660, 0.500) - 0.110, _reach(p, y, -0.660, 0.720, -0.660, 0.720) - 0.084)))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, -0.720, 0.560, -0.820, 0.660), _reach(p, y, -0.820, 0.660, -0.740, 0.740)), np.minimum(_reach(p, y, -0.600, 0.560, -0.500, 0.660), _reach(p, y, -0.500, 0.660, -0.580, 0.740))) - 0.034)
        t = np.minimum(t, np.minimum(_oval(p - 0.720, y - 0.120, 0.080, 0.120), np.minimum(_reach(p, y, 0.720, 0.280, 0.720, 0.280) - 0.054, np.minimum(np.maximum(np.maximum(0.600 * p - 0.800 * y - 0.162, 0.894 * p + 0.447 * y - 0.783), 0 - 0.994 * p + 0.110 * y + 0.633), np.maximum(np.maximum(0 - 0.600 * p - 0.800 * y + 0.702, 0.994 * p + 0.110 * y - 0.798), 0 - 0.894 * p + 0.447 * y + 0.505)))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.2 * _past(np.abs(_reach(p, y, 0.000, 0.660, 0.000, 0.660) - 0.150), 0.012) + 1.2 * _past(np.minimum(_reach(p, y, 0.000, 0.660, 0.000, 0.770), _reach(p, y, 0.000, 0.660, 0.070, 0.700)), 0.010) + 1.3 * _past(np.maximum(np.abs(p - 0.050) - 0.060, np.abs(y - 0.900) - 0.040), 0) + 1.4 * _past(_reach(p, y, 0.610, 1.016, 0.610, 1.016), 0.013) + 1 * _past(np.abs(_reach(p, y, 0.034, 0.220, 0.034, 0.220) - 0.034), 0.007) + 1 * _past(np.abs(np.abs(p) - 0.230), 0.007) * _past(np.abs(y - 0.680), 0.140) + 1.2 * _past(np.minimum(_reach(p, y, -0.690, 0.730, -0.690, 0.730), _reach(p, y, -0.630, 0.730, -0.630, 0.730)), 0.011) + 1.2 * _past(np.abs(_oval(p + 0.660, y - 0.680, 0.024, 0.024)), 0.008) + 1.2 * _past(np.minimum(_reach(p, y, 0.700, 0.290, 0.700, 0.290), _reach(p, y, 0.740, 0.290, 0.740, 0.290)), 0.010)
        return d, lamp
    if kind == 250:                                             # a skunk with his tail up, and the last of everybody else
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.020, y - 0.330, 0.270, 0.160), np.minimum(_oval(p - 0.310, y - 0.420, 0.130, 0.110), np.maximum(np.maximum(0 - 1.000 * p + 0.000 * y + 0.380, 0.184 * p - 0.983 * y + 0.274), 0.567 * p + 0.824 * y - 0.619)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.250, 0.530, 0.250, 0.530), _reach(p, y, 0.350, 0.540, 0.350, 0.540)) - 0.040, np.minimum(np.minimum(_reach(p, y, 0.170, 0.260, 0.190, 0.040), _reach(p, y, 0.060, 0.240, 0.050, 0.040)), np.minimum(_reach(p, y, -0.130, 0.260, -0.110, 0.040), _reach(p, y, -0.220, 0.280, -0.250, 0.040))) - 0.046))
        v = np.minimum(np.minimum(_oval(p + 0.340, y - 0.600, 0.150, 0.290), _oval(p + 0.280, y - 0.880, 0.190, 0.190)), _oval(p + 0.110, y - 0.990, 0.170, 0.120))
        v = np.minimum(v, _reach(p, y, -0.240, 0.360, -0.340, 0.520) - 0.080)
        t = np.minimum(_reach(p, y, 0.800, 0.720, 0.800, 0.720) - 0.070, np.minimum(_reach(p, y, 0.780, 0.600, 0.720, 0.400) - 0.066, np.minimum(_reach(p, y, 0.740, 0.380, 0.880, 0.250), _reach(p, y, 0.880, 0.250, 0.840, 0.060)) - 0.040))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.700, 0.380, 0.640, 0.200), _reach(p, y, 0.640, 0.200, 0.520, 0.160)) - 0.038, np.minimum(np.minimum(_reach(p, y, 0.780, 0.560, 0.900, 0.460), _reach(p, y, 0.900, 0.460, 0.960, 0.560)), np.minimum(_reach(p, y, 0.760, 0.560, 0.640, 0.620), _reach(p, y, 0.640, 0.620, 0.660, 0.500))) - 0.030))
        t = np.minimum(t, np.minimum(_oval(p - 0.840, y - 0.960, 0.100, 0.026), np.maximum(np.abs(p - 0.840) - 0.056, np.abs(y - 1.000) - 0.040)))
        t = np.minimum(t, np.minimum(_oval(p + 0.780, y - 0.080, 0.150, 0.080), np.minimum(np.minimum(np.maximum(np.maximum(0.351 * p - 0.936 * y + 0.414, 0.832 * p + 0.555 * y + 0.566), 0 - 1.000 * p + 0.000 * y - 0.860), np.maximum(np.maximum(0 - 0.243 * p - 0.970 * y - 0.053, 0.988 * p + 0.152 * y + 0.674), 0 - 0.878 * p + 0.479 * y - 0.752)), _reach(p, y, -0.920, 0.070, -0.920, 0.070) - 0.044)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.360, 0.450, 0.360, 0.450), 0.015) + 1.3 * _past(_reach(p, y, 0.540, 0.380, 0.540, 0.380), 0.018) + 1.2 * _past(_reach(p, y, -0.180, 0.420, 0.120, 0.430), 0.022) + 1.2 * _past(_reach(p, y, 0.200, 0.460, 0.270, 0.500), 0.013) + 1.2 * _past(np.minimum(_reach(p, y, -0.270, 0.500, -0.330, 0.700), np.minimum(_reach(p, y, -0.330, 0.700, -0.260, 0.900), _reach(p, y, -0.260, 0.900, -0.070, 0.980))), 0.030) + 1.1 * _past(np.abs(np.abs(p + 0.660) - 0.040 - 0.030 * np.sin(26 * y)), 0.009) * _past(np.abs(y - 0.560), 0.180) + 1.2 * _past(np.maximum(np.abs(p - 0.840) - 0.050, np.abs(y - 0.978) - 0.007), 0) + 1.2 * _past(_reach(p, y, 0.780, 0.736, 0.780, 0.736), 0.012) + 1.1 * _past(np.abs(np.sin(24 * y)), 0.240) * _past(_reach(p, y, 0.780, 0.580, 0.720, 0.420), 0.040)
        return d, lamp
    if kind == 251:                                             # somebody large in the snow, who has seen you and is waving
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p, y - 0.520, 0.260, 0.310), np.minimum(_oval(p, y - 0.900, 0.170, 0.170), _oval(p, y - 0.740, 0.270, 0.130)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.110, 0.300, -0.130, 0.080), _reach(p, y, 0.110, 0.300, 0.130, 0.080)) - 0.100, np.minimum(_oval(p + 0.170, y - 0.036, 0.150, 0.050), _oval(p - 0.170, y - 0.036, 0.150, 0.050))))
        q = np.minimum(q, np.minimum(np.maximum(np.maximum(0.196 * p - 0.981 * y + 1.024, 0.753 * p + 0.659 * y - 0.670), 0 - 0.958 * p + 0.287 * y - 0.408), np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 1.040, 0.940 * p + 0.342 * y - 0.412), 0 - 0.878 * p + 0.479 * y - 0.533), np.maximum(np.maximum(0 - 0.287 * p - 0.958 * y + 1.002, 0.995 * p + 0.100 * y - 0.220), 0 - 0.614 * p + 0.789 * y - 0.809))))
        v = np.minimum(np.minimum(_reach(p, y, 0.220, 0.760, 0.420, 0.840), _reach(p, y, 0.420, 0.840, 0.460, 1.060)), np.minimum(_reach(p, y, -0.220, 0.740, -0.380, 0.560), _reach(p, y, -0.380, 0.560, -0.360, 0.380))) - 0.080
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.430, 1.100, 0.400, 1.190), _reach(p, y, 0.460, 1.110, 0.460, 1.210)), np.minimum(_reach(p, y, 0.490, 1.100, 0.520, 1.190), _reach(p, y, 0.520, 1.060, 0.580, 1.110))) - 0.024)
        t = np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.000, 0.907 * p + 0.422 * y + 0.508), 0 - 0.890 * p + 0.455 * y - 0.872), np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.150, 0.946 * p + 0.323 * y - 0.900), 0 - 0.946 * p + 0.323 * y + 0.538), np.maximum(np.abs(p - 0.760) - 0.030, np.abs(y - 0.080) - 0.080)))
        t = np.minimum(t, np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.060, 0.894 * p + 0.447 * y - 0.868), 0 - 0.894 * p + 0.447 * y + 0.492), np.minimum(np.maximum(np.abs(p + 0.400) - 0.060, np.abs(y - 0.310) - 0.050), np.abs(_oval(p + 0.330, y - 0.310, 0.040, 0.040)) - 0.010)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, -0.060, 0.930, -0.060, 0.930), _reach(p, y, 0.060, 0.930, 0.060, 0.930)), 0.019) + 1.2 * _past(np.abs(_oval(p, y - 0.830, 0.110, 0.056)), 0.008) * _past(y, 0.830) + 1.2 * _past(np.maximum(np.abs(np.abs(p) - 0.044) - 0.014, np.abs(y - 0.800) - 0.022), 0) + 0.9 * _past(np.abs(y - 0.560 - 0.030 * np.abs(np.sin(24 * p))), 0.008) * _past(np.abs(p), 0.170) + 0.9 * _past(np.abs(y - 0.420 - 0.030 * np.abs(np.sin(24 * p + 1.5))), 0.008) * _past(np.abs(p), 0.190) + 0.9 * _past(np.abs(y - 0.290 - 0.030 * np.abs(np.sin(24 * p))), 0.008) * _past(np.abs(p), 0.150) + 1.1 * _past(np.maximum(np.abs(p + 0.400) - 0.040, np.abs(y - 0.330) - 0.007), 0) + 0.9 * _past(np.abs(y - 0.260 - 0.900 * np.abs(p + 0.760) + 0.200 * np.abs(np.sin(20 * p))), 0.012) * _past(np.abs(p + 0.760), 0.110) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, 0.720, 0.200, 0.720, 0.200), _reach(p, y, 0.800, 0.260, 0.800, 0.260)), np.minimum(_reach(p, y, 0.760, 0.380, 0.760, 0.380), _reach(p, y, 0.840, 0.120, 0.840, 0.120))), 0.013)
        return d, lamp
    if kind == 252:                                             # a hen on an egg that can't be hers
        p = np.where(b < 0.5, x, -x)
        q = _oval(p, y - 0.350, 0.300, 0.360)
        q = np.minimum(q, np.minimum(_oval(p, y - 0.030, 0.440, 0.070), np.minimum(_reach(p, y, -0.420, 0.060, -0.200, 0.020), _reach(p, y, 0.420, 0.070, 0.200, 0.020)) - 0.040))
        v = np.minimum(_oval(p + 0.020, y - 0.810, 0.220, 0.130), np.minimum(_oval(p - 0.140, y - 0.900, 0.110, 0.130), _oval(p - 0.200, y - 1.030, 0.076, 0.080)))
        v = np.minimum(v, np.minimum(np.maximum(np.maximum(0 - 1.000 * p + 0.000 * y + 0.260, 0.100 * p - 0.995 * y + 0.969), 0.371 * p + 0.928 * y - 1.071), np.minimum(_oval(p - 0.260, y - 0.960, 0.026, 0.046), np.minimum(_reach(p, y, 0.160, 1.110, 0.160, 1.110), np.minimum(_reach(p, y, 0.210, 1.126, 0.210, 1.126), _reach(p, y, 0.250, 1.100, 0.250, 1.100))) - 0.032)))
        v = np.minimum(v, np.minimum(np.maximum(np.maximum(0.928 * p - 0.371 * y + 0.457, 0 - 0.751 * p - 0.661 * y + 0.380), 0.500 * p + 0.866 * y - 0.692), np.minimum(np.maximum(np.maximum(0.640 * p - 0.768 * y + 0.768, 0 - 0.985 * p - 0.170 * y - 0.101), 0.745 * p + 0.667 * y - 0.511), np.minimum(_reach(p, y, -0.060, 0.720, -0.080, 0.650), _reach(p, y, 0.060, 0.720, 0.080, 0.650)) - 0.022)))
        t = np.minimum(_oval(p - 0.720, y - 0.180, 0.130, 0.090), np.minimum(_oval(p - 0.800, y - 0.310, 0.050, 0.056), np.minimum(_reach(p, y, 0.700, 0.120, 0.690, 0.000), _reach(p, y, 0.750, 0.120, 0.760, 0.000)) - 0.014))
        t = np.minimum(t, np.minimum(np.maximum(np.maximum(0 - 1.000 * p + 0.000 * y + 0.840, 0.164 * p - 0.986 * y + 0.148), 0.447 * p + 0.894 * y - 0.671), np.maximum(np.maximum(0.970 * p + 0.243 * y - 0.677, 0 - 0.753 * p - 0.659 * y + 0.595), 0.555 * p + 0.832 * y - 0.546)))
        t = np.minimum(t, np.minimum(_oval(p + 0.700, y - 0.220, 0.140, 0.100), np.minimum(_oval(p + 0.790, y - 0.350, 0.054, 0.060), np.minimum(_reach(p, y, -0.680, 0.140, -0.670, 0.000), _reach(p, y, -0.730, 0.140, -0.740, 0.000)) - 0.014)))
        t = np.minimum(t, np.minimum(np.maximum(np.maximum(1.000 * p + 0.000 * y + 0.840, 0 - 0.164 * p - 0.986 * y + 0.187), 0 - 0.447 * p + 0.894 * y - 0.707), np.maximum(np.maximum(0 - 0.976 * p + 0.217 * y - 0.644, 0.811 * p - 0.585 * y + 0.608), 0 - 0.633 * p + 0.774 * y - 0.589)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.224, 1.044, 0.224, 1.044), 0.014) + 1 * _past(np.abs(_oval(p + 0.030, y - 0.820, 0.110, 0.064)), 0.008) * _past(y, 0.830) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, -0.120, 0.460, -0.120, 0.460), _reach(p, y, 0.100, 0.520, 0.100, 0.520)), np.minimum(_reach(p, y, 0.020, 0.340, 0.020, 0.340), np.minimum(_reach(p, y, -0.150, 0.250, -0.150, 0.250), _reach(p, y, 0.160, 0.260, 0.160, 0.260)))), 0.026) + 0.9 * _past(np.abs(np.sin(17 * p + 9 * y)), 0.200) * _past(np.maximum(np.abs(p) - 0.380, np.abs(y - 0.036) - 0.036), 0) + 1.3 * _past(np.minimum(_reach(p, y, 0.810, 0.322, 0.810, 0.322), _reach(p, y, -0.800, 0.364, -0.800, 0.364)), 0.011) + 1.1 * _past(np.minimum(_reach(p, y, 0.040, 0.640, 0.070, 0.590), _reach(p, y, 0.070, 0.590, 0.050, 0.550)), 0.008) + 1 * _past(np.minimum(np.abs(_oval(p - 0.700, y - 0.190, 0.060, 0.036)), np.abs(_oval(p + 0.680, y - 0.230, 0.066, 0.040))), 0.007)
        return d, lamp
    if kind == 253:                                             # somebody with a magnifying glass, and whoever went that way
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.080, y - 0.870, 0.100, 0.110), np.minimum(_oval(p + 0.080, y - 0.970, 0.120, 0.080), np.minimum(np.maximum(np.maximum(0.316 * p + 0.949 * y - 0.908, 0.077 * p - 0.997 * y + 0.909), 0 - 0.981 * p + 0.196 * y - 0.198), np.maximum(np.maximum(0 - 0.385 * p + 0.923 * y - 0.944, 0 - 0.077 * p - 0.997 * y + 0.887), 0.986 * p + 0.164 * y - 0.010))))
        q = np.minimum(q, np.minimum(np.maximum(np.abs(p + 0.200 + 0.400 * (0.760 - y)) - 0.130 - 0.160 * (0.760 - y), np.abs(y - 0.540) - 0.220), np.maximum(np.maximum(0.071 * p + 0.997 * y - 0.759, 0.521 * p - 0.853 * y + 0.638), 0 - 0.949 * p + 0.316 * y - 0.493)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.270, 0.340, -0.150, 0.180), _reach(p, y, -0.150, 0.180, -0.170, 0.030)), np.minimum(_reach(p, y, -0.380, 0.340, -0.440, 0.180), _reach(p, y, -0.440, 0.180, -0.580, 0.060))) - 0.046)
        q = np.minimum(q, np.minimum(_oval(p + 0.120, y - 0.030, 0.090, 0.034), _oval(p + 0.560, y - 0.034, 0.080, 0.036)))
        v = np.minimum(np.minimum(_reach(p, y, -0.110, 0.720, 0.080, 0.560), _reach(p, y, 0.080, 0.560, 0.230, 0.540)) - 0.042, np.minimum(_reach(p, y, 0.230, 0.540, 0.330, 0.430) - 0.018, np.abs(_reach(p, y, 0.430, 0.330, 0.430, 0.330) - 0.130) - 0.020))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.000, 0.830, 0.080, 0.790), _reach(p, y, 0.080, 0.790, 0.120, 0.800)) - 0.012, np.maximum(np.abs(p - 0.130) - 0.026, np.abs(y - 0.826) - 0.034)))
        t = np.minimum(np.maximum(np.abs(p - 0.840) - 0.022, np.abs(y - 0.420) - 0.420), np.minimum(np.maximum(np.abs(p - 0.840) - 0.050, np.abs(y - 0.900) - 0.070), np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.970, 0.707 * p + 0.707 * y - 1.336), 0 - 0.707 * p + 0.707 * y - 0.148)))
        t = np.minimum(t, np.minimum(_oval(p + 0.830, y - 0.120, 0.080, 0.120), np.minimum(_reach(p, y, -0.830, 0.280, -0.830, 0.280) - 0.056, np.minimum(np.maximum(np.maximum(0.600 * p - 0.800 * y + 0.768, 0.894 * p + 0.447 * y + 0.604), 0 - 0.994 * p + 0.110 * y - 0.908), np.maximum(np.maximum(0 - 0.600 * p - 0.800 * y - 0.228, 0.994 * p + 0.110 * y + 0.742), 0 - 0.894 * p + 0.447 * y - 0.881)))))
        t = np.minimum(t, np.minimum(np.minimum(_oval(p - 0.300, y - 0.030, 0.060, 0.026), _oval(p - 0.440, y - 0.060, 0.060, 0.026)), np.minimum(_oval(p - 0.590, y - 0.030, 0.060, 0.026), _oval(p - 0.720, y - 0.060, 0.060, 0.026))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.036, 0.880, -0.036, 0.880), 0.013) + 1 * _past(np.abs(np.sin(24 * p)), 0.180) * _past(_oval(p + 0.080, y - 0.990, 0.090, 0.050), 0) + 1 * _past(np.abs(np.sin(24 * y)), 0.180) * _past(_oval(p + 0.080, y - 0.990, 0.090, 0.050), 0) + 1.1 * _past(np.abs(_reach(p, y, 0.430, 0.330, 0.430, 0.330) - 0.130), 0.008) + 1.1 * _past(np.abs(np.abs(p - y - 0.100) - 0.026), 0.007) * _past(_reach(p, y, 0.430, 0.330, 0.430, 0.330), 0.080) + 1.2 * _past(np.maximum(np.abs(p - 0.840) - 0.034, np.abs(y - 0.900) - 0.050), 0) + 1.2 * _past(np.minimum(np.minimum(_oval(p - 0.300, y - 0.030, 0.040, 0.012), _oval(p - 0.440, y - 0.060, 0.040, 0.012)), np.minimum(_oval(p - 0.590, y - 0.030, 0.040, 0.012), _oval(p - 0.720, y - 0.060, 0.040, 0.012))), 0) + 1.3 * _past(np.maximum(np.abs(p - 0.130) - 0.018, np.abs(y - 0.852) - 0.008), 0) + 1 * _past(np.minimum(_reach(p, y, -0.200, 0.660, -0.200, 0.660), np.minimum(_reach(p, y, -0.230, 0.560, -0.230, 0.560), _reach(p, y, -0.260, 0.460, -0.260, 0.460))), 0.012) + 1.2 * _past(np.minimum(_reach(p, y, -0.850, 0.290, -0.850, 0.290), _reach(p, y, -0.810, 0.290, -0.810, 0.290)), 0.010)
        return d, lamp
    if kind == 254:                                             # ten pins, and what they have just noticed
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.200, y - 0.260, 0.110, 0.250), np.minimum(_oval(p + 0.200, y - 0.640, 0.066, 0.084), np.maximum(np.abs(p + 0.200) - 0.044, np.abs(y - 0.500) - 0.110)))
        q = np.minimum(q, np.minimum(_oval(p + 0.480, y - 0.260, 0.110, 0.250), np.minimum(_oval(p + 0.480, y - 0.640, 0.066, 0.084), np.maximum(np.abs(p + 0.480) - 0.044, np.abs(y - 0.500) - 0.110))))
        q = np.minimum(q, np.minimum(_oval(p + 0.760, y - 0.260, 0.110, 0.250), np.minimum(_oval(p + 0.760, y - 0.640, 0.066, 0.084), np.maximum(np.abs(p + 0.760) - 0.044, np.abs(y - 0.500) - 0.110))))
        v = np.minimum(_oval(p + 0.340, y - 0.560, 0.090, 0.210), np.minimum(_oval(p + 0.340, y - 0.870, 0.054, 0.070), np.maximum(np.abs(p + 0.340) - 0.036, np.abs(y - 0.760) - 0.090)))
        v = np.minimum(v, np.minimum(_oval(p + 0.620, y - 0.560, 0.090, 0.210), np.minimum(_oval(p + 0.620, y - 0.870, 0.054, 0.070), np.maximum(np.abs(p + 0.620) - 0.036, np.abs(y - 0.760) - 0.090))))
        t = np.minimum(_reach(p, y, 0.520, 0.260, 0.520, 0.260) - 0.260, _reach(p, y, 0.880, 0.020, 0.980, 0.020) - 0.016)
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(np.minimum(_reach(p, y, -0.220, 0.650, -0.220, 0.650), _reach(p, y, -0.170, 0.650, -0.170, 0.650)), np.minimum(np.minimum(_reach(p, y, -0.500, 0.650, -0.500, 0.650), _reach(p, y, -0.450, 0.650, -0.450, 0.650)), np.minimum(_reach(p, y, -0.780, 0.650, -0.780, 0.650), _reach(p, y, -0.730, 0.650, -0.730, 0.650)))), 0.014) + 1.4 * _past(np.minimum(np.minimum(_reach(p, y, -0.356, 0.880, -0.356, 0.880), _reach(p, y, -0.320, 0.880, -0.320, 0.880)), np.minimum(_reach(p, y, -0.636, 0.880, -0.636, 0.880), _reach(p, y, -0.600, 0.880, -0.600, 0.880))), 0.012) + 1.2 * _past(np.minimum(_oval(p + 0.190, y - 0.600, 0.016, 0.022), np.minimum(_oval(p + 0.470, y - 0.600, 0.016, 0.022), _oval(p + 0.750, y - 0.600, 0.016, 0.022))), 0) + 1 * _past(np.abs(np.abs(y - 0.480) - 0.018), 0.007) * _past(np.minimum(np.abs(p + 0.200), np.minimum(np.abs(p + 0.480), np.abs(p + 0.760))), 0.046) + 1 * _past(np.abs(np.abs(y - 0.750) - 0.014), 0.006) * _past(np.minimum(np.abs(p + 0.340), np.abs(p + 0.620)), 0.040) + 1.4 * _past(np.minimum(np.minimum(_reach(p, y, 0.420, 0.390, 0.420, 0.390), _reach(p, y, 0.490, 0.420, 0.490, 0.420)), _reach(p, y, 0.470, 0.340, 0.470, 0.340)), 0.024) + 0.9 * _past(np.abs(_reach(p, y, 0.520, 0.260, 0.520, 0.260) - 0.225), 0.006) * _past(p, 0.560) + 0.9 * _past(np.minimum(np.abs(y - 0.120), np.minimum(np.abs(y - 0.250), np.abs(y - 0.380))), 0.006) * _past(np.abs(p - 0.900), 0.080)
        return d, lamp
    if kind == 255:                                             # somebody in a kilt with a tree, about to let go of it
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.080, y - 0.920, 0.090, 0.100), np.minimum(np.maximum(np.abs(p + 0.080) - 0.110, np.abs(y - 1.000) - 0.020), np.maximum(np.abs(p + 0.090) - 0.150 + 0.120 * (0.800 - y), np.abs(y - 0.680) - 0.150)))
        q = np.minimum(q, np.minimum(np.maximum(np.abs(p + 0.090) - 0.130 - 0.300 * (0.530 - y), np.abs(y - 0.430) - 0.110), np.minimum(_reach(p, y, -0.150, 0.330, -0.210, 0.030), _reach(p, y, -0.020, 0.330, 0.080, 0.040)) - 0.050))
        q = np.minimum(q, np.minimum(_oval(p + 0.170, y - 0.030, 0.100, 0.034), _oval(p - 0.120, y - 0.034, 0.100, 0.034)))
        q = np.minimum(q, np.minimum(np.maximum(np.maximum(0.110 * p + 0.994 * y - 0.843, 0.949 * p - 0.316 * y + 0.288), 0 - 0.933 * p - 0.359 * y + 0.206), _reach(p, y, -0.080, 1.040, -0.080, 1.040) - 0.026))
        v = np.minimum(np.minimum(_reach(p, y, 0.030, 0.760, 0.180, 0.600), _reach(p, y, 0.180, 0.600, 0.240, 0.420)), np.minimum(_reach(p, y, -0.200, 0.760, -0.100, 0.560), _reach(p, y, -0.100, 0.560, 0.200, 0.440))) - 0.044
        t = np.minimum(_reach(p, y, 0.240, 0.400, 0.400, 1.200) - 0.046, np.minimum(_oval(p + 0.680, y - 0.260, 0.170, 0.120), np.minimum(_reach(p, y, -0.500, 0.320, -0.500, 0.320) - 0.074, np.minimum(_reach(p, y, -0.780, 0.180, -0.780, 0.000), _reach(p, y, -0.590, 0.180, -0.590, 0.000)) - 0.020)))
        t = np.minimum(t, np.minimum(_oval(p - 0.760, y - 0.200, 0.110, 0.130), np.minimum(np.minimum(_reach(p, y, 0.700, 0.280, 0.620, 0.560), _reach(p, y, 0.760, 0.300, 0.740, 0.600)), np.minimum(_reach(p, y, 0.820, 0.280, 0.860, 0.540), _reach(p, y, 0.660, 0.180, 0.560, 0.260))) - 0.016))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.030, 0.930, -0.030, 0.930), 0.013) + 0.9 * _past(np.abs(np.sin(26 * p)), 0.160) * _past(np.maximum(np.abs(p + 0.090) - 0.140, np.abs(y - 0.430) - 0.090), 0) + 0.9 * _past(np.abs(np.sin(26 * y)), 0.160) * _past(np.maximum(np.abs(p + 0.090) - 0.140, np.abs(y - 0.430) - 0.090), 0) + 1.2 * _past(np.maximum(np.abs(p + 0.060) - 0.026, np.abs(y - 0.470) - 0.036), 0) + 1 * _past(np.abs(np.abs(y - 0.210) - 0.014), 0.007) * _past(np.minimum(np.abs(p + 0.175), np.abs(p - 0.024)), 0.044) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, 0.290, 0.640, 0.290, 0.640), _reach(p, y, 0.330, 0.850, 0.330, 0.850)), _reach(p, y, 0.370, 1.040, 0.370, 1.040)), 0.012) + 1.3 * _past(_reach(p, y, -0.470, 0.340, -0.470, 0.340), 0.011) + 1 * _past(np.abs(_reach(p, y, -0.690, 0.270, -0.690, 0.270) - 0.050), 0.007) + 1 * _past(np.abs(np.sin(24 * p)), 0.160) * _past(_oval(p - 0.760, y - 0.200, 0.080, 0.100), 0)
        return d, lamp
    if kind == 256:                                             # two very large people being polite to one another
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        s = np.abs(p)
        q = np.minimum(_oval(s - 0.400, y - 0.430, 0.240, 0.230), np.minimum(_oval(s - 0.330, y - 0.640, 0.170, 0.120), _oval(s - 0.260, y - 0.800, 0.086, 0.094)))
        q = np.minimum(q, np.minimum(_reach(s, y, 0.290, 0.910, 0.290, 0.910) - 0.034, np.minimum(_reach(s, y, 0.300, 0.260, 0.180, 0.180), _reach(s, y, 0.180, 0.180, 0.200, 0.030)) - 0.086))
        q = np.minimum(q, np.minimum(np.minimum(_reach(s, y, 0.490, 0.260, 0.620, 0.170), _reach(s, y, 0.620, 0.170, 0.610, 0.030)) - 0.086, np.minimum(_oval(s - 0.170, y - 0.030, 0.100, 0.034), _oval(s - 0.610, y - 0.030, 0.100, 0.034))))
        v = np.minimum(np.minimum(_reach(s, y, 0.260, 0.620, 0.130, 0.480), _reach(s, y, 0.130, 0.480, 0.160, 0.300)), np.minimum(_reach(s, y, 0.440, 0.620, 0.600, 0.480), _reach(s, y, 0.600, 0.480, 0.640, 0.300))) - 0.060
        t = np.minimum(np.maximum(np.abs(s - 0.860) - 0.022, np.abs(y - 0.600) - 0.600), np.maximum(np.abs(y - 1.060) - 0.028, 0 - s))
        t = np.minimum(t, np.minimum(np.maximum(np.maximum(np.abs(y - 1.150) - 0.040 - 0.060 * s, 0 - s), s - 1.000), np.minimum(_oval(p, y - 0.140, 0.050, 0.110), _reach(p, y, 0.000, 0.300, 0.000, 0.300) - 0.046)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(s, y, 0.215, 0.815, 0.215, 0.815), 0.013) + 1.2 * _past(np.abs(y - 0.300 - 0.35 * (s - 0.400)), 0.014) * _past(np.abs(s - 0.390), 0.210) + 1 * _past(np.maximum(np.abs(s - 0.340) - 0.014, np.abs(y - 0.230) - 0.060), 0) + 1 * _past(_reach(s, y, 0.350, 0.430, 0.350, 0.430), 0.012) + 1 * _past(np.abs(_oval(s - 0.300, y - 0.610, 0.070, 0.036)), 0.006) * _past(y, 0.610) + 1.1 * _past(np.maximum(np.abs(s - 0.500) - 0.012, np.abs(np.abs(y - 1.000) - 0.012) - 0.026), 0) + 1 * _past(np.abs(np.abs(y - 1.060) - 0.012), 0.005) * _past(s, 0.840) + 1.3 * _past(np.minimum(_reach(p, y, -0.016, 0.310, -0.016, 0.310), _reach(p, y, 0.016, 0.310, 0.016, 0.310)), 0.009) + 1 * _past(np.abs(y - 0.160), 0.008) * _past(np.abs(p), 0.040)
        return d, lamp
    if kind == 257:                                             # somebody up a ladder after the last apple, and a pig who can wait
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.300) - 0.060 - 0.080 * np.maximum(0.200 - y, 0), np.abs(y - 0.320) - 0.320), np.minimum(np.minimum(_oval(p + 0.300, y - 0.900, 0.330, 0.200), _oval(p + 0.540, y - 0.780, 0.200, 0.140)), np.minimum(_oval(p + 0.080, y - 0.790, 0.200, 0.130), _oval(p + 0.280, y - 1.040, 0.200, 0.110))))
        v = np.minimum(np.minimum(_reach(p, y, 0.440, 0.000, 0.140, 0.820), _reach(p, y, 0.560, 0.000, 0.260, 0.820)) - 0.014, np.maximum(np.maximum(np.abs(p - 0.500 + 0.366 * y) - 0.060, np.abs(np.sin(26 * y)) - 0.260), y - 0.800))
        v = np.minimum(v, np.minimum(_oval(p - 0.390, y - 0.950, 0.064, 0.074), np.minimum(_reach(p, y, 0.390, 0.820, 0.400, 0.660) - 0.074, _reach(p, y, 0.360, 0.840, 0.180, 0.990) - 0.030)))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.380, 0.620, 0.300, 0.500), _reach(p, y, 0.420, 0.600, 0.380, 0.380)) - 0.038, np.maximum(np.abs(p - 0.390) - 0.090, np.abs(y - 1.006) - 0.012)))
        v = np.minimum(v, np.minimum(_reach(p, y, 0.440, 0.800, 0.540, 0.680) - 0.030, np.maximum(np.abs(p - 0.560) - 0.076 - 0.200 * (y - 0.560), np.abs(y - 0.570) - 0.060)))
        t = np.minimum(_oval(p + 0.760, y - 0.200, 0.180, 0.120), np.minimum(_reach(p, y, -0.580, 0.250, -0.580, 0.250) - 0.084, np.minimum(np.maximum(np.abs(p + 0.500) - 0.034, np.abs(y - 0.230) - 0.030), np.maximum(np.maximum(0.243 * p - 0.970 * y + 0.456, 0.768 * p + 0.640 * y + 0.219), 0 - 0.936 * p + 0.351 * y - 0.708))))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, -0.880, 0.120, -0.880, 0.000), _reach(p, y, -0.650, 0.120, -0.650, 0.000)) - 0.026, np.minimum(np.maximum(np.abs(p - 0.800) - 0.110 - 0.100 * (y - 0.100), np.abs(y - 0.090) - 0.090), np.minimum(_reach(p, y, 0.750, 0.210, 0.750, 0.210), np.minimum(_reach(p, y, 0.850, 0.210, 0.850, 0.210), _reach(p, y, 0.800, 0.270, 0.800, 0.270))) - 0.044)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.150, 1.010, 0.150, 1.010), 0.030) + 1.4 * _past(_reach(p, y, 0.350, 0.960, 0.350, 0.960), 0.012) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, 0.750, 0.220, 0.750, 0.220), _reach(p, y, 0.850, 0.220, 0.850, 0.220)), _reach(p, y, 0.800, 0.280, 0.800, 0.280)), 0.020) + 1 * _past(np.abs(np.sin(26 * (p + y))), 0.170) * _past(np.maximum(np.abs(p - 0.800) - 0.100, np.abs(y - 0.090) - 0.076), 0) + 1 * _past(np.abs(np.sin(30 * p)), 0.200) * _past(np.maximum(np.abs(p - 0.560) - 0.060, np.abs(y - 0.560) - 0.040), 0) + 1.3 * _past(_reach(p, y, -0.560, 0.280, -0.560, 0.280), 0.012) + 1.2 * _past(np.minimum(_reach(p, y, -0.488, 0.240, -0.488, 0.240), _reach(p, y, -0.488, 0.216, -0.488, 0.216)), 0.007) + 0.8 * _past(np.minimum(np.minimum(np.abs(_oval(p + 0.420, y - 0.900, 0.070, 0.044)), np.abs(_oval(p + 0.200, y - 0.980, 0.070, 0.044))), np.minimum(np.abs(_oval(p + 0.560, y - 0.780, 0.070, 0.044)), np.abs(_oval(p + 0.120, y - 0.800, 0.070, 0.044)))), 0.007) * _past(0, np.sin(40 * p))
        return d, lamp
    if kind == 258:                                             # an elephant and a mouse, and the mouse is winning
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.000, 0.928 * p + 0.371 * y - 0.111), 0 - 0.928 * p + 0.371 * y - 0.111), _reach(p, y, -0.760, 0.560, 0.760, 0.060) - 0.026)
        v = np.minimum(_oval(p + 0.560, y - 0.780, 0.250, 0.190), np.minimum(_oval(p + 0.300, y - 0.900, 0.140, 0.140), np.minimum(_reach(p, y, -0.200, 0.880, -0.080, 0.800), np.minimum(_reach(p, y, -0.080, 0.800, -0.040, 0.960), _reach(p, y, -0.040, 0.960, 0.040, 1.040))) - 0.042))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.700, 0.660, -0.690, 0.560), _reach(p, y, -0.420, 0.660, -0.400, 0.480)) - 0.066, np.minimum(_reach(p, y, -0.800, 0.840, -0.900, 0.700) - 0.014, _oval(p + 0.400, y - 0.900, 0.100, 0.130))))
        t = np.minimum(_oval(p - 0.660, y - 0.200, 0.060, 0.100), np.minimum(_oval(p - 0.640, y - 0.330, 0.060, 0.050), np.minimum(_reach(p, y, 0.670, 0.400, 0.670, 0.400), _reach(p, y, 0.600, 0.390, 0.600, 0.390)) - 0.036))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.720, 0.140, 0.840, 0.180), _reach(p, y, 0.840, 0.180, 0.880, 0.300)) - 0.010, np.minimum(_reach(p, y, 0.620, 0.240, 0.540, 0.330), _reach(p, y, 0.690, 0.240, 0.760, 0.350)) - 0.014))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.230, 0.940, -0.230, 0.940), 0.014) + 1 * _past(np.abs(_oval(p + 0.400, y - 0.900, 0.080, 0.110)), 0.008) + 1 * _past(np.minimum(np.minimum(np.abs(p + 0.040), np.abs(p + 0.060)), 9), 0) + 1.1 * _past(np.maximum(np.abs(p + 0.560) - 0.120, np.abs(y - 0.960) - 0.012), 0) + 1 * _past(np.abs(y - 0.560 + 0.329 * (p + 0.760)), 0.006) * _past(np.abs(p), 0.740) + 1.2 * _past(_reach(p, y, 0.000, 0.190, 0.000, 0.190), 0.026) + 1.4 * _past(np.minimum(_reach(p, y, 0.620, 0.340, 0.620, 0.340), _reach(p, y, 0.660, 0.340, 0.660, 0.340)), 0.010) + 1.2 * _past(_reach(p, y, 0.580, 0.320, 0.580, 0.320), 0.010) + 1.1 * _past(np.minimum(_reach(p, y, 0.670, 0.400, 0.670, 0.400), _reach(p, y, 0.600, 0.390, 0.600, 0.390)), 0.018) + 1 * _past(np.minimum(np.minimum(np.abs(p + 0.730), np.abs(p + 0.690)), np.minimum(np.abs(p + 0.430), np.abs(p + 0.390))), 0.007) * _past(np.abs(y - 0.570 + 0.18 * _past(-0.550, p)), 0.018)
        return d, lamp
    if kind == 259:                                             # a cow who has looked round to see who that is
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.180, y - 0.540, 0.360, 0.200), np.minimum(_oval(p + 0.420, y - 0.560, 0.160, 0.180), np.maximum(np.abs(p + 0.100) - 0.260, np.abs(y - 0.600) - 0.120)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.460, 0.440, -0.460, 0.030), _reach(p, y, -0.330, 0.420, -0.340, 0.030)), np.minimum(_reach(p, y, 0.000, 0.420, 0.010, 0.030), _reach(p, y, 0.120, 0.440, 0.140, 0.030))) - 0.044)
        q = np.minimum(q, np.minimum(_oval(p - 0.200, y - 0.780, 0.110, 0.140), np.minimum(_oval(p - 0.180, y - 0.660, 0.090, 0.070), np.minimum(_oval(p - 0.340, y - 0.850, 0.080, 0.034), _oval(p - 0.060, y - 0.860, 0.080, 0.034)))))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.140, 0.900, 0.090, 1.000), _reach(p, y, 0.260, 0.900, 0.310, 1.000)) - 0.018, np.minimum(_reach(p, y, -0.560, 0.640, -0.660, 0.260) - 0.014, _oval(p + 0.670, y - 0.230, 0.034, 0.070))))
        v = np.minimum(_oval(p + 0.130, y - 0.330, 0.100, 0.070), np.minimum(_oval(p - 0.440, y - 0.640, 0.066, 0.074), np.minimum(_reach(p, y, 0.460, 0.530, 0.480, 0.300) - 0.090, _reach(p, y, 0.440, 0.520, 0.240, 0.360) - 0.034)))
        v = np.minimum(v, np.minimum(np.maximum(np.abs(p - 0.500) - 0.130, np.abs(y - 0.190) - 0.022), np.minimum(_reach(np.abs(p - 0.500), y, 0.090, 0.180, 0.110, 0.000) - 0.016, _reach(p, y, 0.440, 0.300, 0.340, 0.030) - 0.046)))
        t = np.minimum(np.maximum(np.abs(p - 0.130) - 0.070 - 0.150 * (y - 0.080), np.abs(y - 0.080) - 0.080), np.minimum(_oval(p - 0.800, y - 0.130, 0.070, 0.130), np.minimum(_reach(p, y, 0.800, 0.300, 0.800, 0.300) - 0.056, np.minimum(np.maximum(np.maximum(0.600 * p - 0.800 * y - 0.194, 0.894 * p + 0.447 * y - 0.863), 0 - 0.994 * p + 0.110 * y + 0.710), np.maximum(np.maximum(0 - 0.600 * p - 0.800 * y + 0.766, 0.994 * p + 0.110 * y - 0.880), 0 - 0.894 * p + 0.447 * y + 0.568)))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, 0.155, 0.810, 0.155, 0.810), _reach(p, y, 0.245, 0.810, 0.245, 0.810)), 0.015) + 1.2 * _past(np.minimum(_reach(p, y, 0.150, 0.665, 0.150, 0.665), _reach(p, y, 0.210, 0.665, 0.210, 0.665)), 0.012) + 1 * _past(np.minimum(_oval(p + 0.300, y - 0.600, 0.090, 0.060), np.minimum(_oval(p + 0.080, y - 0.500, 0.070, 0.054), _oval(p + 0.460, y - 0.470, 0.050, 0.060))), 0) + 1.2 * _past(np.abs(_reach(p, y, 0.180, 0.560, 0.180, 0.560) - 0.026), 0.009) + 1.1 * _past(np.minimum(_reach(p, y, -0.160, 0.260, 0.110, 0.170), _reach(p, y, -0.100, 0.260, 0.140, 0.170)), 0.007) + 1 * _past(np.abs(y - 0.120), 0.007) * _past(np.abs(p - 0.130), 0.070) + 1.4 * _past(_reach(p, y, 0.415, 0.650, 0.415, 0.650), 0.010) + 1.2 * _past(np.minimum(_reach(p, y, 0.780, 0.310, 0.780, 0.310), _reach(p, y, 0.820, 0.310, 0.820, 0.310)), 0.010)
        return d, lamp
    if kind == 260:                                             # somebody serving, and the dog, who has the ball
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.340, y - 0.860, 0.080, 0.090), np.minimum(_reach(p, y, -0.340, 0.720, -0.360, 0.520) - 0.090, np.maximum(np.abs(p + 0.360) - 0.110 - 0.200 * (0.480 - y), np.abs(y - 0.420) - 0.070)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.400, 0.380, -0.500, 0.200), _reach(p, y, -0.500, 0.200, -0.640, 0.100)), np.minimum(_reach(p, y, -0.320, 0.380, -0.260, 0.200), _reach(p, y, -0.260, 0.200, -0.270, 0.030))) - 0.042)
        q = np.minimum(q, np.minimum(_oval(p + 0.230, y - 0.030, 0.090, 0.034), np.maximum(np.abs(p + 0.340) - 0.086, np.abs(y - 0.890) - 0.014)))
        v = np.minimum(np.minimum(_reach(p, y, -0.280, 0.760, -0.140, 0.900), _reach(p, y, -0.140, 0.900, -0.090, 1.060)), np.minimum(_reach(p, y, -0.420, 0.760, -0.560, 0.860), _reach(p, y, -0.560, 0.860, -0.620, 0.760))) - 0.034
        v = np.minimum(v, np.minimum(_reach(p, y, -0.620, 0.760, -0.720, 0.900) - 0.016, np.abs(_oval(p + 0.800, y - 1.020, 0.100, 0.130)) - 0.016))
        t = np.minimum(np.maximum(np.abs(p - 0.200) - 0.018, np.abs(y - 0.230) - 0.230), np.minimum(np.maximum(np.abs(p - 0.920) - 0.018, np.abs(y - 0.230) - 0.230), np.maximum(np.maximum(np.abs(p - 0.560) - 0.360, np.abs(y - 0.420) - 0.016), 0 - y)))
        t = np.minimum(t, np.minimum(_oval(p - 0.540, y - 0.640, 0.150, 0.080), np.minimum(_reach(p, y, 0.390, 0.740, 0.390, 0.740) - 0.074, np.minimum(np.maximum(np.abs(p - 0.320) - 0.050, np.abs(y - 0.720) - 0.026), np.maximum(np.maximum(0.316 * p + 0.949 * y - 0.889, 0.997 * p - 0.083 * y - 0.404), 0 - 0.942 * p - 0.336 * y + 0.655)))))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.440, 0.590, 0.330, 0.520), _reach(p, y, 0.480, 0.580, 0.390, 0.480)), np.minimum(_reach(p, y, 0.660, 0.620, 0.780, 0.550), np.minimum(_reach(p, y, 0.630, 0.600, 0.730, 0.510), _reach(p, y, 0.680, 0.680, 0.780, 0.780)))) - 0.024)
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.300, 0.880, -0.300, 0.880), 0.012) + 0.9 * _past(np.abs(np.sin(60 * p)), 0.300) * _past(_oval(p + 0.800, y - 1.020, 0.084, 0.114), 0) + 0.9 * _past(np.abs(np.sin(60 * y)), 0.300) * _past(_oval(p + 0.800, y - 1.020, 0.084, 0.114), 0) + 1.4 * _past(_reach(p, y, 0.260, 0.716, 0.260, 0.716), 0.034) + 1.3 * _past(_reach(p, y, 0.380, 0.764, 0.380, 0.764), 0.012) + 1 * _past(np.abs(np.sin(40 * p)), 0.200) * _past(np.maximum(np.abs(p - 0.560) - 0.350, np.abs(y - 0.230) - 0.170), 0) + 1 * _past(np.abs(np.sin(40 * y)), 0.200) * _past(np.maximum(np.abs(p - 0.560) - 0.350, np.abs(y - 0.230) - 0.170), 0) + 1 * _past(np.abs(np.abs(y - 0.700) - 0.060), 0.007) * _past(np.abs(p + 0.340), 0.076) + 0.9 * _past(np.abs(np.sin(34 * p)), 0.200) * _past(np.maximum(np.abs(p + 0.360) - 0.110, np.abs(y - 0.420) - 0.056), 0)
        return d, lamp
    if kind == 261:                                             # somebody with horns on, blowing one
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.180, y - 0.880, 0.100, 0.100), np.minimum(np.maximum(_oval(p + 0.180, y - 0.920, 0.130, 0.130), 0.920 - y), np.maximum(np.maximum(0.105 * p + 0.995 * y - 0.846, 0.940 * p - 0.342 * y + 0.378), 0 - 0.909 * p - 0.417 * y + 0.112)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.300, 0.960, -0.400, 1.000), _reach(p, y, -0.400, 1.000, -0.420, 1.110)), np.minimum(_reach(p, y, -0.060, 0.960, 0.040, 1.000), _reach(p, y, 0.040, 1.000, 0.060, 1.110))) - 0.026)
        q = np.minimum(q, np.minimum(np.maximum(np.abs(p + 0.200) - 0.170 - 0.120 * (0.700 - y), np.abs(y - 0.500) - 0.240), np.minimum(_reach(p, y, -0.290, 0.280, -0.300, 0.040), _reach(p, y, -0.110, 0.280, -0.090, 0.040)) - 0.062))
        q = np.minimum(q, np.minimum(_oval(p + 0.270, y - 0.030, 0.110, 0.036), _oval(p + 0.050, y - 0.030, 0.110, 0.036)))
        v = np.minimum(np.minimum(_reach(p, y, -0.080, 0.680, 0.080, 0.700), _reach(p, y, 0.080, 0.700, 0.100, 0.840)) - 0.044, np.minimum(np.minimum(_reach(p, y, -0.080, 0.840, 0.080, 0.850) - 0.020, _reach(p, y, 0.080, 0.850, 0.240, 0.920) - 0.040), _reach(p, y, 0.240, 0.920, 0.320, 1.060) - 0.066))
        v = np.minimum(v, _reach(p, y, -0.440, 0.440, -0.440, 0.440) - 0.200)
        t = np.minimum(np.minimum(_reach(p, y, 0.480, 0.180, 0.560, 0.500), np.minimum(_reach(p, y, 0.560, 0.500, 0.500, 0.740), _reach(p, y, 0.500, 0.740, 0.560, 0.880))) - 0.044, np.minimum(_oval(p - 0.600, y - 0.910, 0.090, 0.064), np.maximum(np.maximum(0 - 0.970 * p - 0.243 * y + 0.851, 0.196 * p - 0.981 * y + 0.724), 0.447 * p + 0.894 * y - 1.136)))
        t = np.minimum(t, np.minimum(np.maximum(np.maximum(_oval(p - 0.760, y - 0.330, 0.330, 0.330), y - 0.300), 0 - y), np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.960, 0.707 * p + 0.707 * y - 1.096), 0 - 0.936 * p - 0.351 * y + 0.843), np.maximum(np.abs(p - 0.840) - 0.014, np.abs(y - 0.600) - 0.340))))
        t = np.minimum(t, np.maximum(np.abs(p - 0.840) - 0.150, np.abs(y - 0.700) - 0.170))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.140, 0.900, -0.140, 0.900), 0.013) + 1.1 * _past(np.abs(_reach(p, y, -0.440, 0.440, -0.440, 0.440) - 0.170), 0.008) + 1.2 * _past(_reach(p, y, -0.440, 0.440, -0.440, 0.440), 0.044) + 1 * _past(np.abs(np.abs(p + 0.440) - np.abs(y - 0.440)), 0.008) * _past(_reach(p, y, -0.440, 0.440, -0.440, 0.440), 0.150) + 1 * _past(np.abs(y - 0.940), 0.007) * _past(np.abs(p + 0.180), 0.110) + 1.1 * _past(np.maximum(np.abs(p + 0.160) - 0.130, np.abs(y - 0.420) - 0.016), 0) * _past(-0.260, p) + 1 * _past(np.abs(np.sin(30 * p)), 0.300) * _past(np.maximum(np.abs(p - 0.840) - 0.140, np.abs(y - 0.700) - 0.160), 0) + 1.3 * _past(_reach(p, y, 0.620, 0.930, 0.620, 0.930), 0.012) + 1.1 * _past(np.minimum(_reach(p, y, 0.600, 0.200, 0.600, 0.200), np.minimum(_reach(p, y, 0.720, 0.200, 0.720, 0.200), _reach(p, y, 0.840, 0.200, 0.840, 0.200))), 0.030) + 1.1 * _past(np.abs(_reach(p, y, 0.330, 1.080, 0.330, 1.080) - 0.050), 0.007)
        return d, lamp
    if kind == 262:                                             # somebody bringing the marrow home, and it is the marrow that is winning
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p - 0.480, y - 0.800, 0.076, 0.086), np.minimum(np.maximum(np.abs(p - 0.480) - 0.140, np.abs(y - 0.856) - 0.012), np.maximum(np.abs(p - 0.480) - 0.074, np.abs(y - 0.890) - 0.036)))
        q = np.minimum(q, np.minimum(_reach(p, y, 0.500, 0.660, 0.560, 0.460) - 0.090, np.minimum(np.minimum(_reach(p, y, 0.540, 0.400, 0.460, 0.220), _reach(p, y, 0.460, 0.220, 0.520, 0.030)), np.minimum(_reach(p, y, 0.590, 0.400, 0.660, 0.220), _reach(p, y, 0.660, 0.220, 0.780, 0.080))) - 0.050))
        q = np.minimum(q, np.minimum(_oval(p - 0.480, y - 0.030, 0.090, 0.034), _reach(p, y, 0.460, 0.660, 0.360, 0.440) - 0.036))
        v = np.minimum(_oval(p + 0.220, y - 0.560, 0.480, 0.200), np.minimum(_oval(p + 0.420, y - 0.580, 0.260, 0.190), np.minimum(_reach(p, y, 0.240, 0.600, 0.340, 0.680) - 0.030, np.maximum(np.maximum(0.908 * p - 0.419 * y - 0.004, 0 - 0.530 * p + 0.848 * y - 0.541), 0 - 0.970 * p - 0.243 * y + 0.446) + 0.020)))
        t = np.minimum(np.maximum(np.maximum(np.abs(p + 0.200) - 0.300 - 0.300 * (y - 0.300), np.abs(y - 0.310) - 0.070), 0 - y), np.minimum(_reach(p, y, 0.060, 0.260, 0.380, 0.420) - 0.018, np.abs(_reach(p, y, -0.420, 0.110, -0.420, 0.110) - 0.090) - 0.020))
        t = np.minimum(t, np.minimum(_reach(p, y, -0.420, 0.110, -0.200, 0.260) - 0.016, np.minimum(_reach(p, y, 0.020, 0.260, 0.060, 0.030) - 0.018, np.maximum(np.abs(p + 0.840) - 0.020, np.abs(y - 0.260) - 0.260))))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p + 0.840) - 0.130, np.abs(y - 0.520) - 0.080), np.minimum(_oval(p - 0.880, y - 0.070, 0.070, 0.070), _reach(p, y, 0.940, 0.130, 0.940, 0.130) - 0.036)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.440, 0.810, 0.440, 0.810), 0.012) + 0.9 * _past(np.minimum(np.abs(y - 0.560 - 0.100 * np.cos(3 * (p + 0.220))), np.minimum(np.abs(y - 0.560), np.abs(y - 0.560 + 0.100 * np.cos(3 * (p + 0.220))))), 0.007) * _past(_oval(p + 0.220, y - 0.560, 0.440, 0.160), 0) + 1.2 * _past(np.maximum(np.maximum(np.abs(p + 0.840) - 0.100, np.abs(np.abs(y - 0.520) - 0.026) - 0.007), 0), 0) + 1.1 * _past(_reach(p, y, -0.420, 0.110, -0.420, 0.110), 0.020) + 1 * _past(np.abs(y - 0.350), 0.007) * _past(np.abs(p + 0.200), 0.280) + 1.2 * _past(_reach(p, y, 0.950, 0.140, 0.950, 0.140), 0.009) + 1 * _past(np.abs(np.sin(30 * p)), 0.200) * _past(_oval(p - 0.880, y - 0.070, 0.050, 0.050), 0) + 1.1 * _past(np.maximum(np.abs(p - 0.480) - 0.070, np.abs(y - 0.872) - 0.007), 0)
        return d, lamp
    if kind == 263:                                             # a mouse with a key in it, and a cat who has been had
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(_oval(p + 0.340, y - 0.060, 0.330, 0.330), 0.060 - y), np.minimum(np.maximum(np.maximum(0 - 0.894 * p - 0.447 * y - 0.045, 0.525 * p + 0.851 * y - 0.150), 0.135 * p - 0.991 * y + 0.070), _reach(p, y, 0.130, 0.090, 0.130, 0.090) - 0.026))
        q = np.minimum(q, np.minimum(_oval(p + 0.170, y - 0.390, 0.070, 0.090), np.minimum(_reach(p, y, -0.500, 0.050, -0.500, 0.050) - 0.050, _reach(p, y, -0.180, 0.050, -0.180, 0.050) - 0.050)))
        q = np.minimum(q, np.minimum(_reach(p, y, -0.660, 0.100, -0.800, 0.080), np.minimum(_reach(p, y, -0.800, 0.080, -0.860, 0.200), _reach(p, y, -0.860, 0.200, -0.960, 0.160))) - 0.014)
        v = np.minimum(_reach(p, y, -0.420, 0.380, -0.420, 0.540) - 0.020, np.minimum(np.abs(_oval(p + 0.510, y - 0.630, 0.080, 0.070)) - 0.022, np.abs(_oval(p + 0.330, y - 0.630, 0.080, 0.070)) - 0.022))
        t = np.minimum(_oval(p - 0.660, y - 0.330, 0.170, 0.330), np.minimum(_oval(p - 0.560, y - 0.740, 0.150, 0.130), np.minimum(np.maximum(np.maximum(0.514 * p - 0.857 * y + 0.461, 0.822 * p + 0.569 * y - 0.911), 0 - 0.999 * p + 0.053 * y + 0.378), np.maximum(np.maximum(0 - 0.514 * p - 0.857 * y + 1.038, 0.999 * p + 0.053 * y - 0.741), 0 - 0.822 * p + 0.569 * y + 0.009))))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.560, 0.360, 0.500, 0.030), _reach(p, y, 0.660, 0.300, 0.640, 0.030)) - 0.050, np.minimum(_oval(p - 0.480, y - 0.030, 0.080, 0.034), np.minimum(_oval(p - 0.620, y - 0.030, 0.080, 0.034), _oval(p - 0.780, y - 0.090, 0.130, 0.090)))))
        t = np.minimum(t, np.minimum(_reach(p, y, 0.880, 0.050, 0.980, 0.160), np.minimum(_reach(p, y, 0.980, 0.160, 0.920, 0.360), _reach(p, y, 0.920, 0.360, 0.980, 0.460))) - 0.034)
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, 0.500, 0.760, 0.500, 0.760), _reach(p, y, 0.610, 0.760, 0.610, 0.760)), 0.024) + 1.2 * _past(np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.710, 0.768 * p - 0.640 * y + 0.009), 0 - 0.768 * p - 0.640 * y + 0.862), 0) + 1 * _past(np.minimum(np.minimum(_reach(p, y, 0.500, 0.690, 0.340, 0.720), _reach(p, y, 0.500, 0.670, 0.340, 0.660)), np.minimum(_reach(p, y, 0.610, 0.690, 0.770, 0.720), _reach(p, y, 0.610, 0.670, 0.770, 0.660))), 0.006) + 1.4 * _past(_reach(p, y, 0.000, 0.170, 0.000, 0.170), 0.018) + 1 * _past(np.abs(_oval(p + 0.170, y - 0.390, 0.044, 0.060)), 0.007) + 1 * _past(np.abs(np.abs(p + 0.340) - 0.080), 0.007) * _past(np.abs(y - 0.200), 0.110) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -0.500, 0.050, -0.500, 0.050), _reach(p, y, -0.180, 0.050, -0.180, 0.050)), 9), 0.020) + 1 * _past(np.abs(np.abs(y - 0.460) - 0.050), 0.008) * _past(np.abs(p - 0.690), 0.110) + 1 * _past(np.minimum(_reach(p, y, -0.560, 0.180, -0.560, 0.180), np.minimum(_reach(p, y, -0.340, 0.330, -0.340, 0.330), _reach(p, y, -0.200, 0.250, -0.200, 0.250))), 0.012)
        return d, lamp
    if kind == 264:                                             # a horse at the top half of its door, and somebody who has brought the wrong thing
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.360) - 0.300, np.abs(y - 0.250) - 0.250), np.minimum(np.maximum(np.abs(p + 0.740) - 0.040, np.abs(y - 0.620) - 0.620), np.minimum(np.maximum(np.abs(p - 0.020) - 0.040, np.abs(y - 0.620) - 0.620), np.maximum(np.abs(p + 0.360) - 0.460, np.abs(y - 1.220) - 0.040))))
        v = np.minimum(_reach(p, y, -0.480, 0.520, -0.320, 0.900) - 0.130, np.minimum(_oval(p + 0.260, y - 0.960, 0.130, 0.100), np.minimum(_reach(p, y, -0.220, 0.930, 0.060, 0.740) - 0.074, _oval(p - 0.080, y - 0.720, 0.086, 0.070))))
        v = np.minimum(v, np.minimum(np.maximum(np.maximum(0.243 * p - 0.970 * y + 1.072, 0.908 * p + 0.419 * y - 0.200), 0 - 0.991 * p + 0.132 * y - 0.472), np.minimum(np.maximum(np.maximum(0 - 0.394 * p - 0.919 * y + 0.861, 0.990 * p + 0.141 * y + 0.025), 0 - 0.910 * p + 0.414 * y - 0.649), _reach(p, y, -0.560, 0.620, -0.420, 0.960) - 0.060)))
        t = np.minimum(_oval(p - 0.720, y - 0.640, 0.070, 0.080), np.minimum(_reach(p, y, 0.720, 0.520, 0.740, 0.320) - 0.086, np.minimum(_reach(p, y, 0.700, 0.260, 0.660, 0.030), _reach(p, y, 0.780, 0.260, 0.840, 0.030)) - 0.042))
        t = np.minimum(t, np.minimum(_reach(p, y, 0.690, 0.500, 0.480, 0.600) - 0.032, np.minimum(np.maximum(np.abs(p - 0.440) - 0.050, np.abs(y - 0.640) - 0.080), np.minimum(np.maximum(np.abs(p - 0.720) - 0.110, np.abs(y - 0.690) - 0.012), np.maximum(np.abs(p - 0.720) - 0.060, np.abs(y - 0.720) - 0.034)))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.180, 0.960, -0.180, 0.960), 0.018) + 1.2 * _past(_reach(p, y, 0.110, 0.735, 0.110, 0.735), 0.014) + 1 * _past(_reach(p, y, 0.030, 0.690, 0.110, 0.680), 0.007) + 1 * _past(np.minimum(np.abs(p + 0.560), np.minimum(np.abs(p + 0.460), np.minimum(np.abs(p + 0.360), np.minimum(np.abs(p + 0.260), np.abs(p + 0.160))))), 0.007) * _past(np.abs(y - 0.250), 0.230) + 1.1 * _past(np.minimum(np.abs(y - 0.420), np.abs(y - 0.080)), 0.010) * _past(np.abs(p + 0.360), 0.290) + 1.2 * _past(np.maximum(np.abs(p + 0.120) - 0.040, np.abs(y - 0.330) - 0.014), 0) + 0.9 * _past(np.minimum(_reach(p, y, -0.540, 0.700, -0.440, 0.720), np.minimum(_reach(p, y, -0.490, 0.800, -0.390, 0.820), _reach(p, y, -0.440, 0.900, -0.340, 0.920))), 0.007) + 1.3 * _past(np.maximum(np.abs(p - 0.440) - 0.036, np.abs(y - 0.650) - 0.010), 0) + 1.3 * _past(_reach(p, y, 0.680, 0.650, 0.680, 0.650), 0.011)
        return d, lamp
    if kind == 265:                                             # somebody being taken for a walk by a dog who knows the way
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p - 0.300, y - 0.480, 0.330, 0.150), np.minimum(_oval(p - 0.560, y - 0.550, 0.130, 0.140), np.minimum(_reach(p, y, 0.620, 0.620, 0.680, 0.760) - 0.090, np.minimum(_oval(p - 0.700, y - 0.830, 0.120, 0.104), _reach(p, y, 0.760, 0.810, 0.920, 0.780) - 0.052))))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.040, 0.420, -0.060, 0.220), _reach(p, y, -0.060, 0.220, -0.120, 0.030)), np.minimum(_reach(p, y, 0.120, 0.400, 0.180, 0.200), _reach(p, y, 0.180, 0.200, 0.080, 0.040))) - 0.040)
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.540, 0.440, 0.700, 0.260), _reach(p, y, 0.700, 0.260, 0.820, 0.300)), np.minimum(_reach(p, y, 0.480, 0.420, 0.500, 0.200), _reach(p, y, 0.500, 0.200, 0.620, 0.060))) - 0.038)
        q = np.minimum(q, np.minimum(_oval(p - 0.620, y - 0.800, 0.050, 0.120), _reach(p, y, -0.010, 0.540, -0.120, 0.760) - 0.028))
        v = np.minimum(_oval(p + 0.800, y - 0.800, 0.070, 0.078), np.minimum(_reach(p, y, -0.760, 0.700, -0.660, 0.520) - 0.078, np.minimum(np.minimum(_reach(p, y, -0.640, 0.480, -0.480, 0.360), _reach(p, y, -0.480, 0.360, -0.400, 0.440)), np.minimum(_reach(p, y, -0.660, 0.460, -0.700, 0.280), _reach(p, y, -0.700, 0.280, -0.860, 0.200))) - 0.040))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.720, 0.680, -0.440, 0.700) - 0.030, _reach(p, y, -0.740, 0.700, -0.920, 0.560) - 0.030))
        t = np.minimum(_reach(p, y, -0.440, 0.700, 0.640, 0.700) - 0.010, np.minimum(_oval(p + 0.640, y - 0.960, 0.110, 0.030), _oval(p + 0.640, y - 0.990, 0.060, 0.050)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.740, 0.860, 0.740, 0.860), 0.015) + 1.3 * _past(_reach(p, y, 0.930, 0.800, 0.930, 0.800), 0.018) + 1.1 * _past(np.abs(_reach(p, y, 0.600, 0.690, 0.720, 0.710)), 0.014) + 1 * _past(np.minimum(_oval(p - 0.220, y - 0.520, 0.080, 0.050), _oval(p - 0.440, y - 0.460, 0.060, 0.044)), 0) + 1.3 * _past(_reach(p, y, -0.760, 0.810, -0.760, 0.810), 0.011) + 1.1 * _past(_oval(p + 0.740, y - 0.770, 0.020, 0.024), 0) + 0.9 * _past(np.minimum(_reach(p, y, -0.980, 0.420, -0.860, 0.420), np.minimum(_reach(p, y, -0.960, 0.340, -0.800, 0.340), _reach(p, y, -0.980, 0.120, -0.840, 0.120))), 0.007) + 1 * _past(np.abs(y - 0.968), 0.006) * _past(np.abs(p + 0.640), 0.055)
        return d, lamp
    if kind == 266:                                             # a bear in a small tin bath, and somebody with a brush
        p = np.where(b < 0.5, x, -x)
        q = np.maximum(np.abs(p + 0.160) - 0.420 - 0.200 * (y - 0.180), np.abs(y - 0.200) - 0.160)
        q = np.minimum(q, np.maximum(np.abs(p + 0.160) - 0.480, np.abs(y - 0.370) - 0.020))
        v = np.minimum(_oval(p + 0.200, y - 0.560, 0.210, 0.260), np.minimum(_oval(p + 0.080, y - 0.900, 0.150, 0.126), np.minimum(_reach(p, y, 0.020, 0.870, 0.180, 0.830) - 0.060, np.minimum(_reach(p, y, -0.150, 0.980, -0.230, 0.780) - 0.050, _reach(p, y, -0.100, 0.460, 0.060, 0.400) - 0.054))))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.440, 0.440, -0.440, 0.440) - 0.090, np.minimum(_reach(p, y, 0.140, 0.450, 0.140, 0.450) - 0.080, np.minimum(_reach(p, y, -0.300, 0.420, -0.300, 0.420) - 0.070, np.minimum(_reach(p, y, -0.080, 1.040, -0.080, 1.040) - 0.060, _reach(p, y, 0.000, 1.030, 0.000, 1.030) - 0.046)))))
        t = np.minimum(_oval(p - 0.720, y - 0.820, 0.070, 0.080), np.minimum(_reach(p, y, 0.720, 0.690, 0.720, 0.440) - 0.090, np.minimum(_reach(p, y, 0.680, 0.380, 0.660, 0.030), _reach(p, y, 0.770, 0.380, 0.790, 0.030)) - 0.044))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.690, 0.660, 0.520, 0.600), _reach(p, y, 0.520, 0.600, 0.330, 0.700)) - 0.032, np.minimum(np.maximum(np.abs(p - 0.260) - 0.090, np.abs(y - 0.710) - 0.026), np.minimum(_oval(p - 0.730, y - 0.900, 0.076, 0.044), _reach(p, y, -0.860, 0.000, -0.860, 0.300) - 0.016))))
        t = np.minimum(t, np.maximum(np.abs(p + 0.860) - 0.080 - 0.050 * (y - 0.300), np.abs(y - 0.360) - 0.080))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.020, 0.930, -0.020, 0.930), 0.016) + 1.3 * _past(_reach(p, y, 0.225, 0.850, 0.225, 0.850), 0.020) + 1 * _past(_reach(p, y, 0.100, 0.800, 0.210, 0.800), 0.006) + 1.1 * _past(np.minimum(np.abs(_reach(p, y, -0.440, 0.440, -0.440, 0.440) - 0.060), np.minimum(np.abs(_reach(p, y, 0.140, 0.450, 0.140, 0.450) - 0.050), np.abs(_reach(p, y, -0.300, 0.420, -0.300, 0.420) - 0.044))), 0.007) + 1 * _past(np.minimum(np.abs(y - 0.120), np.abs(y - 0.260)), 0.007) * _past(np.abs(p + 0.160), 0.400) + 1.1 * _past(np.abs(np.abs(p + 0.160) - 0.440), 0.012) * _past(np.abs(y - 0.300), 0.040) + 1.2 * _past(np.minimum(np.abs(_reach(p, y, 0.420, 0.980, 0.420, 0.980) - 0.040), np.minimum(np.abs(_reach(p, y, 0.520, 1.100, 0.520, 1.100) - 0.028), np.minimum(np.abs(_reach(p, y, -0.480, 0.900, -0.480, 0.900) - 0.034), np.abs(_reach(p, y, -0.600, 1.060, -0.600, 1.060) - 0.024)))), 0.006) + 1.3 * _past(_reach(p, y, 0.680, 0.830, 0.680, 0.830), 0.011) + 1 * _past(np.minimum(np.abs(p - 0.200), np.minimum(np.abs(p - 0.240), np.minimum(np.abs(p - 0.280), np.abs(p - 0.320)))), 0.007) * _past(np.abs(y - 0.674), 0.012)
        return d, lamp
    if kind == 267:                                             # two otters asleep on their backs, holding hands so as not to wake up somewhere else
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        s = np.abs(p)
        q = np.minimum(_oval(s - 0.460, y - 0.170, 0.320, 0.110), np.minimum(_oval(s - 0.480, y - 0.240, 0.200, 0.080), np.minimum(_oval(s - 0.180, y - 0.300, 0.110, 0.104), _oval(s - 0.160, y - 0.400, 0.050, 0.034))))
        q = np.minimum(q, np.minimum(_reach(s, y, 0.700, 0.200, 0.840, 0.360) - 0.044, np.minimum(_oval(s - 0.860, y - 0.390, 0.040, 0.070), _reach(s, y, 0.660, 0.220, 0.720, 0.420) - 0.040)))
        q = np.minimum(q, np.minimum(_oval(s - 0.730, y - 0.450, 0.040, 0.066), _reach(s, y, 0.780, 0.160, 0.960, 0.130) - 0.036))
        v = np.minimum(np.minimum(_reach(s, y, 0.300, 0.300, 0.200, 0.480), _reach(s, y, 0.200, 0.480, 0.000, 0.560)) - 0.034, np.minimum(_reach(s, y, 0.420, 0.300, 0.500, 0.400), _reach(s, y, 0.500, 0.400, 0.440, 0.440)) - 0.032)
        t = np.minimum(_oval(p - 0.470, y - 0.500, 0.070, 0.060), np.minimum(_oval(p + 0.450, y - 0.360, 0.120, 0.050), np.minimum(_oval(p + 0.420, y - 0.440, 0.050, 0.044), np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.360, 0 - 0.981 * p - 0.196 * y - 0.518), 0.581 * p + 0.814 * y - 0.014))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.1 * _past(np.abs(_oval(s - 0.140, y - 0.320, 0.026, 0.012)), 0.007) * _past(y, 0.322) + 1.3 * _past(_oval(s - 0.080, y - 0.290, 0.018, 0.022), 0) + 1 * _past(np.minimum(_reach(s, y, 0.110, 0.260, 0.200, 0.230), _reach(s, y, 0.110, 0.270, 0.210, 0.270)), 0.005) + 1.2 * _past(_reach(p, y, 0.000, 0.560, 0.000, 0.560), 0.022) + 1.1 * _past(np.minimum(np.abs(p - 0.440), np.minimum(np.abs(p - 0.470), np.abs(p - 0.500))), 0.006) * _past(np.abs(y - 0.505), 0.040) + 1.3 * _past(_reach(p, y, -0.400, 0.450, -0.400, 0.450), 0.009) + 1 * _past(np.abs(np.abs(y - 0.080) - 0.020 * np.sin(18 * p)), 0.007) + 1.2 * _past(np.minimum(_reach(s, y, 0.850, 0.400, 0.850, 0.400), _reach(s, y, 0.728, 0.460, 0.728, 0.460)), 0.014) + 1.3 * _past(np.minimum(_reach(p, y, -0.200, 0.780, -0.200, 0.780), np.minimum(_reach(p, y, 0.260, 0.900, 0.260, 0.900), _reach(p, y, 0.040, 1.040, 0.040, 1.040))), 0.012)
        return d, lamp
    if kind == 268:                                             # a goat on the roof of a car, where the view is better
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.maximum(np.abs(p) - 0.680, np.abs(y - 0.260) - 0.120), 0 - y), np.minimum(np.maximum(np.abs(p + 0.060) - 0.300 - 0.500 * (0.560 - y), np.abs(y - 0.470) - 0.100), np.minimum(_reach(p, y, -0.420, 0.120, -0.420, 0.120) - 0.120, _reach(p, y, 0.420, 0.120, 0.420, 0.120) - 0.120)))
        q = np.minimum(q, np.minimum(_oval(p - 0.660, y - 0.270, 0.070, 0.110), np.maximum(np.abs(p + 0.700) - 0.040, np.abs(y - 0.200) - 0.030)))
        v = np.minimum(_oval(p + 0.080, y - 0.860, 0.230, 0.110), np.minimum(np.minimum(_reach(p, y, -0.260, 0.800, -0.240, 0.590), _reach(p, y, -0.180, 0.800, -0.160, 0.590)), np.minimum(_reach(p, y, 0.040, 0.800, 0.060, 0.590), _reach(p, y, 0.100, 0.800, 0.140, 0.590))) - 0.026)
        v = np.minimum(v, np.minimum(_reach(p, y, 0.100, 0.900, 0.200, 1.020) - 0.066, np.minimum(_reach(p, y, 0.200, 1.050, 0.320, 1.000) - 0.052, np.minimum(np.maximum(np.maximum(0.164 * p + 0.986 * y - 1.006, 0.965 * p - 0.263 * y - 0.034), 0 - 0.970 * p - 0.243 * y + 0.471), np.minimum(_reach(p, y, 0.190, 1.090, 0.120, 1.180), _reach(p, y, 0.120, 1.180, 0.020, 1.170)) - 0.020))))
        v = np.minimum(v, np.minimum(_reach(p, y, 0.160, 1.050, 0.070, 1.020) - 0.022, _reach(p, y, -0.290, 0.900, -0.350, 0.990) - 0.026))
        t = np.minimum(_oval(p - 0.860, y - 0.660, 0.060, 0.070), np.minimum(_reach(p, y, 0.860, 0.560, 0.870, 0.340) - 0.074, np.minimum(_reach(p, y, 0.840, 0.300, 0.820, 0.030), _reach(p, y, 0.900, 0.300, 0.920, 0.030)) - 0.036))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.840, 0.540, 0.700, 0.680), _reach(p, y, 0.700, 0.680, 0.660, 0.820)) - 0.026, np.maximum(np.abs(p + 0.860) - 0.016, np.abs(y - 0.440) - 0.440)))
        t = np.minimum(t, _reach(p, y, -0.860, 0.940, -0.860, 0.940) - 0.120)
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.2 * _past(np.maximum(np.abs(p + 0.060) - 0.250 - 0.450 * (0.540 - y), np.abs(y - 0.460) - 0.066), 0) * _past(0.012, np.abs(p + 0.040)) + 1.4 * _past(_reach(p, y, 0.690, 0.290, 0.690, 0.290), 0.034) + 1.1 * _past(np.minimum(_reach(p, y, -0.420, 0.120, -0.420, 0.120), _reach(p, y, 0.420, 0.120, 0.420, 0.120)), 0.044) + 1 * _past(np.abs(y - 0.290), 0.006) * _past(np.abs(p), 0.600) + 1.2 * _past(np.maximum(np.abs(p - 0.080) - 0.030, np.abs(y - 0.320) - 0.007), 0) + 1.4 * _past(_reach(p, y, 0.240, 1.060, 0.240, 1.060), 0.012) + 1 * _past(_reach(p, y, 0.330, 0.980, 0.400, 0.960), 0.007) + 1.3 * _past(np.abs(_reach(p, y, -0.860, 0.940, -0.860, 0.940) - 0.096), 0.007) + 1.3 * _past(np.maximum(np.abs(p + 0.860) - 0.066, np.abs(y - 0.940) - 0.018), 0) + 1.3 * _past(_reach(p, y, 0.830, 0.670, 0.830, 0.670), 0.010)
        return d, lamp
    if kind == 269:                                             # a giraffe having a drink, which takes some arranging
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.260, y - 0.700, 0.280, 0.140), np.minimum(_reach(p, y, -0.440, 0.760, -0.120, 0.640) - 0.110, _oval(p + 0.080, y - 0.660, 0.120, 0.130)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.460, 0.660, -0.520, 0.340), _reach(p, y, -0.520, 0.340, -0.500, 0.030)), np.minimum(_reach(p, y, -0.360, 0.640, -0.360, 0.340), _reach(p, y, -0.360, 0.340, -0.380, 0.030))) - 0.034)
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.060, 0.600, -0.200, 0.300), _reach(p, y, -0.200, 0.300, -0.260, 0.030)), np.minimum(_reach(p, y, 0.000, 0.600, 0.260, 0.340), _reach(p, y, 0.260, 0.340, 0.420, 0.030))) - 0.034)
        v = np.minimum(_reach(p, y, 0.000, 0.700, 0.300, 0.480) - 0.066, np.minimum(_reach(p, y, 0.300, 0.480, 0.560, 0.200) - 0.048, np.minimum(_reach(p, y, 0.580, 0.190, 0.660, 0.090) - 0.044, np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.240, 0.970 * p - 0.243 * y - 0.563), 0 - 0.625 * p + 0.781 * y + 0.162), _reach(p, y, 0.600, 0.220, 0.690, 0.260) - 0.012))))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.540, 0.740, -0.620, 0.480) - 0.012, _oval(p + 0.624, y - 0.450, 0.024, 0.060)))
        t = np.minimum(np.maximum(np.abs(p - 0.720) - 0.200, np.abs(y - 0.020) - 0.020), np.minimum(_oval(p - 0.880, y - 0.170, 0.050, 0.080), np.minimum(_reach(p, y, 0.880, 0.280, 0.880, 0.280) - 0.040, np.minimum(_reach(p, y, 0.860, 0.100, 0.850, 0.030), _reach(p, y, 0.900, 0.100, 0.900, 0.030)) - 0.010)))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p + 0.880) - 0.024, np.abs(y - 0.460) - 0.460), np.minimum(_oval(p + 0.860, y - 0.980, 0.240, 0.070), _oval(p + 0.800, y - 1.060, 0.150, 0.060))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.1 * _past(np.minimum(np.minimum(_oval(p + 0.420, y - 0.740, 0.046, 0.044), _oval(p + 0.300, y - 0.700, 0.050, 0.046)), np.minimum(_oval(p + 0.170, y - 0.720, 0.046, 0.044), _oval(p + 0.080, y - 0.640, 0.040, 0.040))), 0) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, 0.090, 0.630, 0.090, 0.630), _reach(p, y, 0.190, 0.560, 0.190, 0.560)), np.minimum(_reach(p, y, 0.290, 0.490, 0.290, 0.490), np.minimum(_reach(p, y, 0.380, 0.390, 0.380, 0.390), _reach(p, y, 0.470, 0.300, 0.470, 0.300)))), 0.022) + 1.4 * _past(_reach(p, y, 0.610, 0.180, 0.610, 0.180), 0.011) + 1.2 * _past(np.minimum(_reach(p, y, 0.670, 0.330, 0.670, 0.330), _reach(p, y, 0.700, 0.264, 0.700, 0.264)), 0.014) + 1.3 * _past(np.abs(y - 0.028), 0.007) * _past(np.abs(p - 0.720), 0.180) + 1.4 * _past(_reach(p, y, 0.870, 0.290, 0.870, 0.290), 0.009) + 1.2 * _past(_reach(p, y, 0.840, 0.276, 0.800, 0.270), 0.009) + 1 * _past(np.minimum(np.abs(_reach(p, y, 0.660, 0.030, 0.660, 0.030) - 0.060), np.abs(_reach(p, y, 0.660, 0.030, 0.660, 0.030) - 0.110)), 0.006) * _past(0.030, y)
        return d, lamp
    if kind == 270:                                             # a moose in a bus shelter, who will not be getting the bus
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.080) - 0.760, np.abs(y - 1.120) - 0.036), np.minimum(np.maximum(np.abs(p + 0.800) - 0.020, np.abs(y - 0.560) - 0.560), np.minimum(np.maximum(np.abs(p - 0.640) - 0.020, np.abs(y - 0.560) - 0.560), np.maximum(np.abs(p + 0.640) - 0.160, np.abs(y - 0.260) - 0.020))))
        q = np.minimum(q, np.minimum(np.maximum(np.abs(p - 0.880) - 0.016, np.abs(y - 0.480) - 0.480), np.maximum(np.abs(p - 0.880) - 0.090, np.abs(y - 0.900) - 0.090)))
        v = np.minimum(_oval(p + 0.180, y - 0.560, 0.270, 0.140), np.minimum(_oval(p + 0.020, y - 0.640, 0.150, 0.130), np.minimum(_reach(p, y, 0.060, 0.660, 0.180, 0.760) - 0.080, np.minimum(_reach(p, y, 0.200, 0.780, 0.380, 0.640) - 0.060, _oval(p - 0.390, y - 0.620, 0.074, 0.060)))))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.380, 0.500, -0.390, 0.030), _reach(p, y, -0.270, 0.480, -0.260, 0.030)), np.minimum(_reach(p, y, -0.020, 0.500, -0.030, 0.030), _reach(p, y, 0.080, 0.520, 0.090, 0.030))) - 0.034)
        v = np.minimum(v, np.minimum(_oval(p - 0.220, y - 0.560, 0.026, 0.070), np.minimum(_oval(p - 0.080, y - 0.940, 0.140, 0.050), np.minimum(_oval(p - 0.360, y - 0.940, 0.140, 0.050), _reach(p, y, 0.200, 0.840, 0.220, 0.920) - 0.026))))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.020, 0.960, -0.060, 1.050), _reach(p, y, 0.060, 0.970, 0.050, 1.060)), np.minimum(_reach(p, y, 0.380, 0.970, 0.390, 1.060), _reach(p, y, 0.460, 0.960, 0.500, 1.050))) - 0.016)
        t = np.minimum(_oval(p + 0.640, y - 0.640, 0.060, 0.070), np.minimum(_reach(p, y, -0.640, 0.540, -0.640, 0.320) - 0.080, np.minimum(np.minimum(_reach(p, y, -0.640, 0.310, -0.500, 0.310), _reach(p, y, -0.500, 0.310, -0.500, 0.030)) - 0.036, np.maximum(np.abs(p + 0.640) - 0.080, np.abs(y - 0.704) - 0.012))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.240, 0.780, 0.240, 0.780), 0.013) + 1.2 * _past(_reach(p, y, 0.420, 0.640, 0.420, 0.640), 0.013) + 1 * _past(np.abs(np.abs(y - 0.900) - 0.036), 0.012) * _past(np.abs(p - 0.880), 0.066) + 1.1 * _past(np.abs(y - 1.120), 0.008) * _past(np.abs(p + 0.080), 0.720) + 1.3 * _past(_reach(p, y, -0.600, 0.650, -0.600, 0.650), 0.010) + 1.2 * _past(np.maximum(np.abs(p + 0.540) - 0.074, np.abs(y - 0.460) - 0.050), 0) * _past(np.abs(np.sin(60 * y)), 0.700) + 0.9 * _past(np.minimum(_reach(p, y, -0.960, 1.060, -0.990, 0.940), np.minimum(_reach(p, y, 0.740, 0.700, 0.710, 0.580), np.minimum(_reach(p, y, 0.980, 0.640, 0.950, 0.520), _reach(p, y, -0.920, 0.520, -0.950, 0.400)))), 0.006)
        return d, lamp
    if kind == 271:                                             # a hen on a bicycle, with this morning's in the basket
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.abs(_reach(p, y, -0.420, 0.240, -0.420, 0.240) - 0.210) - 0.018, np.abs(_reach(p, y, 0.440, 0.240, 0.440, 0.240) - 0.210) - 0.018)
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.420, 0.240, -0.240, 0.520), _reach(p, y, -0.240, 0.520, 0.300, 0.540)), np.minimum(_reach(p, y, -0.260, 0.480, 0.000, 0.220), np.minimum(_reach(p, y, 0.000, 0.220, 0.320, 0.520), _reach(p, y, -0.420, 0.240, 0.000, 0.220)))) - 0.018)
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.440, 0.240, 0.300, 0.660), _reach(p, y, 0.300, 0.660, 0.200, 0.690)) - 0.018, _reach(p, y, -0.330, 0.560, -0.180, 0.560) - 0.026))
        v = np.minimum(_oval(p + 0.220, y - 0.770, 0.210, 0.170), np.minimum(np.maximum(np.maximum(0.707 * p - 0.707 * y + 0.834, 0.419 * p + 0.908 * y - 0.726), 0 - 0.809 * p - 0.588 * y + 0.191), np.minimum(_reach(p, y, -0.080, 0.840, 0.000, 0.980) - 0.076, _oval(p - 0.010, y - 1.020, 0.080, 0.078))))
        v = np.minimum(v, np.minimum(np.maximum(np.maximum(0 - 1.000 * p + 0.000 * y + 0.070, 0.217 * p - 0.976 * y + 0.951), 0.406 * p + 0.914 * y - 0.988), np.minimum(_reach(p, y, -0.030, 1.110, -0.030, 1.110), np.minimum(_reach(p, y, 0.020, 1.120, 0.020, 1.120), _reach(p, y, 0.066, 1.096, 0.066, 1.096))) - 0.030))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.120, 0.760, 0.200, 0.700) - 0.034, np.minimum(_reach(p, y, -0.180, 0.620, -0.060, 0.400), _reach(p, y, -0.060, 0.400, 0.010, 0.170)) - 0.022))
        t = np.minimum(np.maximum(np.abs(p - 0.500) - 0.110 - 0.140 * (y - 0.640), np.abs(y - 0.640) - 0.080), np.minimum(_oval(p - 0.440, y - 0.750, 0.044, 0.056), np.minimum(_oval(p - 0.520, y - 0.760, 0.044, 0.056), _oval(p - 0.590, y - 0.740, 0.040, 0.050))))
        t = np.minimum(t, np.minimum(_oval(p + 0.780, y - 0.040, 0.050, 0.040), _oval(p + 0.920, y - 0.040, 0.050, 0.040)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.030, 1.040, 0.030, 1.040), 0.013) + 1 * _past(np.abs(_oval(p + 0.220, y - 0.770, 0.110, 0.080)), 0.008) * _past(y, 0.780) + 1.2 * _past(np.minimum(_reach(p, y, -0.420, 0.240, -0.420, 0.240), np.minimum(_reach(p, y, 0.440, 0.240, 0.440, 0.240), _reach(p, y, 0.000, 0.220, 0.000, 0.220))), 0.030) + 0.8 * _past(np.minimum(np.abs(np.abs(p + 0.420) - np.abs(y - 0.240)), np.minimum(np.abs(np.abs(p - 0.440) - np.abs(y - 0.240)), 9)), 0.006) * _past(np.minimum(_reach(p, y, -0.420, 0.240, -0.420, 0.240), _reach(p, y, 0.440, 0.240, 0.440, 0.240)), 0.190) + 1 * _past(np.minimum(np.abs(y - 0.610), np.abs(y - 0.670)), 0.007) * _past(np.abs(p - 0.500), 0.110) + 1 * _past(np.abs(np.sin(40 * p)), 0.200) * _past(np.maximum(np.abs(p - 0.500) - 0.110, np.abs(y - 0.640) - 0.070), 0) + 1.2 * _past(np.minimum(_reach(p, y, 0.440, 0.770, 0.440, 0.770), np.minimum(_reach(p, y, 0.520, 0.780, 0.520, 0.780), _reach(p, y, 0.590, 0.760, 0.590, 0.760))), 0.012) + 1.1 * _past(np.minimum(_reach(p, y, -0.780, 0.050, -0.740, 0.080), _reach(p, y, -0.920, 0.050, -0.960, 0.080)), 0.007)
        return d, lamp
    if kind == 272:                                             # a parrot who has said it again, and the vicar, who has heard it
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.300) - 0.018, np.abs(y - 0.320) - 0.320), np.minimum(np.maximum(np.abs(p + 0.300) - 0.170, np.abs(y - 0.020) - 0.020), np.minimum(np.maximum(np.abs(p + 0.300) - 0.300, np.abs(y - 0.640) - 0.018), np.minimum(np.maximum(np.abs(p + 0.580) - 0.050, np.abs(y - 0.670) - 0.040), np.maximum(np.abs(p + 0.020) - 0.050, np.abs(y - 0.670) - 0.040)))))
        v = np.minimum(_oval(p + 0.320, y - 0.820, 0.110, 0.180), np.minimum(_oval(p + 0.270, y - 1.020, 0.110, 0.104), np.minimum(np.maximum(np.maximum(0.625 * p + 0.781 * y - 0.731, 0.664 * p - 0.747 * y + 0.801), 0 - 0.998 * p - 0.062 * y - 0.112), np.minimum(_reach(p, y, -0.360, 0.740, -0.460, 0.340) - 0.036, _reach(p, y, -0.320, 0.720, -0.380, 0.300) - 0.030))))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.310, 1.100, -0.400, 1.180), _reach(p, y, -0.280, 1.110, -0.320, 1.200)) - 0.018, np.minimum(_reach(p, y, -0.340, 0.700, -0.340, 0.640), _reach(p, y, -0.270, 0.700, -0.270, 0.640)) - 0.020))
        t = np.minimum(_oval(p - 0.560, y - 0.820, 0.080, 0.092), np.minimum(np.maximum(np.abs(p - 0.560) - 0.120 - 0.160 * (0.640 - y), np.abs(y - 0.360) - 0.340), np.minimum(np.maximum(np.abs(p - 0.560) - 0.180, np.abs(y - 0.910) - 0.012), _oval(p - 0.560, y - 0.930, 0.090, 0.050))))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.460, 0.640, 0.340, 0.500), _reach(p, y, 0.340, 0.500, 0.300, 0.620)) - 0.034, np.minimum(_reach(p, y, 0.660, 0.640, 0.780, 0.780), _reach(p, y, 0.780, 0.780, 0.640, 0.860)) - 0.034))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p - 0.300) - 0.050, np.abs(y - 0.680) - 0.030), np.maximum(np.abs(p - 0.560) - 0.150, np.abs(y - 0.024) - 0.024)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.230, 1.040, -0.230, 1.040), 0.020) + 1 * _past(np.abs(_oval(p + 0.360, y - 0.800, 0.060, 0.120)), 0.008) + 1.1 * _past(np.minimum(_reach(p, y, -0.060, 1.110, 0.040, 1.160), np.minimum(_reach(p, y, -0.040, 1.040, 0.080, 1.050), _reach(p, y, -0.060, 0.970, 0.040, 0.930))), 0.008) + 1.4 * _past(np.maximum(np.abs(p - 0.560) - 0.040, np.abs(y - 0.700) - 0.014), 0) + 1.3 * _past(np.minimum(_reach(p, y, 0.520, 0.830, 0.520, 0.830), _reach(p, y, 0.590, 0.830, 0.590, 0.830)), 0.012) + 1.2 * _past(_reach(p, y, 0.540, 0.770, 0.540, 0.770), 0.014) + 1 * _past(np.abs(p - 0.560), 0.006) * _past(np.abs(y - 0.350), 0.300) + 1.2 * _past(np.maximum(np.abs(p - 0.300) - 0.040, np.abs(y - 0.690) - 0.010), 0) + 1 * _past(np.minimum(_reach(p, y, -0.580, 0.690, -0.580, 0.690), _reach(p, y, -0.020, 0.690, -0.020, 0.690)), 0.018)
        return d, lamp
    if kind == 273:                                             # an ape on a tyre, and nobody else's turn
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_reach(p, y, -0.900, 0.000, -0.860, 1.100) - 0.070, np.minimum(_reach(p, y, -0.880, 1.000, 0.500, 1.140) - 0.044, np.minimum(_oval(p + 0.760, y - 1.180, 0.240, 0.100), _oval(p + 0.300, y - 1.200, 0.200, 0.080))))
        q = np.minimum(q, np.minimum(_oval(p - 0.440, y - 1.200, 0.200, 0.080), _reach(p, y, 0.120, 1.100, -0.100, 0.660) - 0.014))
        v = np.abs(_reach(p, y, -0.190, 0.470, -0.190, 0.470) - 0.150) - 0.046
        t = np.minimum(_oval(p + 0.160, y - 0.690, 0.150, 0.150), np.minimum(_oval(p + 0.060, y - 0.870, 0.100, 0.096), np.minimum(_oval(p + 0.000, y - 0.830, 0.066, 0.054), np.minimum(_reach(p, y, -0.100, 0.800, 0.040, 0.980) - 0.040, _reach(p, y, -0.240, 0.760, -0.480, 0.900) - 0.040))))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, -0.120, 0.580, 0.100, 0.500), _reach(p, y, 0.100, 0.500, 0.180, 0.340)) - 0.044, np.minimum(_reach(p, y, -0.240, 0.600, -0.440, 0.500), _reach(p, y, -0.440, 0.500, -0.480, 0.340)) - 0.044))
        t = np.minimum(t, np.minimum(_oval(p - 0.640, y - 0.200, 0.100, 0.150), np.minimum(_oval(p - 0.620, y - 0.400, 0.074, 0.070), np.minimum(_reach(p, y, 0.560, 0.260, 0.520, 0.060) - 0.034, np.minimum(_reach(p, y, 0.720, 0.260, 0.780, 0.060) - 0.034, _oval(p - 0.640, y - 0.040, 0.140, 0.040))))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, -0.020, 0.880, -0.020, 0.880), _reach(p, y, 0.030, 0.876, 0.030, 0.876)), 0.012) + 1.1 * _past(np.abs(_oval(p - 0.006, y - 0.820, 0.036, 0.018)), 0.006) * _past(y, 0.822) + 1.1 * _past(np.abs(_reach(p, y, -0.190, 0.470, -0.190, 0.470) - 0.150), 0.007) + 1 * _past(_oval(p + 0.150, y - 0.680, 0.080, 0.090), 0) * _past(np.abs(np.sin(44 * y)), 0.250) + 1.3 * _past(np.minimum(_reach(p, y, 0.596, 0.410, 0.596, 0.410), _reach(p, y, 0.644, 0.410, 0.644, 0.410)), 0.010) + 1.1 * _past(_reach(p, y, 0.596, 0.366, 0.644, 0.366), 0.006) + 1 * _past(np.minimum(np.abs(_reach(p, y, -0.190, 0.470, -0.190, 0.470) - 0.186), 9), 0.005) + 0.9 * _past(np.minimum(_reach(p, y, 0.240, 0.620, 0.340, 0.560), np.minimum(_reach(p, y, 0.260, 0.500, 0.360, 0.470), _reach(p, y, -0.700, 0.700, -0.600, 0.760))), 0.007) + 1.2 * _past(np.minimum(_reach(p, y, -0.500, 0.910, -0.500, 0.910), 9), 0.018)
        return d, lamp
    if kind == 274:                                             # three raccoons in one long coat, buying one ticket
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.420) - 0.150 - 0.170 * (0.760 - y), np.abs(y - 0.420) - 0.360), np.minimum(np.maximum(np.abs(p + 0.420) - 0.200, np.abs(y - 0.770) - 0.024), np.minimum(_reach(p, y, -0.300, 0.640, -0.080, 0.560) - 0.052, _reach(p, y, -0.540, 0.640, -0.660, 0.360) - 0.052)))
        q = np.minimum(q, np.minimum(_reach(p, y, -0.480, 0.060, -0.500, 0.020), _reach(p, y, -0.340, 0.060, -0.320, 0.020)) - 0.036)
        v = np.minimum(_oval(p + 0.410, y - 0.900, 0.130, 0.110), np.minimum(np.maximum(np.maximum(0 - 1.000 * p + 0.000 * y - 0.330, 0.164 * p - 0.986 * y + 0.883), 0.447 * p + 0.894 * y - 0.675), np.minimum(_reach(p, y, -0.500, 0.990, -0.500, 0.990) - 0.040, np.minimum(_reach(p, y, -0.330, 1.000, -0.330, 1.000) - 0.040, np.minimum(np.maximum(np.abs(p + 0.410) - 0.190, np.abs(y - 1.010) - 0.012), np.maximum(np.abs(p + 0.410) - 0.110, np.abs(y - 1.060) - 0.050))))))
        v = np.minimum(v, np.minimum(_oval(p + 0.880, y - 0.110, 0.080, 0.050), _reach(p, y, -0.660, 0.140, -0.920, 0.120) - 0.050))
        t = np.minimum(np.maximum(np.abs(p - 0.560) - 0.320, np.abs(y - 0.260) - 0.260), np.minimum(np.maximum(np.abs(p - 0.560) - 0.360, np.abs(y - 0.530) - 0.020), np.minimum(np.maximum(np.abs(p - 0.560) - 0.360, np.abs(y - 1.060) - 0.060), np.minimum(np.maximum(np.abs(np.abs(p - 0.560) - 0.310) - 0.022, np.abs(y - 0.780) - 0.260), np.minimum(_oval(p - 0.560, y - 0.800, 0.080, 0.092), np.maximum(np.abs(p - 0.560) - 0.120, np.abs(y - 0.620) - 0.090))))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, -0.370, 0.930, -0.370, 0.930), _reach(p, y, -0.450, 0.930, -0.450, 0.930)), 0.015) + 1.3 * _past(_reach(p, y, -0.210, 0.862, -0.210, 0.862), 0.016) + 1.1 * _past(np.minimum(_reach(p, y, -0.420, 0.660, -0.420, 0.660), np.minimum(_reach(p, y, -0.420, 0.300, -0.420, 0.300), _reach(p, y, -0.420, 0.180, -0.420, 0.180))), 0.016) + 1.3 * _past(np.minimum(np.minimum(_reach(p, y, -0.460, 0.500, -0.460, 0.500), _reach(p, y, -0.390, 0.500, -0.390, 0.500)), np.minimum(_reach(p, y, -0.470, 0.240, -0.470, 0.240), _reach(p, y, -0.370, 0.240, -0.370, 0.240))), 0.013) + 1 * _past(np.abs(p + 0.420), 0.006) * _past(np.abs(y - 0.400), 0.320) + 1 * _past(np.minimum(np.abs(p + 0.720), np.minimum(np.abs(p + 0.790), np.abs(p + 0.860))), 0.014) * _past(np.abs(y - 0.130), 0.040) + 1.3 * _past(np.minimum(_reach(p, y, 0.530, 0.820, 0.530, 0.820), _reach(p, y, 0.590, 0.820, 0.590, 0.820)), 0.012) + 1.2 * _past(np.abs(np.abs(y - 1.060) - 0.024), 0.008) * _past(np.abs(p - 0.560), 0.260) + 1.3 * _past(np.maximum(np.abs(p - 0.060) - 0.040, np.abs(y - 0.580) - 0.022), 0) + 1 * _past(np.minimum(np.abs(p - 0.420), np.minimum(np.abs(p - 0.560), np.abs(p - 0.700))), 0.007) * _past(np.abs(y - 0.260), 0.200)
        return d, lamp
    if kind == 275:                                             # people who are getting a piano upstairs
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.660) - 0.260, np.abs(y - 0.050) - 0.050), np.minimum(np.maximum(np.abs(p + 0.200) - 0.240, np.abs(y - 0.110) - 0.110), np.minimum(np.maximum(np.abs(p - 0.240) - 0.240, np.abs(y - 0.170) - 0.170), np.maximum(np.abs(p - 0.700) - 0.260, np.abs(y - 0.230) - 0.230))))
        v = np.maximum(np.abs(0.940 * (p + 0.020) + 0.340 * (y - 0.720)) - 0.360, np.abs(0.940 * (y - 0.720) - 0.340 * (p + 0.020)) - 0.200)
        v = np.minimum(v, np.minimum(np.maximum(np.abs(0.940 * (p + 0.020) + 0.340 * (y - 0.720)) - 0.400, np.abs(0.940 * (y - 0.720) - 0.340 * (p + 0.020) - 0.210) - 0.026), _reach(p, y, 0.160, 0.560, -0.220, 0.420) - 0.040))
        t = np.minimum(_oval(p + 0.560, y - 0.560, 0.066, 0.076), np.minimum(_reach(p, y, -0.600, 0.460, -0.640, 0.290) - 0.078, np.minimum(np.minimum(_reach(p, y, -0.620, 0.260, -0.500, 0.200), _reach(p, y, -0.500, 0.200, -0.560, 0.120)) - 0.038, np.minimum(_reach(p, y, -0.660, 0.260, -0.780, 0.120) - 0.038, _reach(p, y, -0.560, 0.450, -0.340, 0.480) - 0.030))))
        t = np.minimum(t, np.minimum(_oval(p - 0.640, y - 1.000, 0.066, 0.076), np.minimum(_reach(p, y, 0.660, 0.900, 0.680, 0.730) - 0.078, np.minimum(np.minimum(_reach(p, y, 0.660, 0.700, 0.600, 0.480), _reach(p, y, 0.720, 0.700, 0.780, 0.480)) - 0.038, _reach(p, y, 0.620, 0.880, 0.360, 0.860) - 0.030))))
        t = np.minimum(t, np.minimum(_oval(p - 0.060, y - 1.000, 0.070, 0.050), np.minimum(_reach(p, y, 0.130, 1.040, 0.130, 1.040) - 0.036, _reach(p, y, 0.000, 1.000, -0.100, 1.080) - 0.012)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.2 * _past(np.abs(0.940 * (y - 0.720) - 0.340 * (p + 0.020) + 0.040), 0.034) * _past(np.abs(0.940 * (p + 0.020) + 0.340 * (y - 0.720)), 0.330) * _past(0.250, np.abs(np.sin(26 * (0.940 * (p + 0.020) + 0.340 * (y - 0.720))))) + 1 * _past(np.abs(np.abs(0.940 * (y - 0.720) - 0.340 * (p + 0.020) - 0.090) - 0.050), 0.007) * _past(np.abs(0.940 * (p + 0.020) + 0.340 * (y - 0.720)), 0.280) + 1.3 * _past(np.minimum(_reach(p, y, -0.530, 0.570, -0.530, 0.570), _reach(p, y, 0.605, 1.010, 0.605, 1.010)), 0.011) + 1.4 * _past(_reach(p, y, 0.142, 1.050, 0.142, 1.050), 0.010) + 0.9 * _past(np.minimum(np.minimum(_reach(p, y, -0.900, 0.092, -0.440, 0.092), _reach(p, y, -0.430, 0.212, 0.000, 0.212)), np.minimum(_reach(p, y, 0.010, 0.332, 0.460, 0.332), _reach(p, y, 0.450, 0.452, 0.950, 0.452))), 0.007) + 1 * _past(np.minimum(_reach(p, y, -0.420, 0.660, -0.480, 0.720), np.minimum(_reach(p, y, -0.460, 0.560, -0.420, 0.640), _reach(p, y, -0.480, 0.640, -0.540, 0.680))), 0.007)
        return d, lamp
    if kind == 276:                                             # people with umbrellas, and what the wind thinks of umbrellas
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.420, y - 0.660, 0.074, 0.084), np.minimum(_reach(p, y, -0.480, 0.560, -0.600, 0.340) - 0.092, np.minimum(np.minimum(_reach(p, y, -0.600, 0.320, -0.460, 0.200), _reach(p, y, -0.460, 0.200, -0.540, 0.030)), np.minimum(_reach(p, y, -0.640, 0.320, -0.740, 0.180), _reach(p, y, -0.740, 0.180, -0.920, 0.120))) - 0.044))
        q = np.minimum(q, np.minimum(np.maximum(np.maximum(0.832 * p - 0.555 * y + 0.749, 0 - 0.419 * p - 0.908 * y - 0.021), 0 - 0.156 * p + 0.988 * y - 0.565), np.minimum(_reach(p, y, -0.460, 0.540, -0.240, 0.620) - 0.032, _reach(p, y, -0.480, 0.500, -0.240, 0.560) - 0.032)))
        v = np.minimum(_reach(p, y, -0.260, 0.480, -0.120, 0.900) - 0.012, np.minimum(np.minimum(_reach(p, y, -0.120, 0.900, -0.420, 1.060), _reach(p, y, -0.120, 0.900, 0.160, 1.000)), np.minimum(_reach(p, y, -0.120, 0.900, -0.200, 1.120), _reach(p, y, -0.120, 0.900, 0.020, 1.100))) - 0.014)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.420, 1.060, -0.200, 1.120), _reach(p, y, -0.200, 1.120, 0.020, 1.100)), _reach(p, y, 0.020, 1.100, 0.160, 1.000)) - 0.026)
        t = np.minimum(_oval(p - 0.620, y - 0.380, 0.066, 0.076), np.minimum(_reach(p, y, 0.600, 0.280, 0.700, 0.160) - 0.082, np.minimum(_reach(p, y, 0.740, 0.120, 0.940, 0.060) - 0.040, np.minimum(_reach(p, y, 0.620, 0.250, 0.480, 0.120) - 0.030, _reach(p, y, 0.700, 0.120, 0.640, 0.030) - 0.040))))
        t = np.minimum(t, np.minimum(_oval(p - 0.560, y - 0.820, 0.150, 0.026), _oval(p - 0.570, y - 0.860, 0.080, 0.062)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.3 * _past(_reach(p, y, -0.385, 0.670, -0.385, 0.670), 0.012) + 1.3 * _past(_reach(p, y, 0.585, 0.390, 0.585, 0.390), 0.011) + 0.9 * _past(np.minimum(np.minimum(_reach(p, y, 0.300, 0.940, 0.460, 0.920), _reach(p, y, 0.700, 0.840, 0.900, 0.810)), np.minimum(_reach(p, y, -0.080, 0.700, 0.260, 0.680), np.minimum(_reach(p, y, 0.060, 0.560, 0.420, 0.540), np.minimum(_reach(p, y, -0.200, 0.300, 0.240, 0.280), _reach(p, y, 0.200, 0.180, 0.420, 0.170))))), 0.007) + 1.1 * _past(_reach(p, y, 0.490, 0.840, 0.650, 0.845), 0.012) + 1 * _past(np.minimum(_reach(p, y, -0.280, 1.060, -0.140, 0.920), np.minimum(_reach(p, y, -0.080, 1.090, -0.115, 0.930), _reach(p, y, 0.080, 1.030, -0.090, 0.915))), 0.006) + 1.1 * _past(np.minimum(_oval(p - 0.200, y - 0.440, 0.030, 0.014), np.minimum(_oval(p - 0.060, y - 0.800, 0.030, 0.014), _oval(p + 0.180, y - 0.120, 0.030, 0.014))), 0) + 1 * _past(np.maximum(np.abs(p + 0.560) - 0.050, np.abs(y - 0.400) - 0.010), 0)
        return d, lamp
    if kind == 277:                                             # hens with a suitcase, who are not going to be asked why
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.180, y - 0.560, 0.270, 0.220), np.minimum(np.minimum(_reach(p, y, -0.360, 0.620, -0.520, 0.800) - 0.060, np.minimum(_reach(p, y, -0.380, 0.600, -0.600, 0.720) - 0.050, _reach(p, y, -0.380, 0.560, -0.600, 0.610) - 0.044)), np.minimum(_reach(p, y, 0.000, 0.660, 0.080, 0.880) - 0.090, _oval(p - 0.100, y - 0.940, 0.110, 0.100))))
        q = np.minimum(q, np.minimum(np.maximum(np.maximum(0 - 1.000 * p + 0.000 * y + 0.190, 0.263 * p - 0.965 * y + 0.818), 0.414 * p + 0.910 * y - 0.971), np.minimum(_reach(p, y, 0.040, 1.060, 0.040, 1.060) - 0.042, np.minimum(_reach(p, y, 0.110, 1.080, 0.110, 1.080) - 0.042, _oval(p - 0.170, y - 0.840, 0.034, 0.056)))))
        v = np.minimum(np.minimum(_reach(p, y, -0.220, 0.360, -0.320, 0.200), _reach(p, y, -0.320, 0.200, -0.300, 0.030)), np.minimum(_reach(p, y, -0.120, 0.360, 0.040, 0.240), _reach(p, y, 0.040, 0.240, 0.060, 0.060))) - 0.024
        v = np.minimum(v, np.minimum(_reach(p, y, -0.360, 0.024, -0.200, 0.024), _reach(p, y, 0.000, 0.060, 0.160, 0.080)) - 0.018)
        t = np.minimum(np.maximum(np.abs(p - 0.420) - 0.160, np.abs(y - 0.260) - 0.120), np.minimum(np.abs(_oval(p - 0.420, y - 0.400, 0.056, 0.050)) - 0.012, np.minimum(_reach(p, y, 0.040, 0.620, 0.260, 0.520) - 0.050, _reach(p, y, 0.260, 0.520, 0.410, 0.440) - 0.040)))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p - 0.860) - 0.020, np.abs(y - 0.460) - 0.460), np.minimum(_reach(p, y, 0.860, 0.940, 0.860, 0.940) - 0.110, np.maximum(np.abs(p + 0.820) - 0.100, np.abs(y - 0.040) - 0.040))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.130, 0.960, 0.130, 0.960), 0.016) + 1.1 * _past(np.abs(_oval(p + 0.200, y - 0.570, 0.140, 0.100)), 0.009) * _past(y, 0.590) + 1.2 * _past(np.minimum(np.abs(p - 0.320), np.abs(p - 0.520)), 0.010) * _past(np.abs(y - 0.260), 0.110) + 1.3 * _past(np.maximum(np.abs(p - 0.420) - 0.030, np.abs(y - 0.300) - 0.024), 0) + 1.3 * _past(np.abs(_reach(p, y, 0.860, 0.940, 0.860, 0.940) - 0.088), 0.008) + 1.3 * _past(np.maximum(np.abs(p - 0.860) - 0.016, np.abs(y - 0.960) - 0.036), 0) + 1.3 * _past(_reach(p, y, 0.860, 0.894, 0.860, 0.894), 0.012) + 1.1 * _past(np.minimum(np.maximum(np.abs(p + 0.560) - 0.060, np.abs(y - 0.012) - 0.012), np.minimum(np.maximum(np.abs(p + 0.060) - 0.060, np.abs(y - 0.012) - 0.012), np.maximum(np.abs(p - 0.440) - 0.060, np.abs(y - 0.012) - 0.012))), 0)
        return d, lamp
    if kind == 278:                                             # ostriches who think nobody can see them, and somebody who can
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.420, y - 0.600, 0.280, 0.170), np.minimum(np.minimum(_reach(p, y, -0.220, 0.560, -0.060, 0.360), _reach(p, y, -0.060, 0.360, 0.000, 0.040)) - 0.036, np.minimum(_reach(p, y, -0.640, 0.660, -0.840, 0.750) - 0.050, _reach(p, y, -0.640, 0.610, -0.860, 0.620) - 0.046)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.480, 0.460, -0.560, 0.260), _reach(p, y, -0.560, 0.260, -0.500, 0.030)), np.minimum(_reach(p, y, -0.360, 0.450, -0.420, 0.250), _reach(p, y, -0.420, 0.250, -0.340, 0.030))) - 0.028)
        q = np.minimum(q, _oval(p - 0.000, y - 0.020, 0.150, 0.040))
        v = np.minimum(_oval(p - 0.560, y - 0.660, 0.170, 0.170), np.minimum(_oval(p - 0.440, y - 0.610, 0.080, 0.064), np.minimum(_reach(p, y, 0.600, 0.480, 0.640, 0.160) - 0.150, np.minimum(_reach(p, y, 0.540, 0.420, 0.480, 0.040) - 0.044, _reach(p, y, 0.640, 0.300, 0.600, 0.040) - 0.044))))
        v = np.minimum(v, np.minimum(_reach(p, y, 0.780, 0.080, 0.920, 0.120) - 0.022, np.minimum(_reach(p, y, 0.920, 0.120, 0.940, 0.300) - 0.022, _reach(p, y, 0.940, 0.340, 0.940, 0.340) - 0.050)))
        t = np.minimum(_oval(p - 0.200, y - 0.040, 0.050, 0.030), _oval(p + 0.180, y - 0.030, 0.050, 0.026))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, 0.480, 0.690, 0.480, 0.690), _reach(p, y, 0.560, 0.700, 0.560, 0.700)), 0.015) + 1.3 * _past(_reach(p, y, 0.372, 0.630, 0.372, 0.630), 0.018) + 1.1 * _past(np.abs(_reach(p, y, 0.540, 0.655, 0.540, 0.655) - 0.120), 0.008) * _past(0.480, p) + 1.1 * _past(_reach(p, y, 0.390, 0.580, 0.470, 0.575), 0.007) + 1 * _past(np.abs(_oval(p + 0.440, y - 0.610, 0.170, 0.090)), 0.008) * _past(y, 0.640) + 1.2 * _past(np.minimum(_reach(p, y, -0.840, 0.750, -0.680, 0.690), _reach(p, y, -0.860, 0.622, -0.680, 0.620)), 0.008) + 1.2 * _past(np.minimum(_reach(p, y, 0.240, 0.980, 0.240, 0.980), np.minimum(_reach(p, y, 0.300, 0.900, 0.300, 0.900), _reach(p, y, 0.360, 0.830, 0.360, 0.830))), 0.018)
        return d, lamp
    if kind == 279:                                             # somebody in two halves, and quite comfortable
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.440) - 0.260, np.abs(y - 0.480) - 0.120), np.maximum(np.abs(p - 0.260) - 0.260, np.abs(y - 0.480) - 0.120))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.660, 0.360, -0.660, 0.040), _reach(p, y, -0.220, 0.360, -0.220, 0.040)), np.minimum(_reach(p, y, 0.040, 0.360, 0.040, 0.040), _reach(p, y, 0.480, 0.360, 0.480, 0.040))) - 0.018)
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.660, 0.030, -0.660, 0.030), _reach(p, y, -0.220, 0.030, -0.220, 0.030)), np.minimum(_reach(p, y, 0.040, 0.030, 0.040, 0.030), _reach(p, y, 0.480, 0.030, 0.480, 0.030))) - 0.034)
        v = np.minimum(_oval(p + 0.780, y - 0.520, 0.076, 0.084), np.minimum(_reach(p, y, -0.860, 0.560, -0.840, 0.400) - 0.040, np.minimum(np.minimum(_reach(p, y, 0.520, 0.520, 0.640, 0.520), _reach(p, y, 0.520, 0.440, 0.640, 0.440)) - 0.032, np.minimum(_reach(p, y, 0.650, 0.530, 0.660, 0.620), _reach(p, y, 0.650, 0.440, 0.700, 0.520)) - 0.032)))
        t = np.minimum(_oval(p + 0.080, y - 0.980, 0.072, 0.082), np.minimum(np.maximum(np.abs(p + 0.080) - 0.120, np.abs(y - 1.050) - 0.012), np.minimum(np.maximum(np.abs(p + 0.080) - 0.074, np.abs(y - 1.110) - 0.060), np.minimum(np.maximum(np.abs(p + 0.080) - 0.080 - 0.160 * (0.860 - y), np.abs(y - 0.440) - 0.440), _reach(p, y, -0.140, 0.820, -0.360, 0.900) - 0.034))))
        t = np.minimum(t, np.minimum(_reach(p, y, -0.020, 0.820, 0.180, 0.760) - 0.034, np.maximum(np.abs(0.900 * (p - 0.340) + 0.436 * (y - 0.900)) - 0.026 - 0.120 * np.abs(0.900 * (y - 0.900) - 0.436 * (p - 0.340)), np.abs(0.900 * (y - 0.900) - 0.436 * (p - 0.340)) - 0.260)))
        t = np.minimum(t, np.minimum(_reach(p, y, 0.880, 0.060, 0.880, 0.060) - 0.050, np.minimum(_oval(p - 0.850, y - 0.120, 0.040, 0.044), np.minimum(_reach(p, y, 0.840, 0.150, 0.830, 0.250), _reach(p, y, 0.865, 0.150, 0.880, 0.250)) - 0.014)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.3 * _past(np.minimum(_reach(p, y, -0.810, 0.540, -0.810, 0.540), _reach(p, y, -0.755, 0.540, -0.755, 0.540)), 0.011) + 1.1 * _past(np.abs(_reach(p, y, -0.780, 0.500, -0.780, 0.500) - 0.030), 0.006) * _past(y, 0.495) + 1.3 * _past(np.minimum(_reach(p, y, -0.105, 0.990, -0.105, 0.990), _reach(p, y, -0.055, 0.990, -0.055, 0.990)), 0.011) + 1.1 * _past(_reach(p, y, -0.110, 0.940, -0.050, 0.940), 0.010) + 1.2 * _past(np.minimum(_reach(p, y, -0.440, 0.480, -0.440, 0.480), _reach(p, y, 0.260, 0.480, 0.260, 0.480)), 0.050) * _past(0.026, np.minimum(_reach(p, y, -0.440, 0.480, -0.440, 0.480), _reach(p, y, 0.260, 0.480, 0.260, 0.480))) + 1 * _past(np.abs(np.abs(y - 0.480) - 0.096), 0.007) * _past(np.abs(np.abs(p + 0.090) - 0.350), 0.230) + 1.2 * _past(np.maximum(np.abs(p + 0.080) - 0.120, np.abs(y - 1.066) - 0.008), 0) + 1.1 * _past(np.minimum(_reach(p, y, -0.420, 0.960, -0.420, 0.960), np.minimum(_reach(p, y, -0.480, 1.040, -0.480, 1.040), np.minimum(_reach(p, y, -0.380, 1.060, -0.380, 1.060), _reach(p, y, -0.560, 0.940, -0.560, 0.940)))), 0.015) + 1.3 * _past(_reach(p, y, 0.838, 0.130, 0.838, 0.130), 0.008)
        return d, lamp
    if kind == 280:                                             # somebody pushing the car, and the dog who is driving it
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p - 0.240) - 0.560, np.abs(y - 0.270) - 0.130), np.minimum(np.maximum(np.abs(p - 0.160) - 0.240 - 0.340 * (0.620 - y), np.maximum(np.abs(y - 0.500) - 0.120, 0.100 - np.abs(y - 0.510))), np.minimum(np.minimum(_reach(p, y, -0.140, 0.400, -0.070, 0.610), _reach(p, y, 0.460, 0.400, 0.390, 0.610)) - 0.016, np.minimum(_reach(p, y, -0.060, 0.130, -0.060, 0.130) - 0.120, _reach(p, y, 0.560, 0.130, 0.560, 0.130) - 0.120))))
        q = np.minimum(q, np.minimum(np.maximum(np.abs(p - 0.160) - 0.250, np.abs(y - 0.630) - 0.022), np.minimum(np.maximum(np.abs(p - 0.820) - 0.030, np.abs(y - 0.190) - 0.030), np.maximum(np.abs(p + 0.340) - 0.030, np.abs(y - 0.190) - 0.030))))
        v = np.minimum(_oval(p - 0.260, y - 0.520, 0.076, 0.070), np.minimum(_reach(p, y, 0.300, 0.510, 0.370, 0.490) - 0.032, np.minimum(_oval(p - 0.200, y - 0.500, 0.026, 0.060), _reach(p, y, 0.230, 0.470, 0.200, 0.400) - 0.060)))
        t = np.minimum(_oval(p + 0.580, y - 0.580, 0.066, 0.076), np.minimum(_reach(p, y, -0.640, 0.490, -0.760, 0.340) - 0.080, np.minimum(np.minimum(_reach(p, y, -0.760, 0.310, -0.640, 0.200), _reach(p, y, -0.640, 0.200, -0.760, 0.040)) - 0.040, np.minimum(_reach(p, y, -0.780, 0.310, -0.940, 0.040) - 0.040, _reach(p, y, -0.620, 0.500, -0.360, 0.380) - 0.032))))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p + 0.580) - 0.080, np.abs(y - 0.640) - 0.012), _oval(p + 0.590, y - 0.660, 0.060, 0.036)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.3 * _past(np.minimum(_reach(p, y, -0.060, 0.130, -0.060, 0.130), _reach(p, y, 0.560, 0.130, 0.560, 0.130)), 0.050) + 1.4 * _past(_reach(p, y, 0.770, 0.310, 0.770, 0.310), 0.034) + 1.4 * _past(_reach(p, y, 0.275, 0.540, 0.275, 0.540), 0.012) + 1.3 * _past(_reach(p, y, 0.405, 0.498, 0.405, 0.498), 0.014) + 1.1 * _past(np.abs(_reach(p, y, 0.400, 0.420, 0.400, 0.420) - 0.044), 0.008) + 1 * _past(np.abs(y - 0.310), 0.006) * _past(np.abs(p - 0.200), 0.460) + 1.2 * _past(np.maximum(np.abs(p - 0.160) - 0.034, np.abs(y - 0.340) - 0.008), 0) + 1.3 * _past(_reach(p, y, -0.550, 0.590, -0.550, 0.590), 0.011) + 1.1 * _past(np.minimum(_oval(p + 0.460, y - 0.700, 0.014, 0.024), np.minimum(_oval(p + 0.440, y - 0.620, 0.014, 0.024), _oval(p + 0.700, y - 0.700, 0.014, 0.024))), 0) + 1 * _past(np.minimum(np.abs(_reach(p, y, 0.640, 0.480, 0.640, 0.480) - 0.040), np.minimum(np.abs(_reach(p, y, 0.720, 0.580, 0.720, 0.580) - 0.054), np.abs(_reach(p, y, 0.820, 0.710, 0.820, 0.710) - 0.070))), 0.007)
        return d, lamp
    if kind == 281:                                             # cats at the fishmonger's, who were here first
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p - 0.420) - 0.480, np.abs(y - 0.180) - 0.180), np.minimum(np.maximum(np.abs(p - 0.420) - 0.520, np.abs(y - 0.380) - 0.024), np.minimum(np.maximum(np.abs(p - 0.420) - 0.540, np.abs(y - 1.060) - 0.060), np.maximum(np.abs(np.abs(p - 0.420) - 0.480) - 0.018, np.abs(y - 0.720) - 0.340))))
        v = np.minimum(_oval(p - 0.520, y - 0.780, 0.076, 0.086), np.minimum(_reach(p, y, 0.520, 0.660, 0.520, 0.440) - 0.110, np.minimum(np.maximum(np.abs(p - 0.520) - 0.110, np.abs(y - 0.860) - 0.012), np.minimum(np.maximum(np.abs(p - 0.520) - 0.070, np.abs(y - 0.890) - 0.034), np.minimum(_reach(p, y, 0.440, 0.640, 0.240, 0.740) - 0.034, np.minimum(_oval(p - 0.200, y - 0.660, 0.044, 0.110), np.maximum(np.maximum(0 - 0.800 * p + 0.600 * y - 0.176, 0.000 * p - 1.000 * y + 0.480), 0.800 * p + 0.600 * y - 0.496)))))))
        t = np.minimum(_oval(p + 0.260, y - 0.200, 0.100, 0.180), np.minimum(_oval(p + 0.230, y - 0.430, 0.086, 0.076), np.minimum(np.maximum(np.maximum(0.555 * p - 0.832 * y + 0.555, 0.707 * p + 0.707 * y - 0.177), 0 - 1.000 * p + 0.000 * y - 0.310), np.maximum(np.maximum(0 - 0.447 * p - 0.894 * y + 0.353, 0.994 * p + 0.110 * y + 0.097), 0 - 0.768 * p + 0.640 * y - 0.481))))
        t = np.minimum(t, np.minimum(_oval(p + 0.560, y - 0.240, 0.120, 0.230), np.minimum(_oval(p + 0.530, y - 0.540, 0.100, 0.088), np.minimum(np.maximum(np.maximum(0.496 * p - 0.868 * y + 0.811, 0.707 * p + 0.707 * y - 0.049), 0 - 1.000 * p + 0.000 * y - 0.620), np.maximum(np.maximum(0 - 0.394 * p - 0.919 * y + 0.369, 0.995 * p + 0.100 * y + 0.379), 0 - 0.759 * p + 0.651 * y - 0.791)))))
        t = np.minimum(t, np.minimum(_oval(p + 0.840, y - 0.170, 0.090, 0.160), np.minimum(_oval(p + 0.820, y - 0.370, 0.076, 0.066), np.minimum(np.maximum(np.maximum(0.479 * p - 0.878 * y + 0.777, 0.673 * p + 0.740 * y + 0.244), 0 - 1.000 * p + 0.000 * y - 0.890), np.maximum(np.maximum(0 - 0.342 * p - 0.940 * y + 0.129, 0.997 * p + 0.071 * y + 0.719), 0 - 0.707 * p + 0.707 * y - 0.873)))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(np.minimum(_reach(p, y, -0.200, 0.440, -0.200, 0.440), _reach(p, y, -0.260, 0.440, -0.260, 0.440)), np.minimum(np.minimum(_reach(p, y, -0.490, 0.550, -0.490, 0.550), _reach(p, y, -0.565, 0.550, -0.565, 0.550)), np.minimum(_reach(p, y, -0.795, 0.378, -0.795, 0.378), _reach(p, y, -0.845, 0.378, -0.845, 0.378)))), 0.013) + 1 * _past(np.minimum(np.minimum(_reach(p, y, -0.200, 0.405, -0.110, 0.415), _reach(p, y, -0.200, 0.395, -0.110, 0.385)), np.minimum(_reach(p, y, -0.490, 0.510, -0.390, 0.525), _reach(p, y, -0.490, 0.498, -0.390, 0.488))), 0.005) + 1.2 * _past(np.minimum(_oval(p - 0.100, y - 0.430, 0.080, 0.022), np.minimum(_oval(p - 0.360, y - 0.430, 0.080, 0.022), np.minimum(_oval(p - 0.620, y - 0.430, 0.080, 0.022), _oval(p - 0.820, y - 0.430, 0.060, 0.020)))), 0) + 1.3 * _past(_reach(p, y, 0.200, 0.720, 0.200, 0.720), 0.012) + 1.3 * _past(np.minimum(_reach(p, y, 0.492, 0.796, 0.492, 0.796), _reach(p, y, 0.546, 0.796, 0.546, 0.796)), 0.011) + 1.1 * _past(np.abs(np.sin(20 * p)), 0.200) * _past(np.maximum(np.abs(p - 0.420) - 0.500, np.abs(y - 1.050) - 0.046), 0) + 1.1 * _past(np.minimum(np.maximum(np.abs(p + 0.550) - 0.050, np.abs(y - 0.420) - 0.012), 9), 0) + 1 * _past(np.minimum(np.abs(p - 0.140), np.minimum(np.abs(p - 0.420), np.abs(p - 0.700))), 0.007) * _past(np.abs(y - 0.180), 0.140)
        return d, lamp
    if kind == 282:                                             # a pram that has gone on ahead, and somebody who had only stopped for a minute
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(_oval(p - 0.440, y - 0.460, 0.240, 0.190), y - 0.480), np.minimum(np.maximum(np.maximum(_oval(p - 0.360, y - 0.480, 0.180, 0.240), 0.470 - y), p - 0.380), np.minimum(_reach(p, y, 0.660, 0.470, 0.840, 0.620) - 0.020, np.minimum(_reach(p, y, 0.300, 0.300, 0.560, 0.180), _reach(p, y, 0.580, 0.300, 0.320, 0.180)) - 0.014)))
        q = np.minimum(q, np.minimum(np.abs(_reach(p, y, 0.290, 0.130, 0.290, 0.130) - 0.100) - 0.016, np.abs(_reach(p, y, 0.590, 0.130, 0.590, 0.130) - 0.100) - 0.016))
        v = np.minimum(_oval(p - 0.480, y - 0.540, 0.066, 0.070), np.minimum(_reach(p, y, 0.540, 0.500, 0.620, 0.660) - 0.026, _reach(p, y, 0.440, 0.500, 0.400, 0.480) - 0.026))
        t = np.minimum(_oval(p + 0.420, y - 0.880, 0.070, 0.080), np.minimum(np.maximum(np.abs(p + 0.420) - 0.080, np.abs(y - 0.960) - 0.034), np.minimum(_reach(p, y, -0.480, 0.760, -0.560, 0.520) - 0.090, np.minimum(np.maximum(np.maximum(0.970 * p - 0.243 * y + 0.558, 0 - 0.336 * p - 0.942 * y + 0.114), 0 - 0.381 * p + 0.925 * y - 0.667), np.minimum(_reach(p, y, -0.460, 0.750, -0.200, 0.800) - 0.030, _reach(p, y, -0.520, 0.740, -0.320, 0.640) - 0.030)))))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, -0.540, 0.380, -0.360, 0.260), _reach(p, y, -0.360, 0.260, -0.400, 0.050)), np.minimum(_reach(p, y, -0.640, 0.380, -0.760, 0.220), _reach(p, y, -0.760, 0.220, -0.940, 0.240))) - 0.034)
        t = np.minimum(t, np.maximum(np.maximum(0.555 * p - 0.832 * y + 1.010, 0.316 * p - 0.949 * y + 0.993), 0 - 0.385 * p + 0.923 * y - 1.018))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, 0.465, 0.550, 0.465, 0.550), _reach(p, y, 0.510, 0.550, 0.510, 0.550)), 0.011) + 1.1 * _past(np.abs(_reach(p, y, 0.488, 0.520, 0.488, 0.520) - 0.022), 0.006) * _past(y, 0.518) + 1.1 * _past(np.minimum(np.abs(p - 0.300), np.minimum(np.abs(p - 0.250), np.abs(p - 0.200))), 0.006) * _past(np.maximum(_oval(p - 0.360, y - 0.480, 0.170, 0.226), 0.490 - y), 0) + 1 * _past(np.abs(y - 0.440), 0.007) * _past(np.abs(p - 0.440), 0.210) + 1.2 * _past(np.minimum(_reach(p, y, 0.290, 0.130, 0.290, 0.130), _reach(p, y, 0.590, 0.130, 0.590, 0.130)), 0.026) + 1.3 * _past(_reach(p, y, -0.385, 0.890, -0.385, 0.890), 0.012) + 1.1 * _past(_oval(p + 0.372, y - 0.850, 0.012, 0.018), 0) + 1.2 * _past(np.maximum(np.abs(p + 0.420) - 0.018, np.abs(y - 0.962) - 0.018), 0) + 0.9 * _past(np.minimum(_reach(p, y, 0.060, 0.300, 0.180, 0.300), np.minimum(_reach(p, y, 0.000, 0.200, 0.140, 0.200), _reach(p, y, 0.040, 0.420, 0.160, 0.420))), 0.007) + 1.1 * _past(_reach(p, y, 0.700, 0.760, 0.700, 0.760), 0.030) * _past(0.014, _reach(p, y, 0.700, 0.760, 0.700, 0.760))
        return d, lamp
    if kind == 283:                                             # a crocodile in bed, and a nurse who is being careful about the thermometer
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.120) - 0.620, np.abs(y - 0.260) - 0.090), np.minimum(np.maximum(np.abs(p + 0.760) - 0.030, np.abs(y - 0.460) - 0.460), np.minimum(np.maximum(np.abs(p - 0.520) - 0.030, np.abs(y - 0.300) - 0.300), np.minimum(_oval(p + 0.560, y - 0.420, 0.170, 0.080), _reach(p, y, -0.320, 0.420, 0.440, 0.390) - 0.110))))
        v = np.minimum(_reach(p, y, -0.480, 0.560, -0.340, 0.600) - 0.100, np.minimum(_reach(p, y, -0.340, 0.650, 0.080, 0.820) - 0.044, np.minimum(_reach(p, y, -0.320, 0.560, 0.120, 0.580) - 0.044, np.minimum(_reach(p, y, -0.420, 0.690, -0.420, 0.690) - 0.052, np.minimum(_reach(p, y, 0.090, 0.840, 0.090, 0.840) - 0.040, np.minimum(_reach(p, y, -0.300, 0.500, -0.140, 0.500) - 0.034, _reach(p, y, 0.500, 0.440, 0.660, 0.340) - 0.040))))))
        v = np.minimum(v, np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.500, 0.768 * p + 0.640 * y - 0.443), 0 - 0.768 * p + 0.640 * y - 0.274), np.maximum(np.maximum(0 - 0.100 * p - 0.995 * y + 0.511, 0.814 * p + 0.581 * y - 0.556), 0 - 0.768 * p + 0.640 * y - 0.129)))
        t = np.minimum(_oval(p - 0.800, y - 0.860, 0.070, 0.080), np.minimum(np.maximum(np.abs(p - 0.800) - 0.076, np.abs(y - 0.945) - 0.034), np.minimum(np.maximum(np.abs(p - 0.800) - 0.070 - 0.190 * (0.760 - y), np.abs(y - 0.480) - 0.290), np.minimum(np.minimum(_reach(p, y, 0.770, 0.200, 0.770, 0.030), _reach(p, y, 0.840, 0.200, 0.840, 0.030)) - 0.030, np.minimum(_reach(p, y, 0.740, 0.720, 0.480, 0.760) - 0.030, _reach(p, y, 0.480, 0.760, 0.080, 0.700) - 0.012)))))
        t = np.minimum(t, np.maximum(np.abs(p + 0.920) - 0.060, np.abs(y - 0.200) - 0.200))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.410, 0.700, -0.410, 0.700), 0.018) + 1.3 * _past(_reach(p, y, 0.100, 0.850, 0.100, 0.850), 0.012) + 1.2 * _past(np.minimum(np.minimum(np.maximum(np.maximum(0 - 0.371 * p + 0.928 * y - 0.696, 0.949 * p - 0.316 * y + 0.360), 0 - 0.800 * p - 0.600 * y + 0.242), np.maximum(np.maximum(0 - 0.371 * p + 0.928 * y - 0.695, 0.949 * p - 0.316 * y + 0.245), 0 - 0.800 * p - 0.600 * y + 0.387)), np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.600, 0.894 * p + 0.447 * y - 0.116), 0 - 0.894 * p + 0.447 * y - 0.465), np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.605, 0.894 * p + 0.447 * y - 0.262), 0 - 0.894 * p + 0.447 * y - 0.324))), 0) + 1.4 * _past(_reach(p, y, 0.110, 0.704, 0.300, 0.732), 0.009) + 1.3 * _past(_reach(p, y, 0.765, 0.870, 0.765, 0.870), 0.012) + 1.3 * _past(np.maximum(np.abs(p - 0.800) - 0.034, np.abs(y - 0.945) - 0.009), 0) + 1.3 * _past(np.maximum(np.abs(p - 0.800) - 0.009, np.abs(y - 0.945) - 0.028), 0) + 1 * _past(np.minimum(np.abs(p + 0.200), np.minimum(np.abs(p + 0.040), np.minimum(np.abs(p - 0.120), np.abs(p - 0.280)))), 0.007) * _past(np.abs(y - 0.400), 0.090) + 1.1 * _past(np.abs(y - 0.260), 0.008) * _past(np.abs(p + 0.120), 0.580) + 1.2 * _past(np.maximum(np.abs(p + 0.920) - 0.022, np.abs(y - 0.440) - 0.034), 0)
        return d, lamp
    if kind == 284:                                             # a bear most of the way through somebody's house
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p, y - 0.040, 0.440, 0.700), np.maximum(np.abs(p - 0.120) - 0.052, np.abs(y - 0.780) - 0.090))
        v = np.minimum(_oval(p + 0.560, y - 0.400, 0.140, 0.130), np.minimum(_reach(p, y, -0.640, 0.530, -0.640, 0.530) - 0.044, np.minimum(_reach(p, y, -0.480, 0.540, -0.480, 0.540) - 0.044, _reach(p, y, -0.640, 0.370, -0.720, 0.360) - 0.056)))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.440, 0.300, -0.560, 0.180), _reach(p, y, -0.560, 0.180, -0.700, 0.200)) - 0.046)
        v = np.minimum(v, np.minimum(_oval(p - 0.500, y - 0.350, 0.190, 0.180), np.minimum(_reach(p, y, 0.680, 0.440, 0.680, 0.440) - 0.036, np.minimum(_reach(p, y, 0.560, 0.280, 0.760, 0.200) - 0.070, np.minimum(_reach(p, y, 0.560, 0.420, 0.740, 0.540) - 0.066, np.minimum(_oval(p - 0.800, y - 0.200, 0.044, 0.080), _oval(p - 0.780, y - 0.570, 0.050, 0.078)))))))
        t = np.minimum(np.maximum(np.abs(p + 0.860) - 0.080, np.abs(y - 0.120) - 0.120), np.maximum(np.abs(p + 0.860) - 0.060, np.abs(y - 0.256) - 0.022))
        t = np.minimum(t, np.minimum(_oval(p + 0.280, y - 0.900, 0.066, 0.076), np.minimum(_reach(p, y, -0.280, 0.800, -0.260, 0.640) - 0.072, np.minimum(_reach(p, y, -0.320, 0.820, -0.460, 0.700) - 0.028, _reach(p, y, -0.240, 0.820, -0.120, 0.940) - 0.028))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, -0.620, 0.440, -0.620, 0.440), _reach(p, y, -0.540, 0.450, -0.540, 0.450)), 0.014) + 1.3 * _past(_reach(p, y, -0.770, 0.375, -0.770, 0.375), 0.018) + 1.1 * _past(_reach(p, y, -0.700, 0.318, -0.640, 0.300), 0.007) + 1.2 * _past(np.abs(_oval(p + 0.410, y - 0.360, 0.080, 0.210)), 0.010) * _past(-0.440, p) + 1.2 * _past(np.abs(_oval(p - 0.360, y - 0.350, 0.080, 0.230)), 0.010) * _past(p, 0.390) + 1.3 * _past(np.maximum(np.abs(p) - 0.080, np.abs(y - 0.420) - 0.080), 0) * _past(0.010, np.minimum(np.abs(p), np.abs(y - 0.420))) + 1.2 * _past(np.maximum(np.abs(p + 0.860) - 0.056, np.abs(y - 0.120) - 0.040), 0) + 1 * _past(np.minimum(_reach(p, y, 0.120, 0.940, 0.120, 0.940), np.minimum(_reach(p, y, 0.160, 1.010, 0.160, 1.010), _reach(p, y, 0.130, 1.080, 0.130, 1.080))), 0.018) + 1.1 * _past(np.minimum(_reach(p, y, -0.300, 0.910, -0.300, 0.910), _reach(p, y, -0.255, 0.910, -0.255, 0.910)), 0.010) + 1 * _past(np.maximum(np.abs(p) - 0.300, np.abs(y - 0.080) - 0.006), 0)
        return d, lamp
    if kind == 285:                                             # a general in bronze, and those who have come to sit on him
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.160) - 0.320, np.abs(y - 0.040) - 0.040), np.minimum(np.maximum(np.abs(p + 0.160) - 0.220, np.abs(y - 0.240) - 0.200), np.maximum(np.abs(p + 0.160) - 0.260, np.abs(y - 0.440) - 0.024)))
        v = np.minimum(np.minimum(_reach(p, y, -0.240, 0.480, -0.220, 0.680), _reach(p, y, -0.080, 0.480, -0.120, 0.680)) - 0.046, np.minimum(np.maximum(np.abs(p + 0.160) - 0.100 - 0.120 * (0.860 - y), np.abs(y - 0.730) - 0.130), np.minimum(_oval(p + 0.160, y - 0.930, 0.070, 0.080), np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.970, 0.600 * p + 0.800 * y - 0.800), 0 - 0.600 * p + 0.800 * y - 0.992), np.minimum(_reach(p, y, -0.060, 0.820, 0.200, 0.900) - 0.034, np.minimum(_reach(p, y, 0.200, 0.900, 0.500, 1.040) - 0.012, _reach(p, y, -0.260, 0.820, -0.340, 0.660) - 0.034))))))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.060, 0.850, -0.060, 0.850) - 0.044, _reach(p, y, -0.260, 0.850, -0.260, 0.850) - 0.044))
        t = np.minimum(_oval(p + 0.180, y - 1.140, 0.070, 0.036), np.minimum(_reach(p, y, -0.120, 1.180, -0.120, 1.180) - 0.026, _reach(p, y, -0.240, 1.140, -0.300, 1.120) - 0.014))
        t = np.minimum(t, np.minimum(np.minimum(_oval(p - 0.120, y - 0.930, 0.062, 0.034), _reach(p, y, 0.070, 0.968, 0.070, 0.968) - 0.025), np.minimum(_oval(p + 0.420, y - 0.110, 0.064, 0.036), _reach(p, y, -0.468, 0.150, -0.468, 0.150) - 0.025)))
        t = np.minimum(t, np.minimum(_oval(p - 0.660, y - 0.520, 0.066, 0.076), np.minimum(_reach(p, y, 0.680, 0.420, 0.680, 0.260) - 0.084, np.minimum(np.minimum(_reach(p, y, 0.660, 0.220, 0.500, 0.210), _reach(p, y, 0.500, 0.210, 0.500, 0.040)) - 0.040, np.minimum(_reach(p, y, 0.640, 0.420, 0.480, 0.360) - 0.028, np.minimum(np.maximum(np.abs(p - 0.700) - 0.200, np.abs(y - 0.170) - 0.018), np.minimum(np.maximum(np.abs(p - 0.880) - 0.018, np.abs(y - 0.250) - 0.250), np.maximum(np.abs(p - 0.560) - 0.014, np.abs(y - 0.080) - 0.080))))))))
        t = np.minimum(t, np.minimum(np.minimum(_oval(p - 0.300, y - 0.050, 0.060, 0.034), _reach(p, y, 0.352, 0.090, 0.352, 0.090) - 0.024), np.minimum(_oval(p - 0.440, y - 0.400, 0.056, 0.032), _reach(p, y, 0.396, 0.436, 0.396, 0.436) - 0.022)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.2 * _past(np.maximum(np.abs(p + 0.160) - 0.150, np.abs(y - 0.250) - 0.110), 0) * _past(0.350, np.abs(np.sin(44 * y))) + 1.2 * _past(np.minimum(_reach(p, y, -0.160, 0.800, -0.160, 0.800), np.minimum(_reach(p, y, -0.160, 0.730, -0.160, 0.730), _reach(p, y, -0.160, 0.660, -0.160, 0.660))), 0.013) + 1.2 * _past(np.minimum(_reach(p, y, -0.120, 0.860, -0.120, 0.860), _reach(p, y, -0.080, 0.780, -0.080, 0.780)), 0.014) + 1.1 * _past(np.minimum(_reach(p, y, -0.340, 0.982, -0.160, 1.000), _reach(p, y, -0.160, 1.000, 0.020, 0.982)), 0.008) + 1.3 * _past(np.minimum(_reach(p, y, -0.110, 1.186, -0.110, 1.186), np.minimum(_reach(p, y, 0.062, 0.974, 0.062, 0.974), np.minimum(_reach(p, y, -0.476, 0.156, -0.476, 0.156), np.minimum(_reach(p, y, 0.360, 0.096, 0.360, 0.096), _reach(p, y, 0.390, 0.442, 0.390, 0.442))))), 0.009) + 1.2 * _past(_reach(p, y, 0.632, 0.530, 0.632, 0.530), 0.011) + 1.2 * _past(np.minimum(_reach(p, y, 0.420, 0.110, 0.420, 0.110), np.minimum(_reach(p, y, 0.240, 0.020, 0.240, 0.020), np.minimum(_reach(p, y, 0.470, 0.240, 0.470, 0.240), _reach(p, y, 0.400, 0.030, 0.400, 0.030)))), 0.009) + 1.1 * _past(_reach(p, y, 0.220, 0.920, 0.480, 1.040), 0.005)
        return d, lamp
    if kind == 286:                                             # an elephant behind a tree, and somebody who is counting
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.200, y - 0.500, 0.380, 0.260), np.minimum(_oval(p + 0.580, y - 0.600, 0.200, 0.190), _oval(p + 0.440, y - 0.590, 0.150, 0.200)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.720, 0.560, -0.800, 0.340), _reach(p, y, -0.800, 0.340, -0.760, 0.140)) - 0.048, np.minimum(_reach(p, y, -0.760, 0.140, -0.840, 0.120) - 0.036, _reach(p, y, 0.160, 0.560, 0.250, 0.360) - 0.014)))
        q = np.minimum(q, np.minimum(np.minimum(np.maximum(np.abs(p + 0.440) - 0.066, np.abs(y - 0.180) - 0.180), np.maximum(np.abs(p + 0.300) - 0.060, np.abs(y - 0.180) - 0.180)), np.minimum(np.maximum(np.abs(p + 0.080) - 0.060, np.abs(y - 0.180) - 0.180), np.maximum(np.abs(p - 0.060) - 0.066, np.abs(y - 0.180) - 0.180))))
        v = np.minimum(np.maximum(np.abs(p + 0.190) - 0.036, np.abs(y - 0.500) - 0.500), np.minimum(_oval(p + 0.190, y - 1.000, 0.260, 0.110), np.minimum(_oval(p + 0.060, y - 0.930, 0.140, 0.080), _oval(p + 0.330, y - 0.930, 0.140, 0.080))))
        t = np.minimum(np.maximum(np.abs(p - 0.820) - 0.030, np.abs(y - 0.420) - 0.420), np.minimum(_oval(p - 0.840, y - 0.900, 0.160, 0.140), np.minimum(_oval(p - 0.660, y - 0.560, 0.066, 0.076), np.minimum(_reach(p, y, 0.640, 0.460, 0.600, 0.300) - 0.076, np.minimum(np.minimum(_reach(p, y, 0.580, 0.260, 0.560, 0.030), _reach(p, y, 0.620, 0.260, 0.660, 0.030)) - 0.036, np.minimum(_reach(p, y, 0.640, 0.460, 0.740, 0.520), _reach(p, y, 0.740, 0.520, 0.700, 0.580)) - 0.026)))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.2 * _past(np.abs(np.abs(p + 0.190) - 0.040), 0.007) * _past(np.abs(y - 0.460), 0.380) + 1.2 * _past(np.minimum(_reach(p, y, -0.680, 0.660, -0.620, 0.650), _reach(p, y, -0.620, 0.650, -0.600, 0.670)), 0.009) + 1.1 * _past(np.abs(_oval(p + 0.440, y - 0.590, 0.120, 0.165)), 0.010) * _past(-0.520, p) + 1 * _past(np.minimum(np.minimum(_reach(p, y, -0.480, 0.018, -0.480, 0.018), _reach(p, y, -0.440, 0.018, -0.440, 0.018)), np.minimum(_reach(p, y, -0.400, 0.018, -0.400, 0.018), np.minimum(_reach(p, y, 0.030, 0.018, 0.030, 0.018), _reach(p, y, 0.070, 0.018, 0.070, 0.018)))), 0.012) + 1.2 * _past(np.minimum(_reach(p, y, 0.460, 0.760, 0.460, 0.760), np.minimum(_reach(p, y, 0.420, 0.840, 0.420, 0.840), _reach(p, y, 0.380, 0.930, 0.380, 0.930))), 0.016) + 1 * _past(_reach(p, y, 0.600, 0.392, 0.700, 0.392), 0.008) + 1 * _past(np.minimum(_reach(p, y, -0.300, 0.990, -0.300, 0.990), np.minimum(_reach(p, y, -0.140, 1.030, -0.140, 1.030), np.minimum(_reach(p, y, -0.060, 0.930, -0.060, 0.930), _reach(p, y, 0.860, 0.930, 0.860, 0.930)))), 0.017)
        return d, lamp
    if kind == 287:                                             # somebody with soup, and the waiter, and what is in the soup
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.120) - 0.340, np.abs(y - 0.400) - 0.020), np.minimum(np.maximum(np.abs(p + 0.120) - 0.300, np.abs(y - 0.320) - 0.080), np.minimum(np.maximum(np.abs(p + 0.120) - 0.024, np.abs(y - 0.160) - 0.160), np.maximum(np.abs(p + 0.120) - 0.140, np.abs(y - 0.014) - 0.014))))
        q = np.minimum(q, np.minimum(np.maximum(_oval(p + 0.120, y - 0.520, 0.170, 0.100), y - 0.520), np.maximum(np.abs(p - 0.140) - 0.012, np.abs(y - 0.500) - 0.080)))
        v = np.minimum(_oval(p + 0.640, y - 0.760, 0.072, 0.082), np.minimum(_reach(p, y, -0.680, 0.640, -0.700, 0.400) - 0.092, np.minimum(np.minimum(_reach(p, y, -0.680, 0.340, -0.500, 0.330), _reach(p, y, -0.500, 0.330, -0.500, 0.040)) - 0.046, np.minimum(np.minimum(_reach(p, y, -0.660, 0.640, -0.480, 0.520), _reach(p, y, -0.480, 0.520, -0.320, 0.560)) - 0.030, np.minimum(np.maximum(np.abs(p + 0.820) - 0.018, np.abs(y - 0.380) - 0.380), np.maximum(np.abs(p + 0.720) - 0.110, np.abs(y - 0.290) - 0.018))))))
        t = np.minimum(_oval(p - 0.600, y - 0.960, 0.068, 0.080), np.minimum(np.maximum(np.abs(p - 0.620) - 0.080 - 0.060 * (0.860 - y), np.abs(y - 0.660) - 0.210), np.minimum(np.minimum(_reach(p, y, 0.590, 0.460, 0.590, 0.030), _reach(p, y, 0.670, 0.460, 0.680, 0.030)) - 0.036, np.minimum(np.minimum(_reach(p, y, 0.560, 0.800, 0.440, 0.660), _reach(p, y, 0.440, 0.660, 0.360, 0.760)) - 0.028, np.maximum(np.abs(p - 0.420) - 0.060, np.abs(y - 0.580) - 0.090)))))
        t = np.minimum(t, np.minimum(_oval(p + 0.120, y - 0.600, 0.040, 0.066), np.minimum(_reach(p, y, -0.120, 0.690, -0.120, 0.690) - 0.034, np.minimum(_reach(p, y, -0.140, 0.620, -0.240, 0.720), _reach(p, y, -0.100, 0.620, 0.000, 0.720)) - 0.024)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, -0.136, 0.700, -0.136, 0.700), _reach(p, y, -0.104, 0.700, -0.104, 0.700)), 0.011) + 1.2 * _past(np.maximum(np.abs(p + 0.120) - 0.140, np.abs(y - 0.516) - 0.007), 0) + 1.4 * _past(_oval(p - 0.140, y - 0.610, 0.014, 0.030), 0) + 1.3 * _past(_reach(p, y, -0.604, 0.775, -0.604, 0.775), 0.011) + 1.3 * _past(_reach(p, y, 0.560, 0.975, 0.560, 0.975), 0.011) + 1.1 * _past(np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.660, 0.978 * p - 0.210 * y + 0.686), 0 - 0.942 * p - 0.336 * y - 0.381), 0) + 1.1 * _past(np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.850, 0.982 * p - 0.187 * y - 0.470), 0 - 0.990 * p - 0.141 * y + 0.684), 0) + 1.2 * _past(np.abs(p + 0.120), 0.290) * _past(np.abs(y - 0.250 - 0.020 * np.sin(30 * p)), 0.007) + 1 * _past(np.maximum(np.abs(p - 0.420) - 0.046, np.abs(np.abs(y - 0.580) - 0.040) - 0.006), 0) + 1.1 * _past(np.minimum(_reach(p, y, -0.320, 0.560, -0.300, 0.640), _reach(p, y, -0.300, 0.650, -0.300, 0.650)), 0.012)
        return d, lamp
    if kind == 288:                                             # a cow out in a rowing boat, and somebody who is rowing
        p = np.where(b < 0.5, x, -x)
        q = np.maximum(np.maximum(np.abs(p) - 0.760 - 0.500 * (y - 0.160), np.abs(y - 0.110) - 0.130), 0 - y - 0.040)
        v = np.minimum(np.maximum(_oval(p + 0.360, y - 0.440, 0.260, 0.280), 0.160 - y), np.minimum(_oval(p + 0.300, y - 0.800, 0.110, 0.110), np.minimum(_reach(p, y, -0.260, 0.780, -0.160, 0.700) - 0.080, np.minimum(_reach(p, y, -0.360, 0.830, -0.480, 0.800) - 0.034, np.minimum(_reach(p, y, -0.320, 0.560, -0.140, 0.340) - 0.046, _reach(p, y, -0.420, 0.500, -0.220, 0.280) - 0.046)))))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.350, 0.890, -0.400, 0.980), _reach(p, y, -0.250, 0.890, -0.200, 0.980)) - 0.018, np.minimum(_reach(p, y, -0.600, 0.360, -0.700, 0.480), _reach(p, y, -0.700, 0.480, -0.680, 0.600)) - 0.014))
        t = np.minimum(_oval(p - 0.360, y - 0.600, 0.066, 0.076), np.minimum(_reach(p, y, 0.380, 0.500, 0.420, 0.300) - 0.078, np.minimum(_reach(p, y, 0.380, 0.490, 0.180, 0.420) - 0.030, np.minimum(_reach(p, y, 0.140, 0.440, 0.700, 0.060), _reach(p, y, 0.700, 0.060, 0.780, 0.010)) - 0.016)))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p - 0.360) - 0.110, np.abs(y - 0.670) - 0.010), _oval(p - 0.360, y - 0.700, 0.064, 0.036)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, -0.330, 0.830, -0.330, 0.830), _reach(p, y, -0.250, 0.835, -0.250, 0.835)), 0.014) + 1.3 * _past(np.minimum(_reach(p, y, -0.150, 0.710, -0.150, 0.710), _reach(p, y, -0.120, 0.680, -0.120, 0.680)), 0.010) + 1.2 * _past(np.minimum(_oval(p + 0.440, y - 0.480, 0.070, 0.060), _oval(p + 0.280, y - 0.340, 0.050, 0.044)), 0) + 1.3 * _past(_reach(p, y, -0.250, 0.610, -0.250, 0.610), 0.026) + 1.2 * _past(np.maximum(np.abs(p) - 0.780, np.abs(y - 0.200) - 0.007), 0) + 1 * _past(np.maximum(np.abs(p) - 0.700, np.abs(y - 0.110) - 0.006), 0) + 1.3 * _past(_reach(p, y, 0.328, 0.610, 0.328, 0.610), 0.011) + 1.1 * _past(np.maximum(np.abs(p - 0.360) - 0.062, np.abs(y - 0.686) - 0.007), 0)
        return d, lamp
    if kind == 289:                                             # a mouse taking an elephant for a walk
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p - 0.400, y - 0.560, 0.360, 0.270), np.minimum(_oval(p - 0.040, y - 0.700, 0.190, 0.190), _oval(p - 0.160, y - 0.690, 0.140, 0.200)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.100, 0.660, -0.190, 0.500), _reach(p, y, -0.190, 0.500, -0.160, 0.340)) - 0.048, np.minimum(_reach(p, y, -0.160, 0.340, -0.240, 0.320) - 0.036, _reach(p, y, 0.730, 0.640, 0.840, 0.440) - 0.015)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.180, 0.380, 0.100, 0.050), _reach(p, y, 0.280, 0.360, 0.320, 0.050)), np.minimum(_reach(p, y, 0.540, 0.360, 0.480, 0.050), _reach(p, y, 0.640, 0.380, 0.700, 0.050))) - 0.060)
        v = np.minimum(_oval(p + 0.640, y - 0.360, 0.074, 0.070), np.minimum(np.minimum(_reach(p, y, -0.590, 0.440, -0.590, 0.440), _reach(p, y, -0.700, 0.440, -0.700, 0.440)) - 0.050, np.minimum(_reach(p, y, -0.700, 0.350, -0.740, 0.340) - 0.030, np.minimum(_oval(p + 0.630, y - 0.200, 0.080, 0.110), np.minimum(np.minimum(_reach(p, y, -0.660, 0.120, -0.720, 0.030), _reach(p, y, -0.610, 0.120, -0.560, 0.030)) - 0.022, _reach(p, y, -0.610, 0.240, -0.500, 0.280) - 0.022)))))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.560, 0.130, -0.440, 0.060), _reach(p, y, -0.440, 0.060, -0.360, 0.110)) - 0.009)
        t = np.minimum(_reach(p, y, -0.500, 0.280, -0.280, 0.420), np.minimum(_reach(p, y, -0.280, 0.420, -0.100, 0.500), _reach(p, y, -0.100, 0.500, 0.060, 0.500))) - 0.008
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p + 0.880) - 0.018, np.abs(y - 0.300) - 0.300), np.maximum(np.abs(p + 0.880) - 0.090, np.abs(y - 0.640) - 0.060)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.030, 0.740, -0.030, 0.740), 0.016) + 1.1 * _past(np.abs(_oval(p - 0.160, y - 0.690, 0.115, 0.165)), 0.010) * _past(0.120, p) + 1.3 * _past(_reach(p, y, 0.000, 0.520, 0.200, 0.450), 0.014) + 1.4 * _past(_reach(p, y, 0.070, 0.450, 0.070, 0.450), 0.022) + 1.3 * _past(_reach(p, y, -0.665, 0.375, -0.665, 0.375), 0.011) + 1.3 * _past(_reach(p, y, -0.770, 0.340, -0.770, 0.340), 0.012) + 1 * _past(np.minimum(_reach(p, y, -0.590, 0.440, -0.590, 0.440), _reach(p, y, -0.700, 0.440, -0.700, 0.440)), 0.026) + 1.2 * _past(np.maximum(np.abs(p + 0.880) - 0.064, np.abs(np.abs(y - 0.640) - 0.022) - 0.006), 0) + 1 * _past(np.minimum(np.minimum(_reach(p, y, 0.070, 0.022, 0.070, 0.022), _reach(p, y, 0.120, 0.022, 0.120, 0.022)), np.minimum(_reach(p, y, 0.300, 0.022, 0.300, 0.022), np.minimum(_reach(p, y, 0.460, 0.022, 0.460, 0.022), _reach(p, y, 0.690, 0.022, 0.690, 0.022)))), 0.012)
        return d, lamp
    if kind == 290:                                             # a shark in the paddling pool
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.060) - 0.620, np.abs(y - 0.110) - 0.110), np.minimum(np.maximum(np.abs(p + 0.060) - 0.660, np.abs(y - 0.220) - 0.030), np.maximum(np.abs(p + 0.060) - 0.660, np.abs(y - 0.040) - 0.034)))
        v = np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.230, 0.993 * p + 0.120 * y - 0.286), 0 - 0.718 * p + 0.696 * y - 0.232), np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.230, 0.972 * p - 0.233 * y - 0.471), 0 - 0.812 * p + 0.584 * y + 0.206), np.minimum(np.maximum(_oval(p + 0.240, y - 0.240, 0.210, 0.150), 0.200 - y), _reach(p, y, -0.300, 0.320, -0.460, 0.330) - 0.050)))
        t = np.minimum(_oval(p + 0.860, y - 0.560, 0.080, 0.086), np.minimum(_reach(p, y, -0.860, 0.440, -0.860, 0.300) - 0.074, np.minimum(np.minimum(_reach(p, y, -0.890, 0.240, -0.900, 0.030), _reach(p, y, -0.830, 0.240, -0.820, 0.030)) - 0.034, np.minimum(np.minimum(_reach(p, y, -0.920, 0.430, -0.960, 0.340), _reach(p, y, -0.800, 0.430, -0.740, 0.340)) - 0.026, _oval(p + 0.860, y - 0.310, 0.140, 0.052)))))
        t = np.minimum(t, np.minimum(_reach(p, y, 0.740, 0.200, 0.960, 0.200) - 0.018, np.minimum(_reach(p, y, 0.780, 0.200, 0.760, 0.040) - 0.016, np.maximum(np.abs(p - 0.820) - 0.014, np.abs(y - 0.500) - 0.420))))
        t = np.minimum(t, np.maximum(_oval(p - 0.820, y - 0.900, 0.300, 0.160), 0.900 - y))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.330, 0.352, -0.330, 0.352), 0.014) + 1.2 * _past(np.abs(p + 0.400), 0.100) * _past(np.abs(y - 0.302 - 0.012 * np.sin(120 * p)), 0.007) + 1.2 * _past(np.abs(p + 0.060), 0.590) * _past(np.abs(y - 0.262 - 0.010 * np.sin(40 * p)), 0.007) + 1.1 * _past(np.maximum(np.abs(p + 0.060) - 0.580, np.abs(y - 0.120) - 0.040), 0) * _past(0.700, np.abs(np.sin(15 * p))) + 1.3 * _past(np.minimum(_reach(p, y, -0.830, 0.570, -0.830, 0.570), _reach(p, y, -0.880, 0.570, -0.880, 0.570)), 0.011) + 1.2 * _past(_reach(p, y, -0.850, 0.525, -0.850, 0.525), 0.014) + 1.2 * _past(np.abs(_oval(p + 0.860, y - 0.310, 0.110, 0.028)), 0.008) + 1.1 * _past(np.maximum(_oval(p - 0.820, y - 0.900, 0.270, 0.130), 0.920 - y), 0) * _past(0.500, np.abs(np.sin(19 * (p - 0.820)))) + 1.2 * _past(np.minimum(_reach(p, y, 0.660, 0.360, 0.660, 0.360), _reach(p, y, 0.680, 0.300, 0.680, 0.300)), 0.012) + 1.2 * _past(_reach(p, y, 0.140, 0.420, 0.200, 0.460), 0.006)
        return d, lamp
    if kind == 291:                                             # a fox at the henhouse, with flowers
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.440) - 0.340, np.abs(y - 0.580) - 0.200), np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.760, 0.588 * p + 0.809 * y - 0.615), 0 - 0.588 * p + 0.809 * y - 1.132), np.minimum(np.maximum(np.abs(np.abs(p + 0.440) - 0.280) - 0.028, np.abs(y - 0.200) - 0.200), _reach(p, y, -0.160, 0.400, 0.100, 0.020) - 0.026)))
        q = np.minimum(q, np.minimum(np.minimum(_oval(p + 0.420, y - 1.120, 0.074, 0.052), _reach(p, y, -0.350, 1.170, -0.350, 1.170) - 0.032), _reach(p, y, -0.480, 1.140, -0.540, 1.190) - 0.022))
        v = np.minimum(_oval(p - 0.520, y - 0.740, 0.100, 0.090), np.minimum(_reach(p, y, 0.460, 0.720, 0.340, 0.690) - 0.040, np.minimum(np.maximum(np.maximum(0.316 * p - 0.949 * y + 0.604, 0.844 * p + 0.537 * y - 0.904), 0 - 0.990 * p + 0.141 * y + 0.344), np.maximum(np.maximum(0 - 0.447 * p - 0.894 * y + 0.966, 0.997 * p + 0.071 * y - 0.673), 0 - 0.819 * p + 0.573 * y - 0.022))))
        v = np.minimum(v, np.minimum(_reach(p, y, 0.560, 0.620, 0.580, 0.340) - 0.092, np.minimum(np.minimum(_reach(p, y, 0.540, 0.280, 0.520, 0.030), _reach(p, y, 0.620, 0.280, 0.640, 0.030)) - 0.036, np.minimum(_reach(p, y, 0.520, 0.590, 0.320, 0.520) - 0.030, np.minimum(_reach(p, y, 0.640, 0.300, 0.820, 0.240) - 0.050, np.minimum(_reach(p, y, 0.820, 0.240, 0.920, 0.440) - 0.078, _reach(p, y, 0.920, 0.440, 0.900, 0.560) - 0.034))))))
        t = np.minimum(np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.620, 0.949 * p - 0.316 * y - 0.145), 0 - 0.949 * p - 0.316 * y + 0.424), np.minimum(np.minimum(_reach(p, y, 0.240, 0.660, 0.240, 0.660), _reach(p, y, 0.300, 0.690, 0.300, 0.690)), _reach(p, y, 0.360, 0.660, 0.360, 0.660)) - 0.042)
        t = np.minimum(t, np.minimum(_reach(p, y, 0.600, 0.580, 0.740, 0.500) - 0.028, np.minimum(np.maximum(np.abs(p - 0.790) - 0.090, np.abs(y - 0.486) - 0.012), np.maximum(np.abs(p - 0.790) - 0.052, np.abs(y - 0.540) - 0.050))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.3 * _past(np.minimum(np.maximum(np.abs(p + 0.600) - 0.080, np.abs(y - 0.600) - 0.090), np.maximum(np.abs(p + 0.300) - 0.080, np.abs(y - 0.560) - 0.130)), 0) * _past(0, np.minimum(np.minimum(_oval(p + 0.600, y - 0.580, 0.040, 0.044), _oval(p + 0.600, y - 0.500, 0.070, 0.050)), np.minimum(_oval(p + 0.310, y - 0.580, 0.042, 0.046), _oval(p + 0.300, y - 0.480, 0.072, 0.070)))) + 1.3 * _past(np.minimum(np.minimum(_reach(p, y, -0.590, 0.590, -0.590, 0.590), _reach(p, y, -0.300, 0.590, -0.300, 0.590)), _reach(p, y, -0.340, 1.178, -0.340, 1.178)), 0.010) + 1.4 * _past(_reach(p, y, 0.480, 0.755, 0.480, 0.755), 0.013) + 1.3 * _past(_reach(p, y, 0.300, 0.690, 0.300, 0.690), 0.018) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, 0.240, 0.660, 0.240, 0.660), _reach(p, y, 0.300, 0.690, 0.300, 0.690)), _reach(p, y, 0.360, 0.660, 0.360, 0.660)), 0.020) + 1.1 * _past(_reach(p, y, 0.360, 0.664, 0.460, 0.680), 0.006) + 1.2 * _past(_reach(p, y, 0.904, 0.590, 0.904, 0.590), 0.020) + 1 * _past(np.minimum(_reach(p, y, -0.110, 0.360, -0.050, 0.390), np.minimum(_reach(p, y, -0.050, 0.270, 0.010, 0.300), _reach(p, y, 0.010, 0.180, 0.070, 0.210))), 0.008) + 1 * _past(np.abs(np.abs(y - 0.580) - 0.180), 0.006) * _past(np.abs(p + 0.440), 0.320)
        return d, lamp
    if kind == 292:                                             # a hippopotamus on the scales, who would rather not see
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.060) - 0.360, np.abs(y - 0.050) - 0.050), np.minimum(np.maximum(np.abs(p - 0.420) - 0.036, np.abs(y - 0.480) - 0.480), _reach(p, y, 0.420, 0.960, 0.420, 0.960) - 0.150))
        v = np.minimum(_oval(p + 0.080, y - 0.440, 0.250, 0.270), np.minimum(np.minimum(_reach(p, y, -0.190, 0.260, -0.200, 0.140), _reach(p, y, 0.040, 0.260, 0.050, 0.140)) - 0.070, np.minimum(_oval(p + 0.080, y - 0.850, 0.150, 0.110), np.minimum(_oval(p + 0.080, y - 0.760, 0.180, 0.110), np.minimum(_reach(p, y, -0.200, 0.960, -0.200, 0.960), _reach(p, y, 0.040, 0.960, 0.040, 0.960)) - 0.038))))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.280, 0.580, -0.420, 0.720), _reach(p, y, -0.420, 0.720, -0.180, 0.880)), np.minimum(_reach(p, y, 0.120, 0.580, 0.260, 0.720), _reach(p, y, 0.260, 0.720, 0.020, 0.880))) - 0.044)
        t = np.minimum(_oval(p - 0.760, y - 0.400, 0.100, 0.086), np.minimum(_reach(p, y, 0.700, 0.440, 0.680, 0.560) - 0.036, np.minimum(_reach(p, y, 0.680, 0.600, 0.680, 0.600) - 0.048, np.minimum(np.maximum(np.maximum(1.000 * p + 0.000 * y - 0.640, 0 - 0.394 * p - 0.919 * y + 0.785), 0 - 0.275 * p + 0.962 * y - 0.430), np.minimum(np.maximum(np.maximum(0 - 0.848 * p + 0.530 * y + 0.483, 0.990 * p + 0.141 * y - 0.990), 0.164 * p - 0.986 * y + 0.260), np.maximum(np.abs(p - 0.760) - 0.120, np.abs(y - 0.130) - 0.130))))))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.740, 0.340, 0.740, 0.260), _reach(p, y, 0.790, 0.340, 0.790, 0.260)) - 0.012, np.minimum(_reach(p, y, 0.680, 0.656, 0.680, 0.656) - 0.020, np.maximum(np.abs(p + 0.800) - 0.110, np.abs(y - 0.050) - 0.050))))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p + 0.800) - 0.090, np.abs(y - 0.120) - 0.022), np.maximum(np.abs(p + 0.800) - 0.066, np.abs(y - 0.164) - 0.022)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.420, 0.960, 0.420, 0.960), 0.120) * _past(0.012, _reach(p, y, 0.420, 0.960, 0.490, 0.900)) * _past(0.012, np.abs(_reach(p, y, 0.420, 0.960, 0.420, 0.960) - 0.090) + 0.200 * _past(np.abs(np.sin(6 * np.arctan2(y - 0.960, p - 0.420))), 0.700)) + 1.3 * _past(np.minimum(_reach(p, y, -0.140, 0.790, -0.140, 0.790), _reach(p, y, -0.020, 0.790, -0.020, 0.790)), 0.014) + 1.1 * _past(_reach(p, y, -0.160, 0.710, 0.000, 0.710), 0.008) + 1.1 * _past(np.minimum(_reach(p, y, -0.210, 0.870, -0.150, 0.885), _reach(p, y, 0.050, 0.870, -0.010, 0.885)), 0.008) + 1 * _past(np.maximum(np.abs(p + 0.060) - 0.320, np.abs(y - 0.050) - 0.007), 0) + 1.3 * _past(_reach(p, y, 0.668, 0.612, 0.668, 0.612), 0.011) + 1 * _past(np.abs(_oval(p + 0.080, y - 0.420, 0.150, 0.170)), 0.008) * _past(y, 0.400) + 1.2 * _past(_reach(p, y, -0.800, 0.200, -0.800, 0.200), 0.018)
        return d, lamp
    if kind == 293:                                             # a knight being let down on to his horse
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.700) - 0.030, np.abs(y - 0.540) - 0.540), np.minimum(_reach(p, y, -0.700, 1.060, 0.120, 1.060) - 0.026, np.minimum(_reach(p, y, -0.700, 0.800, -0.440, 1.050) - 0.018, np.minimum(np.maximum(np.abs(p + 0.700) - 0.160, np.abs(y - 0.024) - 0.024), _reach(p, y, 0.100, 1.060, 0.100, 0.960) - 0.010))))
        v = np.minimum(np.maximum(np.abs(p - 0.100) - 0.056, np.abs(y - 0.900) - 0.060), np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.950, 0.588 * p + 0.809 * y - 0.851), 0 - 0.936 * p - 0.351 * y + 0.390), np.minimum(np.maximum(np.abs(p - 0.100) - 0.096, np.abs(y - 0.740) - 0.100), np.minimum(np.minimum(_reach(p, y, 0.030, 0.640, -0.080, 0.560), _reach(p, y, -0.080, 0.560, -0.060, 0.440)), np.minimum(_reach(p, y, 0.170, 0.640, 0.280, 0.560), _reach(p, y, 0.280, 0.560, 0.260, 0.440))) - 0.040)))
        v = np.minimum(v, np.minimum(_reach(p, y, 0.180, 0.820, 0.300, 0.720) - 0.034, np.minimum(_reach(p, y, 0.240, 0.480, 0.420, 1.100) - 0.012, _reach(p, y, 0.020, 0.820, -0.080, 0.700) - 0.034)))
        t = np.minimum(_oval(p - 0.120, y - 0.300, 0.260, 0.110), np.minimum(_reach(p, y, 0.340, 0.340, 0.460, 0.500) - 0.070, np.minimum(_reach(p, y, 0.480, 0.520, 0.620, 0.560) - 0.052, np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.560, 0.832 * p + 0.555 * y - 0.727), 0 - 0.976 * p + 0.217 * y + 0.289), np.minimum(_reach(p, y, -0.120, 0.320, -0.240, 0.140) - 0.026, np.minimum(np.minimum(_reach(p, y, -0.060, 0.240, -0.080, 0.030), _reach(p, y, 0.040, 0.240, 0.040, 0.030)), np.minimum(_reach(p, y, 0.240, 0.240, 0.220, 0.030), _reach(p, y, 0.330, 0.260, 0.350, 0.030))) - 0.028)))))
        t = np.minimum(t, np.minimum(_oval(p + 0.420, y - 0.520, 0.060, 0.070), np.minimum(_reach(p, y, -0.420, 0.420, -0.400, 0.280) - 0.070, np.minimum(np.minimum(_reach(p, y, -0.430, 0.240, -0.460, 0.030), _reach(p, y, -0.380, 0.240, -0.340, 0.030)) - 0.034, np.minimum(_reach(p, y, -0.440, 0.430, -0.600, 0.400) - 0.026, _reach(p, y, -0.640, 0.400, -0.640, 0.400) - 0.060)))))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p - 0.820) - 0.090, np.abs(y - 0.120) - 0.120), np.maximum(np.abs(p - 0.820) - 0.110, np.abs(y - 0.250) - 0.014)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.maximum(np.abs(p - 0.100) - 0.044, np.abs(y - 0.912) - 0.008), 0) + 1.1 * _past(np.maximum(np.abs(p - 0.100) - 0.010, np.abs(y - 0.740) - 0.060), 0) + 1.1 * _past(np.maximum(np.abs(p - 0.100) - 0.060, np.abs(y - 0.750) - 0.010), 0) + 1.3 * _past(_reach(p, y, 0.520, 0.560, 0.520, 0.560), 0.013) + 1.2 * _past(np.maximum(_oval(p - 0.120, y - 0.330, 0.140, 0.080), 0.330 - y), 0) + 1 * _past(np.minimum(_reach(p, y, -0.060, 0.300, -0.060, 0.300), np.minimum(_reach(p, y, 0.120, 0.270, 0.120, 0.270), _reach(p, y, 0.280, 0.300, 0.280, 0.300))), 0.014) + 1.3 * _past(_reach(p, y, -0.392, 0.530, -0.392, 0.530), 0.011) + 1.2 * _past(np.abs(_reach(p, y, -0.640, 0.400, -0.640, 0.400) - 0.040), 0.008) + 1.1 * _past(np.minimum(_reach(p, y, -0.080, 0.560, -0.080, 0.560), _reach(p, y, 0.280, 0.560, 0.280, 0.560)), 0.016) + 1 * _past(np.maximum(np.abs(p - 0.820) - 0.070, np.abs(y - 0.150) - 0.006), 0) + 1 * _past(_reach(p, y, -0.660, 1.060, 0.080, 1.060), 0.006)
        return d, lamp
    if kind == 294:                                             # a rhinoceros in a shopping trolley, and a lady who came in for milk
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(_reach(p, y, -0.420, 0.620, -0.300, 0.300), _reach(p, y, -0.300, 0.300, 0.400, 0.300)), np.minimum(_reach(p, y, 0.400, 0.300, 0.480, 0.560), np.minimum(_reach(p, y, -0.300, 0.300, -0.260, 0.150), _reach(p, y, -0.260, 0.150, 0.420, 0.150)))) - 0.018
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.220, 0.060, -0.220, 0.060), _reach(p, y, 0.380, 0.060, 0.380, 0.060)) - 0.060, _reach(p, y, -0.420, 0.620, -0.540, 0.640) - 0.018))
        v = np.minimum(_oval(p - 0.040, y - 0.640, 0.380, 0.250), np.minimum(_oval(p - 0.440, y - 0.760, 0.160, 0.140), _reach(p, y, 0.480, 0.720, 0.640, 0.660) - 0.090))
        v = np.minimum(v, np.minimum(np.maximum(np.maximum(0 - 0.164 * p - 0.986 * y + 0.812, 1.000 * p + 0.000 * y - 0.740), 0 - 0.908 * p + 0.419 * y + 0.261), np.minimum(np.maximum(np.maximum(0 - 0.406 * p - 0.914 * y + 0.952, 0.990 * p + 0.141 * y - 0.694), 0 - 0.819 * p + 0.573 * y - 0.061), np.minimum(np.maximum(np.maximum(0.196 * p - 0.981 * y + 0.757, 0.822 * p + 0.569 * y - 0.851), 0 - 0.998 * p + 0.067 * y + 0.283), _reach(p, y, -0.320, 0.700, -0.420, 0.560) - 0.016))))
        v = np.minimum(v, np.minimum(_reach(p, y, 0.200, 0.480, 0.240, 0.360), _reach(p, y, -0.140, 0.480, -0.120, 0.360)) - 0.070)
        t = np.minimum(_oval(p + 0.760, y - 0.800, 0.066, 0.076), np.minimum(_reach(p, y, -0.800, 0.880, -0.800, 0.880) - 0.040, np.minimum(np.maximum(np.maximum(0 - 0.965 * p + 0.263 * y - 0.938, 0.000 * p - 1.000 * y + 0.120), 0.972 * p + 0.236 * y + 0.555), _reach(p, y, -0.760, 0.680, -0.540, 0.640) - 0.028)))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, -0.820, 0.160, -0.820, 0.030), _reach(p, y, -0.720, 0.160, -0.720, 0.030)) - 0.028, np.maximum(np.abs(p - 0.860) - 0.060, np.abs(y - 0.060) - 0.060)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.490, 0.790, 0.490, 0.790), 0.016) + 1.2 * _past(np.maximum(_oval(p - 0.040, y - 0.430, 0.360, 0.120), 0.320 - y), 0) * _past(y, 0.520) * _past(0.930, np.maximum(np.abs(np.sin(26 * p)), np.abs(np.sin(26 * y)))) + 1.2 * _past(np.minimum(_reach(p, y, -0.300, 0.300, 0.400, 0.300), _reach(p, y, -0.420, 0.620, -0.300, 0.300)), 0.008) + 1.3 * _past(np.minimum(_reach(p, y, -0.220, 0.060, -0.220, 0.060), _reach(p, y, 0.380, 0.060, 0.380, 0.060)), 0.024) + 1.3 * _past(_reach(p, y, -0.734, 0.815, -0.734, 0.815), 0.011) + 1.1 * _past(np.maximum(np.maximum(0 - 0.974 * p + 0.227 * y - 0.877, 0.000 * p - 1.000 * y + 0.260), 0.974 * p + 0.227 * y + 0.623), 0) + 1.2 * _past(np.maximum(np.abs(p - 0.860) - 0.040, np.abs(y - 0.070) - 0.018), 0) + 1.1 * _past(np.abs(_oval(p - 0.360, y - 0.700, 0.060, 0.140)), 0.008) * _past(p, 0.360) + 1 * _past(_reach(p, y, 0.600, 0.620, 0.690, 0.625), 0.008)
        return d, lamp
    if kind == 295:                                             # a fish out fishing, and what it has caught
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.560) - 0.440, np.abs(y - 0.110) - 0.110), np.minimum(np.maximum(np.abs(p + 0.560) - 0.480, np.abs(y - 0.230) - 0.024), np.minimum(np.maximum(np.abs(p + 0.860) - 0.030, np.abs(y - 0.120) - 0.200), np.maximum(np.abs(p + 0.260) - 0.030, np.abs(y - 0.120) - 0.200))))
        v = np.minimum(_oval(p + 0.500, y - 0.540, 0.140, 0.220), np.minimum(_oval(p + 0.440, y - 0.720, 0.120, 0.110), np.minimum(_reach(p, y, -0.540, 0.340, -0.360, 0.290) - 0.050, np.minimum(np.maximum(np.maximum(0 - 0.541 * p + 0.841 * y - 0.449, 0.998 * p - 0.055 * y + 0.261), 0 - 0.569 * p - 0.822 * y + 0.022), np.maximum(np.maximum(0.555 * p + 0.832 * y - 0.183, 0 - 0.916 * p - 0.401 * y - 0.418), 0.981 * p - 0.196 * y + 0.710)))))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.440, 0.520, -0.300, 0.500) - 0.034, np.minimum(np.maximum(np.abs(p + 0.440) - 0.140, np.abs(y - 0.832) - 0.012), np.maximum(np.abs(p + 0.440) - 0.080, np.abs(y - 0.880) - 0.050))))
        t = np.minimum(_reach(p, y, -0.340, 0.440, 0.300, 1.020) - 0.013, _reach(p, y, 0.300, 1.020, 0.400, 0.700) - 0.006)
        t = np.minimum(t, np.minimum(_oval(p - 0.420, y - 0.600, 0.070, 0.080), np.minimum(_reach(p, y, 0.460, 0.500, 0.540, 0.260) - 0.090, np.minimum(np.minimum(_reach(p, y, 0.420, 0.480, 0.280, 0.560), _reach(p, y, 0.280, 0.560, 0.220, 0.700)) - 0.028, np.minimum(_reach(p, y, 0.520, 0.460, 0.660, 0.560), _reach(p, y, 0.660, 0.560, 0.680, 0.700)) - 0.028))))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.520, 0.240, 0.420, 0.100), _reach(p, y, 0.420, 0.100, 0.500, 0.000)), np.minimum(_reach(p, y, 0.580, 0.240, 0.680, 0.140), _reach(p, y, 0.680, 0.140, 0.660, 0.010))) - 0.040)
        t = np.minimum(t, np.maximum(np.abs(p + 0.780) - 0.060, np.abs(y - 0.320) - 0.070))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.400, 0.750, -0.400, 0.750), 0.018) + 1.1 * _past(np.minimum(np.abs(_oval(p + 0.500, y - 0.560, 0.100, 0.060)), np.minimum(np.abs(_oval(p + 0.500, y - 0.480, 0.100, 0.060)), np.abs(_oval(p + 0.500, y - 0.400, 0.090, 0.050)))), 0.007) * _past(p, -0.440) + 1 * _past(_reach(p, y, -0.360, 0.690, -0.330, 0.680), 0.009) + 1.1 * _past(np.maximum(np.abs(p + 0.440) - 0.078, np.abs(y - 0.852) - 0.008), 0) + 1.3 * _past(np.minimum(_reach(p, y, 0.396, 0.620, 0.396, 0.620), _reach(p, y, 0.444, 0.620, 0.444, 0.620)), 0.012) + 1.3 * _past(_reach(p, y, 0.410, 0.566, 0.410, 0.566), 0.018) + 1.1 * _past(np.maximum(np.maximum(0.164 * p + 0.986 * y - 0.575, 1.000 * p + 0.000 * y - 0.500), 0 - 0.928 * p - 0.371 * y + 0.598), 0) + 1 * _past(np.maximum(np.abs(p + 0.560) - 0.420, np.abs(y - 0.150) - 0.006), 0) + 1 * _past(np.maximum(np.abs(p + 0.560) - 0.420, np.abs(y - 0.080) - 0.006), 0) + 1.2 * _past(np.maximum(np.abs(p + 0.780) - 0.050, np.abs(y - 0.350) - 0.010), 0) + 1.2 * _past(np.minimum(_reach(p, y, 0.740, 0.420, 0.740, 0.420), np.minimum(_reach(p, y, 0.300, 0.300, 0.300, 0.300), _reach(p, y, 0.780, 0.560, 0.780, 0.560))), 0.014)
        return d, lamp
    if kind == 296:                                             # a lion with a chair, and somebody up on the stool
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p - 0.560) - 0.180 + 0.100 * y, np.abs(y - 0.140) - 0.140), np.minimum(np.maximum(np.abs(p - 0.560) - 0.190, np.abs(y - 0.290) - 0.018), np.maximum(np.abs(p - 0.560) - 0.200, np.abs(y - 0.012) - 0.012)))
        v = np.minimum(_reach(p, y, -0.480, 0.760, -0.480, 0.760) - 0.220 - 0.022 * np.sin(13 * np.arctan2(y - 0.760, p + 0.480)), np.minimum(_reach(p, y, -0.500, 0.560, -0.540, 0.280) - 0.130, np.minimum(np.minimum(_reach(p, y, -0.600, 0.240, -0.620, 0.040), _reach(p, y, -0.470, 0.240, -0.450, 0.040)) - 0.054, np.minimum(_reach(p, y, -0.640, 0.180, -0.860, 0.200) - 0.018, _reach(p, y, -0.860, 0.200, -0.900, 0.420) - 0.018))))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.900, 0.460, -0.900, 0.460) - 0.050, np.minimum(np.minimum(_reach(p, y, -0.440, 0.540, -0.220, 0.520), _reach(p, y, -0.420, 0.440, -0.220, 0.460)) - 0.046, np.minimum(np.minimum(_reach(p, y, -0.640, 0.540, -0.780, 0.700), _reach(p, y, -0.780, 0.700, -0.740, 0.860)) - 0.042, _oval(p + 0.410, y - 0.030, 0.090, 0.034)))))
        t = np.minimum(np.maximum(np.abs(p + 0.060) - 0.014, np.abs(y - 0.540) - 0.140), np.minimum(np.maximum(np.abs(p + 0.130) - 0.080, np.abs(y - 0.680) - 0.012), np.minimum(np.maximum(np.abs(p + 0.130) - 0.080, np.abs(y - 0.400) - 0.012), np.minimum(_reach(p, y, -0.060, 0.660, 0.140, 0.680), np.minimum(_reach(p, y, -0.060, 0.560, 0.140, 0.580), np.minimum(_reach(p, y, -0.060, 0.430, 0.140, 0.440), _reach(p, y, -0.060, 0.500, 0.140, 0.500)))) - 0.012)))
        t = np.minimum(t, np.minimum(_oval(p - 0.600, y - 0.840, 0.062, 0.072), np.minimum(_reach(p, y, 0.600, 0.740, 0.590, 0.580) - 0.074, np.minimum(np.minimum(_reach(p, y, 0.560, 0.540, 0.480, 0.440), _reach(p, y, 0.480, 0.440, 0.520, 0.320)) - 0.036, np.minimum(_reach(p, y, 0.620, 0.540, 0.640, 0.320) - 0.036, np.minimum(np.maximum(np.abs(p - 0.600) - 0.100, np.abs(y - 0.905) - 0.010), np.maximum(np.abs(p - 0.600) - 0.060, np.abs(y - 0.970) - 0.070)))))))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.560, 0.720, 0.460, 0.660), _reach(p, y, 0.460, 0.660, 0.500, 0.780)), np.minimum(_reach(p, y, 0.660, 0.720, 0.740, 0.660), _reach(p, y, 0.740, 0.660, 0.690, 0.780))) - 0.026)
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.2 * _past(np.abs(_oval(p + 0.450, y - 0.760, 0.130, 0.130)), 0.009) + 1.4 * _past(np.minimum(_reach(p, y, -0.470, 0.800, -0.470, 0.800), _reach(p, y, -0.380, 0.800, -0.380, 0.800)), 0.015) + 1.2 * _past(_oval(p + 0.410, y - 0.745, 0.024, 0.016), 0) + 1.1 * _past(np.minimum(_reach(p, y, -0.480, 0.700, -0.410, 0.690), _reach(p, y, -0.410, 0.690, -0.360, 0.710)), 0.008) + 1.2 * _past(np.maximum(np.abs(p - 0.560) - 0.130, np.abs(y - 0.140) - 0.090), 0) * _past(0.500, np.abs(np.sin(22 * (p - 0.560)))) + 1.3 * _past(np.minimum(_reach(p, y, 0.578, 0.850, 0.578, 0.850), _reach(p, y, 0.620, 0.850, 0.620, 0.850)), 0.010) + 1.2 * _past(np.maximum(np.abs(p - 0.600) - 0.058, np.abs(y - 0.925) - 0.007), 0) + 1.2 * _past(np.maximum(np.abs(p - 0.600) - 0.010, np.abs(y - 0.660) - 0.070), 0) + 1 * _past(_oval(p - 0.600, y - 0.808, 0.014, 0.010), 0)
        return d, lamp
    if kind == 297:                                             # an octopus in goal, and somebody who has put the ball down
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.maximum(np.abs(p + 0.920) - 0.022, np.abs(y - 0.460) - 0.460), np.maximum(np.abs(p - 0.300) - 0.022, np.abs(y - 0.460) - 0.460)), np.maximum(np.abs(p + 0.310) - 0.632, np.abs(y - 0.920) - 0.022))
        v = np.minimum(_oval(p + 0.310, y - 0.600, 0.150, 0.190), np.minimum(_oval(p + 0.310, y - 0.400, 0.110, 0.110), np.minimum(np.maximum(np.abs(p + 0.310) - 0.160, np.abs(y - 0.690) - 0.012), np.maximum(_oval(p + 0.310, y - 0.700, 0.140, 0.110), 0.700 - y))))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.380, 0.400, -0.600, 0.560), _reach(p, y, -0.600, 0.560, -0.780, 0.780)), np.minimum(_reach(p, y, -0.240, 0.400, -0.020, 0.560), _reach(p, y, -0.020, 0.560, 0.160, 0.780))) - 0.032)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.380, 0.360, -0.640, 0.360), _reach(p, y, -0.640, 0.360, -0.820, 0.460)), np.minimum(_reach(p, y, -0.240, 0.360, 0.020, 0.360), _reach(p, y, 0.020, 0.360, 0.200, 0.460))) - 0.032)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.380, 0.340, -0.560, 0.180), _reach(p, y, -0.560, 0.180, -0.780, 0.120)), np.minimum(_reach(p, y, -0.240, 0.340, -0.060, 0.180), _reach(p, y, -0.060, 0.180, 0.160, 0.120))) - 0.032)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.340, 0.320, -0.420, 0.040), _reach(p, y, -0.280, 0.320, -0.200, 0.040)) - 0.034, np.minimum(np.minimum(_reach(p, y, -0.790, 0.810, -0.790, 0.810), _reach(p, y, 0.170, 0.810, 0.170, 0.810)), np.minimum(np.minimum(_reach(p, y, -0.840, 0.480, -0.840, 0.480), _reach(p, y, 0.210, 0.480, 0.210, 0.480)), np.minimum(_reach(p, y, -0.800, 0.110, -0.800, 0.110), _reach(p, y, 0.180, 0.110, 0.180, 0.110)))) - 0.056))
        t = np.minimum(_reach(p, y, 0.560, 0.060, 0.560, 0.060) - 0.060, np.minimum(_oval(p - 0.800, y - 0.560, 0.062, 0.072), np.minimum(_reach(p, y, 0.810, 0.460, 0.820, 0.290) - 0.074, np.minimum(np.minimum(_reach(p, y, 0.800, 0.260, 0.740, 0.030), _reach(p, y, 0.850, 0.260, 0.920, 0.040)) - 0.036, np.minimum(_reach(p, y, 0.780, 0.450, 0.700, 0.340), _reach(p, y, 0.850, 0.450, 0.930, 0.350)) - 0.026))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, -0.370, 0.600, -0.370, 0.600), _reach(p, y, -0.250, 0.600, -0.250, 0.600)), 0.022) + 1.1 * _past(np.minimum(_reach(p, y, -0.410, 0.655, -0.340, 0.635), _reach(p, y, -0.210, 0.655, -0.280, 0.635)), 0.009) + 1.1 * _past(np.maximum(np.abs(p + 0.310) - 0.140, np.abs(y - 0.725) - 0.008), 0) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, -0.790, 0.810, -0.790, 0.810), _reach(p, y, 0.170, 0.810, 0.170, 0.810)), np.minimum(np.minimum(_reach(p, y, -0.840, 0.480, -0.840, 0.480), _reach(p, y, 0.210, 0.480, 0.210, 0.480)), np.minimum(_reach(p, y, -0.800, 0.110, -0.800, 0.110), _reach(p, y, 0.180, 0.110, 0.180, 0.110)))), 0.026) + 1.2 * _past(np.maximum(np.abs(p + 0.310) - 0.600, np.abs(y - 0.920) - 0.007), 0) + 1.3 * _past(np.minimum(_reach(p, y, 0.560, 0.060, 0.560, 0.060), np.minimum(_reach(p, y, 0.522, 0.080, 0.522, 0.080), _reach(p, y, 0.590, 0.030, 0.590, 0.030))), 0.014) + 1.3 * _past(_reach(p, y, 0.760, 0.575, 0.760, 0.575), 0.012) + 1.1 * _past(np.maximum(np.abs(p - 0.815) - 0.050, np.abs(y - 0.380) - 0.030), 0) + 1 * _past(_reach(p, y, -0.350, 0.510, -0.270, 0.510), 0.009)
        return d, lamp
    if kind == 298:                                             # a pig at the opera, on the high note, and the conductor
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.280) - 0.560, np.abs(y - 0.060) - 0.060), np.minimum(np.maximum(np.abs(p - 0.560) - 0.120, np.abs(y - 0.050) - 0.050), np.minimum(_reach(p, y, 0.420, 0.040, 0.420, 0.420) - 0.012, _reach(p, y, 0.340, 0.440, 0.480, 0.520) - 0.018)))
        v = np.minimum(_oval(p + 0.300, y - 0.460, 0.260, 0.240), np.minimum(np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.420, 0.911 * p + 0.412 * y - 0.064), 0 - 0.527 * p - 0.850 * y + 0.104), np.minimum(np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.420, 0.527 * p - 0.850 * y + 0.420), 0 - 0.911 * p + 0.412 * y - 0.610), np.minimum(np.maximum(np.abs(p + 0.300) - 0.300, np.abs(y - 0.140) - 0.024), _oval(p + 0.280, y - 0.800, 0.140, 0.130)))))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.200, 0.800, -0.130, 0.830) - 0.056, np.minimum(np.minimum(np.maximum(np.maximum(0.447 * p - 0.894 * y + 0.957, 0.614 * p + 0.789 * y - 0.542), 0 - 0.996 * p - 0.091 * y - 0.299), np.maximum(np.maximum(0 - 0.243 * p - 0.970 * y + 0.825, 0.965 * p + 0.263 * y - 0.044), 0 - 0.874 * p + 0.486 * y - 0.692)), np.minimum(np.minimum(_reach(p, y, -0.120, 0.560, 0.060, 0.620), _reach(p, y, 0.060, 0.620, 0.120, 0.780)), np.minimum(_reach(p, y, -0.480, 0.560, -0.640, 0.600), _reach(p, y, -0.640, 0.600, -0.700, 0.760))) - 0.044)))
        v = np.minimum(v, np.minimum(np.maximum(np.maximum(0.447 * p - 0.894 * y + 0.975, 0.789 * p + 0.614 * y - 0.253), 0 - 0.934 * p - 0.356 * y - 0.101), np.maximum(np.maximum(0 - 0.707 * p - 0.707 * y + 0.523, 0.894 * p - 0.447 * y + 0.492), 0 - 0.753 * p + 0.659 * y - 0.713)))
        t = np.minimum(_oval(p - 0.560, y - 0.330, 0.120, 0.130), np.minimum(_reach(p, y, 0.540, 0.420, 0.520, 0.560) - 0.052, np.minimum(_oval(p - 0.520, y - 0.600, 0.060, 0.056), np.minimum(np.maximum(np.maximum(1.000 * p + 0.000 * y - 0.480, 0 - 0.124 * p - 0.992 * y + 0.625), 0 - 0.351 * p + 0.936 * y - 0.403), np.minimum(np.maximum(np.maximum(0 - 0.753 * p + 0.659 * y + 0.258, 1.000 * p + 0.000 * y - 0.780), 0 - 0.275 * p - 0.962 * y + 0.503), np.maximum(np.maximum(0 - 0.316 * p - 0.949 * y + 0.778, 0.992 * p + 0.124 * y - 0.672), 0 - 0.768 * p + 0.640 * y + 0.005))))))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.530, 0.220, 0.530, 0.110), _reach(p, y, 0.590, 0.220, 0.590, 0.110)) - 0.012, np.minimum(np.minimum(_reach(p, y, 0.500, 0.380, 0.380, 0.480), _reach(p, y, 0.620, 0.400, 0.700, 0.560)) - 0.026, _reach(p, y, 0.380, 0.480, 0.260, 0.640) - 0.008)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, -0.300, 0.830, -0.300, 0.830), _reach(p, y, -0.220, 0.840, -0.220, 0.840)), 0.014) + 1.3 * _past(_oval(p + 0.210, y - 0.745, 0.030, 0.036), 0) + 1.2 * _past(np.minimum(_reach(p, y, -0.125, 0.842, -0.125, 0.842), _reach(p, y, -0.110, 0.820, -0.110, 0.820)), 0.009) + 1.2 * _past(np.abs(_oval(p + 0.280, y - 0.660, 0.140, 0.080)), 0.009) * _past(y, 0.660) + 1.1 * _past(np.maximum(np.abs(p + 0.300) - 0.260, np.abs(y - 0.150) - 0.007), 0) + 1.2 * _past(np.maximum(np.abs(p + 0.280) - 0.520, np.abs(y - 0.060) - 0.024), 0) * _past(0.800, np.abs(np.sin(18 * p))) + 1.3 * _past(_reach(p, y, 0.500, 0.612, 0.500, 0.612), 0.010) + 1.2 * _past(_reach(p, y, 0.350, 0.452, 0.470, 0.530), 0.006) + 1.3 * _past(np.minimum(_reach(p, y, 0.100, 0.920, 0.100, 0.920), np.minimum(_reach(p, y, 0.240, 0.860, 0.240, 0.860), _reach(p, y, 0.340, 0.980, 0.340, 0.980))), 0.022) + 1.2 * _past(np.minimum(_reach(p, y, 0.120, 0.920, 0.120, 1.030), np.minimum(_reach(p, y, 0.260, 0.860, 0.260, 0.970), _reach(p, y, 0.360, 0.980, 0.360, 1.080))), 0.006)
        return d, lamp
    if kind == 299:                                             # a cat burglar on the ladder, and the dog who is holding it
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p - 0.500) - 0.420, np.abs(y - 0.420) - 0.420), np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.820, 0.530 * p + 0.848 * y - 1.215), 0 - 0.530 * p + 0.848 * y - 0.685), np.maximum(np.abs(p - 0.720) - 0.050, np.abs(y - 1.020) - 0.110)))
        v = np.minimum(np.minimum(_reach(p, y, -0.500, 0.000, -0.020, 0.760), _reach(p, y, -0.380, 0.000, 0.080, 0.740)) - 0.013, np.minimum(np.minimum(_reach(p, y, -0.450, 0.080, -0.330, 0.080), _reach(p, y, -0.370, 0.200, -0.256, 0.200)), np.minimum(_reach(p, y, -0.296, 0.320, -0.180, 0.320), np.minimum(_reach(p, y, -0.220, 0.440, -0.108, 0.440), _reach(p, y, -0.145, 0.560, -0.030, 0.560)))) - 0.011)
        t = np.minimum(_reach(p, y, -0.220, 0.560, -0.140, 0.740) - 0.094, np.minimum(_oval(p + 0.080, y - 0.920, 0.100, 0.088), np.minimum(np.minimum(np.maximum(np.maximum(0.555 * p - 0.832 * y + 0.893, 0.759 * p + 0.651 * y - 0.567), 0 - 1.000 * p + 0.000 * y - 0.170), np.maximum(np.maximum(0 - 0.555 * p - 0.832 * y + 0.804, 1.000 * p + 0.000 * y - 0.010), 0 - 0.759 * p + 0.651 * y - 0.689)), np.minimum(np.minimum(_reach(p, y, -0.220, 0.500, -0.180, 0.460), _reach(p, y, -0.200, 0.520, -0.260, 0.330)) - 0.040, _reach(p, y, -0.080, 0.760, 0.050, 0.700) - 0.034))))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, -0.280, 0.500, -0.440, 0.460), _reach(p, y, -0.440, 0.460, -0.460, 0.640)) - 0.018, np.minimum(_oval(p + 0.360, y - 0.760, 0.130, 0.140), _reach(p, y, -0.300, 0.860, -0.200, 0.780) - 0.026)))
        t = np.minimum(t, np.minimum(_oval(p + 0.660, y - 0.480, 0.084, 0.078), np.minimum(_reach(p, y, -0.600, 0.470, -0.530, 0.460) - 0.042, np.minimum(_reach(p, y, -0.690, 0.380, -0.700, 0.180) - 0.084, np.minimum(np.minimum(_reach(p, y, -0.720, 0.140, -0.730, 0.030), _reach(p, y, -0.650, 0.140, -0.640, 0.030)) - 0.036, np.minimum(_reach(p, y, -0.660, 0.360, -0.460, 0.240) - 0.028, np.minimum(_reach(p, y, -0.730, 0.520, -0.760, 0.400) - 0.036, _reach(p, y, -0.780, 0.140, -0.900, 0.260) - 0.018)))))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.2 * _past(np.maximum(np.abs(np.abs(p - 0.500) - 0.220) - 0.090, np.abs(np.abs(y - 0.460) - 0.170) - 0.100), 0) * _past(0.010, np.abs(np.abs(p - 0.500) - 0.220)) + 1.4 * _past(np.minimum(_reach(p, y, -0.110, 0.930, -0.110, 0.930), _reach(p, y, -0.045, 0.930, -0.045, 0.930)), 0.016) + 1.1 * _past(_oval(p + 0.080, y - 0.925, 0.092, 0.050), 0) * _past(0.027, np.minimum(_reach(p, y, -0.110, 0.930, -0.110, 0.930), _reach(p, y, -0.045, 0.930, -0.045, 0.930))) + 1.1 * _past(_reach(p, y, -0.220, 0.560, -0.140, 0.740) - 0.080, 0) * _past(0.600, np.sin(60 * y)) + 1.2 * _past(np.maximum(np.abs(p + 0.360) - 0.030, np.abs(y - 0.750) - 0.008), 0) + 1.2 * _past(np.maximum(np.abs(p + 0.360) - 0.008, np.abs(y - 0.750) - 0.050), 0) + 1.4 * _past(_reach(p, y, -0.640, 0.500, -0.640, 0.500), 0.013) + 1.1 * _past(np.maximum(np.abs(p + 0.690) - 0.080, np.abs(y - 0.390) - 0.009), 0)
        return d, lamp
    if kind == 300:                                             # a snake with a flute, and the gentleman in the basket
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p - 0.480) - 0.170 - 0.220 * y, np.abs(y - 0.150) - 0.150), np.maximum(np.abs(p - 0.480) - 0.250, np.abs(y - 0.310) - 0.022))
        v = np.minimum(_oval(p + 0.560, y - 0.060, 0.300, 0.062), np.minimum(_oval(p + 0.560, y - 0.160, 0.240, 0.058), np.minimum(_oval(p + 0.560, y - 0.250, 0.180, 0.054), np.minimum(_reach(p, y, -0.520, 0.260, -0.640, 0.440) - 0.054, np.minimum(_reach(p, y, -0.640, 0.440, -0.520, 0.620) - 0.054, _reach(p, y, -0.520, 0.620, -0.480, 0.740) - 0.054)))))
        v = np.minimum(v, np.minimum(_oval(p + 0.440, y - 0.790, 0.120, 0.076), np.minimum(_oval(p + 0.470, y - 0.880, 0.110, 0.066), np.minimum(_reach(p, y, -0.470, 0.950, -0.470, 0.950) - 0.030, _reach(p, y, -0.860, 0.040, -0.940, 0.140) - 0.022))))
        t = np.minimum(_reach(p, y, -0.330, 0.770, -0.040, 0.640) - 0.018, np.maximum(np.maximum(0 - 0.394 * p + 0.919 * y - 0.621, 0.997 * p - 0.083 * y + 0.047), 0 - 0.832 * p - 0.555 * y + 0.311))
        t = np.minimum(t, np.minimum(_reach(p, y, 0.480, 0.330, 0.440, 0.620) - 0.080, np.minimum(_oval(p - 0.440, y - 0.790, 0.066, 0.078), np.minimum(np.minimum(_reach(p, y, 0.390, 0.660, 0.240, 0.740), _reach(p, y, 0.240, 0.740, 0.340, 0.900)), np.minimum(_reach(p, y, 0.500, 0.660, 0.660, 0.740), _reach(p, y, 0.660, 0.740, 0.560, 0.920))) - 0.028)))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p - 0.440) - 0.100, np.abs(y - 0.862) - 0.010), np.maximum(_oval(p - 0.440, y - 0.866, 0.064, 0.080), 0.866 - y)))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p - 0.880) - 0.060, np.abs(y - 0.020) - 0.020), np.maximum(_oval(p - 0.880, y - 0.130, 0.080, 0.100), y - 0.130)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, -0.400, 0.815, -0.400, 0.815), _reach(p, y, -0.470, 0.820, -0.470, 0.820)), 0.014) + 1.2 * _past(np.minimum(np.abs(y - 0.880 + 0.200 * (p + 0.470)), np.abs(y - 0.900 - 0.300 * (p + 0.470))), 0.008) * _past(_oval(p + 0.470, y - 0.890, 0.090, 0.050), 0) + 1 * _past(np.minimum(_oval(p + 0.560, y - 0.060, 0.300, 0.062), np.minimum(_oval(p + 0.560, y - 0.160, 0.240, 0.058), _oval(p + 0.560, y - 0.250, 0.180, 0.054))), -0.018) * _past(0.900, np.sin(46 * p)) + 1.2 * _past(np.minimum(_reach(p, y, -0.240, 0.729, -0.240, 0.729), np.minimum(_reach(p, y, -0.180, 0.703, -0.180, 0.703), _reach(p, y, -0.120, 0.676, -0.120, 0.676))), 0.010) + 1.2 * _past(np.maximum(np.abs(p - 0.480) - 0.160 - 0.200 * y, np.abs(y - 0.150) - 0.130), 0) * _past(0.900, np.maximum(np.abs(np.sin(22 * p + 22 * y)), np.abs(np.sin(22 * p - 22 * y)))) + 1.4 * _past(np.minimum(_reach(p, y, 0.415, 0.800, 0.415, 0.800), _reach(p, y, 0.465, 0.800, 0.465, 0.800)), 0.011) + 1.1 * _past(np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.690, 0.990 * p - 0.141 * y - 0.387), 0 - 0.973 * p - 0.232 * y + 0.559), 0) + 1.2 * _past(np.minimum(_reach(p, y, 0.080, 0.780, 0.080, 0.780), np.minimum(_reach(p, y, 0.160, 0.880, 0.160, 0.880), _reach(p, y, 0.060, 0.960, 0.060, 0.960))), 0.018)
        return d, lamp
    if kind == 301:                                             # a dragon doing the candles, and a birthday that is nearly over
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p - 0.500) - 0.300, np.abs(y - 0.190) - 0.024), np.minimum(np.maximum(np.abs(p - 0.500) - 0.030, np.abs(y - 0.090) - 0.090), np.minimum(np.maximum(np.abs(p - 0.500) - 0.220, np.abs(y - 0.300) - 0.090), np.maximum(np.abs(p - 0.500) - 0.140, np.abs(y - 0.460) - 0.074))))
        q = np.minimum(q, np.minimum(np.minimum(np.maximum(np.abs(p - 0.400) - 0.012, np.abs(y - 0.590) - 0.060), np.maximum(np.abs(p - 0.500) - 0.012, np.abs(y - 0.590) - 0.060)), np.maximum(np.abs(p - 0.600) - 0.012, np.abs(y - 0.590) - 0.060)))
        v = np.minimum(_oval(p + 0.580, y - 0.300, 0.220, 0.260), np.minimum(_reach(p, y, -0.500, 0.460, -0.420, 0.700) - 0.090, np.minimum(_oval(p + 0.340, y - 0.800, 0.130, 0.090), np.minimum(_reach(p, y, -0.280, 0.780, -0.160, 0.750) - 0.056, np.minimum(np.maximum(np.maximum(0.394 * p - 0.919 * y + 0.938, 0.607 * p + 0.794 * y - 0.478), 0 - 0.848 * p - 0.530 * y + 0.089), np.maximum(np.maximum(0 - 0.141 * p - 0.990 * y + 0.813, 0.817 * p + 0.577 * y - 0.275), 0 - 0.954 * p - 0.298 * y - 0.065))))))
        v = np.minimum(v, np.minimum(np.minimum(np.maximum(np.maximum(0.625 * p - 0.781 * y + 0.762, 0.762 * p + 0.648 * y + 0.034), 0 - 0.894 * p - 0.447 * y - 0.340), np.maximum(np.maximum(0.581 * p - 0.814 * y + 0.749, 0.430 * p + 0.903 * y - 0.229), 0 - 0.731 * p - 0.682 * y - 0.225)), np.minimum(np.minimum(_reach(p, y, -0.740, 0.160, -0.880, 0.080), _reach(p, y, -0.880, 0.080, -0.970, 0.240)) - 0.040, np.minimum(_oval(p + 0.440, y - 0.050, 0.120, 0.050), _reach(p, y, -0.440, 0.400, -0.300, 0.440) - 0.030))))
        t = np.minimum(_oval(p - 0.880, y - 0.420, 0.054, 0.062), np.minimum(_reach(p, y, 0.890, 0.340, 0.900, 0.210) - 0.058, np.minimum(np.minimum(_reach(p, y, 0.880, 0.180, 0.870, 0.030), _reach(p, y, 0.920, 0.180, 0.930, 0.030)) - 0.026, np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.470, 0.974 * p + 0.225 * y - 1.002), 0 - 0.933 * p + 0.359 * y + 0.615), np.minimum(_reach(p, y, 0.860, 0.330, 0.810, 0.390), _reach(p, y, 0.810, 0.390, 0.850, 0.430)) - 0.020))))
        t = np.minimum(t, np.minimum(_reach(p, y, -0.120, 0.750, 0.300, 0.680), np.minimum(_reach(p, y, -0.120, 0.730, 0.320, 0.640), _reach(p, y, -0.120, 0.765, 0.260, 0.750))) - 0.014)
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, -0.110, 0.750, 0.290, 0.680), np.minimum(_reach(p, y, -0.110, 0.730, 0.310, 0.640), _reach(p, y, -0.110, 0.765, 0.250, 0.750))), 0.013) + 1.5 * _past(np.minimum(_oval(p - 0.400, y - 0.690, 0.020, 0.038), np.minimum(_oval(p - 0.500, y - 0.690, 0.020, 0.038), _oval(p - 0.600, y - 0.690, 0.020, 0.038))), 0) + 1.4 * _past(_reach(p, y, -0.330, 0.830, -0.330, 0.830), 0.017) + 1.2 * _past(_reach(p, y, -0.170, 0.775, -0.170, 0.775), 0.010) + 1.1 * _past(np.minimum(np.abs(_oval(p + 0.500, y - 0.220, 0.120, 0.080)), np.minimum(np.abs(_oval(p + 0.500, y - 0.320, 0.120, 0.080)), np.abs(_oval(p + 0.500, y - 0.420, 0.110, 0.070)))), 0.008) * _past(-0.520, p) + 1.2 * _past(np.abs(p - 0.500), 0.200) * _past(np.abs(y - 0.340 - 0.016 * np.sin(40 * p)), 0.009) + 1.2 * _past(np.abs(p - 0.500), 0.125) * _past(np.abs(y - 0.490 - 0.014 * np.sin(50 * p)), 0.008) + 1.4 * _past(np.minimum(_reach(p, y, 0.862, 0.430, 0.862, 0.430), _reach(p, y, 0.896, 0.430, 0.896, 0.430)), 0.009) + 1.2 * _past(_oval(p - 0.876, y - 0.396, 0.013, 0.015), 0) + 1.1 * _past(_reach(p, y, 0.890, 0.600, 0.890, 0.600), 0.018)
        return d, lamp
    if kind == 302:                                             # a van with ices, and the penguins, who have been here for some time
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.480) - 0.420, np.abs(y - 0.400) - 0.280), np.minimum(np.maximum(np.abs(p + 0.480) - 0.440, np.abs(y - 0.700) - 0.030), np.minimum(np.minimum(_reach(p, y, -0.740, 0.090, -0.740, 0.090), _reach(p, y, -0.240, 0.090, -0.240, 0.090)) - 0.090, np.minimum(np.maximum(np.maximum(0 - 1.000 * p + 0.000 * y - 0.060, 0.000 * p - 1.000 * y + 0.120), 0.964 * p + 0.268 * y - 0.071), np.maximum(np.abs(p + 0.480) - 0.430, np.abs(y - 0.140) - 0.024)))))
        v = np.minimum(np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.880, 0.894 * p - 0.447 * y + 0.742), 0 - 0.894 * p - 0.447 * y - 0.116), np.minimum(_reach(p, y, -0.480, 0.930, -0.480, 0.930) - 0.090, _reach(p, y, -0.480, 1.030, -0.480, 1.030) - 0.056))
        v = np.minimum(v, np.minimum(np.maximum(np.abs(p + 0.560) - 0.250, np.abs(y - 0.600) - 0.018), _oval(p + 0.560, y - 0.340, 0.260, 0.014)))
        t = np.minimum(np.minimum(_oval(p - 0.180, y - 0.190, 0.080, 0.180), _reach(p, y, 0.170, 0.390, 0.170, 0.390) - 0.058), np.minimum(np.minimum(_oval(p - 0.400, y - 0.180, 0.076, 0.170), _reach(p, y, 0.390, 0.370, 0.390, 0.370) - 0.056), np.minimum(np.minimum(_oval(p - 0.620, y - 0.190, 0.080, 0.180), _reach(p, y, 0.610, 0.390, 0.610, 0.390) - 0.058), np.minimum(_oval(p - 0.860, y - 0.110, 0.052, 0.100), _reach(p, y, 0.856, 0.230, 0.856, 0.230) - 0.042))))
        t = np.minimum(t, np.minimum(np.minimum(np.maximum(np.maximum(1.000 * p + 0.000 * y - 0.126, 0 - 0.259 * p - 0.966 * y + 0.390), 0 - 0.408 * p + 0.913 * y - 0.323), np.maximum(np.maximum(1.000 * p + 0.000 * y - 0.346, 0 - 0.259 * p - 0.966 * y + 0.428), 0 - 0.408 * p + 0.913 * y - 0.215)), np.minimum(np.maximum(np.maximum(1.000 * p + 0.000 * y - 0.566, 0 - 0.259 * p - 0.966 * y + 0.504), 0 - 0.408 * p + 0.913 * y - 0.144), np.maximum(np.maximum(1.000 * p + 0.000 * y - 0.824, 0 - 0.287 * p - 0.958 * y + 0.444), 0 - 0.410 * p + 0.912 * y + 0.114))))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.130, 0.260, 0.050, 0.360), _reach(p, y, 0.460, 0.240, 0.500, 0.150)) - 0.022, np.minimum(_reach(p, y, 0.680, 0.280, 0.780, 0.180) - 0.022, np.minimum(np.minimum(_oval(p - 0.160, y - 0.016, 0.070, 0.018), _oval(p - 0.380, y - 0.016, 0.070, 0.018)), np.minimum(_oval(p - 0.600, y - 0.016, 0.070, 0.018), _oval(p - 0.850, y - 0.014, 0.046, 0.016))))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.3 * _past(np.maximum(np.abs(p + 0.560) - 0.220, np.abs(y - 0.460) - 0.090), 0) * _past(0, np.minimum(_oval(p + 0.560, y - 0.480, 0.050, 0.056), _oval(p + 0.560, y - 0.370, 0.090, 0.060))) + 1.2 * _past(np.maximum(np.abs(p + 0.160) - 0.070, np.abs(y - 0.480) - 0.100), 0) + 1.2 * _past(np.maximum(np.abs(p + 0.480) - 0.400, np.abs(y - 0.210) - 0.018), 0) * _past(0, np.sin(40 * p)) + 1.2 * _past(np.minimum(_reach(p, y, -0.740, 0.090, -0.740, 0.090), _reach(p, y, -0.240, 0.090, -0.240, 0.090)), 0.036) + 1.3 * _past(_reach(p, y, -0.480, 1.030, -0.480, 1.030), 0.030) + 1 * _past(np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.870, 0.894 * p - 0.447 * y + 0.756), 0 - 0.894 * p - 0.447 * y - 0.103), 0) * _past(0.850, np.maximum(np.abs(np.sin(40 * p + 40 * y)), np.abs(np.sin(40 * p - 40 * y)))) + 1.1 * _past(np.minimum(_oval(p - 0.160, y - 0.170, 0.046, 0.130), np.minimum(_oval(p - 0.380, y - 0.160, 0.044, 0.120), np.minimum(_oval(p - 0.600, y - 0.170, 0.046, 0.130), _oval(p - 0.846, y - 0.100, 0.030, 0.070)))), 0) + 1.4 * _past(np.minimum(_reach(p, y, 0.150, 0.402, 0.150, 0.402), np.minimum(_reach(p, y, 0.370, 0.382, 0.370, 0.382), np.minimum(_reach(p, y, 0.590, 0.402, 0.590, 0.402), _reach(p, y, 0.840, 0.240, 0.840, 0.240)))), 0.011)
        return d, lamp
    if kind == 303:                                             # a giraffe going under the bar, and the two who are holding it
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.maximum(np.abs(p + 0.300) - 0.018, np.abs(y - 0.400) - 0.400), np.maximum(np.abs(p - 0.360) - 0.018, np.abs(y - 0.400) - 0.400)), np.minimum(_reach(p, y, -0.360, 0.560, 0.420, 0.560) - 0.016, np.minimum(np.maximum(np.abs(p + 0.300) - 0.070, np.abs(y - 0.014) - 0.014), np.maximum(np.abs(p - 0.360) - 0.070, np.abs(y - 0.014) - 0.014))))
        v = np.minimum(_oval(p + 0.020, y - 0.330, 0.230, 0.110), np.minimum(_reach(p, y, 0.140, 0.360, 0.420, 0.380) - 0.066, np.minimum(_reach(p, y, 0.420, 0.380, 0.640, 0.300) - 0.054, np.minimum(_oval(p - 0.700, y - 0.280, 0.080, 0.054), _reach(p, y, 0.740, 0.260, 0.790, 0.230) - 0.036))))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.680, 0.330, 0.650, 0.400), _reach(p, y, 0.710, 0.330, 0.700, 0.410)) - 0.011, np.minimum(np.minimum(_reach(p, y, -0.180, 0.290, -0.420, 0.300), _reach(p, y, -0.420, 0.300, -0.480, 0.030)), np.minimum(_reach(p, y, -0.140, 0.260, -0.360, 0.200), _reach(p, y, -0.360, 0.200, -0.400, 0.030))) - 0.030))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.100, 0.280, 0.040, 0.140), _reach(p, y, 0.040, 0.140, 0.120, 0.030)), np.minimum(_reach(p, y, 0.160, 0.300, 0.200, 0.160), _reach(p, y, 0.200, 0.160, 0.260, 0.030))) - 0.028)
        t = np.minimum(_oval(p + 0.620, y - 0.720, 0.062, 0.072), np.minimum(np.maximum(np.maximum(0 - 0.944 * p + 0.330 * y - 0.803, 0.000 * p - 1.000 * y + 0.260), 0.958 * p + 0.287 * y + 0.404), np.minimum(np.minimum(_reach(p, y, -0.660, 0.260, -0.660, 0.030), _reach(p, y, -0.590, 0.260, -0.590, 0.030)) - 0.030, np.minimum(_reach(p, y, -0.600, 0.600, -0.380, 0.560) - 0.026, np.maximum(np.abs(p + 0.620) - 0.110, np.abs(y - 0.785) - 0.012)))))
        t = np.minimum(t, np.minimum(_oval(p - 0.560, y - 0.780, 0.062, 0.072), np.minimum(_reach(p, y, 0.570, 0.680, 0.580, 0.500) - 0.070, np.minimum(_reach(p, y, 0.550, 0.650, 0.420, 0.560) - 0.026, np.maximum(np.abs(p - 0.880) - 0.080, np.abs(y - 0.260) - 0.040)))))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.560, 0.460, 0.550, 0.030), _reach(p, y, 0.610, 0.460, 0.620, 0.030)) - 0.030, np.minimum(np.maximum(np.abs(p - 0.880) - 0.070, np.abs(y - 0.110) - 0.110), np.minimum(_oval(p - 0.880, y - 0.420, 0.044, 0.050), _reach(p, y, -0.880, 0.080, -0.880, 0.080) - 0.080))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.350, 0.560, 0.410, 0.560), 0.009) * _past(0, np.sin(40 * p)) + 1.4 * _past(_reach(p, y, 0.705, 0.296, 0.705, 0.296), 0.012) + 1.1 * _past(np.minimum(np.minimum(_oval(p + 0.120, y - 0.340, 0.034, 0.030), _oval(p + 0.020, y - 0.360, 0.034, 0.030)), np.minimum(_oval(p - 0.080, y - 0.330, 0.034, 0.030), np.minimum(_oval(p + 0.050, y - 0.290, 0.030, 0.024), np.minimum(_oval(p - 0.220, y - 0.370, 0.030, 0.026), np.minimum(_oval(p - 0.330, y - 0.375, 0.026, 0.024), np.minimum(_oval(p - 0.440, y - 0.370, 0.024, 0.022), _oval(p - 0.540, y - 0.335, 0.022, 0.020))))))), 0) + 1.3 * _past(_reach(p, y, -0.590, 0.735, -0.590, 0.735), 0.011) + 1.3 * _past(_reach(p, y, 0.526, 0.795, 0.526, 0.795), 0.011) + 1.1 * _past(np.maximum(np.abs(p + 0.630) - 0.060, np.abs(y - 0.360) - 0.010), 0) + 1.2 * _past(np.maximum(np.abs(p - 0.880) - 0.050, np.abs(y - 0.110) - 0.012), 0) + 1.1 * _past(np.maximum(np.abs(p - 0.580) - 0.050, np.abs(np.abs(y - 0.590) - 0.030) - 0.008), 0)
        return d, lamp
    if kind == 304:                                             # a tortoise who has been going a little fast, and a policeman with his notebook out
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(_oval(p - 0.300, y - 0.240, 0.480, 0.480), 0.220 - y), np.maximum(np.abs(p - 0.300) - 0.500, np.abs(y - 0.215) - 0.030))
        v = np.minimum(_reach(p, y, -0.140, 0.250, -0.280, 0.420) - 0.066, _oval(p + 0.330, y - 0.490, 0.120, 0.094))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.020, 0.190, -0.060, 0.050), _reach(p, y, 0.620, 0.190, 0.660, 0.050)) - 0.070, np.maximum(np.maximum(0 - 1.000 * p + 0.000 * y + 0.780, 0 - 0.124 * p - 0.992 * y + 0.265), 0.530 * p + 0.848 * y - 0.625)))
        v = np.minimum(v, np.minimum(np.maximum(np.abs(p + 0.330) - 0.130, np.abs(y - 0.574) - 0.014), np.maximum(_oval(p + 0.310, y - 0.570, 0.094, 0.090), 0.570 - y)))
        t = np.minimum(_oval(p + 0.760, y - 0.830, 0.062, 0.074), np.minimum(np.maximum(_oval(p + 0.760, y - 0.880, 0.074, 0.130), 0.880 - y), np.maximum(np.abs(p + 0.750) - 0.100, np.abs(y - 0.884) - 0.014)))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p + 0.760) - 0.110 + 0.050 * (y - 0.400), np.abs(y - 0.560) - 0.200), np.minimum(_reach(p, y, -0.820, 0.380, -0.830, 0.030), _reach(p, y, -0.710, 0.380, -0.690, 0.030)) - 0.044))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, -0.670, 0.720, -0.560, 0.600), _reach(p, y, -0.560, 0.600, -0.500, 0.720)) - 0.030, np.maximum(np.abs(p + 0.480) - 0.070, np.abs(y - 0.760) - 0.050)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.2 * _past(np.abs(_oval(p - 0.300, y - 0.240, 0.360, 0.360)), 0.007) * _past(0.250, y) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, 0.300, 0.600, 0.300, 0.710), _reach(p, y, 0.080, 0.500, 0.000, 0.590)), np.minimum(_reach(p, y, 0.520, 0.500, 0.600, 0.590), np.minimum(_reach(p, y, 0.200, 0.590, 0.200, 0.260), _reach(p, y, 0.400, 0.590, 0.400, 0.260)))), 0.008) * _past(0.250, y) + 1.3 * _past(_reach(p, y, -0.365, 0.510, -0.365, 0.510), 0.014) + 1 * _past(_reach(p, y, -0.430, 0.450, -0.340, 0.446), 0.007) + 1.3 * _past(np.maximum(np.abs(p - 0.300) - 0.110, np.abs(y - 0.420) - 0.060), 0) + 1.3 * _past(np.minimum(np.minimum(_reach(p, y, -0.760, 0.690, -0.760, 0.690), _reach(p, y, -0.760, 0.600, -0.760, 0.600)), np.minimum(_reach(p, y, -0.760, 0.510, -0.760, 0.510), _reach(p, y, -0.755, 0.950, -0.755, 0.950))), 0.013) + 1.2 * _past(np.minimum(_reach(p, y, -0.520, 0.780, -0.440, 0.780), _reach(p, y, -0.520, 0.750, -0.460, 0.750)), 0.007) + 1.2 * _past(np.maximum(np.abs(p + 0.760) - 0.110, np.abs(y - 0.450) - 0.012), 0)
        return d, lamp
    if kind == 305:                                             # a wolf, quite out of breath, and a house that turns out to be brick
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p - 0.540) - 0.340, np.abs(y - 0.250) - 0.250), np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.480, 0.651 * p + 0.759 * y - 0.989), 0 - 0.651 * p + 0.759 * y - 0.286), np.maximum(np.abs(p - 0.760) - 0.050, np.abs(y - 0.740) - 0.150)))
        v = np.minimum(_oval(p + 0.560, y - 0.400, 0.150, 0.230), np.minimum(_oval(p + 0.480, y - 0.720, 0.130, 0.110), _reach(p, y, -0.420, 0.700, -0.220, 0.690) - 0.052))
        v = np.minimum(v, np.minimum(np.minimum(np.maximum(np.maximum(0.414 * p - 0.910 * y + 0.953, 0.707 * p + 0.707 * y - 0.226), 0 - 0.988 * p - 0.156 * y - 0.482), np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.800, 0.884 * p + 0.468 * y - 0.012), 0 - 0.985 * p + 0.174 * y - 0.661)), np.minimum(_reach(p, y, -0.520, 0.600, -0.540, 0.540) - 0.090, np.minimum(_reach(p, y, -0.700, 0.300, -0.860, 0.200), _reach(p, y, -0.860, 0.200, -0.940, 0.360)) - 0.052)))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.620, 0.260, -0.560, 0.140), _reach(p, y, -0.560, 0.140, -0.640, 0.030)), np.minimum(_reach(p, y, -0.500, 0.260, -0.420, 0.140), _reach(p, y, -0.420, 0.140, -0.460, 0.030))) - 0.050)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.460, 0.520, -0.340, 0.370), _reach(p, y, -0.340, 0.370, -0.410, 0.220)) - 0.036, np.minimum(_reach(p, y, -0.640, 0.036, -0.540, 0.036), _reach(p, y, -0.460, 0.036, -0.360, 0.036)) - 0.034))
        d = np.minimum(q, v)
        lamp = 1.4 * _past(np.maximum(np.abs(p - 0.400) - 0.080, np.abs(y - 0.310) - 0.080), 0) * _past(0.014, np.minimum(np.abs(p - 0.400), np.abs(y - 0.310))) + 1.2 * _past(np.maximum(np.abs(p - 0.680) - 0.080, np.abs(y - 0.180) - 0.180), 0) * _past(0.012, _reach(p, y, 0.730, 0.180, 0.730, 0.180)) + 1 * _past(np.minimum(np.minimum(_reach(p, y, 0.240, 0.440, 0.560, 0.440), _reach(p, y, 0.240, 0.160, 0.520, 0.160)), np.minimum(_reach(p, y, 0.240, 0.080, 0.520, 0.080), _reach(p, y, 0.800, 0.300, 0.860, 0.300))), 0.006) + 0.9 * _past(np.minimum(np.minimum(_reach(p, y, 0.340, 0.160, 0.340, 0.080), _reach(p, y, 0.460, 0.160, 0.460, 0.080)), np.minimum(_reach(p, y, 0.280, 0.080, 0.280, 0.010), _reach(p, y, 0.400, 0.080, 0.400, 0.010))), 0.006) + 1.3 * _past(_oval(p - 0.540, y - 0.620, 0.050, 0.050), 0) + 1.3 * _past(_reach(p, y, -0.440, 0.750, -0.440, 0.750), 0.014) + 1.1 * _past(np.minimum(_reach(p, y, -0.140, 0.690, 0.060, 0.680), np.minimum(_reach(p, y, -0.140, 0.730, 0.000, 0.770), _reach(p, y, -0.140, 0.650, 0.000, 0.600))), 0.010) + 1 * _past(_reach(p, y, -0.340, 0.670, -0.220, 0.662), 0.007)
        return d, lamp
    if kind == 306:                                             # a kangaroo with the gloves on, and somebody who had been told that it was a wallaby
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p - 0.480, y - 0.380, 0.180, 0.260), np.minimum(_reach(p, y, 0.440, 0.560, 0.360, 0.760) - 0.084, _oval(p - 0.310, y - 0.830, 0.110, 0.074)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.380, 0.880, 0.420, 1.000), _reach(p, y, 0.330, 0.890, 0.330, 1.010)) - 0.026, np.minimum(_reach(p, y, 0.600, 0.260, 0.800, 0.080), _reach(p, y, 0.800, 0.080, 1.000, 0.040)) - 0.060))
        q = np.minimum(q, np.minimum(_reach(p, y, 0.500, 0.220, 0.400, 0.100) - 0.080, np.minimum(_reach(p, y, 0.420, 0.060, 0.220, 0.040) - 0.040, np.minimum(_reach(p, y, 0.400, 0.600, 0.220, 0.540), _reach(p, y, 0.220, 0.540, 0.140, 0.660)) - 0.038)))
        q = np.minimum(q, np.minimum(_reach(p, y, 0.120, 0.700, 0.120, 0.700) - 0.080, np.minimum(_reach(p, y, 0.460, 0.560, 0.260, 0.420) - 0.036, _reach(p, y, 0.210, 0.400, 0.210, 0.400) - 0.074)))
        v = np.minimum(_oval(p + 0.500, y - 0.770, 0.066, 0.080), np.minimum(_reach(p, y, -0.540, 0.600, -0.580, 0.400) - 0.100, np.minimum(np.minimum(_reach(p, y, -0.560, 0.360, -0.440, 0.200), _reach(p, y, -0.440, 0.200, -0.500, 0.030)), np.minimum(_reach(p, y, -0.620, 0.340, -0.720, 0.200), _reach(p, y, -0.720, 0.200, -0.860, 0.060))) - 0.044))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.500, 0.620, -0.340, 0.580), _reach(p, y, -0.340, 0.580, -0.300, 0.720)) - 0.032, np.minimum(_reach(p, y, -0.290, 0.760, -0.290, 0.760) - 0.066, np.minimum(_reach(p, y, -0.580, 0.600, -0.700, 0.500) - 0.032, _reach(p, y, -0.700, 0.470, -0.700, 0.470) - 0.066))))
        t = np.minimum(np.minimum(np.abs(p + 0.960), np.abs(p - 0.960)) - 0.022, np.minimum(np.abs(y - 0.250), np.abs(y - 0.480)) - 0.008)
        t = np.maximum(t, y - 0.560)
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.3 * _past(_reach(p, y, 0.280, 0.845, 0.280, 0.845), 0.013) + 1.2 * _past(np.abs(_oval(p - 0.400, y - 0.330, 0.080, 0.090)), 0.008) * _past(y, 0.360) + 1.3 * _past(_oval(p - 0.400, y - 0.420, 0.042, 0.044), 0) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, 0.150, 0.640, 0.190, 0.660), _reach(p, y, 0.250, 0.440, 0.270, 0.390)), np.minimum(_reach(p, y, -0.340, 0.712, -0.270, 0.700), _reach(p, y, -0.660, 0.520, -0.720, 0.530))), 0.009) + 1.1 * _past(np.maximum(np.abs(p + 0.580) - 0.120, np.abs(y - 0.410) - 0.020), 0) + 1.3 * _past(_reach(p, y, -0.470, 0.780, -0.470, 0.780), 0.010) + 1 * _past(np.minimum(_reach(p, y, -0.060, 0.900, -0.020, 0.980), np.minimum(_reach(p, y, -0.120, 0.900, -0.180, 0.970), _reach(p, y, -0.100, 0.880, -0.090, 1.000))), 0.010) + 1 * _past(np.minimum(_reach(p, y, -0.960, 0.560, -0.960, 0.560), _reach(p, y, 0.960, 0.560, 0.960, 0.560)), 0.024)
        return d, lamp
    if kind == 307:                                             # a squirrel at the bank, paying in
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p - 0.420) - 0.500, np.abs(y - 0.180) - 0.180), np.maximum(np.abs(p - 0.420) - 0.540, np.abs(y - 0.385) - 0.026))
        q = np.minimum(q, np.minimum(np.maximum(np.minimum(np.abs(p - 0.060), np.abs(p - 0.780)) - 0.022, np.abs(y - 0.660) - 0.260), np.maximum(np.abs(p - 0.420) - 0.420, np.abs(y - 0.930) - 0.040)))
        t = np.minimum(_oval(p - 0.420, y - 0.700, 0.066, 0.080), np.minimum(np.maximum(np.abs(p - 0.420) - 0.130 + 0.200 * (y - 0.400), np.abs(y - 0.490) - 0.100), np.maximum(np.abs(p - 0.420) - 0.090, np.abs(y - 0.756) - 0.012)))
        t = np.minimum(t, np.minimum(_reach(p, y, 0.320, 0.560, 0.200, 0.440), _reach(p, y, 0.520, 0.560, 0.620, 0.440)) - 0.030)
        v = np.minimum(_oval(p + 0.420, y - 0.300, 0.140, 0.200), np.minimum(_oval(p + 0.320, y - 0.560, 0.120, 0.096), np.minimum(_reach(p, y, -0.240, 0.550, -0.200, 0.540) - 0.040, np.minimum(np.maximum(np.maximum(0.351 * p - 0.936 * y + 0.728, 0.878 * p + 0.479 * y - 0.013), 0 - 0.990 * p + 0.141 * y - 0.503), np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.640, 0.970 * p + 0.243 * y + 0.116), 0 - 0.949 * p + 0.316 * y - 0.534)))))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.520, 0.140, -0.780, 0.220), _reach(p, y, -0.780, 0.220, -0.800, 0.560)), _reach(p, y, -0.800, 0.560, -0.660, 0.740)) - 0.110)
        v = np.minimum(v, np.minimum(_reach(p, y, -0.500, 0.060, -0.300, 0.050) - 0.050, np.minimum(_reach(p, y, -0.360, 0.400, -0.180, 0.440) - 0.032, np.minimum(_oval(p + 0.080, y - 0.480, 0.052, 0.062), np.maximum(_oval(p + 0.080, y - 0.520, 0.066, 0.044), 0.510 - y)))))
        v = np.minimum(v, np.maximum(np.abs(p + 0.420) - 0.060, np.abs(y - 0.040) - 0))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.3 * _past(_reach(p, y, -0.290, 0.580, -0.290, 0.580), 0.015) + 1.1 * _past(np.abs(_oval(p + 0.700, y - 0.640, 0.080, 0.070)), 0.009) + 1 * _past(_reach(p, y, -0.790, 0.250, -0.810, 0.500), 0.008) + 1 * _past(_reach(p, y, -0.132, 0.516, -0.028, 0.516), 0.007) + 1.2 * _past(np.maximum(np.abs(p - 0.420) - 0.200, np.abs(y - 0.930) - 0.018), 0) * _past(0.012, np.abs(np.abs(p - 0.420) - 0.100)) + 1.1 * _past(np.maximum(np.abs(p - 0.420) - 0.330, np.abs(y - 0.180) - 0.120), 0) * _past(0.310, np.maximum(np.abs(p - 0.420), y * 1 + 0.030)) + 1.2 * _past(np.minimum(_reach(p, y, 0.395, 0.710, 0.395, 0.710), _reach(p, y, 0.445, 0.710, 0.445, 0.710)), 0.010) + 1.1 * _past(np.minimum(_reach(p, y, 0.420, 0.560, 0.420, 0.560), np.minimum(_reach(p, y, 0.420, 0.500, 0.420, 0.500), _reach(p, y, 0.420, 0.440, 0.420, 0.440))), 0.010) + 1.3 * _past(np.maximum(np.abs(p - 0.420) - 0.090, np.abs(y - 0.180) - 0.050), 0) + 1.1 * _past(np.minimum(_oval(p - 0.840, y - 0.440, 0.040, 0.012), np.minimum(_oval(p - 0.840, y - 0.470, 0.040, 0.012), _oval(p - 0.840, y - 0.500, 0.040, 0.012))), 0)
        return d, lamp
    if kind == 308:                                             # a vulture with a napkin on, and somebody who is only having a rest
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(_reach(p, y, 0.560, 0.000, 0.600, 0.360), _reach(p, y, 0.600, 0.360, 0.780, 0.560)) - 0.034, np.minimum(np.minimum(_reach(p, y, 0.600, 0.360, 0.420, 0.420), _reach(p, y, 0.420, 0.420, 0.180, 0.430)), _reach(p, y, 0.780, 0.560, 0.820, 0.720)) - 0.026)
        q = np.minimum(q, _reach(p, y, 0.600, 0.360, 0.560, 0.480) - 0.018)
        v = np.minimum(_oval(p - 0.330, y - 0.660, 0.170, 0.200), np.minimum(_oval(p - 0.360, y - 0.760, 0.200, 0.110), np.minimum(_reach(p, y, 0.420, 0.560, 0.520, 0.440) - 0.060, _reach(p, y, 0.260, 0.800, 0.120, 0.790) - 0.040)))
        v = np.minimum(v, np.minimum(_oval(p - 0.060, y - 0.800, 0.080, 0.066), np.minimum(np.maximum(np.maximum(0.990 * p - 0.141 * y + 0.119, 0.287 * p - 0.958 * y + 0.740), 0 - 0.673 * p + 0.740 * y - 0.622), np.minimum(_reach(p, y, 0.280, 0.480, 0.270, 0.440), _reach(p, y, 0.370, 0.480, 0.370, 0.440)) - 0.024)))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.200, 0.620, 0.060, 0.580), _reach(p, y, 0.060, 0.580, 0.040, 0.660)) - 0.026, np.minimum(_reach(p, y, 0.040, 0.560, 0.020, 0.780) - 0.013, np.maximum(np.maximum(np.abs(p - 0.020) - 0.034, np.abs(y - 0.810) - 0.040), -np.maximum(np.abs(p - 0.020) - 0.010, 0.800 - y)))))
        t = np.minimum(_oval(p + 0.820, y - 0.170, 0.076, 0.070), np.minimum(_reach(p, y, -0.660, 0.130, -0.420, 0.120) - 0.090, np.minimum(np.minimum(_reach(p, y, -0.360, 0.110, -0.180, 0.300), _reach(p, y, -0.180, 0.300, -0.060, 0.050)), _reach(p, y, -0.360, 0.090, 0.060, 0.070)) - 0.046))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p + 0.780) - 0.130, np.abs(y - 0.244) - 0.012), np.maximum(_oval(p + 0.780, y - 0.244, 0.080, 0.110), 0.244 - y)))
        t = np.minimum(t, np.minimum(_reach(p, y, 0.060, 0.080, 0.080, 0.160) - 0.034, np.maximum(np.abs(y - 0.012) - 0.022, np.abs(p) - 0.980)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.040, 0.815, 0.040, 0.815), 0.013) + 1.3 * _past(np.maximum(np.maximum(0.164 * p + 0.986 * y - 0.773, 0.894 * p - 0.447 * y + 0.098), 0 - 0.989 * p - 0.148 * y + 0.251), 0) + 1 * _past(np.minimum(_reach(p, y, 0.300, 0.780, 0.460, 0.600), np.minimum(_reach(p, y, 0.360, 0.800, 0.500, 0.640), _reach(p, y, 0.260, 0.740, 0.420, 0.560))), 0.007) * _past(0.250, p) + 1.1 * _past(np.minimum(_reach(p, y, -0.900, 0.170, -0.840, 0.170), _reach(p, y, -0.560, 0.170, -0.500, 0.060)), 0.009) + 1 * _past(np.minimum(_reach(p, y, -0.700, 0.420, -0.620, 0.420), np.minimum(_reach(p, y, -0.620, 0.420, -0.700, 0.340), _reach(p, y, -0.700, 0.340, -0.620, 0.340))), 0.010) + 1 * _past(np.minimum(_reach(p, y, -0.560, 0.600, -0.460, 0.600), np.minimum(_reach(p, y, -0.460, 0.600, -0.560, 0.500), _reach(p, y, -0.560, 0.500, -0.460, 0.500))), 0.010)
        return d, lamp
    if kind == 309:                                             # a spider on the rug, and two people up on the one chair
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p - 0.480) - 0.200, np.abs(y - 0.330) - 0.028), np.minimum(np.minimum(np.abs(p - 0.310), np.abs(p - 0.650)) - 0.026, 9))
        q = np.maximum(q, y - 0.360)
        q = np.minimum(q, np.minimum(np.maximum(np.abs(p - 0.650) - 0.026, np.abs(y - 0.460) - 0.160), np.maximum(np.abs(p - 0.310) - 0.340, np.abs(y - 0.170) - 0)))
        v = np.minimum(_oval(p - 0.400, y - 0.890, 0.054, 0.066), np.minimum(np.maximum(np.maximum(0 - 0.954 * p + 0.301 * y + 0.116, 0.000 * p - 1.000 * y + 0.470), 0.961 * p + 0.278 * y - 0.611), np.minimum(_reach(p, y, 0.360, 0.480, 0.360, 0.380), _reach(p, y, 0.430, 0.480, 0.430, 0.380)) - 0.026))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.380, 0.780, 0.240, 0.820), _reach(p, y, 0.240, 0.820, 0.180, 0.960)) - 0.024, np.minimum(_reach(p, y, 0.330, 0.600, 0.300, 0.560) - 0.030, np.maximum(np.abs(p - 0.400) - 0.046, np.abs(y - 0.950) - 0.020))))
        t = np.minimum(_oval(p - 0.570, y - 0.920, 0.056, 0.066), np.minimum(_reach(p, y, 0.570, 0.780, 0.570, 0.600) - 0.074, np.minimum(_reach(p, y, 0.540, 0.580, 0.530, 0.380), _reach(p, y, 0.600, 0.580, 0.600, 0.380)) - 0.032))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.620, 0.800, 0.780, 0.840), _reach(p, y, 0.780, 0.840, 0.800, 1.000)) - 0.026, np.minimum(_reach(p, y, 0.800, 0.960, 0.940, 0.780) - 0.016, np.maximum(np.abs(p - 0.945) - 0.040, np.abs(y - 0.750) - 0.060))))
        b = np.abs(p + 0.460)
        s = np.minimum(_oval(b, y - 0.220, 0.150, 0.120), _oval(b, y - 0.350, 0.086, 0.070))
        s = np.minimum(s, np.minimum(np.minimum(_reach(b, y, 0.080, 0.260, 0.260, 0.500), _reach(b, y, 0.260, 0.500, 0.380, 0.020)), np.minimum(_reach(b, y, 0.080, 0.230, 0.240, 0.340), _reach(b, y, 0.240, 0.340, 0.300, 0.020))) - 0.018)
        s = np.minimum(s, np.minimum(np.minimum(_reach(b, y, 0.080, 0.300, 0.200, 0.640), _reach(b, y, 0.200, 0.640, 0.480, 0.060)), np.minimum(_reach(b, y, 0.080, 0.190, 0.180, 0.220), _reach(b, y, 0.180, 0.220, 0.200, 0.020))) - 0.018)
        d = np.minimum(np.minimum(np.minimum(q, v), np.minimum(t, s)), np.maximum(np.abs(p + 0.460) - 0.520, np.abs(y - 0.012) - 0.020))
        lamp = 1.4 * _past(np.minimum(_reach(b, y, 0.032, 0.370, 0.032, 0.370), _reach(b, y, 0.066, 0.350, 0.066, 0.350)), 0.013) + 1.1 * _past(np.abs(_oval(b, y - 0.200, 0.070, 0.060)), 0.008) + 1 * _past(_reach(b, y, 0.000, 0.312, 0.030, 0.318), 0.007) + 1.2 * _past(np.minimum(_reach(p, y, 0.380, 0.900, 0.380, 0.900), _reach(p, y, 0.420, 0.900, 0.420, 0.900)), 0.009) + 1.2 * _past(np.minimum(_oval(p - 0.400, y - 0.862, 0.014, 0.018), _oval(p - 0.570, y - 0.890, 0.014, 0.020)), 0) + 1.2 * _past(np.minimum(_reach(p, y, 0.550, 0.935, 0.550, 0.935), _reach(p, y, 0.590, 0.935, 0.590, 0.935)), 0.009) + 1 * _past(np.minimum(_reach(p, y, 0.320, 0.560, 0.470, 0.560), _reach(p, y, 0.300, 0.500, 0.480, 0.500)), 0.006) + 1.1 * _past(np.maximum(np.abs(np.abs(p + 0.460) - 0.420) - 0.030, np.abs(y - 0.012) - 0.010), 0)
        return d, lamp
    if kind == 310:                                             # a camel with everything on, and somebody who has one more straw
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p - 0.360, y - 0.440, 0.330, 0.150), np.minimum(_oval(p - 0.360, y - 0.580, 0.120, 0.110), np.minimum(np.minimum(_reach(p, y, 0.080, 0.420, -0.080, 0.440), _reach(p, y, -0.080, 0.440, -0.140, 0.680)) - 0.060, _reach(p, y, -0.140, 0.710, -0.270, 0.680) - 0.052)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.140, 0.360, 0.120, 0.020), _reach(p, y, 0.240, 0.360, 0.260, 0.020)), np.minimum(_reach(p, y, 0.500, 0.360, 0.480, 0.020), _reach(p, y, 0.620, 0.360, 0.640, 0.020))) - 0.036)
        q = np.minimum(q, np.minimum(_reach(p, y, 0.680, 0.480, 0.760, 0.300) - 0.018, np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.740, 0.992 * p + 0.124 * y - 0.022), 0 - 0.848 * p + 0.530 * y - 0.502)))
        v = np.minimum(np.maximum(np.abs(p - 0.360) - 0.300, np.abs(y - 0.690) - 0.050), np.minimum(np.maximum(np.abs(p - 0.260) - 0.160, np.abs(y - 0.810) - 0.066), np.minimum(np.maximum(np.abs(p - 0.530) - 0.090, np.abs(y - 0.800) - 0.056), _reach(p, y, 0.120, 0.920, 0.560, 0.920) - 0.042)))
        v = np.minimum(v, np.minimum(np.minimum(_oval(p - 0.120, y - 0.500, 0.080, 0.110), _oval(p - 0.620, y - 0.500, 0.080, 0.110)), np.minimum(np.maximum(np.abs(p - 0.360) - 0.050, np.abs(y - 0.985) - 0.024), np.maximum(np.maximum(0.124 * p - 0.992 * y + 0.660, 0.919 * p + 0.394 * y - 0.998), 0 - 0.848 * p + 0.530 * y + 0.117))))
        t = np.minimum(_oval(p + 0.700, y - 0.700, 0.066, 0.078), np.minimum(np.maximum(np.maximum(0 - 0.970 * p + 0.243 * y - 0.844, 0.000 * p - 1.000 * y + 0.040), 0.970 * p + 0.243 * y + 0.514), np.minimum(_oval(p + 0.700, y - 0.750, 0.096, 0.060), np.minimum(_reach(p, y, -0.780, 0.080, -0.780, 0.020), _reach(p, y, -0.630, 0.080, -0.630, 0.020)) - 0.030)))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, -0.680, 0.560, -0.520, 0.620), _reach(p, y, -0.520, 0.620, -0.420, 0.840)) - 0.028, np.minimum(_reach(p, y, -0.500, 0.860, -0.200, 0.920) - 0.009, _reach(p, y, -0.720, 0.540, -0.780, 0.360) - 0.026)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.3 * _past(_reach(p, y, -0.190, 0.720, -0.190, 0.720), 0.012) + 1 * _past(_reach(p, y, -0.310, 0.660, -0.230, 0.660), 0.007) + 1.1 * _past(np.minimum(_reach(p, y, 0.360, 0.640, 0.360, 0.740), np.minimum(_reach(p, y, 0.200, 0.740, 0.200, 0.880), _reach(p, y, 0.330, 0.740, 0.330, 0.880))), 0.008) + 1 * _past(np.minimum(_reach(p, y, 0.220, 0.880, 0.220, 0.960), _reach(p, y, 0.460, 0.880, 0.460, 0.960)), 0.007) + 1.2 * _past(np.minimum(np.maximum(np.abs(p - 0.120) - 0.040, np.abs(y - 0.520) - 0.010), np.maximum(np.abs(p - 0.620) - 0.040, np.abs(y - 0.520) - 0.010)), 0) + 1 * _past(np.minimum(_reach(p, y, 0.180, 0.460, 0.540, 0.460), _reach(p, y, 0.200, 0.420, 0.520, 0.420)), 0.007) + 1.2 * _past(np.minimum(_reach(p, y, -0.720, 0.710, -0.720, 0.710), _reach(p, y, -0.675, 0.710, -0.675, 0.710)), 0.009) + 1 * _past(_reach(p, y, -0.770, 0.380, -0.630, 0.380), 0.009) + 1.1 * _past(np.maximum(np.abs(p - 0.530) - 0.040, np.abs(y - 0.800) - 0.026), 0)
        return d, lamp
    if kind == 311:                                             # a peacock at the glass, and the hen, who has been ready since six
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        q = np.maximum(_oval(p - 0.300, y - 0.300, 0.620, 0.700), 0.240 - y)
        v = np.minimum(_oval(p - 0.240, y - 0.300, 0.110, 0.170), np.minimum(np.minimum(_reach(p, y, 0.200, 0.420, 0.160, 0.620), _reach(p, y, 0.160, 0.620, 0.120, 0.680)) - 0.046, np.minimum(np.maximum(np.maximum(1.000 * p + 0.000 * y - 0.080, 0 - 0.110 * p - 0.994 * y + 0.665), 0 - 0.486 * p + 0.874 * y - 0.591), np.minimum(_reach(p, y, 0.210, 0.160, 0.200, 0.020), _reach(p, y, 0.280, 0.160, 0.290, 0.020)) - 0.016)))
        v = np.minimum(v, np.minimum(_reach(p, y, 0.120, 0.020, 0.340, 0.020) - 0.018, 9))
        t = np.minimum(np.maximum(np.abs(p + 0.340) - 0.030, np.abs(y - 0.420) - 0.420), np.minimum(np.abs(_oval(p + 0.340, y - 0.560, 0.090, 0.340)) - 0.016, np.minimum(_reach(p, y, -0.340, 0.120, -0.460, 0.010), _reach(p, y, -0.340, 0.120, -0.220, 0.010)) - 0.022))
        s = np.minimum(_oval(p + 0.780, y - 0.240, 0.120, 0.090), np.minimum(_reach(p, y, -0.720, 0.280, -0.680, 0.400) - 0.036, np.minimum(_oval(p + 0.670, y - 0.430, 0.050, 0.046), np.minimum(np.maximum(np.maximum(0 - 1.000 * p + 0.000 * y - 0.630, 0.100 * p - 0.995 * y + 0.471), 0.447 * p + 0.894 * y - 0.112), np.maximum(np.maximum(0.832 * p + 0.555 * y + 0.588, 0 - 0.680 * p - 0.733 * y - 0.425), 0.573 * p + 0.819 * y + 0.292)))))
        s = np.minimum(s, np.minimum(np.minimum(_reach(p, y, -0.800, 0.160, -0.800, 0.020), _reach(p, y, -0.740, 0.160, -0.740, 0.020)) - 0.013, np.minimum(np.maximum(np.abs(p + 0.560) - 0.060, np.abs(y - 0.050) - 0.050), np.minimum(np.maximum(np.abs(p + 0.670) - 0.066, np.abs(y - 0.474) - 0.010), np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.470, 0.832 * p + 0.555 * y + 0.272), 0 - 1.000 * p + 0.000 * y - 0.700)))))
        d = np.minimum(np.minimum(q, v), np.minimum(t, s))
        a = 7 * np.arctan2(p - 0.300, y - 0.260)
        b = np.sqrt((p - 0.300) * (p - 0.300) + 0.740 * (y - 0.260) * (y - 0.260))
        lamp = 1.2 * _past(0.560, np.cos(a * 2)) * _past(np.abs(b - 0.500), 0.036) * _past(0.300, y) + 1 * _past(0.600, np.cos(a * 2)) * _past(np.abs(b - 0.360), 0.022) * _past(0.300, y) + 1 * _past(np.abs(v), 0.007) * _past(q, 0.010) + 1.3 * _past(_reach(p, y, 0.115, 0.695, 0.115, 0.695), 0.012) + 1.1 * _past(np.minimum(_reach(p, y, 0.150, 0.720, 0.200, 0.800), np.minimum(_reach(p, y, 0.150, 0.720, 0.150, 0.810), _reach(p, y, 0.150, 0.720, 0.100, 0.790))), 0.006) + 1.1 * _past(np.minimum(_reach(p, y, -0.380, 0.700, -0.320, 0.800), _reach(p, y, -0.380, 0.600, -0.300, 0.740)), 0.007) + 1.2 * _past(_reach(p, y, -0.660, 0.440, -0.660, 0.440), 0.009) + 1 * _past(np.abs(_oval(p + 0.790, y - 0.250, 0.060, 0.040)), 0.007) + 1.1 * _past(_reach(p, y, -0.590, 0.100, -0.530, 0.100), 0.012)
        return d, lamp
    if kind == 312:                                             # an owl with a blackboard, and three mice who are getting it all down
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.420) - 0.420, np.abs(y - 0.640) - 0.270), np.minimum(_reach(p, y, -0.720, 0.380, -0.820, 0.010), _reach(p, y, -0.120, 0.380, -0.020, 0.010)) - 0.024)
        v = np.minimum(_oval(p - 0.260, y - 0.440, 0.150, 0.230), np.minimum(_oval(p - 0.260, y - 0.700, 0.150, 0.120), np.minimum(np.maximum(np.maximum(0.555 * p - 0.832 * y + 0.544, 0.588 * p + 0.809 * y - 0.776), 0 - 0.990 * p - 0.141 * y + 0.233), np.maximum(np.maximum(0 - 0.555 * p - 0.832 * y + 0.832, 0 - 0.588 * p + 0.809 * y - 0.471), 0.990 * p - 0.141 * y - 0.281))))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.140, 0.500, 0.020, 0.560), _reach(p, y, 0.020, 0.560, -0.060, 0.680)) - 0.040, np.minimum(_reach(p, y, -0.060, 0.680, -0.180, 0.780) - 0.010, np.minimum(_reach(p, y, 0.380, 0.480, 0.420, 0.300) - 0.044, np.minimum(_reach(p, y, 0.210, 0.230, 0.200, 0.180), _reach(p, y, 0.310, 0.230, 0.320, 0.180)) - 0.022))))
        v = np.minimum(v, np.minimum(np.maximum(np.abs(p - 0.260) - 0.130, np.abs(y - 0.080) - 0.080), np.minimum(np.maximum(np.abs(p - 0.260) - 0.180, np.abs(y - 0.832) - 0.012), np.maximum(np.abs(p - 0.260) - 0.090, np.abs(y - 0.860) - 0.030))))
        t = np.minimum(np.minimum(_oval(p - 0.560, y - 0.110, 0.060, 0.090), np.minimum(_oval(p - 0.560, y - 0.230, 0.050, 0.044), np.minimum(_reach(p, y, 0.520, 0.280, 0.520, 0.280), _reach(p, y, 0.600, 0.280, 0.600, 0.280)) - 0.032)), np.minimum(_oval(p - 0.740, y - 0.110, 0.060, 0.090), np.minimum(_oval(p - 0.740, y - 0.230, 0.050, 0.044), np.minimum(_reach(p, y, 0.700, 0.280, 0.700, 0.280), _reach(p, y, 0.780, 0.280, 0.780, 0.280)) - 0.032)))
        t = np.minimum(t, np.minimum(_oval(p - 0.920, y - 0.110, 0.060, 0.090), np.minimum(_oval(p - 0.920, y - 0.230, 0.050, 0.044), np.minimum(_reach(p, y, 0.880, 0.280, 0.880, 0.280), _reach(p, y, 0.960, 0.280, 0.960, 0.280)) - 0.032)))
        t = np.minimum(t, np.minimum(_reach(p, y, 0.500, 0.130, 0.470, 0.150), np.minimum(_reach(p, y, 0.680, 0.130, 0.650, 0.150), _reach(p, y, 0.860, 0.130, 0.830, 0.150))) - 0.024)
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1 * _past(np.abs(np.maximum(np.abs(p + 0.420) - 0.390, np.abs(y - 0.640) - 0.240)), 0.006) + 1.3 * _past(np.minimum(np.minimum(np.abs(_oval(p + 0.660, y - 0.720, 0.060, 0.070)), _reach(p, y, -0.560, 0.720, -0.500, 0.720)), np.minimum(_reach(p, y, -0.530, 0.690, -0.530, 0.750), np.minimum(np.abs(_oval(p + 0.400, y - 0.720, 0.060, 0.070)), np.minimum(_reach(p, y, -0.310, 0.735, -0.250, 0.735), _reach(p, y, -0.310, 0.705, -0.250, 0.705))))), 0.009) + 1.2 * _past(np.minimum(_oval(p + 0.600, y - 0.500, 0.090, 0.034), np.minimum(np.maximum(np.maximum(0 - 0.447 * p + 0.894 * y - 0.680, 1.000 * p + 0.000 * y + 0.460), 0 - 0.447 * p - 0.894 * y + 0.215), np.abs(_oval(p + 0.280, y - 0.520, 0.080, 0.060)))), 0.007) + 1.3 * _past(np.abs(_reach(np.abs(p - 0.260), y, 0.064, 0.720, 0.064, 0.720)), 0.040) * _past(0.018, _reach(np.abs(p - 0.260), y, 0.064, 0.720, 0.064, 0.720)) + 1.2 * _past(np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.690, 0.894 * p - 0.447 * y + 0.054), 0 - 0.894 * p - 0.447 * y + 0.519), 0) + 1 * _past(0.500, np.sin(34 * p)) * _past(np.abs(np.abs(y - 0.440) - 0.060), 0.012) * _past(np.abs(p - 0.260), 0.090) + 1.2 * _past(np.minimum(_reach(p, y, 0.545, 0.240, 0.545, 0.240), np.minimum(_reach(p, y, 0.725, 0.240, 0.725, 0.240), _reach(p, y, 0.905, 0.240, 0.905, 0.240))), 0.010)
        return d, lamp
    if kind == 313:                                             # a lobster in charge of the pan, and the cook, who has got up on the table
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p - 0.560) - 0.340, np.abs(y - 0.300) - 0.026), np.minimum(np.minimum(np.abs(p - 0.280), np.abs(p - 0.840)) - 0.030, 9))
        q = np.maximum(q, y - 0.330)
        v = np.minimum(_oval(p - 0.560, y - 0.830, 0.066, 0.074), np.minimum(_reach(p, y, 0.560, 0.700, 0.580, 0.540) - 0.090, np.minimum(_reach(p, y, 0.540, 0.500, 0.460, 0.350), _reach(p, y, 0.620, 0.500, 0.700, 0.350)) - 0.040))
        v = np.minimum(v, np.minimum(np.maximum(np.abs(p - 0.560) - 0.062, np.abs(y - 0.910) - 0.034), np.minimum(_oval(p - 0.560, y - 0.970, 0.096, 0.050), np.minimum(_reach(p, y, 0.500, 0.720, 0.360, 0.780), _reach(p, y, 0.360, 0.780, 0.340, 0.920)) - 0.030)))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.640, 0.720, 0.780, 0.780), _reach(p, y, 0.780, 0.780, 0.800, 0.920)) - 0.030, np.minimum(_reach(p, y, 0.800, 0.880, 0.880, 1.000) - 0.012, _oval(p - 0.895, y - 1.010, 0.034, 0.026))))
        t = np.minimum(_reach(p, y, -0.480, 0.600, -0.460, 0.260) - 0.100, np.minimum(_oval(p + 0.480, y - 0.690, 0.094, 0.100), np.minimum(np.minimum(_reach(p, y, -0.460, 0.220, -0.560, 0.090), _reach(p, y, -0.560, 0.090, -0.700, 0.060)) - 0.066, np.minimum(np.maximum(np.maximum(0.530 * p + 0.848 * y + 0.293, 0 - 0.943 * p - 0.333 * y - 0.732), 0.573 * p - 0.819 * y + 0.455), np.maximum(np.maximum(0.514 * p + 0.857 * y + 0.317, 0 - 0.625 * p + 0.781 * y - 0.586), 0.100 * p - 0.995 * y + 0.119)))))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, -0.420, 0.560, -0.260, 0.500), _reach(p, y, -0.260, 0.500, -0.160, 0.640)) - 0.034, np.minimum(np.maximum(_oval(p + 0.110, y - 0.720, 0.090, 0.110), -np.maximum(np.maximum(0 - 0.954 * p - 0.298 * y + 0.104, 0.000 * p + 1.000 * y - 0.860), 0.916 * p - 0.401 * y + 0.381)), np.minimum(_reach(p, y, -0.540, 0.560, -0.700, 0.520), _reach(p, y, -0.700, 0.520, -0.760, 0.680)) - 0.034)))
        t = np.minimum(t, np.minimum(np.maximum(_oval(p + 0.790, y - 0.780, 0.090, 0.120), -np.maximum(np.maximum(0 - 0.943 * p - 0.333 * y - 0.492, 0.000 * p + 1.000 * y - 0.930), 0.943 * p - 0.333 * y + 0.998)), np.minimum(np.minimum(_reach(p, y, -0.440, 0.780, -0.340, 0.960), _reach(p, y, -0.340, 0.960, -0.180, 1.000)), np.minimum(_reach(p, y, -0.520, 0.780, -0.600, 0.960), _reach(p, y, -0.600, 0.960, -0.700, 1.000))) - 0.008))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, -0.400, 0.420, -0.300, 0.360), _reach(p, y, -0.300, 0.360, -0.280, 0.260)), np.minimum(_reach(p, y, -0.400, 0.340, -0.320, 0.280), _reach(p, y, -0.320, 0.280, -0.310, 0.180))) - 0.016)
        s = np.minimum(np.maximum(np.abs(p + 0.080) - 0.150, np.abs(y - 0.120) - 0.110), np.minimum(np.maximum(np.abs(p + 0.080) - 0.180, np.abs(y - 0.236) - 0.014), np.minimum(_reach(p, y, 0.070, 0.190, 0.150, 0.190), _reach(p, y, -0.230, 0.190, -0.300, 0.190)) - 0.018))
        d = np.minimum(np.minimum(q, v), np.minimum(t, s))
        lamp = 1.3 * _past(np.minimum(_reach(p, y, -0.520, 0.730, -0.520, 0.730), _reach(p, y, -0.440, 0.730, -0.440, 0.730)), 0.016) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, -0.560, 0.540, -0.390, 0.550), _reach(p, y, -0.560, 0.450, -0.380, 0.460)), np.minimum(_reach(p, y, -0.550, 0.360, -0.370, 0.370), _reach(p, y, -0.540, 0.270, -0.370, 0.280))), 0.008) + 1.2 * _past(np.minimum(_reach(p, y, 0.535, 0.845, 0.535, 0.845), _reach(p, y, 0.585, 0.845, 0.585, 0.845)), 0.010) + 1.1 * _past(_oval(p - 0.560, y - 0.795, 0.018, 0.022), 0) + 1 * _past(np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.690, 0.968 * p - 0.252 * y - 0.445), 0 - 0.944 * p - 0.329 * y + 0.699), 0) + 1 * _past(np.minimum(_reach(p, y, -0.140, 0.290, -0.160, 0.400), np.minimum(_reach(p, y, -0.080, 0.290, -0.060, 0.420), _reach(p, y, -0.020, 0.290, -0.040, 0.390))), 0.009) + 1.1 * _past(np.maximum(np.abs(p + 0.080) - 0.120, np.abs(y - 0.040) - 0.016), 0) * _past(0, np.sin(40 * p))
        return d, lamp
    if kind == 314:                                             # a hippopotamus at the top of the slide, and those who were going to be next
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(_reach(p, y, -0.200, 0.560, 0.560, 0.080), _reach(p, y, 0.560, 0.080, 0.820, 0.050)) - 0.030, np.maximum(np.abs(p + 0.340) - 0.160, np.abs(y - 0.560) - 0.022))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.480, 0.560, -0.600, 0.000), _reach(p, y, -0.240, 0.540, -0.240, 0.000)) - 0.018, _reach(p, y, 0.300, 0.230, 0.300, 0.000) - 0.016))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.500, 0.440, -0.240, 0.440), _reach(p, y, -0.530, 0.330, -0.240, 0.330)), np.minimum(_reach(p, y, -0.554, 0.220, -0.240, 0.220), _reach(p, y, -0.578, 0.110, -0.240, 0.110))) - 0.012)
        v = np.minimum(_oval(p + 0.310, y - 0.700, 0.190, 0.160), np.minimum(_oval(p + 0.160, y - 0.880, 0.120, 0.090), _oval(p + 0.050, y - 0.846, 0.110, 0.080)))
        v = np.minimum(v, np.minimum(np.minimum(_oval(p + 0.250, y - 0.974, 0.030, 0.034), _oval(p + 0.170, y - 0.984, 0.030, 0.030)), np.minimum(_reach(p, y, -0.240, 0.620, -0.040, 0.560) - 0.060, _reach(p, y, -0.040, 0.560, 0.020, 0.620) - 0.040)))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.180, 0.760, 0.040, 0.700) - 0.036, _reach(p, y, -0.480, 0.700, -0.550, 0.740) - 0.012))
        t = np.minimum(np.minimum(_reach(p, y, 0.760, 0.370, 0.760, 0.370) - 0.056, _reach(p, y, 0.760, 0.270, 0.760, 0.180) - 0.052), np.minimum(_reach(p, y, 0.740, 0.170, 0.720, 0.030), _reach(p, y, 0.780, 0.170, 0.800, 0.030)) - 0.022)
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.740, 0.290, 0.660, 0.390), _reach(p, y, 0.780, 0.290, 0.860, 0.390)) - 0.020, np.minimum(_reach(p, y, -0.780, 0.330, -0.780, 0.330) - 0.054, _reach(p, y, -0.780, 0.240, -0.780, 0.150) - 0.050)))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, -0.800, 0.140, -0.810, 0.020), _reach(p, y, -0.760, 0.140, -0.750, 0.020)) - 0.021, _reach(p, y, -0.760, 0.250, -0.660, 0.300) - 0.018))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.120, 0.910, -0.120, 0.910), 0.014) + 1.2 * _past(np.minimum(_reach(p, y, 0.030, 0.880, 0.030, 0.880), _reach(p, y, 0.000, 0.888, 0.000, 0.888)), 0.010) + 1 * _past(_reach(p, y, -0.080, 0.812, 0.050, 0.804), 0.007) + 1.1 * _past(np.abs(np.maximum(np.abs(p + 0.330) - 0.130, np.abs(y - 0.700) - 0.034)), 0.006) * _past(p, -0.180) + 1 * _past(_reach(p, y, 0.020, 0.450, 0.520, 0.134), 0.007) + 1.2 * _past(np.minimum(_reach(p, y, 0.660, 0.460, 0.630, 0.520), np.minimum(_reach(p, y, 0.760, 0.470, 0.760, 0.540), _reach(p, y, 0.860, 0.460, 0.890, 0.520))), 0.010)
        return d, lamp
    if kind == 315:                                             # a penguin with somebody's dinner on a tray, and a seal who has ordered the same
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.360, y - 0.380, 0.190, 0.340), np.minimum(_oval(p + 0.340, y - 0.780, 0.120, 0.120), np.maximum(np.maximum(0 - 1.000 * p + 0.000 * y - 0.250, 0.132 * p - 0.991 * y + 0.776), 0.371 * p + 0.928 * y - 0.678)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.460, 0.030, -0.360, 0.030), _reach(p, y, -0.320, 0.030, -0.210, 0.030)) - 0.030, np.minimum(_reach(p, y, -0.500, 0.560, -0.640, 0.340) - 0.040, np.minimum(_reach(p, y, -0.220, 0.560, -0.040, 0.560), _reach(p, y, -0.040, 0.560, -0.020, 0.700)) - 0.036)))
        q = np.minimum(q, np.minimum(np.maximum(np.abs(p) - 0.200, np.abs(y - 0.750) - 0.014), np.minimum(_oval(p + 0.010, y - 0.810, 0.110, 0.044), np.maximum(np.maximum(0 - 0.581 * p + 0.814 * y - 0.607, 1.000 * p + 0.000 * y - 0.160), 0 - 0.496 * p - 0.868 * y + 0.748))))
        v = np.minimum(np.minimum(_reach(p, y, 0.940, 0.080, 0.640, 0.120) - 0.090, _reach(p, y, 0.640, 0.140, 0.500, 0.360) - 0.100), np.minimum(_oval(p - 0.480, y - 0.500, 0.094, 0.100), _reach(p, y, 0.440, 0.540, 0.380, 0.610) - 0.040))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.920, 0.100, 1.000, 0.240), _reach(p, y, 0.960, 0.080, 1.060, 0.120)) - 0.034, _reach(p, y, 0.540, 0.200, 0.380, 0.050) - 0.040))
        t = np.minimum(np.maximum(np.abs(p + 0.820) - 0.170, np.abs(y - 0.360) - 0.016), np.minimum(np.maximum(np.abs(p + 0.820) - 0.016, np.abs(y - 0.180) - 0.180), np.maximum(np.abs(p + 0.820) - 0.100, np.abs(y - 0.012) - 0.014)))
        t = np.minimum(t, np.minimum(_reach(p, y, -0.880, 0.380, -0.880, 0.520) - 0.012, np.maximum(_oval(p + 0.760, y - 0.480, 0.040, 0.050), y - 0.500)))
        t = np.minimum(t, _reach(p, y, -0.760, 0.380, -0.760, 0.440) - 0.008)
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.3 * _past(_reach(p, y, -0.290, 0.820, -0.290, 0.820), 0.014) + 1.2 * _past(_oval(p + 0.300, y - 0.360, 0.110, 0.250), 0) * _past(0.012, np.abs(p + 0.300)) * _past(0.020, _reach(p, y, -0.300, 0.500, -0.300, 0.500)) + 1.4 * _past(np.minimum(np.maximum(np.maximum(0.394 * p + 0.919 * y - 0.492, 0 - 1.000 * p + 0.000 * y - 0.360), 0.394 * p - 0.919 * y + 0.721), np.maximum(np.maximum(0 - 0.394 * p + 0.919 * y - 0.721, 1.000 * p + 0.000 * y + 0.220), 0 - 0.394 * p - 0.919 * y + 0.492)), 0) + 1.3 * _past(_reach(p, y, -0.080, 0.820, -0.080, 0.820), 0.009) + 1 * _past(np.minimum(_reach(p, y, 0.010, 0.836, 0.010, 0.786), _reach(p, y, 0.050, 0.830, 0.050, 0.790)), 0.006) + 1.3 * _past(_reach(p, y, 0.456, 0.530, 0.456, 0.530), 0.013) + 1 * _past(np.minimum(_reach(p, y, 0.420, 0.560, 0.520, 0.500), _reach(p, y, 0.430, 0.580, 0.540, 0.540)), 0.006) + 1.5 * _past(_oval(p + 0.880, y - 0.556, 0.014, 0.030), 0)
        return d, lamp
    if kind == 316:                                             # an elephant with the hose on, and somebody who brought an umbrella
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p - 0.500, y - 0.480, 0.330, 0.260), np.minimum(_oval(p - 0.160, y - 0.640, 0.170, 0.170), _oval(p - 0.260, y - 0.620, 0.150, 0.190)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.300, 0.340, 0.290, 0.050), _reach(p, y, 0.430, 0.300, 0.440, 0.050)), np.minimum(_reach(p, y, 0.600, 0.300, 0.590, 0.050), _reach(p, y, 0.730, 0.340, 0.740, 0.050))) - 0.064)
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.030, 0.620, -0.080, 0.560) - 0.060, _reach(p, y, -0.080, 0.560, -0.140, 0.680) - 0.050), np.minimum(_reach(p, y, -0.140, 0.680, -0.120, 0.820) - 0.042, np.minimum(_reach(p, y, -0.120, 0.820, -0.200, 0.900) - 0.036, _reach(p, y, 0.820, 0.540, 0.900, 0.340) - 0.014))))
        v = np.minimum(np.maximum(_oval(p + 0.580, y - 0.560, 0.250, 0.180), 0.560 - y), np.minimum(_reach(p, y, -0.580, 0.780, -0.580, 0.300) - 0.013, _reach(p, y, -0.640, 0.440, -0.640, 0.440) - 0.066))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.640, 0.330, -0.640, 0.200) - 0.062, np.minimum(np.minimum(_reach(p, y, -0.660, 0.180, -0.680, 0.020), _reach(p, y, -0.620, 0.180, -0.590, 0.020)) - 0.028, _reach(p, y, -0.640, 0.330, -0.580, 0.300) - 0.024)))
        t = np.minimum(np.maximum(np.abs(p + 0.930) - 0.070, np.abs(y - 0.070) - 0.070), 9)
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.100, 0.700, 0.100, 0.700), 0.014) + 1.1 * _past(np.abs(_oval(p - 0.290, y - 0.610, 0.110, 0.150)), 0.007) * _past(0.200, p) + 1.2 * _past(_reach(p, y, 0.020, 0.540, -0.060, 0.500), 0.012) + 1.3 * _past(np.minimum(np.minimum(_reach(p, y, -0.240, 0.920, -0.360, 0.960), _reach(p, y, -0.360, 0.960, -0.480, 0.900)), np.minimum(_reach(p, y, -0.240, 0.900, -0.340, 0.900), _reach(p, y, -0.340, 0.900, -0.420, 0.840))), 0.009) + 1.3 * _past(np.minimum(np.minimum(_reach(p, y, -0.540, 0.850, -0.540, 0.850), _reach(p, y, -0.620, 0.900, -0.620, 0.900)), np.minimum(_reach(p, y, -0.700, 0.840, -0.700, 0.840), np.minimum(_reach(p, y, -0.840, 0.700, -0.840, 0.700), np.minimum(_reach(p, y, -0.300, 0.720, -0.300, 0.720), _reach(p, y, -0.860, 0.560, -0.860, 0.560))))), 0.012) + 1 * _past(np.minimum(np.abs(_oval(p + 0.580, y - 0.560, 0.120, 0.180)), np.abs(p + 0.580)), 0.006) * _past(0.560, y) * _past(y, 0.735) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, 0.310, 0.030, 0.270, 0.030), _reach(p, y, 0.460, 0.030, 0.420, 0.030)), np.minimum(_reach(p, y, 0.610, 0.030, 0.570, 0.030), _reach(p, y, 0.760, 0.030, 0.720, 0.030))), 0.010)
        return d, lamp
    if kind == 317:                                             # a ghost up on a chair, and the mouse
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.320, y - 0.800, 0.170, 0.170), np.maximum(np.maximum(np.abs(p + 0.320) - 0.170 - 0.160 * (0.800 - y), 0.440 - y + 0.030 * np.sin(34 * p)), y - 0.800))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.200, 0.700, 0.000, 0.780), _reach(p, y, 0.000, 0.780, 0.040, 0.880)) - 0.042, np.minimum(_reach(p, y, -0.440, 0.700, -0.640, 0.780), _reach(p, y, -0.640, 0.780, -0.680, 0.880)) - 0.042))
        v = np.minimum(np.maximum(np.abs(p + 0.320) - 0.250, np.abs(y - 0.390) - 0.024), np.minimum(np.maximum(np.minimum(np.abs(p + 0.550), np.abs(p + 0.090)) - 0.022, np.abs(y - 0.190) - 0.190), np.maximum(np.abs(p + 0.320) - 0.220, np.abs(y - 0.170) - 0.012)))
        v = np.minimum(v, np.maximum(np.abs(p + 0.550) - 0.020, np.abs(y - 0.480) - 0.120))
        t = np.minimum(_oval(p - 0.520, y - 0.090, 0.140, 0.086), np.minimum(_oval(p - 0.380, y - 0.130, 0.074, 0.056), _reach(p, y, 0.340, 0.120, 0.290, 0.112) - 0.022))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.410, 0.206, 0.410, 0.206), _reach(p, y, 0.450, 0.196, 0.450, 0.196)) - 0.036, np.minimum(np.minimum(_reach(p, y, 0.650, 0.060, 0.800, 0.040), _reach(p, y, 0.800, 0.040, 0.900, 0.110)), _reach(p, y, 0.900, 0.110, 0.860, 0.180)) - 0.010))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.5 * _past(np.minimum(_oval(p + 0.380, y - 0.830, 0.030, 0.046), _oval(p + 0.260, y - 0.830, 0.030, 0.046)), 0) + 1.5 * _past(_oval(p + 0.320, y - 0.715, 0.040, 0.056), 0) + 1.1 * _past(np.minimum(_reach(p, y, -0.420, 0.916, -0.360, 0.900), _reach(p, y, -0.220, 0.916, -0.280, 0.900)), 0.007) + 0.9 * _past(np.minimum(_reach(p, y, -0.420, 0.640, -0.440, 0.500), np.minimum(_reach(p, y, -0.320, 0.620, -0.320, 0.490), _reach(p, y, -0.220, 0.640, -0.200, 0.500))), 0.006) + 1.3 * _past(_reach(p, y, 0.360, 0.144, 0.360, 0.144), 0.011) + 1.1 * _past(np.minimum(_reach(p, y, 0.300, 0.120, 0.230, 0.140), _reach(p, y, 0.300, 0.108, 0.230, 0.090)), 0.005) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, 0.380, 0.300, 0.360, 0.380), _reach(p, y, 0.450, 0.300, 0.460, 0.380)), _reach(p, y, 0.520, 0.270, 0.580, 0.330)), 0.009)
        return d, lamp
    if kind == 318:                                             # a horse on the couch, telling him about it, and an owl who is writing it down
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.260) - 0.560, np.abs(y - 0.260) - 0.066), np.minimum(np.maximum(np.minimum(np.abs(p + 0.740), np.abs(p - 0.220)) - 0.024, np.abs(y - 0.100) - 0.100), _reach(p, y, -0.720, 0.320, -0.860, 0.540) - 0.056))
        v = np.minimum(_reach(p, y, -0.500, 0.420, 0.000, 0.410) - 0.110, np.minimum(_reach(p, y, -0.500, 0.460, -0.660, 0.620) - 0.086, _reach(p, y, -0.660, 0.660, -0.560, 0.840) - 0.068))
        v = np.minimum(v, np.minimum(np.minimum(np.maximum(np.maximum(0.447 * p - 0.894 * y + 0.957, 0.447 * p + 0.894 * y - 0.367), 0 - 0.878 * p - 0.479 * y - 0.314), np.maximum(np.maximum(0.832 * p - 0.555 * y + 0.971, 0.225 * p + 0.974 * y - 0.525), 0 - 0.707 * p - 0.707 * y - 0.071)), np.minimum(np.minimum(_reach(p, y, 0.040, 0.440, 0.180, 0.580), _reach(p, y, 0.180, 0.580, 0.300, 0.400)), _reach(p, y, 0.020, 0.360, 0.300, 0.360)) - 0.042))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.360, 0.500, -0.280, 0.660), _reach(p, y, -0.280, 0.660, -0.400, 0.740)) - 0.036, np.minimum(_reach(p, y, -0.200, 0.500, -0.100, 0.600), _reach(p, y, -0.100, 0.600, -0.240, 0.600)) - 0.034))
        t = np.minimum(_oval(p - 0.720, y - 0.480, 0.130, 0.180), np.minimum(_oval(p - 0.700, y - 0.720, 0.130, 0.110), np.minimum(np.maximum(np.maximum(0.530 * p - 0.848 * y + 0.337, 0.707 * p + 0.707 * y - 1.039), 0 - 1.000 * p + 0.000 * y + 0.580), np.maximum(np.maximum(0 - 0.530 * p - 0.848 * y + 1.079, 0 - 0.707 * p + 0.707 * y - 0.049), 1.000 * p + 0.000 * y - 0.820))))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p - 0.740) - 0.170, np.abs(y - 0.270) - 0.034), np.minimum(np.maximum(np.abs(p - 0.920) - 0.028, np.abs(y - 0.480) - 0.240), np.maximum(np.minimum(np.abs(p - 0.600), np.abs(p - 0.880)) - 0.018, np.abs(y - 0.120) - 0.120))))
        t = np.minimum(t, np.minimum(_reach(p, y, 0.640, 0.520, 0.500, 0.480) - 0.034, _reach(p, y, 0.420, 0.400, 0.480, 0.560) - 0.022))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.660, 0.740, -0.660, 0.740), 0.013) + 1 * _past(_reach(p, y, -0.560, 0.780, -0.510, 0.840), 0.007) + 1 * _past(np.minimum(_reach(p, y, -0.700, 0.260, -0.100, 0.260), np.maximum(np.abs(y - 0.260) - 0.030, np.abs(np.abs(p + 0.260) - 0.300))), 0.006) + 1.4 * _past(np.minimum(np.abs(_oval(p - 0.650, y - 0.740, 0.044, 0.044)), np.abs(_oval(p - 0.750, y - 0.740, 0.044, 0.044))), 0.008) + 1.4 * _past(np.minimum(_reach(p, y, 0.644, 0.736, 0.644, 0.736), _reach(p, y, 0.744, 0.736, 0.744, 0.736)), 0.012) + 1.3 * _past(np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.700, 0.894 * p - 0.447 * y - 0.331), 0 - 0.894 * p - 0.447 * y + 0.921), 0) + 1.1 * _past(np.minimum(_reach(p, y, 0.424, 0.420, 0.470, 0.540), _reach(p, y, 0.500, 0.500, 0.450, 0.560)), 0.008) + 1 * _past(np.minimum(np.minimum(_reach(p, y, 0.680, 0.560, 0.680, 0.560), _reach(p, y, 0.760, 0.560, 0.760, 0.560)), np.minimum(_reach(p, y, 0.720, 0.500, 0.720, 0.500), _reach(p, y, 0.680, 0.440, 0.680, 0.440))), 0.011) + 1.1 * _past(np.minimum(_reach(p, y, -0.420, 0.900, -0.420, 0.900), np.minimum(_reach(p, y, -0.340, 0.940, -0.340, 0.940), _reach(p, y, -0.260, 0.960, -0.260, 0.960))), 0.014)
        return d, lamp
    if kind == 319:                                             # two swans who have only just met, and a man in a boat looking the other way
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(_oval(p + 0.420, y - 0.170, 0.250, 0.110), _oval(p - 0.140, y - 0.170, 0.250, 0.110)), np.minimum(np.maximum(np.maximum(1.000 * p + 0.000 * y + 0.560, 0 - 0.689 * p - 0.725 * y - 0.299), 0.287 * p + 0.958 * y - 0.079), np.maximum(np.maximum(0 - 1.000 * p + 0.000 * y + 0.280, 0.689 * p - 0.725 * y - 0.106), 0 - 0.287 * p + 0.958 * y - 0.159)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.220, 0.180, -0.160, 0.300), _reach(p, y, -0.160, 0.300, -0.340, 0.500)), np.minimum(_reach(p, y, -0.340, 0.500, -0.360, 0.620), np.minimum(_reach(p, y, -0.360, 0.620, -0.270, 0.690), _reach(p, y, -0.270, 0.690, -0.190, 0.630)))) - 0.036)
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.060, 0.180, -0.120, 0.300), _reach(p, y, -0.120, 0.300, 0.060, 0.500)), np.minimum(_reach(p, y, 0.060, 0.500, 0.080, 0.620), np.minimum(_reach(p, y, 0.080, 0.620, -0.010, 0.690), _reach(p, y, -0.010, 0.690, -0.090, 0.630)))) - 0.036)
        q = np.minimum(q, np.minimum(np.maximum(np.maximum(0 - 0.919 * p - 0.394 * y + 0.067, 0.254 * p - 0.967 * y + 0.616), 0.662 * p + 0.750 * y - 0.356), np.maximum(np.maximum(0.919 * p - 0.394 * y + 0.324, 0 - 0.254 * p - 0.967 * y + 0.545), 0 - 0.662 * p + 0.750 * y - 0.541)))
        v = np.minimum(np.maximum(_oval(p - 0.720, y - 0.200, 0.270, 0.170), y - 0.160), np.minimum(_reach(p, y, 0.460, 0.160, 0.420, 0.320) - 0.020, _reach(p, y, 0.970, 0.160, 1.000, 0.260) - 0.018))
        v = np.minimum(v, np.minimum(_reach(p, y, 0.740, 0.500, 0.740, 0.340) - 0.058, np.minimum(np.minimum(_reach(p, y, 0.720, 0.310, 0.690, 0.140), _reach(p, y, 0.760, 0.310, 0.800, 0.140)) - 0.028, np.minimum(_reach(p, y, 0.760, 0.620, 0.760, 0.620) - 0.056, np.maximum(np.abs(p - 0.760) - 0.110, np.abs(y - 0.670) - 0.012)))))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.740, 0.500, 0.880, 0.520), _reach(p, y, 0.740, 0.480, 0.880, 0.400)) - 0.022, np.minimum(_reach(p, y, 0.880, 0.900, 0.880, 0.020) - 0.011, np.maximum(np.abs(p - 0.760) - 0.060, np.abs(y - 0.700) - 0.034))))
        t = np.maximum(np.abs(y - 0.040) - 0.016, np.abs(p) - 0.980)
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, -0.250, 0.680, -0.250, 0.680), _reach(p, y, -0.030, 0.680, -0.030, 0.680)), 0.010) + 1 * _past(np.minimum(np.abs(_oval(p + 0.460, y - 0.200, 0.150, 0.050)), np.abs(_oval(p - 0.180, y - 0.200, 0.150, 0.050))), 0.006) * _past(0.196, y) + 1.4 * _past(np.minimum(np.minimum(_reach(p, y, -0.170, 0.870, -0.170, 0.870), _reach(p, y, -0.110, 0.870, -0.110, 0.870)) - 0.036, np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.850, 0.800 * p - 0.600 * y + 0.574), 0 - 0.800 * p - 0.600 * y + 0.350)), 0) + 1 * _past(np.minimum(np.minimum(_reach(p, y, -0.700, 0.000, -0.460, 0.000), _reach(p, y, -0.200, 0.000, 0.020, 0.000)), np.minimum(_reach(p, y, 0.200, 0.000, 0.400, 0.000), _reach(p, y, 0.600, 0.000, 0.900, 0.000))), 0.007) + 1.1 * _past(np.minimum(_reach(p, y, 0.700, 0.460, 0.780, 0.460), _reach(p, y, 0.700, 0.400, 0.780, 0.400)), 0.008) + 1 * _past(_reach(p, y, 0.520, 0.120, 0.920, 0.120), 0.007)
        return d, lamp
    if kind == 320:                                             # a cow on the trampoline, and somebody who has come to do the milking
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.260, y - 0.700, 0.250, 0.140), np.minimum(_reach(p, y, -0.040, 0.760, 0.080, 0.840) - 0.074, _oval(p - 0.150, y - 0.850, 0.100, 0.070)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.040, 0.910, 0.000, 0.980), _reach(p, y, 0.110, 0.920, 0.120, 0.990)) - 0.017, np.minimum(np.maximum(np.maximum(0.928 * p + 0.371 * y - 0.368, 0 - 0.447 * p - 0.894 * y + 0.778), 0.100 * p + 0.995 * y - 0.890), _oval(p + 0.280, y - 0.570, 0.080, 0.050))))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.080, 0.660, 0.060, 0.540), _reach(p, y, -0.140, 0.640, -0.040, 0.500)), np.minimum(_reach(p, y, -0.420, 0.640, -0.560, 0.540), _reach(p, y, -0.360, 0.620, -0.460, 0.490))) - 0.034)
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.500, 0.760, -0.620, 0.860), _reach(p, y, -0.620, 0.860, -0.560, 0.960)) - 0.013, _oval(p + 0.550, y - 0.970, 0.028, 0.030)))
        v = np.minimum(np.maximum(np.abs(p + 0.260) - 0.500, np.abs(y - 0.250) - 0.020), np.maximum(np.minimum(np.minimum(np.abs(p + 0.720), np.abs(p - 0.200)), np.minimum(np.abs(p + 0.420), np.abs(p + 0.100))) - 0.018, np.abs(y - 0.120) - 0.120))
        t = np.minimum(_reach(p, y, 0.660, 0.500, 0.660, 0.500) - 0.060, np.minimum(_reach(p, y, 0.660, 0.390, 0.660, 0.250) - 0.060, np.minimum(_reach(p, y, 0.640, 0.220, 0.620, 0.020), _reach(p, y, 0.690, 0.220, 0.720, 0.020)) - 0.028))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p - 0.660) - 0.120, np.abs(y - 0.546) - 0.012), np.minimum(np.maximum(_oval(p - 0.660, y - 0.546, 0.066, 0.070), 0.546 - y), np.minimum(_reach(p, y, 0.640, 0.390, 0.540, 0.300), _reach(p, y, 0.690, 0.390, 0.820, 0.300)) - 0.022)))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p - 0.850) - 0.074 - 0.200 * (y - 0.180), np.abs(y - 0.190) - 0.070), np.maximum(np.abs(_oval(p - 0.850, y - 0.260, 0.080, 0.070)) - 0.008, 0.260 - y)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.130, 0.880, 0.130, 0.880), 0.013) + 1.2 * _past(np.minimum(_oval(p + 0.360, y - 0.740, 0.070, 0.050), np.minimum(_oval(p + 0.180, y - 0.700, 0.056, 0.060), _oval(p + 0.080, y - 0.780, 0.034, 0.026))), 0) + 1.1 * _past(np.minimum(_reach(p, y, 0.222, 0.850, 0.222, 0.850), _reach(p, y, 0.180, 0.812, 0.220, 0.816)), 0.008) + 1 * _past(_reach(p, y, -0.700, 0.262, 0.180, 0.262), 0.007) + 1.1 * _past(np.minimum(_reach(p, y, -0.500, 0.300, -0.500, 0.400), np.minimum(_reach(p, y, -0.260, 0.310, -0.260, 0.430), _reach(p, y, -0.020, 0.300, -0.020, 0.400))), 0.008) + 1.2 * _past(np.maximum(np.abs(p - 0.850) - 0.060, np.abs(y - 0.226) - 0.010), 0) + 1 * _past(np.minimum(_reach(p, y, 0.640, 0.340, 0.640, 0.250), _reach(p, y, 0.690, 0.340, 0.690, 0.250)), 0.006)
        return d, lamp
    if kind == 321:                                             # an enormous turnip, and all of those who are pulling
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.660, y - 0.260, 0.290, 0.240), np.maximum(np.abs(p + 0.660) - 0.360, np.abs(y - 0.010) - 0.040))
        q = np.minimum(q, np.minimum(np.minimum(_oval(p + 0.860, y - 0.720, 0.080, 0.150), _oval(p + 0.680, y - 0.800, 0.084, 0.170)), np.minimum(_oval(p + 0.490, y - 0.720, 0.080, 0.140), np.minimum(_reach(p, y, -0.700, 0.460, -0.860, 0.620), np.minimum(_reach(p, y, -0.660, 0.460, -0.680, 0.680), _reach(p, y, -0.620, 0.460, -0.500, 0.620))) - 0.028)))
        v = np.minimum(_reach(p, y, -0.080, 0.560, -0.080, 0.560) - 0.062, np.minimum(_reach(p, y, -0.100, 0.440, -0.140, 0.300) - 0.064, np.minimum(np.minimum(_reach(p, y, -0.140, 0.260, -0.240, 0.160), _reach(p, y, -0.240, 0.160, -0.220, 0.020)), _reach(p, y, -0.120, 0.260, -0.060, 0.030)) - 0.032))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.120, 0.420, -0.440, 0.560) - 0.024, np.maximum(_oval(p + 0.080, y - 0.590, 0.080, 0.080), 0.590 - y)))
        t = np.minimum(_reach(p, y, 0.260, 0.490, 0.260, 0.490) - 0.056, np.minimum(np.maximum(np.maximum(0 - 0.962 * p + 0.275 * y + 0.104, 0.000 * p - 1.000 * y + 0.040), 0.973 * p + 0.232 * y - 0.340), np.minimum(_reach(p, y, 0.240, 0.390, -0.060, 0.340) - 0.021, _reach(p, y, 0.310, 0.540, 0.310, 0.540) - 0.032)))
        t = np.minimum(t, np.minimum(_reach(p, y, 0.460, 0.180, 0.680, 0.160) - 0.060, np.minimum(_reach(p, y, 0.460, 0.220, 0.420, 0.300) - 0.044, _reach(p, y, 0.420, 0.300, 0.330, 0.270) - 0.026)))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.480, 0.140, 0.440, 0.020), _reach(p, y, 0.660, 0.140, 0.700, 0.020)) - 0.022, np.minimum(_reach(p, y, 0.740, 0.190, 0.800, 0.260) - 0.014, np.maximum(np.maximum(0 - 0.164 * p + 0.986 * y - 0.245, 0.995 * p + 0.100 * y - 0.520), 0 - 0.789 * p - 0.614 * y + 0.536))))
        t = np.minimum(t, np.minimum(_oval(p - 0.900, y - 0.056, 0.060, 0.050), np.minimum(_reach(p, y, 0.850, 0.110, 0.850, 0.110) - 0.028, np.minimum(_reach(p, y, 0.880, 0.146, 0.880, 0.146) - 0.020, _reach(p, y, 0.830, 0.110, 0.780, 0.230) - 0.008))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.2 * _past(np.minimum(_reach(p, y, -0.860, 0.350, -0.740, 0.400), np.minimum(_reach(p, y, -0.880, 0.250, -0.780, 0.240), _reach(p, y, -0.560, 0.300, -0.440, 0.330))), 0.008) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, -0.860, 0.620, -0.860, 0.820), _reach(p, y, -0.680, 0.680, -0.680, 0.920)), _reach(p, y, -0.500, 0.620, -0.490, 0.820)), 0.007) + 1.3 * _past(np.minimum(_reach(p, y, -0.108, 0.566, -0.108, 0.566), _reach(p, y, 0.230, 0.496, 0.230, 0.496)), 0.010) + 1.1 * _past(np.maximum(np.abs(p + 0.120) - 0.056, np.abs(y - 0.300) - 0.010), 0) + 1.1 * _past(np.minimum(_reach(p, y, 0.150, 0.080, 0.310, 0.080), _reach(p, y, 0.230, 0.300, 0.230, 0.300)), 0.010) + 1.3 * _past(np.minimum(_reach(p, y, 0.410, 0.316, 0.410, 0.316), _reach(p, y, 0.842, 0.116, 0.842, 0.116)), 0.009) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, -0.020, 0.680, 0.020, 0.740), _reach(p, y, 0.020, 0.640, 0.080, 0.680)), _reach(p, y, 0.340, 0.620, 0.390, 0.670)), 0.009)
        return d, lamp
    if kind == 322:                                             # a tiger who came for a cup of tea and has had the cake, and the small girl who is pouring
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.560, y - 0.440, 0.170, 0.250), np.minimum(_oval(p + 0.480, y - 0.780, 0.150, 0.130), np.minimum(_reach(p, y, -0.600, 0.890, -0.600, 0.890), _reach(p, y, -0.380, 0.890, -0.380, 0.890)) - 0.044))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.460, 0.580, -0.260, 0.540), _reach(p, y, -0.260, 0.540, -0.220, 0.640)) - 0.040, np.minimum(_reach(p, y, -0.560, 0.240, -0.320, 0.230) - 0.068, _reach(p, y, -0.310, 0.220, -0.300, 0.040) - 0.052)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.700, 0.280, -0.900, 0.260), _reach(p, y, -0.900, 0.260, -0.940, 0.520)), _reach(p, y, -0.940, 0.520, -0.840, 0.660)) - 0.032)
        v = np.minimum(np.maximum(np.abs(p - 0.120) - 0.300, np.abs(y - 0.400) - 0.022), np.minimum(np.maximum(np.minimum(np.abs(p + 0.120), np.abs(p - 0.360)) - 0.020, np.abs(y - 0.200) - 0.200), np.maximum(np.abs(p + 0.560) - 0.170, np.abs(y - 0.150) - 0.024)))
        v = np.minimum(v, np.minimum(np.maximum(np.minimum(np.abs(p + 0.700), np.abs(p + 0.420)) - 0.016, np.abs(y - 0.070) - 0.070), np.minimum(np.maximum(np.abs(p - 0.040) - 0.110, np.abs(y - 0.440) - 0.012), np.maximum(np.abs(p + 0.200) - 0.036, np.abs(y - 0.700) - 0.030))))
        t = np.minimum(_reach(p, y, 0.680, 0.640, 0.680, 0.640) - 0.066, np.minimum(np.maximum(np.maximum(0 - 0.958 * p + 0.287 * y + 0.473, 0.000 * p - 1.000 * y + 0.220), 0.958 * p + 0.287 * y - 0.829), np.minimum(_reach(p, y, 0.650, 0.220, 0.650, 0.030), _reach(p, y, 0.720, 0.220, 0.720, 0.030)) - 0.024))
        t = np.minimum(t, np.minimum(_reach(p, y, 0.660, 0.520, 0.480, 0.600) - 0.024, np.minimum(_oval(p - 0.380, y - 0.620, 0.084, 0.064), np.minimum(_reach(p, y, 0.310, 0.620, 0.240, 0.660) - 0.015, _reach(p, y, 0.730, 0.700, 0.800, 0.740) - 0.034))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, -0.530, 0.810, -0.530, 0.810), _reach(p, y, -0.420, 0.810, -0.420, 0.810)), 0.015) + 1.2 * _past(np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.760, 0.768 * p - 0.640 * y + 0.832), 0 - 0.768 * p - 0.640 * y + 0.102), 0) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, -0.560, 0.880, -0.530, 0.850), _reach(p, y, -0.480, 0.900, -0.480, 0.860)), np.minimum(_reach(p, y, -0.620, 0.770, -0.570, 0.770), _reach(p, y, -0.390, 0.740, -0.340, 0.750))), 0.008) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, -0.720, 0.500, -0.600, 0.520), _reach(p, y, -0.730, 0.420, -0.610, 0.430)), np.minimum(_reach(p, y, -0.710, 0.340, -0.600, 0.340), np.minimum(_reach(p, y, -0.400, 0.460, -0.500, 0.470), _reach(p, y, -0.400, 0.380, -0.510, 0.380)))), 0.011) + 1.2 * _past(np.minimum(_reach(p, y, -0.020, 0.466, -0.020, 0.466), np.minimum(_reach(p, y, 0.060, 0.470, 0.060, 0.470), _reach(p, y, 0.100, 0.462, 0.100, 0.462))), 0.010) + 1.2 * _past(np.minimum(_reach(p, y, 0.230, 0.660, 0.210, 0.540), np.minimum(_reach(p, y, 0.210, 0.540, 0.210, 0.440), _reach(p, y, 0.180, 0.430, 0.250, 0.430))), 0.008) + 1 * _past(np.minimum(_reach(p, y, 0.600, 0.280, 0.760, 0.280), _reach(p, y, 0.660, 0.440, 0.660, 0.440)), 0.008) + 1.3 * _past(_reach(p, y, 0.654, 0.650, 0.654, 0.650), 0.010)
        return d, lamp
    if kind == 323:                                             # somebody in the chair, a monkey with the scissors, and not a great deal left
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p + 0.240) - 0.200, np.abs(y - 0.260) - 0.040), np.minimum(_reach(p, y, -0.420, 0.280, -0.500, 0.640) - 0.040, np.minimum(np.maximum(np.abs(p + 0.240) - 0.030, np.abs(y - 0.130) - 0.110), np.maximum(np.abs(p + 0.240) - 0.150, np.abs(y - 0.016) - 0.018))))
        q = np.minimum(q, _reach(p, y, -0.060, 0.260, 0.060, 0.110) - 0.020)
        v = np.minimum(np.maximum(np.maximum(0 - 0.928 * p + 0.371 * y - 0.531, 0.000 * p - 1.000 * y + 0.280), 0.819 * p + 0.573 * y - 0.144), np.minimum(_reach(p, y, -0.290, 0.730, -0.290, 0.730) - 0.092, np.minimum(_reach(p, y, -0.060, 0.300, 0.040, 0.140) - 0.040, _reach(p, y, 0.040, 0.120, 0.130, 0.130) - 0.028)))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.360, 0.800, -0.400, 0.880), _reach(p, y, -0.310, 0.820, -0.320, 0.900)), _reach(p, y, -0.380, 0.760, -0.460, 0.820)) - 0.016)
        t = np.minimum(_oval(p - 0.440, y - 0.560, 0.110, 0.150), np.minimum(_reach(p, y, 0.390, 0.790, 0.390, 0.790) - 0.098, np.minimum(np.minimum(_reach(p, y, 0.280, 0.800, 0.280, 0.800), _reach(p, y, 0.500, 0.800, 0.500, 0.800)) - 0.044, _oval(p - 0.360, y - 0.750, 0.074, 0.056))))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.360, 0.640, 0.160, 0.620), _reach(p, y, 0.160, 0.620, 0.020, 0.760)) - 0.032, np.minimum(_reach(p, y, 0.500, 0.620, 0.660, 0.560), _reach(p, y, 0.660, 0.560, 0.720, 0.700)) - 0.032))
        t = np.minimum(t, np.minimum(np.minimum(np.minimum(_reach(p, y, 0.380, 0.440, 0.300, 0.320), _reach(p, y, 0.500, 0.440, 0.580, 0.320)) - 0.040, np.minimum(_reach(p, y, 0.520, 0.460, 0.720, 0.380), np.minimum(_reach(p, y, 0.720, 0.380, 0.800, 0.200), _reach(p, y, 0.800, 0.200, 0.700, 0.160))) - 0.016), np.minimum(np.maximum(np.abs(p - 0.440) - 0.210, np.abs(y - 0.270) - 0.020), np.maximum(np.minimum(np.abs(p - 0.280), np.abs(p - 0.600)) - 0.018, np.abs(y - 0.130) - 0.130))))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.020, 0.760, -0.130, 0.850), _reach(p, y, 0.020, 0.770, -0.140, 0.790)) - 0.011, np.maximum(np.abs(p + 0.820) - 0.034, np.abs(y - 0.460) - 0.300)))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, -0.820, 0.810, -0.820, 0.810) - 0.044, np.maximum(np.abs(p + 0.820) - 0.048, np.abs(y - 0.140) - 0.024)), np.maximum(np.abs(p + 0.800) - 0.006, y)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, 0.350, 0.820, 0.350, 0.820), _reach(p, y, 0.420, 0.820, 0.420, 0.820)), 0.012) + 1.1 * _past(_reach(p, y, 0.330, 0.736, 0.400, 0.732), 0.007) + 1.3 * _past(np.minimum(_reach(p, y, -0.310, 0.750, -0.310, 0.750), _reach(p, y, -0.240, 0.750, -0.240, 0.750)), 0.012) + 1.1 * _past(_oval(p + 0.270, y - 0.680, 0.022, 0.018), 0) + 1 * _past(np.minimum(_reach(p, y, -0.360, 0.560, -0.420, 0.340), np.minimum(_reach(p, y, -0.280, 0.560, -0.260, 0.340), _reach(p, y, -0.210, 0.500, -0.120, 0.340))), 0.006) + 1.3 * _past(np.maximum(np.abs(p + 0.820) - 0.026, np.abs(y - 0.460) - 0.280), 0) * _past(0.200, np.sin(40 * (y + p))) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -0.440, 0.050, -0.440, 0.050), _reach(p, y, -0.520, 0.020, -0.520, 0.020)), np.minimum(_reach(p, y, -0.060, 0.040, -0.060, 0.040), _reach(p, y, 0.100, 0.020, 0.100, 0.020))), 0.014) + 1 * _past(np.abs(_reach(p, y, 0.740, 0.780, 0.740, 0.780) - 0.070), 0.008)
        return d, lamp
    if kind == 324:                                             # two mice with a rope, which is a snake, and a hen who is skipping
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.040, y - 0.560, 0.190, 0.140), np.minimum(_oval(p - 0.120, y - 0.740, 0.080, 0.080), _reach(p, y, 0.060, 0.620, 0.120, 0.720) - 0.060))
        q = np.minimum(q, np.minimum(np.maximum(np.maximum(1.000 * p + 0.000 * y + 0.180, 0.486 * p + 0.874 * y - 0.490), 0 - 0.743 * p - 0.669 * y + 0.241), np.minimum(np.maximum(np.maximum(0 - 1.000 * p + 0.000 * y + 0.190, 0.217 * p - 0.976 * y + 0.652), 0.406 * p + 0.914 * y - 0.781), np.minimum(_reach(p, y, 0.080, 0.830, 0.080, 0.830), _reach(p, y, 0.130, 0.840, 0.130, 0.840)) - 0.028)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.080, 0.440, -0.130, 0.330), _reach(p, y, -0.130, 0.330, -0.060, 0.290)), np.minimum(_reach(p, y, 0.020, 0.440, 0.010, 0.320), _reach(p, y, 0.010, 0.320, 0.090, 0.290))) - 0.013)
        v = np.minimum(np.minimum(_oval(p + 0.860, y - 0.200, 0.100, 0.180), _oval(p + 0.830, y - 0.440, 0.080, 0.074)), np.minimum(_reach(p, y, -0.900, 0.520, -0.900, 0.520), _reach(p, y, -0.810, 0.540, -0.810, 0.540)) - 0.046)
        v = np.minimum(v, np.minimum(np.minimum(_oval(p - 0.860, y - 0.200, 0.100, 0.180), _oval(p - 0.830, y - 0.440, 0.080, 0.074)), np.minimum(_reach(p, y, 0.900, 0.520, 0.900, 0.520), _reach(p, y, 0.810, 0.540, 0.810, 0.540)) - 0.046))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.780, 0.280, -0.640, 0.340), _reach(p, y, 0.780, 0.280, 0.640, 0.340)) - 0.022, np.minimum(np.maximum(np.abs(np.abs(p) - 0.830) - 0.090, np.abs(y - 0.014) - 0.016), np.minimum(_reach(p, y, -0.950, 0.100, -1.020, 0.260), _reach(p, y, 0.950, 0.100, 1.020, 0.260)) - 0.010)))
        s = 0.150 + 0.520 * p * p
        t = np.maximum(np.abs(y - s) - 0.034, np.abs(p) - 0.640)
        t = np.minimum(t, np.minimum(_oval(p - 0.700, y - 0.400, 0.076, 0.044), _reach(p, y, -0.640, 0.360, -0.730, 0.430) - 0.018))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.146, 0.752, 0.146, 0.752), 0.012) + 1.3 * _past(np.minimum(_reach(p, y, -0.800, 0.456, -0.800, 0.456), _reach(p, y, 0.800, 0.456, 0.800, 0.456)), 0.012) + 1.1 * _past(np.abs(y - s), 0.014) * _past(np.abs(p), 0.620) * _past(np.sin(48 * p), 0) + 1.5 * _past(_reach(p, y, 0.716, 0.412, 0.716, 0.412), 0.009) + 1.2 * _past(np.minimum(_reach(p, y, 0.776, 0.400, 0.830, 0.384), _reach(p, y, 0.830, 0.384, 0.850, 0.400)), 0.006) + 1 * _past(np.minimum(_reach(p, y, -0.100, 0.560, 0.000, 0.500), _reach(p, y, -0.060, 0.600, 0.050, 0.540)), 0.007) + 1 * _past(np.minimum(_reach(p, y, -0.160, 0.220, -0.110, 0.250), np.minimum(_reach(p, y, 0.000, 0.220, 0.000, 0.260), _reach(p, y, 0.140, 0.220, 0.100, 0.250))), 0.007)
        return d, lamp
    if kind == 325:                                             # an elephant on tiptoe with his shoes in his hand, and a mouse who is asleep
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.260, y - 0.520, 0.240, 0.270), np.minimum(_oval(p + 0.120, y - 0.860, 0.150, 0.140), _oval(p + 0.260, y - 0.850, 0.130, 0.170)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.380, 0.320, -0.440, 0.120) - 0.066, np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.120, 0.984 * p - 0.179 * y + 0.395), 0 - 0.740 * p - 0.673 * y - 0.289)), np.minimum(_reach(p, y, -0.140, 0.320, 0.040, 0.200) - 0.066, np.minimum(_reach(p, y, 0.040, 0.200, 0.080, 0.120) - 0.054, np.maximum(np.maximum(0 - 0.091 * p + 0.996 * y - 0.107, 0.981 * p + 0.196 * y - 0.161), 0 - 0.569 * p - 0.822 * y + 0.108)))))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.000, 0.820, 0.100, 0.740), _reach(p, y, 0.100, 0.740, 0.090, 0.620)) - 0.042, np.minimum(_reach(p, y, 0.090, 0.620, 0.170, 0.590) - 0.030, _reach(p, y, -0.480, 0.500, -0.570, 0.560) - 0.010)))
        q = np.minimum(q, np.minimum(_reach(p, y, -0.180, 0.620, 0.060, 0.480) - 0.046, np.minimum(_reach(p, y, 0.060, 0.480, 0.060, 0.400) - 0.008, _reach(p, y, 0.030, 0.380, 0.150, 0.350) - 0.032)))
        v = np.minimum(np.maximum(np.abs(p - 0.660) - 0.280, np.abs(y - 0.110) - 0.056), np.maximum(np.minimum(np.abs(p - 0.400), np.abs(p - 0.920)) - 0.026, np.abs(y - 0.130) - 0.130))
        v = np.minimum(v, np.minimum(_oval(p - 0.720, y - 0.180, 0.200, 0.070), _oval(p - 0.480, y - 0.200, 0.070, 0.036)))
        t = np.minimum(np.minimum(_oval(p - 0.490, y - 0.254, 0.070, 0.050), _reach(p, y, 0.560, 0.300, 0.560, 0.300) - 0.040), np.maximum(np.abs(p + 0.860) - 0.120, np.abs(y - 0.500) - 0.500))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.060, 0.900, -0.060, 0.900), 0.013) + 1.1 * _past(np.abs(_oval(p + 0.270, y - 0.850, 0.090, 0.124)), 0.007) * _past(p, -0.200) + 1.2 * _past(_reach(p, y, 0.000, 0.770, 0.060, 0.700), 0.012) + 1.1 * _past(_reach(p, y, 0.460, 0.264, 0.500, 0.258), 0.006) + 1.3 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, 0.420, 0.420, 0.500, 0.420), _reach(p, y, 0.500, 0.420, 0.420, 0.340)), _reach(p, y, 0.420, 0.340, 0.500, 0.340)), np.minimum(np.minimum(_reach(p, y, 0.560, 0.600, 0.670, 0.600), _reach(p, y, 0.670, 0.600, 0.560, 0.480)), _reach(p, y, 0.560, 0.480, 0.670, 0.480))), 0.009) + 1 * _past(np.abs(np.maximum(np.abs(p + 0.860) - 0.080, np.abs(y - 0.520) - 0.400)), 0.006) + 1.3 * _past(_reach(p, y, -0.790, 0.480, -0.790, 0.480), 0.014) + 1 * _past(np.maximum(np.abs(p - 0.720) - 0.140, np.abs(y - 0.190 + 0.020 * np.sin(30 * p)) - 0.004), 0.004)
        return d, lamp
    if kind == 326:                                             # a vampire at the dentist's, and the dentist, who has a mirror
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_reach(p, y, -0.560, 0.700, -0.340, 0.360) - 0.050, np.minimum(_reach(p, y, -0.340, 0.350, 0.080, 0.330) - 0.050, _reach(p, y, 0.080, 0.330, 0.240, 0.140) - 0.040))
        q = np.minimum(q, np.minimum(np.maximum(np.abs(p + 0.160) - 0.040, np.abs(y - 0.170) - 0.150), np.maximum(np.abs(p + 0.160) - 0.180, np.abs(y - 0.020) - 0.020)))
        v = np.minimum(_reach(p, y, -0.400, 0.620, -0.240, 0.440) - 0.090, np.minimum(_oval(p + 0.420, y - 0.800, 0.092, 0.110), np.minimum(_reach(p, y, -0.240, 0.430, 0.040, 0.450) - 0.056, _reach(p, y, 0.040, 0.450, 0.200, 0.220) - 0.044)))
        v = np.minimum(v, np.minimum(np.minimum(np.maximum(np.maximum(0 - 0.275 * p - 0.962 * y + 0.536, 0.793 * p + 0.610 * y - 0.117), 0 - 0.965 * p - 0.263 * y - 0.298), np.maximum(np.maximum(0.316 * p - 0.949 * y + 0.702, 0.962 * p - 0.275 * y + 0.464), 0 - 0.747 * p + 0.664 * y - 0.713)), np.minimum(_reach(p, y, 0.200, 0.210, 0.300, 0.230) - 0.030, np.maximum(np.maximum(0.659 * p + 0.753 * y - 0.119, 0.646 * p - 0.763 * y + 0.514), 0 - 0.964 * p + 0.268 * y - 0.593))))
        t = np.minimum(_oval(p - 0.500, y - 0.860, 0.080, 0.094), np.minimum(np.maximum(np.maximum(0 - 0.960 * p + 0.281 * y + 0.260, 0.000 * p - 1.000 * y + 0.200), 0.950 * p + 0.311 * y - 0.718), np.minimum(_reach(p, y, 0.440, 0.660, 0.140, 0.720) - 0.034, _reach(p, y, 0.560, 0.660, 0.660, 0.460) - 0.034)))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.440, 0.200, 0.430, 0.020), _reach(p, y, 0.580, 0.200, 0.590, 0.020)) - 0.028, np.minimum(_reach(p, y, 0.140, 0.720, -0.200, 0.790) - 0.009, _reach(p, y, 0.660, 0.450, 0.720, 0.600) - 0.009)))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p - 0.900) - 0.060, np.abs(y - 0.260) - 0.260), _oval(p - 0.900, y - 0.540, 0.090, 0.040)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, -0.390, 0.836, -0.390, 0.836), _reach(p, y, -0.450, 0.836, -0.450, 0.836)), 0.011) + 1.2 * _past(np.abs(_oval(p + 0.410, y - 0.756, 0.040, 0.026)), 0.006) + 1.6 * _past(np.minimum(np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.774, 0.983 * p - 0.182 * y + 0.560), 0 - 0.983 * p - 0.182 * y - 0.298), np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.774, 0.983 * p - 0.182 * y + 0.511), 0 - 0.983 * p - 0.182 * y - 0.248)), 0) + 1.5 * _past(np.abs(_oval(p + 0.230, y - 0.800, 0.036, 0.036)), 0.008) + 1.2 * _past(_reach(p, y, 0.440, 0.880, 0.560, 0.880), 0.010) + 1.3 * _past(np.abs(_oval(p - 0.500, y - 0.950, 0.036, 0.036)), 0.007) + 1.2 * _past(_reach(p, y, 0.450, 0.810, 0.530, 0.810), 0.008) + 1.1 * _past(_reach(p, y, -0.500, 0.660, -0.280, 0.400), 0.006) + 1.1 * _past(np.minimum(_reach(p, y, 0.720, 0.600, 0.750, 0.620), _reach(p, y, 0.720, 0.600, 0.700, 0.630)), 0.007) + 1 * _past(_oval(p - 0.900, y - 0.540, 0.060, 0.016), 0) + 1 * _past(np.maximum(np.abs(p + 0.020) - 0.110, np.abs(y - 0.970) - 0.016), 0)
        return d, lamp
    if kind == 327:                                             # two giraffes who have got into a knot, and a sailor who is thinking
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p + 0.560, y - 0.360, 0.200, 0.130), np.minimum(np.minimum(_reach(p, y, -0.700, 0.280, -0.720, 0.010), _reach(p, y, -0.620, 0.260, -0.610, 0.010)), np.minimum(_reach(p, y, -0.480, 0.260, -0.480, 0.010), _reach(p, y, -0.420, 0.300, -0.400, 0.010))) - 0.022)
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.420, 0.420, -0.200, 0.660), _reach(p, y, -0.200, 0.660, 0.140, 0.640)), np.minimum(_reach(p, y, 0.140, 0.640, 0.180, 0.800), _reach(p, y, 0.180, 0.800, -0.060, 0.840))) - 0.036)
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.060, 0.840, -0.240, 0.960) - 0.034, _reach(p, y, -0.240, 0.980, -0.340, 0.940) - 0.036), _reach(p, y, -0.740, 0.420, -0.800, 0.240) - 0.010))
        v = np.minimum(_oval(p - 0.540, y - 0.360, 0.200, 0.130), np.minimum(np.minimum(_reach(p, y, 0.680, 0.280, 0.700, 0.010), _reach(p, y, 0.600, 0.260, 0.590, 0.010)), np.minimum(_reach(p, y, 0.460, 0.260, 0.460, 0.010), _reach(p, y, 0.400, 0.300, 0.380, 0.010))) - 0.022)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.400, 0.420, 0.180, 0.560), _reach(p, y, 0.180, 0.560, -0.080, 0.560)), np.minimum(_reach(p, y, -0.080, 0.560, -0.120, 0.760), _reach(p, y, -0.120, 0.760, 0.060, 0.740))) - 0.036)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.060, 0.740, 0.300, 0.940) - 0.034, _reach(p, y, 0.300, 0.970, 0.400, 0.930) - 0.036), _reach(p, y, 0.720, 0.420, 0.780, 0.240) - 0.010))
        t = np.minimum(np.minimum(_reach(p, y, 0.940, 0.420, 0.940, 0.420) - 0.056, np.maximum(np.abs(p - 0.940) - 0.066, np.abs(y - 0.486) - 0.018)), np.minimum(_reach(p, y, 0.940, 0.310, 0.940, 0.200) - 0.056, np.minimum(np.minimum(_reach(p, y, 0.920, 0.180, 0.910, 0.020), _reach(p, y, 0.960, 0.180, 0.980, 0.020)) - 0.023, np.minimum(_reach(p, y, 0.900, 0.310, 0.850, 0.240), _reach(p, y, 0.850, 0.240, 0.890, 0.380)) - 0.017)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, -0.270, 1.000, -0.270, 1.000), _reach(p, y, 0.330, 0.990, 0.330, 0.990)), 0.012) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -0.220, 1.000, -0.210, 1.050), _reach(p, y, -0.260, 1.010, -0.260, 1.060)), np.minimum(_reach(p, y, 0.280, 0.990, 0.270, 1.040), _reach(p, y, 0.320, 1.000, 0.320, 1.050))), 0.009) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, -0.640, 0.400, -0.640, 0.400), _reach(p, y, -0.540, 0.330, -0.540, 0.330)), np.minimum(_reach(p, y, -0.460, 0.400, -0.460, 0.400), _reach(p, y, -0.300, 0.550, -0.300, 0.550))), 0.020) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, 0.620, 0.400, 0.620, 0.400), _reach(p, y, 0.520, 0.330, 0.520, 0.330)), np.minimum(_reach(p, y, 0.440, 0.400, 0.440, 0.400), _reach(p, y, 0.300, 0.490, 0.300, 0.490))), 0.020) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, -0.080, 0.662, -0.080, 0.662), _reach(p, y, 0.060, 0.650, 0.060, 0.650)), np.minimum(_reach(p, y, 0.040, 0.560, 0.040, 0.560), _reach(p, y, 0.060, 0.822, 0.060, 0.822))), 0.017) + 1.2 * _past(_reach(p, y, 0.890, 0.486, 0.990, 0.486), 0.007) + 1.1 * _past(np.minimum(_reach(p, y, 0.890, 0.300, 0.990, 0.300), np.minimum(_reach(p, y, 0.890, 0.260, 0.990, 0.260), _reach(p, y, 0.890, 0.220, 0.990, 0.220))), 0.007)
        return d, lamp
    if kind == 328:                                             # a hedgehog who would like a balloon, and the man who sells them, who has seen him
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(_oval(p + 0.560, y - 0.080, 0.300, 0.300 + 0.030 * np.sin(40 * p)), 0.050 - y), np.minimum(np.maximum(np.maximum(0 - 1.000 * p + 0.000 * y - 0.300, 0.196 * p - 0.981 * y + 0.118), 0.545 * p + 0.838 * y - 0.029), np.minimum(_reach(p, y, -0.680, 0.060, -0.680, 0.010), _reach(p, y, -0.400, 0.060, -0.400, 0.010)) - 0.024))
        v = np.minimum(np.minimum(_reach(p, y, 0.400, 0.480, 0.400, 0.480) - 0.064, np.maximum(np.abs(p - 0.400) - 0.110, np.abs(y - 0.540) - 0.012)), np.minimum(np.maximum(np.abs(p - 0.400) - 0.060, np.abs(y - 0.590) - 0.050), _reach(p, y, 0.410, 0.360, 0.430, 0.220) - 0.074))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.400, 0.200, 0.360, 0.020), _reach(p, y, 0.460, 0.200, 0.520, 0.020)) - 0.028, np.minimum(_reach(p, y, 0.350, 0.370, 0.220, 0.420) - 0.022, np.minimum(_reach(p, y, 0.480, 0.370, 0.600, 0.460), _reach(p, y, 0.600, 0.460, 0.620, 0.540)) - 0.022)))
        t = np.minimum(np.minimum(_oval(p - 0.480, y - 0.860, 0.090, 0.110), _oval(p - 0.660, y - 0.940, 0.090, 0.110)), np.minimum(_oval(p - 0.840, y - 0.840, 0.090, 0.110), _oval(p - 0.700, y - 0.720, 0.080, 0.100)))
        t = np.minimum(t, _oval(p + 0.080, y - 0.820, 0.090, 0.110))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.260, 0.160, -0.260, 0.160), 0.013) + 1.4 * _past(_reach(p, y, -0.110, 0.104, -0.110, 0.104), 0.018) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, -0.760, 0.180, -0.820, 0.260), _reach(p, y, -0.660, 0.220, -0.700, 0.330)), np.minimum(_reach(p, y, -0.560, 0.230, -0.570, 0.340), np.minimum(_reach(p, y, -0.460, 0.220, -0.440, 0.330), _reach(p, y, -0.640, 0.110, -0.700, 0.190)))), 0.008) + 1 * _past(np.minimum(np.minimum(_reach(p, y, 0.620, 0.540, 0.480, 0.750), _reach(p, y, 0.620, 0.540, 0.660, 0.830)), np.minimum(_reach(p, y, 0.620, 0.540, 0.830, 0.730), _reach(p, y, 0.620, 0.540, 0.690, 0.620))), 0.005) + 1 * _past(np.minimum(_reach(p, y, -0.080, 0.710, -0.050, 0.600), _reach(p, y, -0.050, 0.600, -0.100, 0.500)), 0.005) + 1.2 * _past(np.minimum(np.minimum(np.abs(_oval(p - 0.480, y - 0.860, 0.064, 0.084)), np.abs(_oval(p - 0.660, y - 0.940, 0.064, 0.084))), np.minimum(np.abs(_oval(p - 0.840, y - 0.840, 0.064, 0.084)), np.minimum(np.abs(_oval(p - 0.700, y - 0.720, 0.054, 0.074)), np.abs(_oval(p + 0.080, y - 0.820, 0.064, 0.084))))), 0.007) + 1.2 * _past(np.minimum(_reach(p, y, 0.370, 0.496, 0.370, 0.496), _reach(p, y, 0.420, 0.496, 0.420, 0.496)), 0.010) + 1.1 * _past(np.abs(_oval(p - 0.390, y - 0.450, 0.014, 0.018)), 0.006)
        return d, lamp
    if kind == 329:                                             # a bull at the ironing, and the red cloth, which has to look right for tonight
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_reach(p, y, -0.500, 0.340, -0.480, 0.620) - 0.140, np.minimum(_oval(p + 0.420, y - 0.850, 0.110, 0.120), _oval(p + 0.330, y - 0.800, 0.080, 0.060)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.560, 0.200, -0.570, 0.030), _reach(p, y, -0.430, 0.200, -0.420, 0.030)) - 0.050, np.minimum(np.minimum(_reach(p, y, -0.500, 0.930, -0.600, 0.970), _reach(p, y, -0.600, 0.970, -0.590, 1.050)), np.minimum(_reach(p, y, -0.350, 0.940, -0.250, 0.980), _reach(p, y, -0.250, 0.980, -0.270, 1.050))) - 0.018))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.400, 0.640, -0.200, 0.520), _reach(p, y, -0.200, 0.520, 0.000, 0.600)) - 0.046, np.minimum(np.minimum(_reach(p, y, -0.620, 0.340, -0.780, 0.300), _reach(p, y, -0.780, 0.300, -0.800, 0.160)) - 0.011, _oval(p + 0.804, y - 0.130, 0.024, 0.046))))
        v = np.minimum(np.maximum(np.abs(p - 0.260) - 0.460, np.abs(y - 0.460) - 0.022), np.minimum(np.minimum(_reach(p, y, -0.020, 0.440, 0.440, 0.020), _reach(p, y, 0.460, 0.440, 0.020, 0.020)) - 0.015, np.maximum(np.abs(p - 0.230) - 0.240, np.abs(y - 0.012) - 0.012)))
        v = np.minimum(v, np.maximum(np.abs(p - 0.400) - 0.170, np.abs(y - 0.330 + 0.020 * np.sin(24 * p)) - 0.130))
        t = np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.490, 0.447 * p + 0.894 * y - 0.505), 0 - 0.981 * p + 0.196 * y - 0.165), np.minimum(_reach(p, y, -0.050, 0.620, 0.070, 0.620) - 0.012, np.maximum(np.abs(p - 0.850) - 0.016, np.abs(y - 0.420) - 0.420)))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p - 0.850) - 0.100, np.abs(y - 0.012) - 0.012), np.minimum(_oval(p - 0.850, y - 0.850, 0.150, 0.030), np.maximum(np.abs(p - 0.850) - 0.074, np.abs(y - 0.900) - 0.044))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.390, 0.880, -0.390, 0.880), 0.013) + 1.4 * _past(np.abs(_oval(p + 0.280, y - 0.770, 0.026, 0.030)), 0.008) + 1.2 * _past(np.abs(np.maximum(np.abs(p - 0.400) - 0.148, np.abs(y - 0.330 + 0.020 * np.sin(24 * p)) - 0.108)), 0.006) + 1 * _past(np.minimum(_reach(p, y, 0.320, 0.420, 0.310, 0.230), np.minimum(_reach(p, y, 0.400, 0.420, 0.400, 0.230), _reach(p, y, 0.480, 0.420, 0.490, 0.230))), 0.005) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, 0.180, 0.520, 0.240, 0.580), _reach(p, y, 0.240, 0.580, 0.200, 0.640)), np.minimum(_reach(p, y, 0.280, 0.540, 0.340, 0.610), _reach(p, y, 0.340, 0.610, 0.300, 0.680))), 0.008) + 1 * _past(_reach(p, y, -0.040, 0.510, 0.100, 0.510), 0.007) + 1.1 * _past(_reach(p, y, 0.780, 0.880, 0.920, 0.880), 0.008) + 1.1 * _past(np.maximum(np.abs(p + 0.490) - 0.150, np.abs(y - 0.440) - 0.007), 0) + 1 * _past(np.minimum(_reach(p, y, -0.500, 0.420, -0.560, 0.340), _reach(p, y, -0.480, 0.420, -0.440, 0.330)), 0.006)
        return d, lamp
    if kind == 330:                                             # a snail at the pump, filling up
        s = np.abs(x)
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(_oval(p - 0.360, y - 0.400, 0.330, 0.330), np.minimum(np.minimum(_reach(p, y, 0.760, 0.070, -0.100, 0.080), _reach(p, y, -0.100, 0.080, -0.240, 0.260)) - 0.070, _reach(p, y, -0.240, 0.260, -0.240, 0.440) - 0.072))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.270, 0.500, -0.330, 0.700), _reach(p, y, -0.210, 0.500, -0.180, 0.710)) - 0.012, np.minimum(_reach(p, y, -0.330, 0.710, -0.330, 0.710), _reach(p, y, -0.180, 0.720, -0.180, 0.720)) - 0.028))
        v = np.minimum(np.maximum(np.abs(p + 0.800) - 0.150, np.abs(y - 0.350) - 0.350), np.minimum(_oval(p + 0.800, y - 0.850, 0.130, 0.130), np.maximum(np.abs(p + 0.800) - 0.190, np.abs(y - 0.020) - 0.020)))
        t = np.minimum(np.minimum(_reach(p, y, -0.650, 0.460, -0.560, 0.180), np.minimum(_reach(p, y, -0.560, 0.180, -0.420, 0.160), _reach(p, y, -0.420, 0.160, -0.160, 0.820))) - 0.012, np.minimum(_reach(p, y, -0.160, 0.820, 0.140, 0.860) - 0.012, _reach(p, y, 0.140, 0.860, 0.200, 0.720) - 0.026))
        t = np.minimum(t, np.minimum(np.maximum(np.abs(p - 0.920) - 0.012, np.abs(y - 0.340) - 0.340), np.maximum(np.abs(p - 0.900) - 0.110, np.abs(y - 0.740) - 0.070)))
        d = np.minimum(np.minimum(q, v), t)
        a = np.arctan2(y - 0.400, p - 0.360)
        s = np.sqrt((p - 0.360) * (p - 0.360) + (y - 0.400) * (y - 0.400))
        lamp = 1.1 * _past(np.abs(np.sin(0.5 * a + 30 * s)), 0.200) * _past(s, 0.290) * _past(0.020, s) + 1.4 * _past(np.minimum(_reach(p, y, -0.330, 0.712, -0.330, 0.712), _reach(p, y, -0.180, 0.722, -0.180, 0.722)), 0.012) + 1.1 * _past(_reach(p, y, -0.300, 0.380, -0.250, 0.366), 0.007) + 1.2 * _past(np.maximum(np.abs(p + 0.800) - 0.110, np.abs(y - 0.560) - 0.070), 0) * _past(0.018, np.abs(y - 0.560)) + 1 * _past(np.abs(np.maximum(np.abs(p + 0.800) - 0.100, np.abs(y - 0.250) - 0.160)), 0.006) + 1.3 * _past(np.abs(_oval(p + 0.800, y - 0.850, 0.094, 0.094)), 0.010) + 1.2 * _past(np.minimum(_reach(p, y, -0.850, 0.850, -0.750, 0.850), _reach(p, y, -0.800, 0.800, -0.800, 0.900)), 0.012) + 1.1 * _past(np.minimum(_reach(p, y, 0.840, 0.760, 0.960, 0.760), _reach(p, y, 0.840, 0.720, 0.920, 0.720)), 0.008) + 1 * _past(_reach(p, y, 0.140, 0.040, 0.700, 0.040), 0.006)
        return d, lamp
    if kind == 331:                                             # a machine with a claw, and a bear who has nearly got one
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(np.abs(p - 0.300) - 0.420, np.abs(y - 0.180) - 0.180), np.minimum(np.maximum(np.abs(p - 0.300) - 0.440, np.abs(y - 0.990) - 0.050), np.maximum(np.minimum(np.abs(p + 0.110), np.abs(p - 0.710)) - 0.012, np.abs(y - 0.660) - 0.300)))
        v = np.minimum(_oval(p + 0.560, y - 0.330, 0.180, 0.240), np.minimum(_oval(p + 0.500, y - 0.680, 0.130, 0.120), np.minimum(_reach(p, y, -0.600, 0.780, -0.600, 0.780), _reach(p, y, -0.430, 0.790, -0.430, 0.790)) - 0.044))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.640, 0.140, -0.660, 0.040), _reach(p, y, -0.480, 0.140, -0.470, 0.040)) - 0.060, np.minimum(_reach(p, y, -0.440, 0.460, -0.180, 0.420) - 0.044, np.minimum(_reach(p, y, -0.170, 0.360, -0.170, 0.440) - 0.012, _reach(p, y, -0.170, 0.460, -0.170, 0.460) - 0.026))))
        t = np.minimum(_reach(p, y, 0.300, 0.940, 0.300, 0.820) - 0.010, np.minimum(np.minimum(_reach(p, y, 0.300, 0.820, 0.210, 0.760), _reach(p, y, 0.210, 0.760, 0.250, 0.680)), np.minimum(_reach(p, y, 0.300, 0.820, 0.390, 0.760), _reach(p, y, 0.390, 0.760, 0.350, 0.680))) - 0.013)
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.300, 0.710, 0.300, 0.710) - 0.040, _reach(p, y, 0.300, 0.640, 0.300, 0.580) - 0.034), np.minimum(np.minimum(_reach(p, y, 0.290, 0.560, 0.270, 0.480), _reach(p, y, 0.310, 0.560, 0.340, 0.490)) - 0.015, np.minimum(_reach(p, y, 0.280, 0.650, 0.200, 0.600), _reach(p, y, 0.320, 0.650, 0.400, 0.600)) - 0.012)))
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.000, 0.440, 0.000, 0.440), np.minimum(_reach(p, y, 0.150, 0.420, 0.150, 0.420), np.minimum(_reach(p, y, 0.460, 0.430, 0.460, 0.430), _reach(p, y, 0.600, 0.450, 0.600, 0.450)))) - 0.040, np.minimum(_reach(p, y, 0.000, 0.360, 0.000, 0.350), _reach(p, y, 0.600, 0.360, 0.600, 0.350)) - 0.040))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(_reach(p, y, -0.450, 0.710, -0.450, 0.710), _reach(p, y, -0.530, 0.710, -0.530, 0.710)), 0.012) + 1.2 * _past(_oval(p + 0.450, y - 0.660, 0.024, 0.016), 0) + 1 * _past(np.abs(_oval(p + 0.470, y - 0.646, 0.060, 0.040)), 0.005) + 1.3 * _past(np.abs(y - 0.990), 0.018) * _past(np.abs(p - 0.300), 0.400) * _past(np.sin(60 * p), 0) + 1 * _past(np.abs(np.maximum(np.abs(p - 0.300) - 0.390, np.abs(y - 0.655) - 0.275)), 0.006) + 1.2 * _past(np.abs(np.maximum(np.abs(p - 0.500) - 0.110, np.abs(y - 0.160) - 0.090)), 0.007) + 1.2 * _past(np.maximum(np.abs(p - 0.080) - 0.080, np.abs(y - 0.240) - 0.030), 0) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, 0.287, 0.716, 0.287, 0.716), _reach(p, y, 0.313, 0.716, 0.313, 0.716)), np.minimum(np.minimum(_reach(p, y, -0.012, 0.446, -0.012, 0.446), _reach(p, y, 0.014, 0.446, 0.014, 0.446)), np.minimum(_reach(p, y, 0.588, 0.456, 0.588, 0.456), _reach(p, y, 0.614, 0.456, 0.614, 0.456)))), 0.007) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, 0.138, 0.426, 0.138, 0.426), _reach(p, y, 0.164, 0.426, 0.164, 0.426)), np.minimum(_reach(p, y, 0.448, 0.436, 0.448, 0.436), _reach(p, y, 0.474, 0.436, 0.474, 0.436))), 0.007)
        return d, lamp
    if kind == 332:                                             # somebody reading in the street, by the light of a fish
        p = np.where(b < 0.5, x, -x)
        q = np.maximum(_oval(p - 0.340, y - 0.640, 0.400, 0.300), -np.maximum(np.maximum(0 - 1.000 * p + 0.000 * y - 0.200, 0.316 * p - 0.949 * y + 0.500), 0.316 * p + 0.949 * y - 0.601))
        q = np.minimum(q, np.minimum(np.maximum(np.maximum(0 - 0.646 * p + 0.763 * y - 0.049, 1.000 * p + 0.000 * y - 0.940), 0 - 0.646 * p - 0.763 * y + 0.928), np.minimum(np.maximum(np.maximum(0 - 0.062 * p - 0.998 * y + 0.913, 0.970 * p + 0.243 * y - 0.757), 0 - 0.447 * p + 0.894 * y - 0.698), np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.380, 1.000 * p + 0.000 * y - 0.480), 0 - 0.585 * p - 0.811 * y + 0.484))))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.200, 0.900, 0.060, 1.040), _reach(p, y, 0.060, 1.040, -0.280, 1.020)), _reach(p, y, -0.280, 1.020, -0.440, 0.860)) - 0.014)
        v = np.minimum(np.minimum(_reach(p, y, -0.560, 0.480, -0.560, 0.480) - 0.060, np.maximum(np.abs(p + 0.560) - 0.100, np.abs(y - 0.532) - 0.012)), np.minimum(_reach(p, y, -0.580, 0.360, -0.590, 0.220) - 0.070, np.minimum(_reach(p, y, -0.610, 0.200, -0.620, 0.020), _reach(p, y, -0.560, 0.200, -0.540, 0.020)) - 0.027))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.560, 0.370, -0.440, 0.330) - 0.022, np.minimum(np.maximum(np.maximum(0.936 * p + 0.351 * y + 0.257, 0 - 0.243 * p - 0.970 * y + 0.179), 0 - 0.990 * p + 0.141 * y - 0.498), _oval(p + 0.550, y - 0.560, 0.064, 0.044))))
        t = np.minimum(np.maximum(np.abs(p + 0.900) - 0.090, np.abs(y - 0.110) - 0.110), _oval(p + 0.900, y - 0.220, 0.110, 0.030))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.7 * _past(_oval(p + 0.450, y - 0.820, 0.050, 0.060), 0) + 1 * _past(np.minimum(np.minimum(_reach(p, y, -0.540, 0.780, -0.600, 0.750), _reach(p, y, -0.360, 0.780, -0.300, 0.750)), np.minimum(_reach(p, y, -0.490, 0.720, -0.520, 0.660), _reach(p, y, -0.410, 0.720, -0.380, 0.660))), 0.008) + 1.4 * _past(np.abs(_oval(p - 0.200, y - 0.760, 0.050, 0.050)), 0.010) + 1.5 * _past(_reach(p, y, 0.190, 0.756, 0.190, 0.756), 0.014) + 1.5 * _past(np.minimum(np.minimum(np.maximum(np.maximum(0.330 * p + 0.944 * y - 0.597, 0.957 * p - 0.290 * y + 0.162), 0 - 0.970 * p - 0.243 * y + 0.136), np.maximum(np.maximum(0.330 * p + 0.944 * y - 0.600, 0.910 * p - 0.414 * y + 0.168), 0 - 0.945 * p - 0.326 * y + 0.249)), np.minimum(np.maximum(np.maximum(0.371 * p - 0.928 * y + 0.483, 0.955 * p + 0.296 * y - 0.186), 0 - 0.959 * p + 0.285 * y - 0.157), np.maximum(np.maximum(0.316 * p - 0.949 * y + 0.495, 0.954 * p + 0.301 * y - 0.252), 0 - 0.936 * p + 0.351 * y - 0.134))), 0) + 1.1 * _past(np.minimum(_reach(p, y, 0.360, 0.700, 0.420, 0.620), np.minimum(_reach(p, y, 0.420, 0.620, 0.360, 0.540), _reach(p, y, 0.480, 0.700, 0.540, 0.620))), 0.008) + 1 * _past(np.minimum(_reach(p, y, 0.760, 0.660, 0.900, 0.760), _reach(p, y, 0.760, 0.620, 0.900, 0.520)), 0.007) + 1.3 * _past(np.minimum(_reach(p, y, -0.440, 0.440, -0.380, 0.280), _reach(p, y, -0.530, 0.490, -0.500, 0.486)), 0.008)
        return d, lamp
    if kind == 333:                                             # a wolf up on a hill, howling at a street lamp, and the moon, which has seen
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.maximum(_oval(p + 0.360, y, 0.560, 0.260), -y), np.minimum(_reach(p, y, -0.480, 0.330, -0.300, 0.560) - 0.110, np.minimum(_reach(p, y, -0.300, 0.600, -0.240, 0.740) - 0.074, _reach(p, y, -0.220, 0.770, -0.100, 0.920) - 0.044)))
        q = np.minimum(q, np.minimum(np.maximum(np.maximum(0.614 * p - 0.789 * y + 0.784, 0.333 * p + 0.943 * y - 0.713), 0 - 0.852 * p - 0.524 * y + 0.143), np.minimum(_reach(p, y, -0.200, 0.750, -0.060, 0.820) - 0.024, np.minimum(_reach(p, y, -0.240, 0.500, -0.200, 0.250), _reach(p, y, -0.320, 0.460, -0.300, 0.250)) - 0.032)))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.560, 0.300, -0.720, 0.260), _reach(p, y, -0.720, 0.260, -0.840, 0.330)) - 0.040, _reach(p, y, -0.480, 0.260, -0.400, 0.260) - 0.030))
        v = np.minimum(np.maximum(np.abs(p - 0.420) - 0.018, np.abs(y - 0.400) - 0.400), np.minimum(np.maximum(np.abs(p - 0.420) - 0.060, np.abs(y - 0.030) - 0.030), np.minimum(np.maximum(np.abs(p - 0.420) - 0.090, np.abs(y - 0.810) - 0.012), np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.990, 0.537 * p + 0.844 * y - 1.120), 0 - 0.537 * p + 0.844 * y - 0.669))))
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.350, 0.820, 0.320, 0.980), _reach(p, y, 0.490, 0.820, 0.520, 0.980)) - 0.009, _reach(p, y, 0.340, 0.700, 0.500, 0.700) - 0.012))
        t = _oval(p - 0.830, y - 0.620, 0.130, 0.130)
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.6 * _past(_oval(p - 0.420, y - 0.890, 0.050, 0.064), 0) + 1 * _past(np.minimum(np.minimum(_reach(p, y, 0.240, 0.900, 0.180, 0.900), _reach(p, y, 0.600, 0.900, 0.660, 0.900)), np.minimum(_reach(p, y, 0.250, 0.800, 0.190, 0.760), np.minimum(_reach(p, y, 0.590, 0.800, 0.640, 0.760), _reach(p, y, 0.250, 1.000, 0.200, 1.040)))), 0.008) + 1.4 * _past(_reach(p, y, -0.200, 0.810, -0.200, 0.810), 0.012) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -0.060, 0.980, -0.020, 1.040), _reach(p, y, 0.000, 0.940, 0.050, 0.980)), _reach(p, y, -0.120, 1.000, -0.120, 1.060)), 0.009) + 1.3 * _past(np.abs(_oval(p - 0.830, y - 0.620, 0.110, 0.110)), 0.010) + 1.3 * _past(np.minimum(_reach(p, y, 0.790, 0.650, 0.790, 0.650), _reach(p, y, 0.860, 0.650, 0.860, 0.650)), 0.015) + 1.2 * _past(np.minimum(_reach(p, y, 0.780, 0.560, 0.830, 0.576), _reach(p, y, 0.830, 0.576, 0.880, 0.560)), 0.008) + 1.1 * _past(np.minimum(_reach(p, y, 0.760, 0.700, 0.810, 0.684), _reach(p, y, 0.840, 0.684, 0.890, 0.700)), 0.007)
        return d, lamp
    if kind == 334:                                             # a crocodile who is standing in for the letterbox, and somebody with a letter
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_reach(p, y, -0.400, 0.240, -0.400, 0.520) - 0.150, np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.600, 0.651 * p - 0.759 * y + 0.612), 0 - 0.258 * p + 0.966 * y - 0.721)), np.minimum(_reach(p, y, -0.400, 0.700, -0.060, 0.960) - 0.050, _reach(p, y, -0.300, 0.660, 0.040, 0.720) - 0.050)), _reach(p, y, -0.440, 0.820, -0.440, 0.820) - 0.070)
        q = np.minimum(q, np.minimum(np.minimum(np.minimum(_reach(p, y, -0.500, 0.120, -0.520, 0.030) - 0.060, _reach(p, y, -0.320, 0.120, -0.280, 0.030) - 0.060), np.minimum(_reach(p, y, -0.520, 0.180, -0.760, 0.080) - 0.060, _reach(p, y, -0.760, 0.080, -0.960, 0.040) - 0.026)), _reach(p, y, -0.300, 0.460, -0.160, 0.400) - 0.030))
        v = np.minimum(np.minimum(np.minimum(_oval(p - 0.560, y - 0.800, 0.075, 0.085), np.maximum(np.abs(p - 0.570) - 0.085, np.abs(y - 0.885) - 0.026)), np.minimum(_reach(p, y, 0.560, 0.620, 0.580, 0.400) - 0.090, _reach(p, y, 0.540, 0.360, 0.480, 0.030) - 0.032)), _reach(p, y, 0.620, 0.360, 0.700, 0.030) - 0.032)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.520, 0.640, 0.340, 0.700), _reach(p, y, 0.340, 0.700, 0.200, 0.820)) - 0.026, _reach(p, y, 0.600, 0.620, 0.740, 0.480) - 0.026))
        t = np.minimum(np.minimum(np.maximum(np.abs(p - 0.800) - 0.110, np.abs(y - 0.360) - 0.120), _reach(p, y, 0.740, 0.480, 0.580, 0.680) - 0.010), np.minimum(np.maximum(np.abs(p + 0.860) - 0.120, np.abs(y - 0.900) - 0.060), _reach(p, y, -0.860, 0.840, -0.860, 0.000) - 0.012))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.440, 0.850, -0.440, 0.850), 0.014) + 1.2 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.320, 0.800, -0.300, 0.750), _reach(p, y, -0.300, 0.750, -0.240, 0.820)), np.minimum(_reach(p, y, -0.240, 0.820, -0.220, 0.780), _reach(p, y, -0.220, 0.780, -0.160, 0.880))), np.minimum(_reach(p, y, -0.160, 0.880, -0.140, 0.830), _reach(p, y, -0.140, 0.830, -0.080, 0.920))), 0.007) + 1.2 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.240, 0.700, -0.200, 0.750), _reach(p, y, -0.200, 0.750, -0.160, 0.710)), np.minimum(_reach(p, y, -0.160, 0.710, -0.120, 0.760), _reach(p, y, -0.120, 0.760, -0.080, 0.720))), _reach(p, y, -0.080, 0.720, -0.040, 0.760)), 0.007) + 1.5 * _past(np.abs(np.maximum(np.abs(p - 0.150) - 0.060, np.abs(y - 0.850) - 0.040)), 0.009) + 1.2 * _past(np.minimum(_reach(p, y, 0.100, 0.880, 0.150, 0.850), _reach(p, y, 0.150, 0.850, 0.200, 0.880)), 0.006) + 1.1 * _past(np.abs(np.maximum(np.abs(p + 0.400) - 0.090, np.abs(y - 0.440) - 0.100)), 0.007) + 1 * _past(np.minimum(np.minimum(_reach(p, y, -0.460, 0.480, -0.340, 0.480), _reach(p, y, -0.460, 0.440, -0.340, 0.440)), _reach(p, y, -0.460, 0.400, -0.340, 0.400)), 0.006) + 1.3 * _past(_reach(p, y, 0.500, 0.810, 0.500, 0.810), 0.010) + 1 * _past(np.abs(np.maximum(np.abs(p - 0.800) - 0.070, np.abs(y - 0.340) - 0.050)), 0.007) + 1.2 * _past(np.minimum(_reach(p, y, -0.950, 0.920, -0.770, 0.920), _reach(p, y, -0.950, 0.880, -0.820, 0.880)), 0.007)
        return d, lamp
    if kind == 335:                                             # a whale at the bus stop, and an old lady who was there before him
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_oval(p + 0.220, y - 0.360, 0.460, 0.300), np.minimum(_reach(p, y, -0.620, 0.300, -0.860, 0.440), _reach(p, y, -0.860, 0.440, -0.880, 0.620)) - 0.060), np.minimum(np.maximum(np.maximum(0 - 0.707 * p - 0.707 * y - 0.212, 0.351 * p + 0.936 * y - 0.339), 0.986 * p + 0.164 * y + 0.773), np.maximum(np.maximum(0.707 * p - 0.707 * y + 1.032, 0 - 0.351 * p + 0.936 * y - 0.957), 0 - 0.986 * p + 0.164 * y - 0.963))), np.maximum(np.maximum(0.196 * p + 0.981 * y - 0.118, 0.447 * p - 0.894 * y + 0.045), 0 - 1.000 * p + 0.000 * y - 0.100))
        v = np.minimum(np.minimum(np.minimum(_reach(p, y, 0.520, 0.440, 0.520, 0.440) - 0.070, _reach(p, y, 0.520, 0.320, 0.540, 0.160) - 0.080), np.minimum(np.maximum(np.abs(p - 0.530) - 0.090, np.abs(y - 0.050) - 0.050), _reach(p, y, 0.550, 0.520, 0.550, 0.520) - 0.036)), _reach(p, y, 0.480, 0.320, 0.400, 0.220) - 0.022)
        v = np.minimum(v, np.minimum(np.maximum(np.abs(p - 0.380) - 0.055, np.abs(y - 0.150) - 0.050), np.minimum(np.minimum(_reach(p, y, 0.340, 0.180, 0.340, 0.250), _reach(p, y, 0.340, 0.250, 0.420, 0.250)), _reach(p, y, 0.420, 0.250, 0.420, 0.180)) - 0.010))
        t = np.minimum(np.minimum(_reach(p, y, 0.840, 0.000, 0.840, 1.000) - 0.016, _reach(p, y, 0.840, 0.940, 0.840, 0.940) - 0.085), np.maximum(np.abs(p - 0.880) - 0.075, np.abs(y - 0.560) - 0.130))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.060, 0.420, 0.060, 0.420), 0.016) + 1.2 * _past(np.minimum(_reach(p, y, 0.230, 0.300, 0.120, 0.250), _reach(p, y, 0.120, 0.250, -0.020, 0.270)), 0.008) + 1 * _past(np.minimum(_reach(p, y, -0.100, 0.170, -0.440, 0.180), _reach(p, y, -0.020, 0.210, -0.500, 0.230)), 0.006) + 1.3 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.200, 0.670, -0.200, 0.780), _reach(p, y, -0.200, 0.780, -0.280, 0.860)), _reach(p, y, -0.200, 0.780, -0.120, 0.860)), _reach(p, y, -0.200, 0.800, -0.200, 0.900)), 0.008) + 1.4 * _past(np.abs(_oval(p - 0.840, y - 0.940, 0.062, 0.062)), 0.010) + 1.2 * _past(_reach(p, y, 0.800, 0.940, 0.880, 0.940), 0.007) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, 0.830, 0.650, 0.930, 0.650), _reach(p, y, 0.830, 0.600, 0.930, 0.600)), np.minimum(_reach(p, y, 0.830, 0.550, 0.930, 0.550), _reach(p, y, 0.830, 0.500, 0.900, 0.500))), 0.006) + 1.2 * _past(np.minimum(_reach(p, y, 0.490, 0.450, 0.490, 0.450), _reach(p, y, 0.540, 0.450, 0.540, 0.450)), 0.009) + 1.1 * _past(np.abs(np.maximum(np.abs(p + 0.360) - 0.100, np.abs(y - 0.400) - 0.080)), 0.006) + 1 * _past(np.minimum(np.minimum(_reach(p, y, -0.440, 0.440, -0.300, 0.440), _reach(p, y, -0.440, 0.400, -0.300, 0.400)), _reach(p, y, -0.440, 0.360, -0.340, 0.360)), 0.005)
        return d, lamp
    if kind == 336:                                             # a tug of war between an elephant and a mouse, and the mouse has got it
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_oval(p + 0.580, y - 0.420, 0.260, 0.220), _reach(p, y, -0.320, 0.580, -0.320, 0.580) - 0.130), np.minimum(_oval(p + 0.420, y - 0.600, 0.090, 0.140), np.minimum(_reach(p, y, -0.220, 0.540, -0.120, 0.420), _reach(p, y, -0.120, 0.420, -0.020, 0.440)) - 0.040)), _reach(p, y, -0.720, 0.280, -0.600, 0.050) - 0.060)
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.600, 0.260, -0.460, 0.050) - 0.060, _reach(p, y, -0.420, 0.280, -0.240, 0.060) - 0.060), np.minimum(_reach(p, y, -0.360, 0.320, -0.140, 0.080) - 0.056, _reach(p, y, -0.820, 0.460, -0.920, 0.340) - 0.010)))
        v = np.minimum(np.minimum(np.minimum(_oval(p - 0.600, y - 0.150, 0.100, 0.080), _reach(p, y, 0.490, 0.240, 0.490, 0.240) - 0.050), np.minimum(_reach(p, y, 0.450, 0.310, 0.450, 0.310) - 0.036, _reach(p, y, 0.540, 0.310, 0.540, 0.310) - 0.036)), _reach(p, y, 0.660, 0.100, 0.800, 0.020) - 0.016)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.620, 0.080, 0.740, 0.020) - 0.016, _reach(p, y, 0.540, 0.200, 0.420, 0.300) - 0.012), np.minimum(_reach(p, y, 0.700, 0.180, 0.860, 0.120), _reach(p, y, 0.860, 0.120, 0.940, 0.240)) - 0.009))
        t = np.minimum(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.040, 0.440, 0.180, 0.360), _reach(p, y, 0.180, 0.360, 0.420, 0.300)) - 0.014, np.maximum(np.abs(p - 0.180) - 0.012, np.abs(y - 0.440) - 0.100)), np.minimum(np.maximum(np.maximum(0 - 1.000 * p + 0.000 * y + 0.180, 0.316 * p - 0.949 * y + 0.379), 0.316 * p + 0.949 * y - 0.569), np.maximum(np.abs(p - 1.020) - 0.050, np.abs(y - 0.200) - 0.200))), _reach(p, y, 1.020, 0.460, 1.020, 0.460) - 0.050)
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.270, 0.620, -0.270, 0.620), 0.013) + 1.1 * _past(np.abs(_oval(p + 0.420, y - 0.600, 0.060, 0.105)), 0.007) + 1.2 * _past(_reach(p, y, -0.330, 0.710, -0.240, 0.670), 0.008) + 1.3 * _past(_reach(p, y, 0.460, 0.250, 0.460, 0.250), 0.010) + 1.1 * _past(np.abs(_oval(p - 0.450, y - 0.310, 0.020, 0.020)), 0.006) + 1.1 * _past(np.abs(_oval(p - 0.540, y - 0.310, 0.020, 0.020)), 0.006) + 1.3 * _past(np.minimum(_reach(p, y, 0.020, 0.000, 0.020, 0.050), _reach(p, y, 0.340, 0.000, 0.340, 0.050)), 0.008) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -0.160, 0.740, -0.080, 0.820), _reach(p, y, -0.100, 0.680, 0.000, 0.720)), _reach(p, y, -0.240, 0.780, -0.220, 0.880)), 0.006) + 1.2 * _past(np.minimum(_reach(p, y, 1.000, 0.470, 1.000, 0.470), _reach(p, y, 1.040, 0.470, 1.040, 0.470)), 0.009) + 1 * _past(np.minimum(np.minimum(_reach(p, y, -0.800, 0.030, -0.700, 0.070), _reach(p, y, -0.680, 0.030, -0.580, 0.020)), _reach(p, y, -0.400, 0.020, -0.300, 0.050)), 0.006)
        return d, lamp
    if kind == 337:                                             # a crocodile who is being the bridge, and the band going over
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_reach(p, y, -0.620, 0.360, 0.440, 0.360) - 0.070, _reach(p, y, 0.400, 0.400, 0.800, 0.420) - 0.030), np.minimum(_reach(p, y, 0.420, 0.320, 0.760, 0.310) - 0.024, _reach(p, y, -0.620, 0.360, -0.920, 0.310) - 0.056)), _reach(p, y, -0.920, 0.310, -1.060, 0.300) - 0.030)
        q = np.minimum(q, np.minimum(np.minimum(np.minimum(_reach(p, y, 0.400, 0.440, 0.400, 0.440) - 0.044, np.maximum(np.abs(p + 0.960) - 0.140, np.abs(y - 0.110) - 0.130)), np.minimum(np.maximum(np.abs(p - 0.860) - 0.200, np.abs(y - 0.130) - 0.150), _reach(p, y, -0.480, 0.320, -0.520, 0.200) - 0.026)), _reach(p, y, 0.240, 0.320, 0.280, 0.200) - 0.026))
        v = np.minimum(np.minimum(np.minimum(_reach(p, y, -0.480, 0.900, -0.480, 0.900) - 0.052, _reach(p, y, -0.480, 0.760, -0.480, 0.640) - 0.054), np.minimum(_reach(p, y, -0.500, 0.600, -0.560, 0.450) - 0.022, _reach(p, y, -0.460, 0.600, -0.380, 0.450) - 0.022)), np.maximum(np.abs(p + 0.480) - 0.046, np.abs(y - 0.965) - 0.030))
        v = np.minimum(v, np.minimum(np.minimum(np.minimum(_reach(p, y, -0.060, 0.900, -0.060, 0.900) - 0.052, _reach(p, y, -0.060, 0.760, -0.060, 0.640) - 0.054), np.minimum(_reach(p, y, -0.080, 0.600, -0.140, 0.450) - 0.022, _reach(p, y, -0.040, 0.600, 0.040, 0.450) - 0.022)), np.maximum(np.abs(p + 0.060) - 0.046, np.abs(y - 0.965) - 0.030)))
        t = np.minimum(np.minimum(np.minimum(_oval(p + 0.300, y - 0.700, 0.095, 0.110), np.minimum(_reach(p, y, -0.060, 0.800, 0.060, 0.760), _reach(p, y, 0.060, 0.760, 0.120, 0.660)) - 0.018), np.minimum(np.minimum(_reach(p, y, 0.080, 0.620, 0.200, 0.660), _reach(p, y, 0.200, 0.660, 0.200, 0.860)) - 0.034, np.maximum(np.maximum(0 - 0.857 * p - 0.514 * y + 0.604, 0.000 * p + 1.000 * y - 1.040), 0.857 * p - 0.514 * y + 0.261))), _reach(p, y, 0.440, 0.780, 0.440, 0.780) - 0.044)
        t = np.minimum(t, np.minimum(np.minimum(np.minimum(_reach(p, y, 0.440, 0.680, 0.440, 0.600) - 0.044, _reach(p, y, 0.420, 0.580, 0.380, 0.470) - 0.020), np.minimum(_reach(p, y, 0.460, 0.580, 0.520, 0.470) - 0.020, _reach(p, y, 0.440, 0.700, 0.560, 0.740) - 0.016)), _reach(p, y, 0.560, 0.600, 0.560, 0.920) - 0.010))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.abs(_oval(p + 0.300, y - 0.700, 0.070, 0.085)), 0.010) + 1.3 * _past(np.abs(_oval(p - 0.200, y - 1.020, 0.100, 0.026)), 0.009) + 1.3 * _past(_reach(p, y, 0.400, 0.455, 0.400, 0.455), 0.011) + 1.2 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, 0.440, 0.385, 0.500, 0.355), _reach(p, y, 0.500, 0.355, 0.550, 0.385)), np.minimum(_reach(p, y, 0.550, 0.385, 0.600, 0.355), _reach(p, y, 0.600, 0.355, 0.650, 0.385))), np.minimum(_reach(p, y, 0.650, 0.385, 0.700, 0.355), _reach(p, y, 0.700, 0.355, 0.750, 0.385))), 0.007) + 1.2 * _past(np.minimum(_reach(p, y, -0.540, 0.935, -0.420, 0.935), _reach(p, y, -0.120, 0.935, 0.000, 0.935)), 0.008) + 1.1 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.560, 0.425, -0.500, 0.450), _reach(p, y, -0.500, 0.450, -0.440, 0.425)), np.minimum(_reach(p, y, -0.440, 0.425, -0.380, 0.450), _reach(p, y, -0.380, 0.450, -0.320, 0.425))), np.minimum(np.minimum(_reach(p, y, -0.320, 0.425, -0.260, 0.450), _reach(p, y, -0.260, 0.450, -0.200, 0.425)), np.minimum(_reach(p, y, -0.200, 0.425, -0.140, 0.450), _reach(p, y, -0.140, 0.450, -0.080, 0.425)))), 0.007) + 1.1 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.480, 0.780, -0.480, 0.780), _reach(p, y, -0.480, 0.720, -0.480, 0.720)), np.minimum(_reach(p, y, -0.480, 0.660, -0.480, 0.660), _reach(p, y, -0.060, 0.780, -0.060, 0.780))), np.minimum(_reach(p, y, -0.060, 0.720, -0.060, 0.720), _reach(p, y, -0.060, 0.660, -0.060, 0.660))), 0.009) + 1 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.800, 0.050, -0.600, 0.070), _reach(p, y, -0.600, 0.070, -0.400, 0.050)), np.minimum(_reach(p, y, -0.400, 0.050, -0.200, 0.070), _reach(p, y, -0.200, 0.070, 0.000, 0.050))), np.minimum(np.minimum(_reach(p, y, 0.000, 0.050, 0.200, 0.070), _reach(p, y, 0.200, 0.070, 0.400, 0.050)), _reach(p, y, 0.400, 0.050, 0.620, 0.070))), 0.006) + 1.2 * _past(np.minimum(_reach(p, y, 0.560, 0.920, 0.660, 0.890), _reach(p, y, 0.660, 0.890, 0.560, 0.860)), 0.009)
        return d, lamp
    if kind == 338:                                             # a butterfly with a net, and a man with nowhere to go
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_reach(p, y, -0.340, 0.500, -0.460, 0.800) - 0.026, _reach(p, y, -0.320, 0.860, -0.320, 0.860) - 0.050), np.minimum(_oval(p + 0.600, y - 0.780, 0.190, 0.160), _oval(p + 0.580, y - 0.520, 0.140, 0.120))), _reach(p, y, -0.360, 0.900, -0.420, 1.020) - 0.012)
        q = np.minimum(q, np.minimum(np.minimum(np.minimum(_reach(p, y, -0.300, 0.910, -0.280, 1.030) - 0.012, _reach(p, y, -0.340, 0.840, -0.380, 0.520) - 0.026), np.minimum(_reach(p, y, -0.360, 0.700, -0.160, 0.660) - 0.012, _reach(p, y, -0.380, 0.560, -0.460, 0.420) - 0.012)), _reach(p, y, -0.360, 0.540, -0.320, 0.400) - 0.012))
        v = np.minimum(np.minimum(np.minimum(_reach(p, y, 0.580, 0.560, 0.580, 0.560) - 0.066, _reach(p, y, 0.600, 0.420, 0.620, 0.280) - 0.070), np.minimum(np.minimum(_reach(p, y, 0.600, 0.220, 0.440, 0.160), _reach(p, y, 0.440, 0.160, 0.360, 0.240)) - 0.028, np.minimum(_reach(p, y, 0.640, 0.220, 0.760, 0.140), _reach(p, y, 0.760, 0.140, 0.720, 0.020)) - 0.028)), _reach(p, y, 0.560, 0.440, 0.420, 0.520) - 0.024)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.660, 0.440, 0.800, 0.540) - 0.024, np.maximum(np.abs(p - 0.520) - 0.080, np.abs(y - 0.660) - 0.012)), np.maximum(np.abs(p - 0.500) - 0.046, np.abs(y - 0.700) - 0.040)))
        t = np.minimum(np.minimum(_reach(p, y, -0.240, 0.620, 0.200, 0.840) - 0.012, _reach(p, y, -0.280, 0.440, 0.440, 0.020) - 0.012), _reach(p, y, 0.940, 0.000, 0.940, 0.180) - 0.010)
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.300, 0.880, -0.300, 0.880), 0.011) + 1.2 * _past(np.abs(_oval(p + 0.600, y - 0.780, 0.120, 0.095)), 0.009) + 1.1 * _past(np.abs(_oval(p + 0.580, y - 0.520, 0.080, 0.066)), 0.008) + 1.3 * _past(_reach(p, y, -0.600, 0.780, -0.600, 0.780), 0.022) + 1.5 * _past(np.abs(_oval(p - 0.320, y - 0.840, 0.120, 0.050)), 0.010) + 1.1 * _past(np.minimum(np.minimum(np.minimum(np.minimum(_reach(p, y, 0.200, 0.840, 0.280, 0.620), _reach(p, y, 0.280, 0.620, 0.360, 0.540)), _reach(p, y, 0.360, 0.540, 0.440, 0.840)), _reach(p, y, 0.260, 0.800, 0.360, 0.560)), np.minimum(_reach(p, y, 0.380, 0.800, 0.300, 0.600), _reach(p, y, 0.240, 0.720, 0.400, 0.700))), 0.005) + 1.3 * _past(_reach(p, y, 0.560, 0.580, 0.560, 0.580), 0.010) + 1.2 * _past(np.abs(_oval(p - 0.545, y - 0.525, 0.014, 0.018)), 0.006) + 1.2 * _past(np.abs(_oval(p - 0.940, y - 0.230, 0.050, 0.050)), 0.008) + 1 * _past(np.minimum(_reach(p, y, 0.940, 0.080, 0.870, 0.130), _reach(p, y, 0.940, 0.060, 1.010, 0.120)), 0.006)
        return d, lamp
    if kind == 339:                                             # penguins stood up like skittles, and an armadillo who is on his way
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_oval(p - 0.060, y - 0.200, 0.075, 0.190), _reach(p, y, 0.060, 0.420, 0.060, 0.420) - 0.062), np.minimum(_oval(p - 0.300, y - 0.200, 0.075, 0.190), _reach(p, y, 0.300, 0.420, 0.300, 0.420) - 0.062)), _oval(p - 0.540, y - 0.200, 0.075, 0.190))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.540, 0.420, 0.540, 0.420) - 0.062, np.maximum(np.maximum(1.000 * p + 0.000 * y - 0.020, 0 - 0.275 * p + 0.962 * y - 0.418), 0 - 0.275 * p - 0.962 * y + 0.390)), np.minimum(np.maximum(np.maximum(1.000 * p + 0.000 * y - 0.260, 0 - 0.275 * p + 0.962 * y - 0.352), 0 - 0.275 * p - 0.962 * y + 0.456), np.maximum(np.maximum(1.000 * p + 0.000 * y - 0.500, 0 - 0.275 * p + 0.962 * y - 0.286), 0 - 0.275 * p - 0.962 * y + 0.522))))
        v = np.minimum(np.minimum(np.minimum(_oval(p - 0.180, y - 0.600, 0.066, 0.140), _reach(p, y, 0.180, 0.770, 0.180, 0.770) - 0.054), np.minimum(_oval(p - 0.420, y - 0.600, 0.066, 0.140), _reach(p, y, 0.420, 0.770, 0.420, 0.770) - 0.054)), np.maximum(np.maximum(1.000 * p + 0.000 * y - 0.150, 0 - 0.275 * p + 0.962 * y - 0.718), 0 - 0.275 * p - 0.962 * y + 0.762))
        v = np.minimum(v, np.minimum(np.minimum(np.maximum(np.maximum(1.000 * p + 0.000 * y - 0.390, 0 - 0.275 * p + 0.962 * y - 0.652), 0 - 0.275 * p - 0.962 * y + 0.828), _reach(p, y, 0.820, 0.220, 0.960, 0.400) - 0.060), _reach(p, y, 1.000, 0.460, 1.000, 0.460) - 0.052))
        t = np.minimum(np.minimum(_reach(p, y, -0.620, 0.240, -0.620, 0.240) - 0.230, _reach(p, y, -0.800, 0.400, -0.980, 0.500) - 0.022), np.maximum(np.abs(p - 0.300) - 0.940, np.abs(y) - 0.012))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.2 * _past(np.abs(_oval(p + 0.620, y - 0.240, 0.170, 0.170)), 0.009) + 1.2 * _past(np.abs(_oval(p + 0.620, y - 0.240, 0.105, 0.105)), 0.009) + 1.1 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.620, 0.240, -0.460, 0.400), _reach(p, y, -0.620, 0.240, -0.600, 0.470)), np.minimum(_reach(p, y, -0.620, 0.240, -0.400, 0.220), _reach(p, y, -0.620, 0.240, -0.500, 0.050))), _reach(p, y, -0.620, 0.240, -0.760, 0.060)), 0.007) + 1.4 * _past(_reach(p, y, -0.460, 0.320, -0.460, 0.320), 0.014) + 1.3 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, 0.040, 0.440, 0.040, 0.440), _reach(p, y, 0.280, 0.440, 0.280, 0.440)), np.minimum(_reach(p, y, 0.520, 0.440, 0.520, 0.440), _reach(p, y, 0.160, 0.790, 0.160, 0.790))), _reach(p, y, 0.400, 0.790, 0.400, 0.790)), 0.009) + 1 * _past(np.abs(_oval(p - 0.060, y - 0.180, 0.042, 0.125)), 0.007) + 1 * _past(np.abs(_oval(p - 0.300, y - 0.180, 0.042, 0.125)), 0.007) + 1 * _past(np.abs(_oval(p - 0.540, y - 0.180, 0.042, 0.125)), 0.007) + 1 * _past(np.abs(_oval(p - 0.180, y - 0.590, 0.036, 0.090)), 0.006) + 1 * _past(np.abs(_oval(p - 0.420, y - 0.590, 0.036, 0.090)), 0.006) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -0.920, 0.200, -1.060, 0.200), _reach(p, y, -0.920, 0.120, -1.100, 0.120)), _reach(p, y, -0.900, 0.300, -1.040, 0.320)), 0.007) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, 0.900, 0.560, 0.840, 0.660), _reach(p, y, 1.000, 0.560, 1.000, 0.680)), _reach(p, y, 1.080, 0.520, 1.140, 0.600)), 0.006)
        return d, lamp
    if kind == 340:                                             # a hippopotamus who came over faint, and the two mice who have come with the stretcher
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_oval(p, y - 0.400, 0.420, 0.150), _reach(p, y, -0.480, 0.440, -0.480, 0.440) - 0.120), np.minimum(_oval(p + 0.620, y - 0.420, 0.110, 0.090), _reach(p, y, -0.440, 0.570, -0.440, 0.570) - 0.032)), _reach(p, y, 0.160, 0.520, 0.180, 0.680) - 0.044)
        q = np.minimum(q, np.minimum(_reach(p, y, 0.300, 0.500, 0.340, 0.660) - 0.044, _reach(p, y, -0.160, 0.400, -0.200, 0.240) - 0.040))
        v = np.minimum(np.minimum(np.minimum(_oval(p + 0.880, y - 0.150, 0.090, 0.110), _reach(p, y, -0.920, 0.300, -0.920, 0.300) - 0.056), np.minimum(_reach(p, y, -0.860, 0.380, -0.860, 0.380) - 0.040, _reach(p, y, -0.980, 0.370, -0.980, 0.370) - 0.040)), _oval(p - 0.880, y - 0.150, 0.090, 0.110))
        v = np.minimum(v, np.minimum(np.minimum(np.minimum(_reach(p, y, 0.920, 0.300, 0.920, 0.300) - 0.056, _reach(p, y, 0.860, 0.380, 0.860, 0.380) - 0.040), np.minimum(_reach(p, y, 0.980, 0.370, 0.980, 0.370) - 0.040, _reach(p, y, -0.840, 0.180, -0.780, 0.240) - 0.014)), _reach(p, y, 0.840, 0.180, 0.780, 0.240) - 0.014))
        v = np.minimum(v, _reach(p, y, 0.960, 0.080, 1.100, 0.200) - 0.009)
        t = np.minimum(np.minimum(_reach(p, y, -0.800, 0.250, 0.800, 0.250) - 0.018, np.maximum(np.abs(p) - 0.110, np.abs(y - 0.800) - 0.014)), np.minimum(np.minimum(_reach(p, y, -0.100, 0.800, -0.100, 0.960), _reach(p, y, -0.100, 0.960, 0.100, 0.960)), _reach(p, y, 0.100, 0.960, 0.100, 0.800)) - 0.012)
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.3 * _past(np.minimum(_reach(p, y, -0.540, 0.500, -0.500, 0.480), _reach(p, y, -0.500, 0.480, -0.460, 0.500)), 0.008) + 1.1 * _past(np.minimum(_reach(p, y, -0.680, 0.450, -0.680, 0.450), _reach(p, y, -0.580, 0.460, -0.580, 0.460)), 0.014) + 1.2 * _past(np.minimum(_reach(p, y, -0.700, 0.380, -0.620, 0.360), _reach(p, y, -0.620, 0.360, -0.540, 0.380)), 0.007) + 1.5 * _past(np.minimum(_reach(p, y, 0.000, 0.840, 0.000, 0.930), _reach(p, y, -0.045, 0.885, 0.045, 0.885)), 0.014) + 1.4 * _past(np.minimum(np.minimum(_reach(p, y, -0.880, 0.120, -0.880, 0.180), _reach(p, y, -0.910, 0.150, -0.850, 0.150)), np.minimum(_reach(p, y, 0.880, 0.120, 0.880, 0.180), _reach(p, y, 0.850, 0.150, 0.910, 0.150))), 0.009) + 1.3 * _past(np.minimum(_reach(p, y, -0.940, 0.310, -0.940, 0.310), _reach(p, y, 0.940, 0.310, 0.940, 0.310)), 0.009) + 1.1 * _past(np.minimum(_reach(p, y, -0.240, 0.320, 0.000, 0.300), _reach(p, y, 0.000, 0.300, 0.300, 0.320)), 0.007) + 1.2 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.500, 0.680, -0.440, 0.680), _reach(p, y, -0.440, 0.680, -0.500, 0.760)), _reach(p, y, -0.500, 0.760, -0.440, 0.760)), np.minimum(np.minimum(_reach(p, y, -0.380, 0.800, -0.310, 0.800), _reach(p, y, -0.310, 0.800, -0.380, 0.890)), _reach(p, y, -0.380, 0.890, -0.310, 0.890))), 0.006) + 1 * _past(np.abs(_oval(p + 0.860, y - 0.380, 0.022, 0.022)), 0.006) + 1 * _past(np.abs(_oval(p - 0.860, y - 0.380, 0.022, 0.022)), 0.006)
        return d, lamp
    if kind == 341:                                             # an elephant who has sat down on it, and somebody who is asking if anyone has seen his hat
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_oval(p + 0.360, y - 0.360, 0.290, 0.300), _reach(p, y, -0.300, 0.740, -0.300, 0.740) - 0.170), np.minimum(_oval(p + 0.480, y - 0.760, 0.130, 0.170), np.minimum(np.minimum(_reach(p, y, -0.160, 0.720, -0.040, 0.560), _reach(p, y, -0.040, 0.560, -0.060, 0.400)), _reach(p, y, -0.060, 0.400, 0.040, 0.360)) - 0.050)), _reach(p, y, -0.220, 0.180, 0.060, 0.100) - 0.066)
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.060, 0.100, 0.100, 0.200) - 0.056, _reach(p, y, -0.220, 0.460, -0.080, 0.300) - 0.050), np.minimum(_reach(p, y, -0.620, 0.240, -0.760, 0.180), _reach(p, y, -0.760, 0.180, -0.800, 0.240)) - 0.012))
        v = np.minimum(np.minimum(np.minimum(_reach(p, y, 0.620, 0.740, 0.620, 0.740) - 0.070, _reach(p, y, 0.620, 0.580, 0.620, 0.420) - 0.074), np.minimum(_reach(p, y, 0.580, 0.360, 0.560, 0.030) - 0.032, _reach(p, y, 0.660, 0.360, 0.700, 0.030) - 0.032)), np.minimum(_reach(p, y, 0.560, 0.620, 0.440, 0.680), _reach(p, y, 0.440, 0.680, 0.540, 0.780)) - 0.026)
        v = np.minimum(v, np.minimum(_reach(p, y, 0.680, 0.620, 0.800, 0.520), _reach(p, y, 0.800, 0.520, 0.740, 0.420)) - 0.026)
        t = np.minimum(np.minimum(np.minimum(_oval(p + 0.420, y - 0.040, 0.420, 0.034), _reach(p, y, 0.920, 0.000, 0.920, 0.860) - 0.012), np.minimum(_reach(p, y, 0.920, 0.800, 1.020, 0.880) - 0.012, _reach(p, y, 0.920, 0.800, 0.820, 0.880) - 0.012)), np.maximum(np.abs(p - 0.920) - 0.080, np.abs(y - 0.020) - 0.020))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.abs(_oval(p + 0.470, y - 0.760, 0.095, 0.130)), 0.010) + 1.4 * _past(_reach(p, y, -0.240, 0.790, -0.240, 0.790), 0.013) + 1.2 * _past(_reach(p, y, -0.300, 0.860, -0.200, 0.880), 0.008) + 1.5 * _past(np.minimum(np.minimum(_reach(p, y, -0.800, 0.055, -0.640, 0.030), _reach(p, y, -0.640, 0.030, -0.400, 0.024)), np.minimum(_reach(p, y, -0.400, 0.024, -0.160, 0.030), _reach(p, y, -0.160, 0.030, -0.020, 0.055))), 0.010) + 1.4 * _past(np.minimum(_reach(p, y, 0.595, 0.760, 0.595, 0.760), _reach(p, y, 0.640, 0.760, 0.640, 0.760)), 0.010) + 1.2 * _past(_reach(p, y, 0.590, 0.700, 0.650, 0.700), 0.007) + 1.1 * _past(np.minimum(_reach(p, y, 0.600, 0.840, 0.580, 0.880), _reach(p, y, 0.640, 0.840, 0.650, 0.890)), 0.007) + 1.2 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, 0.360, 0.940, 0.380, 1.000), _reach(p, y, 0.380, 1.000, 0.440, 1.000)), np.minimum(_reach(p, y, 0.440, 1.000, 0.450, 0.950), _reach(p, y, 0.450, 0.950, 0.410, 0.910))), _reach(p, y, 0.410, 0.910, 0.410, 0.870)), 0.009) + 1.2 * _past(_reach(p, y, 0.410, 0.830, 0.410, 0.830), 0.010) + 1 * _past(_reach(p, y, 0.550, 0.440, 0.690, 0.440), 0.007)
        return d, lamp
    if kind == 342:                                             # a gorilla who is holding the wool, and a grandmother who is getting through it
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_reach(p, y, -0.500, 0.240, -0.460, 0.460) - 0.190, _reach(p, y, -0.400, 0.740, -0.400, 0.740) - 0.110), np.minimum(_reach(p, y, -0.380, 0.820, -0.380, 0.820) - 0.070, np.minimum(_reach(p, y, -0.340, 0.560, -0.140, 0.440), _reach(p, y, -0.140, 0.440, -0.100, 0.620)) - 0.060)), np.minimum(_reach(p, y, -0.560, 0.540, -0.360, 0.340), _reach(p, y, -0.360, 0.340, -0.140, 0.480)) - 0.054)
        q = np.minimum(q, np.minimum(_reach(p, y, -0.560, 0.100, -0.340, 0.050) - 0.070, _reach(p, y, -0.400, 0.100, -0.220, 0.050) - 0.070))
        v = np.minimum(np.minimum(np.minimum(_reach(p, y, 0.600, 0.580, 0.600, 0.580) - 0.070, _reach(p, y, 0.640, 0.660, 0.640, 0.660) - 0.044), np.minimum(_reach(p, y, 0.620, 0.420, 0.640, 0.260) - 0.100, np.minimum(_reach(p, y, 0.600, 0.220, 0.420, 0.220), _reach(p, y, 0.420, 0.220, 0.400, 0.040)) - 0.040)), _reach(p, y, 0.580, 0.440, 0.440, 0.360) - 0.024)
        v = np.minimum(v, np.minimum(_reach(p, y, 0.420, 0.280, 0.360, 0.440) - 0.014, _reach(p, y, 0.420, 0.360, 0.540, 0.400) - 0.014))
        t = np.minimum(np.minimum(np.minimum(np.minimum(_reach(p, y, 0.800, 0.760, 0.800, 0.180), _reach(p, y, 0.800, 0.180, 0.400, 0.140)) - 0.024, _reach(p, y, 0.800, 0.180, 0.840, 0.000) - 0.018), np.minimum(_reach(p, y, 0.440, 0.140, 0.420, 0.000) - 0.018, _reach(p, y, 0.140, 0.070, 0.140, 0.070) - 0.070)), np.maximum(np.abs(p + 0.620) - 0.320, np.abs(y - 0.030) - 0.030))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.5 * _past(np.abs(_oval(p + 0.110, y - 0.560, 0.050, 0.110)), 0.012) + 1.2 * _past(np.abs(_oval(p + 0.110, y - 0.560, 0.030, 0.085)), 0.008) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -0.060, 0.600, 0.100, 0.400), _reach(p, y, 0.100, 0.400, 0.240, 0.360)), _reach(p, y, 0.240, 0.360, 0.400, 0.420)), 0.006) + 1.4 * _past(np.minimum(_reach(p, y, -0.380, 0.760, -0.380, 0.760), _reach(p, y, -0.310, 0.760, -0.310, 0.760)), 0.011) + 1.1 * _past(np.abs(_oval(p + 0.340, y - 0.680, 0.046, 0.034)), 0.008) + 1.3 * _past(np.abs(_oval(p - 0.560, y - 0.590, 0.020, 0.020)), 0.007) + 1.2 * _past(np.abs(_oval(p - 0.620, y - 0.590, 0.020, 0.020)), 0.007) + 1.2 * _past(np.minimum(_reach(p, y, 0.380, 0.300, 0.240, 0.260), _reach(p, y, 0.240, 0.260, 0.140, 0.120)), 0.007) + 1.1 * _past(np.minimum(np.minimum(np.minimum(np.minimum(_reach(p, y, 0.400, 0.300, 0.400, 0.160), _reach(p, y, 0.400, 0.160, 0.520, 0.160)), _reach(p, y, 0.520, 0.160, 0.520, 0.300)), _reach(p, y, 0.400, 0.250, 0.520, 0.250)), _reach(p, y, 0.400, 0.200, 0.520, 0.200)), 0.007) + 1.1 * _past(np.abs(_oval(p - 0.140, y - 0.070, 0.042, 0.042)), 0.007) + 1 * _past(np.abs(_oval(p + 0.480, y - 0.400, 0.090, 0.130)), 0.008)
        return d, lamp
    if kind == 343:                                             # somebody taking a snail out for a walk, and not being hurried
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_reach(p, y, -0.440, 0.360, -0.440, 0.360) - 0.250, _reach(p, y, -0.800, 0.070, 0.020, 0.070) - 0.062), np.minimum(_reach(p, y, 0.020, 0.080, 0.120, 0.280) - 0.056, _reach(p, y, 0.100, 0.320, 0.060, 0.500) - 0.012)), _reach(p, y, 0.150, 0.320, 0.200, 0.480) - 0.012)
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.060, 0.520, 0.060, 0.520) - 0.026, _reach(p, y, 0.200, 0.500, 0.200, 0.500) - 0.026), np.maximum(np.maximum(1.000 * p + 0.000 * y + 0.780, 0.045 * p - 0.999 * y + 0.065), 0 - 0.414 * p + 0.910 * y - 0.432)))
        v = np.minimum(np.minimum(np.minimum(_reach(p, y, 0.740, 0.780, 0.740, 0.780) - 0.066, _reach(p, y, 0.740, 0.620, 0.740, 0.420) - 0.076), np.minimum(_reach(p, y, 0.720, 0.380, 0.660, 0.030) - 0.034, _reach(p, y, 0.760, 0.380, 0.860, 0.030) - 0.034)), _reach(p, y, 0.680, 0.620, 0.520, 0.500) - 0.026)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.800, 0.620, 0.900, 0.460) - 0.026, np.maximum(np.abs(p - 0.740) - 0.090, np.abs(y - 0.850) - 0.012)), _oval(p - 0.740, y - 0.880, 0.062, 0.046)))
        t = np.minimum(np.minimum(np.minimum(_reach(p, y, 0.520, 0.500, 0.340, 0.340), _reach(p, y, 0.340, 0.340, 0.120, 0.220)) - 0.007, np.maximum(np.abs(p - 0.900) - 0.050, np.abs(y - 0.380) - 0.030)), np.minimum(np.maximum(np.abs(p + 1.080) - 0.012, np.abs(y - 0.400) - 0.400), _reach(p, y, -1.080, 0.840, -1.080, 0.840) - 0.050))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.3 * _past(np.abs(_oval(p + 0.440, y - 0.360, 0.185, 0.185)), 0.010) + 1.3 * _past(np.abs(_oval(p + 0.420, y - 0.350, 0.120, 0.120)), 0.010) + 1.3 * _past(np.abs(_oval(p + 0.400, y - 0.340, 0.060, 0.060)), 0.010) + 1.4 * _past(np.minimum(_reach(p, y, 0.060, 0.520, 0.060, 0.520), _reach(p, y, 0.200, 0.500, 0.200, 0.500)), 0.012) + 1.2 * _past(_reach(p, y, 0.050, 0.200, 0.140, 0.170), 0.011) + 1.1 * _past(_reach(p, y, 0.120, 0.240, 0.170, 0.250), 0.007) + 1.3 * _past(_reach(p, y, 0.710, 0.790, 0.710, 0.790), 0.010) + 1.2 * _past(np.abs(_oval(p - 0.500, y - 0.680, 0.052, 0.052)), 0.008) + 1.1 * _past(np.minimum(_reach(p, y, 0.500, 0.680, 0.500, 0.715), _reach(p, y, 0.500, 0.680, 0.525, 0.670)), 0.006) + 1 * _past(np.minimum(_reach(p, y, -0.900, 0.015, -0.600, 0.015), _reach(p, y, -0.500, 0.015, -0.200, 0.015)), 0.006) + 1.1 * _past(np.minimum(_reach(p, y, 0.700, 0.520, 0.780, 0.520), _reach(p, y, 0.700, 0.470, 0.780, 0.470)), 0.007)
        return d, lamp
    if kind == 344:                                             # a giraffe at the auction, who only nodded, and the vase he has bought
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_oval(p + 0.660, y - 0.340, 0.210, 0.120), np.minimum(_reach(p, y, -0.520, 0.400, -0.420, 0.620), _reach(p, y, -0.420, 0.620, -0.360, 0.860)) - 0.050), np.minimum(_oval(p + 0.270, y - 0.900, 0.105, 0.048), _reach(p, y, -0.350, 0.940, -0.370, 1.020) - 0.010)), _reach(p, y, -0.310, 0.950, -0.310, 1.030) - 0.010)
        q = np.minimum(q, np.minimum(np.minimum(np.minimum(np.maximum(np.maximum(0 - 0.316 * p - 0.949 * y + 0.740, 0.669 * p + 0.743 * y - 0.428), 0 - 0.868 * p - 0.496 * y + 0.092), _reach(p, y, -0.800, 0.280, -0.840, 0.020) - 0.026), np.minimum(_reach(p, y, -0.720, 0.240, -0.700, 0.020) - 0.026, _reach(p, y, -0.580, 0.240, -0.600, 0.020) - 0.026)), _reach(p, y, -0.500, 0.280, -0.460, 0.020) - 0.026))
        q = np.minimum(q, _reach(p, y, -0.860, 0.380, -0.940, 0.200) - 0.010)
        v = np.minimum(np.minimum(np.minimum(np.maximum(np.abs(p - 0.580) - 0.130, np.abs(y - 0.170) - 0.170), np.maximum(np.abs(p - 0.580) - 0.160, np.abs(y - 0.360) - 0.020)), np.minimum(_reach(p, y, 0.600, 0.720, 0.600, 0.720) - 0.062, _reach(p, y, 0.600, 0.580, 0.600, 0.440) - 0.066)), np.minimum(_reach(p, y, 0.550, 0.620, 0.440, 0.720), _reach(p, y, 0.440, 0.720, 0.420, 0.860)) - 0.024)
        v = np.minimum(v, np.minimum(np.maximum(np.abs(p - 0.420) - 0.060, np.abs(y - 0.900) - 0.030), np.minimum(_reach(p, y, 0.660, 0.600, 0.760, 0.500), _reach(p, y, 0.760, 0.500, 0.700, 0.400)) - 0.024))
        t = np.minimum(np.minimum(np.minimum(_oval(p - 0.060, y - 0.440, 0.120, 0.150), np.maximum(np.abs(p - 0.060) - 0.044, np.abs(y - 0.620) - 0.060)), np.minimum(np.maximum(np.abs(p - 0.060) - 0.072, np.abs(y - 0.680) - 0.014), np.minimum(_reach(p, y, -0.050, 0.520, -0.100, 0.600), _reach(p, y, -0.100, 0.600, -0.020, 0.660)) - 0.012)), np.minimum(_reach(p, y, 0.170, 0.520, 0.220, 0.600), _reach(p, y, 0.220, 0.600, 0.140, 0.660)) - 0.012)
        t = np.minimum(t, np.minimum(np.minimum(np.minimum(np.maximum(np.abs(p - 0.060) - 0.090, np.abs(y - 0.130) - 0.130), np.maximum(np.abs(p - 0.060) - 0.120, np.abs(y - 0.270) - 0.018)), np.minimum(_reach(p, y, 0.980, 0.220, 0.980, 0.220) - 0.056, _reach(p, y, 0.980, 0.080, 0.980, 0.000) - 0.070)), _reach(p, y, 1.000, 0.100, 0.900, 0.340) - 0.010))
        t = np.minimum(t, _reach(p, y, 0.900, 0.420, 0.900, 0.420) - 0.070)
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.270, 0.915, -0.270, 0.915), 0.011) + 1.1 * _past(np.abs(_oval(p + 0.700, y - 0.360, 0.036, 0.030)), 0.006) + 1.1 * _past(np.abs(_oval(p + 0.600, y - 0.400, 0.030, 0.026)), 0.006) + 1.1 * _past(np.abs(_oval(p + 0.800, y - 0.330, 0.028, 0.028)), 0.006) + 1.1 * _past(np.abs(_oval(p + 0.600, y - 0.300, 0.030, 0.024)), 0.006) + 1 * _past(np.abs(_oval(p + 0.460, y - 0.540, 0.020, 0.026)), 0.005) + 1 * _past(np.abs(_oval(p + 0.410, y - 0.680, 0.016, 0.024)), 0.005) + 1.2 * _past(np.minimum(_reach(p, y, -0.050, 0.500, 0.170, 0.500), _reach(p, y, -0.050, 0.380, 0.170, 0.380)), 0.007) + 1.4 * _past(np.abs(_oval(p - 0.060, y - 0.440, 0.040, 0.044)), 0.008) + 1.3 * _past(np.minimum(_reach(p, y, 0.580, 0.735, 0.580, 0.735), _reach(p, y, 0.620, 0.735, 0.620, 0.735)), 0.010) + 1.2 * _past(np.abs(np.maximum(np.abs(p - 0.580) - 0.090, np.abs(y - 0.170) - 0.100)), 0.007) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, 0.320, 0.980, 0.280, 1.030), _reach(p, y, 0.420, 0.980, 0.420, 1.050)), _reach(p, y, 0.520, 0.980, 0.560, 1.030)), 0.007) + 1.2 * _past(_reach(p, y, 0.870, 0.420, 0.930, 0.420), 0.007)
        return d, lamp
    if kind == 345:                                             # a hippopotamus on the diving board, and those who are getting out
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_oval(p + 0.360, y - 0.800, 0.200, 0.130), _oval(p + 0.140, y - 0.920, 0.110, 0.080)), np.minimum(_reach(p, y, -0.050, 0.900, -0.050, 0.900) - 0.062, _reach(p, y, -0.190, 1.000, -0.190, 1.000) - 0.026)), _reach(p, y, -0.100, 1.000, -0.100, 1.000) - 0.024)
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.480, 0.720, -0.480, 0.600) - 0.040, _reach(p, y, -0.280, 0.720, -0.260, 0.590) - 0.040), _reach(p, y, -0.550, 0.840, -0.620, 0.900) - 0.010))
        v = np.minimum(np.minimum(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.980, 0.600, -0.600, 0.590), _reach(p, y, -0.600, 0.590, -0.300, 0.560)), _reach(p, y, -0.300, 0.560, -0.100, 0.480)) - 0.018, np.maximum(np.abs(p + 0.920) - 0.024, np.abs(y - 0.300) - 0.300)), np.minimum(np.maximum(np.abs(p + 0.720) - 0.024, np.abs(y - 0.300) - 0.300), _reach(p, y, -0.920, 0.100, -0.720, 0.100) - 0.009)), _reach(p, y, -0.920, 0.220, -0.720, 0.220) - 0.009)
        v = np.minimum(v, np.minimum(_reach(p, y, -0.920, 0.340, -0.720, 0.340) - 0.009, _reach(p, y, -0.920, 0.460, -0.720, 0.460) - 0.009))
        t = np.minimum(np.minimum(np.minimum(np.maximum(np.abs(p - 0.360) - 0.560, np.abs(y - 0.030) - 0.034), _reach(p, y, 0.660, 0.420, 0.660, 0.420) - 0.050), np.minimum(_reach(p, y, 0.670, 0.300, 0.700, 0.180) - 0.050, _reach(p, y, 0.700, 0.140, 0.620, 0.060) - 0.018)), _reach(p, y, 0.720, 0.140, 0.840, 0.080) - 0.018)
        t = np.minimum(t, np.minimum(np.minimum(np.minimum(_reach(p, y, 0.640, 0.340, 0.540, 0.400) - 0.016, _reach(p, y, 0.920, 0.340, 0.920, 0.340) - 0.044), np.minimum(_reach(p, y, 0.930, 0.240, 0.950, 0.140) - 0.044, _reach(p, y, 0.930, 0.100, 0.880, 0.020) - 0.016)), _reach(p, y, 0.960, 0.100, 1.040, 0.040) - 0.016))
        t = np.minimum(t, np.minimum(_reach(p, y, 0.200, 0.120, 0.200, 0.120) - 0.046, _reach(p, y, 0.400, 0.120, 0.400, 0.120) - 0.046))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.120, 0.950, -0.120, 0.950), 0.011) + 1.2 * _past(np.minimum(_reach(p, y, -0.020, 0.920, -0.020, 0.920), _reach(p, y, -0.030, 0.880, -0.030, 0.880)), 0.008) + 1.2 * _past(_reach(p, y, -0.200, 0.860, -0.080, 0.840), 0.007) + 1.1 * _past(np.minimum(_reach(p, y, -0.520, 0.800, -0.400, 0.740), _reach(p, y, -0.400, 0.740, -0.260, 0.780)), 0.007) + 1.3 * _past(np.minimum(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.160, 0.030, -0.060, 0.046), _reach(p, y, -0.060, 0.046, 0.040, 0.030)), np.minimum(_reach(p, y, 0.040, 0.030, 0.140, 0.046), _reach(p, y, 0.140, 0.046, 0.240, 0.030))), np.minimum(np.minimum(_reach(p, y, 0.240, 0.030, 0.340, 0.046), _reach(p, y, 0.340, 0.046, 0.440, 0.030)), np.minimum(_reach(p, y, 0.440, 0.030, 0.540, 0.046), _reach(p, y, 0.540, 0.046, 0.640, 0.030)))), np.minimum(_reach(p, y, 0.640, 0.030, 0.740, 0.046), _reach(p, y, 0.740, 0.046, 0.840, 0.030))), 0.008) + 1.3 * _past(np.minimum(np.minimum(_reach(p, y, 0.190, 0.130, 0.190, 0.130), _reach(p, y, 0.230, 0.130, 0.230, 0.130)), np.minimum(_reach(p, y, 0.390, 0.130, 0.390, 0.130), _reach(p, y, 0.430, 0.130, 0.430, 0.130))), 0.009) + 1.2 * _past(np.minimum(_reach(p, y, 0.160, 0.150, 0.260, 0.150), _reach(p, y, 0.360, 0.150, 0.460, 0.150)), 0.006) + 1.3 * _past(np.minimum(np.minimum(_reach(p, y, -0.040, 0.420, 0.000, 0.340), _reach(p, y, 0.040, 0.460, 0.080, 0.380)), _reach(p, y, -0.140, 0.400, -0.120, 0.320)), 0.007) + 1.1 * _past(np.minimum(_reach(p, y, 0.640, 0.430, 0.640, 0.430), _reach(p, y, 0.910, 0.350, 0.910, 0.350)), 0.008)
        return d, lamp
    if kind == 346:                                             # a rhinoceros outside a very small hut, and somebody in no hurry
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_oval(p + 0.420, y - 0.420, 0.240, 0.160), _oval(p + 0.140, y - 0.460, 0.120, 0.090)), np.minimum(np.maximum(np.maximum(0 - 0.555 * p - 0.832 * y + 0.372, 0.949 * p - 0.316 * y + 0.164), 0 - 0.819 * p + 0.573 * y - 0.352), np.maximum(np.maximum(0 - 0.316 * p - 0.949 * y + 0.468, 1.000 * p + 0.000 * y + 0.080), 0 - 0.800 * p + 0.600 * y - 0.436))), np.maximum(np.maximum(0.316 * p - 0.949 * y + 0.576, 0.819 * p + 0.573 * y - 0.146), 0 - 0.997 * p - 0.083 * y - 0.216))
        q = np.minimum(q, np.minimum(np.minimum(np.minimum(_reach(p, y, -0.560, 0.320, -0.500, 0.040) - 0.052, _reach(p, y, -0.460, 0.300, -0.580, 0.040) - 0.052), np.minimum(_reach(p, y, -0.320, 0.300, -0.220, 0.040) - 0.052, _reach(p, y, -0.240, 0.320, -0.340, 0.040) - 0.052)), _reach(p, y, -0.640, 0.480, -0.740, 0.560) - 0.012))
        v = np.minimum(np.minimum(np.maximum(np.abs(p - 0.560) - 0.190, np.abs(y - 0.340) - 0.340), np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.660, 0.678 * p + 0.735 * y - 1.041), 0 - 0.678 * p + 0.735 * y - 0.281)), np.maximum(np.abs(p - 0.700) - 0.024, np.abs(y - 0.840) - 0.070))
        t = np.minimum(np.minimum(np.minimum(_reach(p, y, 0.920, 0.000, 0.920, 0.400) - 0.016, _reach(p, y, 0.920, 0.420, 0.920, 0.420) - 0.030), np.minimum(_reach(p, y, -0.900, 0.340, -0.900, 0.340) - 0.046, _reach(p, y, -0.900, 0.240, -0.900, 0.140) - 0.048)), _reach(p, y, -0.920, 0.100, -0.920, 0.020) - 0.018)
        t = np.minimum(t, np.minimum(_reach(p, y, -0.880, 0.100, -0.880, 0.020) - 0.018, np.maximum(np.abs(p + 0.940) - 0.060, np.abs(y - 0.200) - 0.050)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.abs(_oval(p - 0.560, y - 0.320, 0.130, 0.290)), 0.008) + 1.6 * _past(_oval(p - 0.560, y - 0.520, 0.044, 0.056), 0.000) * (1 - _past(_oval(p - 0.580, y - 0.530, 0.036, 0.050), 0.000)) + 1.4 * _past(_reach(p, y, 0.655, 0.300, 0.655, 0.300), 0.012) + 1.4 * _past(_reach(p, y, -0.120, 0.500, -0.120, 0.500), 0.011) + 1.2 * _past(_reach(p, y, -0.120, 0.410, -0.040, 0.420), 0.007) + 1.2 * _past(np.minimum(_reach(p, y, -0.620, 0.400, -0.520, 0.320), np.minimum(_reach(p, y, -0.360, 0.540, -0.300, 0.440), _reach(p, y, -0.300, 0.440, -0.320, 0.340))), 0.007) + 1.1 * _past(np.minimum(_reach(p, y, 0.380, 0.720, 0.740, 0.720), _reach(p, y, 0.440, 0.780, 0.680, 0.780)), 0.006) + 1.3 * _past(np.minimum(_reach(p, y, -0.020, 0.160, 0.040, 0.100), _reach(p, y, 0.000, 0.240, 0.080, 0.200)), 0.008) + 1.2 * _past(np.minimum(_reach(p, y, -0.920, 0.350, -0.920, 0.350), _reach(p, y, -0.880, 0.350, -0.880, 0.350)), 0.008) + 1.1 * _past(np.minimum(_reach(p, y, -0.980, 0.220, -0.900, 0.220), _reach(p, y, -0.980, 0.180, -0.920, 0.180)), 0.006) + 1.3 * _past(np.minimum(_reach(p, y, 0.700, 0.930, 0.740, 0.980), _reach(p, y, 0.740, 0.980, 0.700, 1.030)), 0.007)
        return d, lamp
    if kind == 347:                                             # a snake who has swallowed a ladder, and the man who was up it
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_reach(p, y, -0.300, 0.040, -0.240, 0.940) - 0.052, _reach(p, y, -0.060, 0.040, 0.000, 0.940) - 0.052), np.minimum(_reach(p, y, -0.300, 0.120, -0.060, 0.120) - 0.024, _reach(p, y, -0.290, 0.260, -0.050, 0.260) - 0.024)), _reach(p, y, -0.280, 0.400, -0.040, 0.400) - 0.024)
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.270, 0.540, -0.030, 0.540) - 0.024, _reach(p, y, -0.260, 0.680, -0.020, 0.680) - 0.024), _reach(p, y, -0.250, 0.820, -0.010, 0.820) - 0.024))
        v = np.minimum(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.180, 0.040, -0.600, 0.040), _reach(p, y, -0.600, 0.040, -0.840, 0.100)) - 0.060, np.minimum(_reach(p, y, -0.840, 0.100, -0.980, 0.050), _reach(p, y, -0.980, 0.050, -1.080, 0.120)) - 0.030), np.minimum(np.minimum(_reach(p, y, 0.000, 0.940, 0.100, 1.020), _reach(p, y, 0.100, 1.020, 0.240, 0.980)) - 0.056, _oval(p - 0.300, y - 0.950, 0.100, 0.056))), np.minimum(_reach(p, y, 0.400, 0.940, 0.500, 0.920), _reach(p, y, 0.500, 0.920, 0.550, 0.960)) - 0.008)
        v = np.minimum(v, _reach(p, y, 0.500, 0.920, 0.540, 0.880) - 0.008)
        t = np.minimum(np.minimum(np.minimum(np.maximum(np.abs(p - 0.740) - 0.200, np.abs(y - 0.320) - 0.320), np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.640, 0.640 * p + 0.768 * y - 1.119), 0 - 0.640 * p + 0.768 * y - 0.172)), np.minimum(_reach(p, y, 0.340, 0.380, 0.340, 0.380) - 0.050, _reach(p, y, 0.350, 0.260, 0.360, 0.160) - 0.050)), _reach(p, y, 0.350, 0.120, 0.300, 0.020) - 0.018)
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.380, 0.120, 0.420, 0.020) - 0.018, _reach(p, y, 0.320, 0.300, 0.220, 0.400) - 0.016), np.minimum(_reach(p, y, 0.200, 0.340, 0.240, 0.460) - 0.010, np.maximum(np.abs(p - 0.460) - 0.034, np.abs(y - 0.050) - 0.050))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.320, 0.970, 0.320, 0.970), 0.011) + 1.2 * _past(_reach(p, y, 0.260, 0.920, 0.380, 0.920), 0.007) + 1.2 * _past(np.minimum(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.275, 0.190, -0.275, 0.190), _reach(p, y, -0.265, 0.330, -0.265, 0.330)), np.minimum(_reach(p, y, -0.255, 0.470, -0.255, 0.470), _reach(p, y, -0.245, 0.610, -0.245, 0.610))), np.minimum(np.minimum(_reach(p, y, -0.235, 0.750, -0.235, 0.750), _reach(p, y, -0.035, 0.190, -0.035, 0.190)), np.minimum(_reach(p, y, -0.025, 0.330, -0.025, 0.330), _reach(p, y, -0.015, 0.470, -0.015, 0.470)))), np.minimum(_reach(p, y, -0.005, 0.610, -0.005, 0.610), _reach(p, y, 0.005, 0.750, 0.005, 0.750))), 0.012) + 1.2 * _past(np.abs(np.maximum(np.abs(p - 0.660) - 0.044, np.abs(y - 0.440) - 0.060)), 0.007) + 1.2 * _past(np.abs(np.maximum(np.abs(p - 0.820) - 0.044, np.abs(y - 0.440) - 0.060)), 0.007) + 1.2 * _past(np.abs(np.maximum(np.abs(p - 0.740) - 0.044, np.abs(y - 0.120) - 0.110)), 0.007) + 1.3 * _past(np.minimum(_reach(p, y, 0.320, 0.400, 0.320, 0.400), _reach(p, y, 0.360, 0.400, 0.360, 0.400)), 0.009) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -0.700, 0.090, -0.640, 0.030), _reach(p, y, -0.600, 0.080, -0.540, 0.020)), np.minimum(_reach(p, y, -0.500, 0.080, -0.440, 0.020), _reach(p, y, -0.400, 0.080, -0.340, 0.020))), 0.006)
        return d, lamp
    if kind == 348:                                             # a hen on a motorcycle, and the eggs in the sidecar
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_reach(p, y, -0.440, 0.180, -0.440, 0.180) - 0.180, _reach(p, y, 0.140, 0.180, 0.140, 0.180) - 0.180), np.minimum(np.minimum(_reach(p, y, -0.400, 0.340, -0.200, 0.280), _reach(p, y, -0.200, 0.280, 0.040, 0.360)) - 0.046, _reach(p, y, 0.140, 0.200, 0.020, 0.620) - 0.016)), _reach(p, y, 0.020, 0.620, -0.080, 0.660) - 0.014)
        q = np.minimum(q, np.minimum(_reach(p, y, -0.600, 0.120, -0.860, 0.080) - 0.030, _reach(p, y, 0.100, 0.500, 0.100, 0.500) - 0.050))
        v = np.minimum(np.minimum(np.minimum(_oval(p + 0.240, y - 0.600, 0.200, 0.140), _reach(p, y, -0.060, 0.800, -0.060, 0.800) - 0.080), np.minimum(np.maximum(np.maximum(0 - 1.000 * p + 0.000 * y - 0.000, 0.243 * p - 0.970 * y + 0.747), 0.351 * p + 0.936 * y - 0.768), np.maximum(np.maximum(0.986 * p + 0.164 * y + 0.270, 0.371 * p + 0.928 * y - 0.557), 0 - 0.673 * p - 0.740 * y + 0.218))), _reach(p, y, -0.160, 0.560, -0.060, 0.640) - 0.024)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.240, 0.460, -0.180, 0.320) - 0.024, np.minimum(_reach(p, y, -0.120, 0.840, -0.340, 0.900), _reach(p, y, -0.340, 0.900, -0.540, 0.860)) - 0.012), np.minimum(_reach(p, y, -0.120, 0.820, -0.320, 0.820), _reach(p, y, -0.320, 0.820, -0.500, 0.780)) - 0.010))
        t = np.minimum(np.minimum(np.minimum(_oval(p - 0.620, y - 0.240, 0.270, 0.150), _reach(p, y, 0.620, 0.100, 0.620, 0.100) - 0.100), np.minimum(_reach(p, y, 0.300, 0.240, 0.460, 0.240) - 0.018, _oval(p - 0.500, y - 0.440, 0.060, 0.080))), _oval(p - 0.640, y - 0.460, 0.060, 0.080))
        t = np.minimum(t, np.minimum(_oval(p - 0.780, y - 0.430, 0.060, 0.080), np.maximum(np.maximum(0 - 0.970 * p - 0.243 * y + 0.907, 0.196 * p + 0.981 * y - 0.537), 0.600 * p - 0.800 * y - 0.276)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.3 * _past(np.abs(_oval(p + 0.440, y - 0.180, 0.110, 0.110)), 0.008) + 1.3 * _past(np.abs(_oval(p - 0.140, y - 0.180, 0.110, 0.110)), 0.008) + 1.4 * _past(np.abs(_oval(p + 0.040, y - 0.820, 0.024, 0.024)), 0.008) + 1.2 * _past(_reach(p, y, -0.130, 0.830, 0.000, 0.830), 0.008) + 1.6 * _past(_reach(p, y, 0.130, 0.500, 0.130, 0.500), 0.022) + 1.2 * _past(np.minimum(_reach(p, y, -0.360, 0.620, -0.240, 0.540), _reach(p, y, -0.240, 0.540, -0.140, 0.600)), 0.007) + 1.4 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, 0.480, 0.470, 0.480, 0.470), _reach(p, y, 0.520, 0.470, 0.520, 0.470)), np.minimum(_reach(p, y, 0.620, 0.490, 0.620, 0.490), _reach(p, y, 0.660, 0.490, 0.660, 0.490))), np.minimum(_reach(p, y, 0.760, 0.460, 0.760, 0.460), _reach(p, y, 0.800, 0.460, 0.800, 0.460))), 0.008) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, 0.470, 0.510, 0.530, 0.510), _reach(p, y, 0.610, 0.530, 0.670, 0.530)), _reach(p, y, 0.750, 0.500, 0.810, 0.500)), 0.006) + 1.2 * _past(np.minimum(_reach(p, y, 0.420, 0.280, 0.620, 0.240), _reach(p, y, 0.620, 0.240, 0.820, 0.280)), 0.007) + 1.2 * _past(np.abs(_oval(p - 0.620, y - 0.100, 0.050, 0.050)), 0.006) + 1.2 * _past(np.minimum(_reach(p, y, -0.920, 0.120, -1.040, 0.160), _reach(p, y, -0.920, 0.060, -1.060, 0.050)), 0.007)
        return d, lamp
    if kind == 349:                                             # the sack race, and somebody who was told that it would be fair
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_oval(p + 0.060, y - 0.620, 0.130, 0.200), _reach(p, y, 0.040, 0.860, 0.040, 0.860) - 0.076), np.minimum(_oval(p - 0.120, y - 0.850, 0.070, 0.036), np.maximum(np.maximum(0.316 * p - 0.949 * y + 0.866, 0.868 * p + 0.496 * y - 0.474), 0 - 0.992 * p - 0.124 * y + 0.072))), np.maximum(np.maximum(0 - 0.196 * p - 0.981 * y + 0.908, 0.970 * p + 0.243 * y - 0.298), 0 - 0.998 * p + 0.067 * y - 0.031))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, 0.040, 0.700, 0.160, 0.620) - 0.024, np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.560, 0.903 * p - 0.429 * y + 0.114), 0 - 0.903 * p - 0.429 * y + 0.023)), np.minimum(np.maximum(np.abs(p + 0.050) - 0.150, np.abs(y - 0.460) - 0.110), np.minimum(_reach(p, y, -0.180, 0.580, -0.420, 0.400), _reach(p, y, -0.420, 0.400, -0.560, 0.440)) - 0.040)))
        v = np.minimum(np.minimum(np.minimum(_reach(p, y, -0.760, 0.400, -0.760, 0.400) - 0.060, _reach(p, y, -0.760, 0.280, -0.750, 0.200) - 0.064), np.minimum(np.maximum(np.abs(p + 0.750) - 0.090, np.abs(y - 0.130) - 0.130), _reach(p, y, -0.700, 0.300, -0.620, 0.220) - 0.018)), _reach(p, y, 0.460, 0.120, 0.460, 0.120) - 0.056)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, 0.600, 0.080, 0.720, 0.070) - 0.060, np.maximum(np.abs(p - 0.860) - 0.130, np.abs(y - 0.070) - 0.070)), _reach(p, y, 0.540, 0.140, 0.500, 0.040) - 0.016))
        t = np.minimum(np.minimum(np.minimum(_reach(p, y, 0.980, 0.000, 0.980, 0.760) - 0.012, _reach(p, y, 0.980, 0.700, 0.700, 0.660) - 0.010), np.minimum(np.maximum(np.maximum(1.000 * p + 0.000 * y - 0.980, 0 - 0.406 * p - 0.914 * y + 0.928), 0 - 0.406 * p + 0.914 * y - 0.278), _reach(p, y, -1.000, 0.000, -1.000, 0.300) - 0.016)), _reach(p, y, -1.000, 0.340, -1.000, 0.340) - 0.044)
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.060, 0.890, 0.060, 0.890), 0.010) + 1.3 * _past(_reach(p, y, 0.170, 0.860, 0.170, 0.860), 0.009) + 1.3 * _past(np.minimum(np.minimum(_reach(p, y, -0.180, 0.540, -0.120, 0.510), _reach(p, y, -0.120, 0.510, -0.060, 0.540)), np.minimum(_reach(p, y, -0.060, 0.540, 0.000, 0.510), _reach(p, y, 0.000, 0.510, 0.080, 0.540))), 0.007) + 1.2 * _past(np.minimum(_reach(p, y, -0.120, 0.440, -0.100, 0.300), _reach(p, y, 0.000, 0.440, -0.010, 0.300)), 0.006) + 1.3 * _past(np.minimum(np.minimum(_reach(p, y, -0.140, 0.100, -0.060, 0.060), _reach(p, y, -0.060, 0.060, 0.040, 0.100)), np.minimum(_reach(p, y, -0.180, 0.050, -0.060, 0.000), _reach(p, y, -0.060, 0.000, 0.080, 0.050))), 0.007) + 1.3 * _past(np.minimum(_reach(p, y, -0.780, 0.420, -0.780, 0.420), _reach(p, y, -0.740, 0.420, -0.740, 0.420)), 0.009) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -0.800, 0.220, -0.700, 0.220), _reach(p, y, -0.780, 0.120, -0.780, 0.040)), _reach(p, y, -0.720, 0.120, -0.720, 0.040)), 0.006) + 1.3 * _past(np.minimum(_reach(p, y, 0.450, 0.140, 0.450, 0.140), _reach(p, y, 0.490, 0.130, 0.490, 0.130)), 0.008) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, 0.760, 0.120, 0.760, 0.020), _reach(p, y, 0.840, 0.120, 0.840, 0.020)), _reach(p, y, 0.920, 0.120, 0.920, 0.020)), 0.006)
        return d, lamp
    if kind == 350:                                             # a duck in the egg and spoon race, and the egg, which has hatched
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_oval(p + 0.340, y - 0.420, 0.240, 0.150), _reach(p, y, -0.180, 0.500, -0.120, 0.680) - 0.056), np.minimum(_reach(p, y, -0.100, 0.760, -0.100, 0.760) - 0.090, _reach(p, y, -0.020, 0.750, 0.100, 0.730) - 0.026)), np.maximum(np.maximum(0.894 * p - 0.447 * y + 0.671, 0.342 * p + 0.940 * y - 0.343), 0 - 0.664 * p - 0.747 * y - 0.002))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.360, 0.280, -0.240, 0.140) - 0.022, _reach(p, y, -0.240, 0.140, -0.100, 0.160) - 0.022), np.minimum(_reach(p, y, -0.420, 0.280, -0.600, 0.180) - 0.022, _reach(p, y, -0.600, 0.180, -0.680, 0.260) - 0.022)))
        v = np.minimum(np.minimum(np.minimum(_reach(p, y, -0.160, 0.440, 0.100, 0.420) - 0.026, _reach(p, y, 0.080, 0.420, 0.380, 0.440) - 0.011), np.minimum(_oval(p - 0.460, y - 0.440, 0.090, 0.030), _oval(p - 0.460, y - 0.520, 0.080, 0.070))), _reach(p, y, 0.460, 0.660, 0.460, 0.660) - 0.056)
        v = np.minimum(v, np.maximum(np.maximum(0 - 1.000 * p + 0.000 * y + 0.500, 0.316 * p - 0.949 * y + 0.440), 0.316 * p + 0.949 * y - 0.794))
        t = np.minimum(np.minimum(np.minimum(_reach(p, y, 0.900, 0.000, 0.900, 0.500) - 0.012, _reach(p, y, 1.080, 0.360, 1.080, 0.360) - 0.050), np.minimum(_reach(p, y, 1.080, 0.240, 1.080, 0.100) - 0.050, _reach(p, y, 0.800, 0.500, 1.080, 0.500) - 0.010)), _reach(p, y, -0.940, 0.240, -0.940, 0.240) - 0.044)
        t = np.minimum(t, np.minimum(np.minimum(_oval(p + 0.960, y - 0.100, 0.080, 0.090), _reach(p, y, -0.880, 0.120, -0.800, 0.140) - 0.010), _oval(p + 0.770, y - 0.170, 0.024, 0.030)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.080, 0.790, -0.080, 0.790), 0.012) + 1.2 * _past(np.minimum(_reach(p, y, -0.460, 0.440, -0.320, 0.360), _reach(p, y, -0.320, 0.360, -0.180, 0.420)), 0.007) + 1.2 * _past(np.minimum(_reach(p, y, -0.420, 0.500, -0.300, 0.440), _reach(p, y, -0.300, 0.440, -0.200, 0.480)), 0.007) + 1.5 * _past(np.minimum(np.minimum(_reach(p, y, 0.380, 0.560, 0.420, 0.520), _reach(p, y, 0.420, 0.520, 0.450, 0.570)), np.minimum(_reach(p, y, 0.450, 0.570, 0.490, 0.520), _reach(p, y, 0.490, 0.520, 0.540, 0.560))), 0.009) + 1.4 * _past(np.minimum(_reach(p, y, 0.450, 0.680, 0.450, 0.680), _reach(p, y, 0.490, 0.680, 0.490, 0.680)), 0.009) + 1.2 * _past(np.minimum(_reach(p, y, -0.240, 0.100, -0.100, 0.100), _reach(p, y, -0.660, 0.100, -0.500, 0.100)), 0.007) + 1.3 * _past(_reach(p, y, -0.930, 0.260, -0.930, 0.260), 0.008) + 1.4 * _past(np.minimum(np.minimum(_reach(p, y, 0.840, 0.460, 0.840, 0.420), _reach(p, y, 0.880, 0.460, 0.880, 0.420)), np.minimum(_reach(p, y, 0.940, 0.460, 0.940, 0.420), _reach(p, y, 1.000, 0.460, 1.000, 0.420))), 0.007) + 1.3 * _past(np.minimum(np.minimum(_reach(p, y, 0.380, 0.780, 0.340, 0.840), _reach(p, y, 0.460, 0.780, 0.460, 0.860)), _reach(p, y, 0.540, 0.780, 0.580, 0.840)), 0.008)
        return d, lamp
    if kind == 351:                                             # a duck who has taken the liner in tow
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_oval(p + 0.720, y - 0.160, 0.180, 0.120), _reach(p, y, -0.840, 0.220, -0.880, 0.380) - 0.046), np.minimum(_reach(p, y, -0.900, 0.440, -0.900, 0.440) - 0.072, _reach(p, y, -0.960, 0.430, -1.060, 0.420) - 0.022)), np.maximum(np.maximum(0 - 0.832 * p - 0.555 * y - 0.372, 0 - 0.394 * p + 0.919 * y - 0.483), 0.768 * p - 0.640 * y + 0.574))
        q = np.minimum(q, np.minimum(_reach(p, y, -0.600, 0.180, -0.360, 0.220), _reach(p, y, -0.360, 0.220, -0.180, 0.340)) - 0.008)
        v = np.minimum(np.minimum(np.minimum(np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.440, 0.962 * p - 0.275 * y + 0.121), 0 - 0.949 * p - 0.316 * y - 0.108), np.maximum(np.abs(p - 0.400) - 0.520, np.abs(y - 0.220) - 0.220)), np.minimum(np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.440, 0.962 * p - 0.275 * y - 0.860), 0 - 1.000 * p + 0.000 * y + 0.900), np.maximum(np.abs(p - 0.400) - 0.420, np.abs(y - 0.500) - 0.060))), np.maximum(np.abs(p - 0.400) - 0.320, np.abs(y - 0.610) - 0.050))
        t = np.minimum(np.minimum(np.minimum(np.maximum(np.abs(p - 0.180) - 0.054, np.abs(y - 0.780) - 0.130), np.maximum(np.abs(p - 0.420) - 0.054, np.abs(y - 0.780) - 0.130)), np.minimum(np.maximum(np.abs(p - 0.660) - 0.054, np.abs(y - 0.780) - 0.130), np.minimum(_reach(p, y, -0.100, 0.440, -0.100, 0.860), _reach(p, y, -0.100, 0.860, 0.180, 0.920)) - 0.007)), np.minimum(_reach(p, y, 0.220, 0.960, 0.360, 1.020), _reach(p, y, 0.360, 1.020, 0.520, 1.000)) - 0.040)
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.920, 0.470, -0.920, 0.470), 0.011) + 1.2 * _past(np.minimum(_reach(p, y, -0.820, 0.180, -0.720, 0.110), _reach(p, y, -0.720, 0.110, -0.620, 0.160)), 0.007) + 1.4 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.020, 0.340, -0.020, 0.340), _reach(p, y, 0.100, 0.340, 0.100, 0.340)), np.minimum(_reach(p, y, 0.220, 0.340, 0.220, 0.340), _reach(p, y, 0.340, 0.340, 0.340, 0.340))), np.minimum(np.minimum(_reach(p, y, 0.460, 0.340, 0.460, 0.340), _reach(p, y, 0.580, 0.340, 0.580, 0.340)), np.minimum(_reach(p, y, 0.700, 0.340, 0.700, 0.340), _reach(p, y, 0.820, 0.340, 0.820, 0.340)))), 0.012) + 1.3 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, 0.040, 0.500, 0.040, 0.500), _reach(p, y, 0.140, 0.500, 0.140, 0.500)), np.minimum(_reach(p, y, 0.240, 0.500, 0.240, 0.500), _reach(p, y, 0.340, 0.500, 0.340, 0.500))), np.minimum(np.minimum(_reach(p, y, 0.440, 0.500, 0.440, 0.500), _reach(p, y, 0.540, 0.500, 0.540, 0.500)), np.minimum(_reach(p, y, 0.640, 0.500, 0.640, 0.500), _reach(p, y, 0.740, 0.500, 0.740, 0.500)))), 0.009) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, 0.130, 0.860, 0.230, 0.860), _reach(p, y, 0.370, 0.860, 0.470, 0.860)), _reach(p, y, 0.610, 0.860, 0.710, 0.860)), 0.008) + 1.1 * _past(_reach(p, y, -0.180, 0.240, 0.900, 0.240), 0.006) + 1.2 * _past(_reach(p, y, 0.140, 0.610, 0.660, 0.610), 0.007)
        return d, lamp
    if kind == 352:                                             # an elephant on the end of a crane, for knocking down one small house
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_reach(p, y, -0.300, 0.940, -0.120, 0.620) - 0.012, _oval(p + 0.060, y - 0.440, 0.180, 0.130)), np.minimum(_reach(p, y, 0.140, 0.500, 0.140, 0.500) - 0.100, _oval(p - 0.060, y - 0.520, 0.070, 0.100))), np.minimum(_reach(p, y, 0.220, 0.460, 0.320, 0.380), _reach(p, y, 0.320, 0.380, 0.340, 0.280)) - 0.030)
        q = np.minimum(q, np.minimum(np.minimum(np.minimum(_reach(p, y, -0.160, 0.360, -0.220, 0.220) - 0.040, _reach(p, y, -0.060, 0.340, -0.080, 0.200) - 0.040), np.minimum(_reach(p, y, 0.040, 0.340, 0.080, 0.220) - 0.040, _reach(p, y, -0.220, 0.500, -0.300, 0.420) - 0.010)), _reach(p, y, -0.140, 0.600, -0.020, 0.600) - 0.020))
        v = np.minimum(np.minimum(np.minimum(_reach(p, y, -0.900, 0.240, -0.300, 0.960) - 0.020, _reach(p, y, -0.820, 0.220, -0.260, 0.900) - 0.012), np.minimum(_reach(p, y, -0.800, 0.380, -0.720, 0.320) - 0.008, _reach(p, y, -0.680, 0.520, -0.600, 0.460) - 0.008)), _reach(p, y, -0.560, 0.660, -0.480, 0.600) - 0.008)
        v = np.minimum(v, np.minimum(np.minimum(_reach(p, y, -0.440, 0.800, -0.360, 0.740) - 0.008, np.maximum(np.abs(p + 0.900) - 0.110, np.abs(y - 0.200) - 0.090)), np.maximum(np.abs(p + 0.920) - 0.150, np.abs(y - 0.070) - 0.050)))
        t = np.minimum(np.minimum(np.minimum(np.maximum(np.abs(p - 0.680) - 0.130, np.abs(y - 0.170) - 0.170), np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.340, 0.707 * p + 0.707 * y - 0.849), 0 - 0.707 * p + 0.707 * y + 0.113)), np.minimum(np.maximum(np.abs(p - 0.760) - 0.024, np.abs(y - 0.480) - 0.060), _reach(p, y, 1.000, 0.300, 1.000, 0.300) - 0.044)), _reach(p, y, 1.000, 0.200, 1.000, 0.100) - 0.046)
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.980, 0.080, 0.980, 0.000) - 0.016, _reach(p, y, 1.020, 0.080, 1.020, 0.000) - 0.016), _reach(p, y, 1.020, 0.240, 1.080, 0.380) - 0.014))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.170, 0.530, 0.170, 0.530), 0.011) + 1.2 * _past(np.abs(_oval(p - 0.060, y - 0.520, 0.044, 0.072)), 0.006) + 1.2 * _past(_reach(p, y, 0.180, 0.440, 0.230, 0.400), 0.008) + 1.3 * _past(np.abs(np.maximum(np.abs(p + 0.880) - 0.050, np.abs(y - 0.220) - 0.046)), 0.008) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -1.020, 0.070, -1.020, 0.070), _reach(p, y, -0.920, 0.070, -0.920, 0.070)), _reach(p, y, -0.820, 0.070, -0.820, 0.070)), 0.014) + 1.4 * _past(np.abs(np.maximum(np.abs(p - 0.620) - 0.032, np.abs(y - 0.220) - 0.036)), 0.007) + 1.4 * _past(np.abs(np.maximum(np.abs(p - 0.740) - 0.032, np.abs(y - 0.220) - 0.036)), 0.007) + 1.2 * _past(np.abs(np.maximum(np.abs(p - 0.680) - 0.028, np.abs(y - 0.070) - 0.068)), 0.006) + 1.2 * _past(np.minimum(_reach(p, y, 0.980, 0.310, 0.980, 0.310), _reach(p, y, 1.020, 0.310, 1.020, 0.310)), 0.008) + 1.1 * _past(np.minimum(_reach(p, y, -0.200, 0.440, -0.080, 0.380), _reach(p, y, -0.080, 0.380, 0.020, 0.420)), 0.006)
        return d, lamp
    if kind == 353:                                             # a hedgehog and a cactus on a bench, who would like to sit closer
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_oval(p + 0.400, y - 0.420, 0.170, 0.160), _oval(p + 0.240, y - 0.380, 0.080, 0.060)), np.minimum(_reach(p, y, -0.150, 0.370, -0.150, 0.370) - 0.022, np.maximum(np.maximum(0.447 * p - 0.894 * y + 0.689, 0.651 * p + 0.759 * y - 0.152), 0 - 0.936 * p - 0.351 * y - 0.286))), np.maximum(np.maximum(0.124 * p - 0.992 * y + 0.598, 0.949 * p + 0.316 * y + 0.145), 0 - 0.995 * p + 0.105 * y - 0.475))
        q = np.minimum(q, np.minimum(np.minimum(np.minimum(np.maximum(np.maximum(0 - 0.496 * p - 0.868 * y + 0.305, 0.994 * p - 0.110 * y + 0.314), 0 - 0.841 * p + 0.541 * y - 0.570), np.maximum(np.maximum(0.936 * p - 0.351 * y + 0.669, 0.217 * p + 0.976 * y - 0.395), 0 - 0.625 * p - 0.781 * y - 0.000)), np.minimum(np.maximum(np.maximum(0.992 * p - 0.124 * y + 0.598, 0 - 0.229 * p + 0.973 * y - 0.535), 0 - 0.243 * p - 0.970 * y + 0.194), _reach(p, y, -0.320, 0.280, -0.260, 0.160) - 0.018)), _reach(p, y, -0.260, 0.360, -0.140, 0.280) - 0.018))
        v = np.minimum(np.minimum(np.minimum(_reach(p, y, 0.420, 0.320, 0.420, 0.740) - 0.090, np.minimum(_reach(p, y, 0.460, 0.460, 0.620, 0.480), _reach(p, y, 0.620, 0.480, 0.640, 0.660)) - 0.044), np.minimum(np.minimum(_reach(p, y, 0.380, 0.520, 0.240, 0.540), _reach(p, y, 0.240, 0.540, 0.200, 0.680)) - 0.044, _reach(p, y, 0.420, 0.880, 0.420, 0.880) - 0.040)), np.maximum(np.maximum(0 - 0.707 * p - 0.707 * y + 0.905, 0.000 * p + 1.000 * y - 0.940), 0.707 * p - 0.707 * y + 0.311))
        t = np.minimum(np.minimum(np.minimum(np.maximum(np.abs(p) - 0.820, np.abs(y - 0.210) - 0.022), np.maximum(np.abs(p) - 0.820, np.abs(y - 0.440) - 0.016)), np.minimum(np.maximum(np.abs(p) - 0.820, np.abs(y - 0.540) - 0.016), _reach(p, y, -0.700, 0.560, -0.700, 0.020) - 0.022)), _reach(p, y, 0.700, 0.560, 0.700, 0.020) - 0.022)
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.980, 0.000, 0.980, 0.800) - 0.012, _reach(p, y, 0.980, 0.860, 0.980, 0.860) - 0.070), np.minimum(_reach(p, y, 0.050, 0.230, 0.050, 0.360) - 0.012, _reach(p, y, 0.050, 0.400, 0.050, 0.400) - 0.036)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.230, 0.410, -0.230, 0.410), 0.011) + 1.2 * _past(_reach(p, y, -0.240, 0.350, -0.180, 0.340), 0.006) + 1.3 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.500, 0.460, -0.460, 0.520), _reach(p, y, -0.420, 0.480, -0.400, 0.540)), np.minimum(_reach(p, y, -0.340, 0.460, -0.320, 0.520), _reach(p, y, -0.520, 0.360, -0.480, 0.420))), np.minimum(_reach(p, y, -0.420, 0.380, -0.400, 0.440), _reach(p, y, -0.460, 0.300, -0.420, 0.350))), 0.007) + 1.3 * _past(np.minimum(_reach(p, y, 0.380, 0.680, 0.380, 0.680), _reach(p, y, 0.460, 0.680, 0.460, 0.680)), 0.010) + 1.2 * _past(np.minimum(_reach(p, y, 0.380, 0.600, 0.420, 0.580), _reach(p, y, 0.420, 0.580, 0.460, 0.600)), 0.007) + 1.1 * _past(np.minimum(np.minimum(_reach(p, y, 0.360, 0.320, 0.360, 0.540), _reach(p, y, 0.420, 0.300, 0.420, 0.520)), _reach(p, y, 0.480, 0.320, 0.480, 0.540)), 0.005) + 1.5 * _past(np.abs(_oval(p - 0.980, y - 0.860, 0.036, 0.036)), 0.010) + 1.3 * _past(_reach(p, y, 0.050, 0.400, 0.050, 0.400), 0.012)
        return d, lamp
    if kind == 354:                                             # an elephant on a very small bicycle, and the mouse it belongs to
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_oval(p + 0.100, y - 0.620, 0.250, 0.170), _reach(p, y, 0.200, 0.740, 0.200, 0.740) - 0.120), np.minimum(_oval(p - 0.100, y - 0.750, 0.080, 0.120), np.minimum(_reach(p, y, 0.300, 0.700, 0.420, 0.600), _reach(p, y, 0.420, 0.600, 0.400, 0.460)) - 0.036)), _reach(p, y, 0.400, 0.460, 0.340, 0.420) - 0.030)
        q = np.minimum(q, np.minimum(np.minimum(np.maximum(np.maximum(0 - 0.447 * p - 0.894 * y + 0.698, 0.541 * p - 0.841 * y + 0.368), 0 - 0.287 * p + 0.958 * y - 0.563), np.minimum(_reach(p, y, -0.200, 0.500, -0.100, 0.340), _reach(p, y, -0.100, 0.340, -0.060, 0.200)) - 0.050), np.minimum(np.minimum(_reach(p, y, -0.020, 0.480, 0.080, 0.380), _reach(p, y, 0.080, 0.380, 0.020, 0.260)) - 0.050, _reach(p, y, -0.340, 0.680, -0.460, 0.580) - 0.012)))
        v = np.minimum(np.minimum(np.minimum(_reach(p, y, -0.240, 0.130, -0.240, 0.130) - 0.130, _reach(p, y, 0.240, 0.130, 0.240, 0.130) - 0.130), np.minimum(np.minimum(np.minimum(_reach(p, y, -0.240, 0.130, -0.020, 0.130), _reach(p, y, -0.020, 0.130, 0.180, 0.300)), np.minimum(_reach(p, y, 0.180, 0.300, -0.120, 0.320), _reach(p, y, -0.120, 0.320, -0.240, 0.130))) - 0.014, _reach(p, y, -0.020, 0.130, -0.130, 0.380) - 0.014)), np.minimum(_reach(p, y, 0.240, 0.130, 0.170, 0.400), _reach(p, y, 0.170, 0.400, 0.280, 0.430)) - 0.014)
        v = np.minimum(v, np.maximum(np.abs(p + 0.130) - 0.070, np.abs(y - 0.400) - 0.020))
        t = np.minimum(np.minimum(np.minimum(_reach(p, y, 0.820, 0.200, 0.820, 0.200) - 0.050, _reach(p, y, 0.780, 0.270, 0.780, 0.270) - 0.032), np.minimum(_reach(p, y, 0.870, 0.270, 0.870, 0.270) - 0.032, _reach(p, y, 0.820, 0.130, 0.820, 0.070) - 0.050)), _reach(p, y, 0.780, 0.120, 0.680, 0.200) - 0.014)
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.860, 0.120, 0.960, 0.200) - 0.014, _reach(p, y, 0.860, 0.040, 1.000, 0.060) - 0.010), np.minimum(_reach(p, y, -0.920, 0.000, -0.920, 0.620) - 0.014, np.maximum(np.abs(p + 0.920) - 0.110, np.abs(y - 0.620) - 0.070))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.240, 0.780, 0.240, 0.780), 0.012) + 1.2 * _past(np.abs(_oval(p - 0.090, y - 0.750, 0.050, 0.086)), 0.007) + 1.3 * _past(np.abs(_oval(p + 0.240, y - 0.130, 0.086, 0.086)), 0.008) + 1.3 * _past(np.abs(_oval(p - 0.240, y - 0.130, 0.086, 0.086)), 0.008) + 1.1 * _past(np.minimum(_reach(p, y, -0.280, 0.620, -0.140, 0.540), _reach(p, y, -0.140, 0.540, 0.020, 0.580)), 0.006) + 1.3 * _past(_reach(p, y, -0.980, 0.620, -0.880, 0.620), 0.008) + 1.3 * _past(np.minimum(_reach(p, y, -0.900, 0.645, -0.860, 0.620), _reach(p, y, -0.860, 0.620, -0.900, 0.595)), 0.008) + 1.3 * _past(np.minimum(_reach(p, y, 0.800, 0.210, 0.800, 0.210), _reach(p, y, 0.840, 0.210, 0.840, 0.210)), 0.008) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -0.440, 0.300, -0.560, 0.300), _reach(p, y, -0.460, 0.180, -0.620, 0.180)), _reach(p, y, -0.440, 0.420, -0.520, 0.420)), 0.007)
        return d, lamp
    if kind == 355:                                             # a mouse at the piano, which is a crocodile
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.140, 0.300, 0.300, 0.340), _reach(p, y, 0.300, 0.340, 0.600, 0.280)) - 0.066, np.minimum(_reach(p, y, 0.600, 0.280, 0.820, 0.220), _reach(p, y, 0.820, 0.220, 1.000, 0.100)) - 0.040), np.minimum(np.maximum(np.maximum(1.000 * p + 0.000 * y + 0.160, 0 - 0.235 * p + 0.972 * y - 0.387), 0.034 * p - 0.999 * y + 0.245), np.minimum(_reach(p, y, -0.180, 0.420, -0.440, 0.620), _reach(p, y, -0.440, 0.620, -0.720, 0.720)) - 0.026)), np.maximum(np.maximum(0.986 * p + 0.164 * y + 0.099, 0.447 * p + 0.894 * y - 0.349), 0 - 0.568 * p - 0.823 * y + 0.206))
        q = np.minimum(q, np.minimum(np.minimum(np.minimum(_reach(p, y, -0.120, 0.460, -0.120, 0.460) - 0.056, np.minimum(_reach(p, y, 0.020, 0.260, 0.000, 0.040), _reach(p, y, 0.000, 0.040, -0.060, 0.030)) - 0.036), np.minimum(np.minimum(_reach(p, y, 0.440, 0.260, 0.460, 0.040), _reach(p, y, 0.460, 0.040, 0.400, 0.030)) - 0.036, np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.380, 0.894 * p + 0.447 * y - 0.277), 0 - 0.894 * p + 0.447 * y - 0.134))), np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.400, 0.894 * p + 0.447 * y - 0.411), 0 - 0.894 * p + 0.447 * y - 0.018)))
        q = np.minimum(q, np.minimum(np.maximum(np.maximum(0 - 0.124 * p - 0.992 * y + 0.437, 0.894 * p + 0.447 * y - 0.532), 0 - 0.868 * p + 0.496 * y + 0.079), np.maximum(np.maximum(0 - 0.243 * p - 0.970 * y + 0.480, 0.894 * p + 0.447 * y - 0.644), 0 - 0.832 * p + 0.555 * y + 0.172)))
        v = np.minimum(np.minimum(np.minimum(_reach(p, y, -0.940, 0.520, -0.940, 0.520) - 0.060, _reach(p, y, -1.000, 0.600, -1.000, 0.600) - 0.036), np.minimum(_reach(p, y, -0.900, 0.610, -0.900, 0.610) - 0.036, _reach(p, y, -0.960, 0.420, -0.970, 0.320) - 0.060)), np.minimum(_reach(p, y, -0.920, 0.400, -0.800, 0.340), _reach(p, y, -0.800, 0.340, -0.720, 0.310)) - 0.016)
        v = np.minimum(v, np.minimum(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.940, 0.360, -0.800, 0.300), _reach(p, y, -0.800, 0.300, -0.700, 0.300)) - 0.016, np.maximum(np.abs(p + 0.960) - 0.080, np.abs(y - 0.220) - 0.022)), np.minimum(_reach(p, y, -0.960, 0.220, -0.960, 0.020) - 0.014, np.maximum(np.abs(p + 0.960) - 0.080, np.abs(y - 0.020) - 0.016))), _reach(p, y, -1.020, 0.320, -1.080, 0.200) - 0.010))
        t = np.minimum(np.minimum(np.minimum(_reach(p, y, -0.600, 0.720, -0.660, 0.900) - 0.010, _reach(p, y, -0.340, 0.600, -0.400, 0.840) - 0.010), np.minimum(np.maximum(np.maximum(0 - 0.164 * p + 0.986 * y - 1.026, 1.000 * p + 0.000 * y + 0.360), 0 - 0.217 * p - 0.976 * y + 0.742), np.maximum(np.maximum(0 - 0.990 * p - 0.141 * y - 0.583, 0.174 * p - 0.985 * y + 0.890), 0.217 * p + 0.976 * y - 0.742))), np.maximum(np.abs(p - 0.860) - 0.014, np.abs(y - 0.640) - 0.200))
        t = np.minimum(t, np.minimum(_reach(p, y, 0.860, 0.440, 0.800, 0.360) - 0.014, _reach(p, y, 0.860, 0.880, 0.860, 0.880) - 0.040))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.110, 0.480, -0.110, 0.480), 0.012) + 1.6 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.700, 0.255, -0.700, 0.290), _reach(p, y, -0.640, 0.255, -0.640, 0.295)), np.minimum(_reach(p, y, -0.580, 0.260, -0.580, 0.300), _reach(p, y, -0.520, 0.265, -0.520, 0.305))), np.minimum(np.minimum(_reach(p, y, -0.460, 0.265, -0.460, 0.310), _reach(p, y, -0.400, 0.270, -0.400, 0.315)), np.minimum(_reach(p, y, -0.340, 0.270, -0.340, 0.320), _reach(p, y, -0.280, 0.275, -0.280, 0.325)))), 0.008) + 1.4 * _past(np.minimum(np.minimum(_reach(p, y, -0.620, 0.680, -0.610, 0.640), _reach(p, y, -0.520, 0.640, -0.510, 0.600)), np.minimum(_reach(p, y, -0.420, 0.590, -0.410, 0.550), _reach(p, y, -0.320, 0.520, -0.310, 0.480))), 0.008) + 1.3 * _past(np.minimum(_reach(p, y, -0.640, 0.900, -0.420, 0.930), _reach(p, y, -0.640, 0.860, -0.420, 0.890)), 0.006) + 1.3 * _past(_reach(p, y, -0.925, 0.540, -0.925, 0.540), 0.008) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, 0.000, 0.320, 0.100, 0.280), _reach(p, y, 0.180, 0.340, 0.280, 0.300)), _reach(p, y, 0.360, 0.330, 0.460, 0.290)), 0.007) + 1.5 * _past(_reach(p, y, 0.860, 0.880, 0.860, 0.880), 0.014) + 1.3 * _past(np.minimum(np.minimum(_reach(p, y, 0.200, 0.700, 0.200, 0.840), _reach(p, y, 0.200, 0.840, 0.280, 0.820)), np.minimum(_reach(p, y, 0.420, 0.620, 0.420, 0.760), _reach(p, y, 0.420, 0.760, 0.500, 0.740))), 0.008) + 1.3 * _past(np.minimum(_reach(p, y, 0.180, 0.700, 0.180, 0.700), _reach(p, y, 0.400, 0.620, 0.400, 0.620)), 0.018)
        return d, lamp
    if kind == 356:                                             # a camel with a tent pitched between her humps
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_oval(p + 0.020, y - 0.440, 0.330, 0.110), _oval(p + 0.260, y - 0.560, 0.100, 0.130)), np.minimum(_oval(p - 0.240, y - 0.560, 0.100, 0.130), np.minimum(np.minimum(_reach(p, y, 0.280, 0.440, 0.460, 0.420), _reach(p, y, 0.460, 0.420, 0.520, 0.620)), _reach(p, y, 0.520, 0.620, 0.560, 0.740)) - 0.044)), _oval(p - 0.620, y - 0.780, 0.090, 0.050))
        q = np.minimum(q, np.minimum(np.minimum(np.minimum(_reach(p, y, 0.550, 0.800, 0.520, 0.880) - 0.012, np.minimum(_reach(p, y, -0.280, 0.380, -0.320, 0.200), _reach(p, y, -0.320, 0.200, -0.300, 0.020)) - 0.024), np.minimum(np.minimum(_reach(p, y, -0.180, 0.360, -0.160, 0.200), _reach(p, y, -0.160, 0.200, -0.180, 0.020)) - 0.024, np.minimum(_reach(p, y, 0.200, 0.360, 0.180, 0.200), _reach(p, y, 0.180, 0.200, 0.200, 0.020)) - 0.024)), np.minimum(_reach(p, y, 0.300, 0.380, 0.340, 0.200), _reach(p, y, 0.340, 0.200, 0.320, 0.020)) - 0.024))
        q = np.minimum(q, _reach(p, y, -0.340, 0.480, -0.440, 0.340) - 0.012)
        v = np.minimum(np.minimum(np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.540, 0.904 * p + 0.427 * y - 0.375), 0 - 0.904 * p + 0.427 * y - 0.393), _reach(p, y, -0.010, 0.900, -0.010, 1.000) - 0.010), np.minimum(_reach(p, y, -0.010, 0.880, -0.300, 0.660) - 0.008, _reach(p, y, -0.010, 0.880, 0.280, 0.660) - 0.008)), np.maximum(np.maximum(0 - 1.000 * p + 0.000 * y - 0.000, 0.330 * p - 0.944 * y + 0.878), 0.330 * p + 0.944 * y - 0.944))
        t = np.minimum(np.minimum(np.minimum(_reach(p, y, -0.780, 0.300, -0.780, 0.300) - 0.046, _reach(p, y, -0.780, 0.200, -0.780, 0.100) - 0.050), np.minimum(_reach(p, y, -0.750, 0.220, -0.620, 0.260) - 0.016, _reach(p, y, -0.600, 0.020, -0.600, 0.400) - 0.010)), np.maximum(np.abs(p + 0.600) - 0.040, np.abs(y - 0.360) - 0.050))
        t = np.minimum(t, np.minimum(np.minimum(np.minimum(_reach(p, y, -0.800, 0.080, -0.820, 0.000) - 0.018, _reach(p, y, -0.760, 0.080, -0.740, 0.000) - 0.018), np.minimum(_reach(p, y, 0.900, 0.000, 0.900, 0.440) - 0.016, _reach(p, y, 0.900, 0.440, 1.020, 0.400) - 0.020)), _reach(p, y, 0.900, 0.440, 0.780, 0.400) - 0.020))
        t = np.minimum(t, np.minimum(_reach(p, y, 0.900, 0.440, 0.980, 0.540) - 0.020, _reach(p, y, 0.900, 0.440, 0.820, 0.540) - 0.020))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.610, 0.800, 0.610, 0.800), 0.010) + 1.2 * _past(_reach(p, y, 0.620, 0.755, 0.690, 0.760), 0.006) + 1.6 * _past(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.560, 0.970 * p + 0.243 * y - 0.175), 0 - 0.970 * p + 0.243 * y - 0.194), 0.000) + 1.6 * _past(_reach(p, y, -0.600, 0.360, -0.600, 0.360), 0.016) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -0.320, 0.420, -0.100, 0.380), _reach(p, y, -0.100, 0.380, 0.100, 0.420)), _reach(p, y, 0.100, 0.420, 0.280, 0.380)), 0.007) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -0.200, 0.460, -0.200, 0.460), _reach(p, y, -0.060, 0.450, -0.060, 0.450)), np.minimum(_reach(p, y, 0.080, 0.460, 0.080, 0.460), _reach(p, y, 0.200, 0.440, 0.200, 0.440))), 0.008) + 1.2 * _past(np.minimum(_reach(p, y, -0.820, 0.180, -0.740, 0.180), _reach(p, y, -0.820, 0.130, -0.740, 0.130)), 0.006) + 1.2 * _past(np.minimum(_reach(p, y, -0.800, 0.310, -0.800, 0.310), _reach(p, y, -0.760, 0.310, -0.760, 0.310)), 0.008)
        return d, lamp
    if kind == 357:                                             # an octopus on point duty, and a car each way
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_oval(p, y - 0.740, 0.150, 0.170), _oval(p, y - 0.580, 0.110, 0.060)), np.minimum(np.minimum(np.minimum(_reach(p, y, -0.080, 0.560, -0.240, 0.500), _reach(p, y, -0.240, 0.500, -0.400, 0.600)), _reach(p, y, -0.400, 0.600, -0.500, 0.760)) - 0.030, np.minimum(np.minimum(_reach(p, y, 0.080, 0.560, 0.240, 0.500), _reach(p, y, 0.240, 0.500, 0.400, 0.600)), _reach(p, y, 0.400, 0.600, 0.500, 0.760)) - 0.030)), np.minimum(_reach(p, y, -0.070, 0.540, -0.280, 0.400), _reach(p, y, -0.280, 0.400, -0.460, 0.440)) - 0.028)
        q = np.minimum(q, np.minimum(np.minimum(np.minimum(np.minimum(_reach(p, y, 0.070, 0.540, 0.280, 0.400), _reach(p, y, 0.280, 0.400, 0.460, 0.440)) - 0.028, np.minimum(_reach(p, y, -0.040, 0.540, -0.160, 0.360), _reach(p, y, -0.160, 0.360, -0.200, 0.260)) - 0.028), np.minimum(np.minimum(_reach(p, y, 0.040, 0.540, 0.160, 0.360), _reach(p, y, 0.160, 0.360, 0.200, 0.260)) - 0.028, _reach(p, y, -0.020, 0.520, -0.050, 0.260) - 0.028)), _reach(p, y, 0.020, 0.520, 0.060, 0.260) - 0.028))
        v = np.minimum(np.minimum(np.minimum(np.maximum(np.abs(p) - 0.200, np.abs(y - 0.150) - 0.110), np.maximum(np.abs(p) - 0.250, np.abs(y - 0.030) - 0.030)), np.minimum(np.maximum(np.abs(p) - 0.120, np.abs(y - 0.920) - 0.030), _oval(p, y - 0.980, 0.100, 0.050))), np.maximum(np.abs(p + 0.520) - 0.100, np.abs(y - 0.860) - 0.090))
        v = np.minimum(v, np.maximum(np.abs(p - 0.520) - 0.100, np.abs(y - 0.860) - 0.090))
        t = np.minimum(np.minimum(np.minimum(_reach(p, y, -0.920, 0.160, -0.620, 0.160) - 0.070, np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.220, 0.753 * p + 0.659 * y + 0.337), 0 - 0.707 * p + 0.707 * y - 0.820)), np.minimum(np.maximum(np.abs(p + 0.780) - 0.080, np.abs(y - 0.280) - 0.050), _reach(p, y, -0.900, 0.070, -0.900, 0.070) - 0.056)), _reach(p, y, -0.660, 0.070, -0.660, 0.070) - 0.056)
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.920, 0.160, 0.620, 0.160) - 0.070, np.maximum(np.abs(p - 0.780) - 0.090, np.abs(y - 0.280) - 0.060)), np.minimum(_reach(p, y, 0.900, 0.070, 0.900, 0.070) - 0.056, _reach(p, y, 0.660, 0.070, 0.660, 0.070) - 0.056)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.abs(_oval(p + 0.050, y - 0.740, 0.028, 0.032)), 0.008) + 1.4 * _past(np.abs(_oval(p - 0.050, y - 0.740, 0.028, 0.032)), 0.008) + 1.3 * _past(np.minimum(_reach(p, y, -0.040, 0.640, 0.000, 0.625), _reach(p, y, 0.000, 0.625, 0.040, 0.640)), 0.008) + 1.4 * _past(np.minimum(_reach(p, y, -0.580, 0.860, -0.460, 0.860), _reach(p, y, 0.460, 0.860, 0.580, 0.860)), 0.010) + 1.4 * _past(_reach(p, y, 0.000, 0.980, 0.000, 0.980), 0.014) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -0.160, 0.100, -0.060, 0.200), _reach(p, y, -0.040, 0.100, 0.060, 0.200)), _reach(p, y, 0.080, 0.100, 0.180, 0.200)), 0.009) + 1.2 * _past(np.abs(np.maximum(np.abs(p + 0.780) - 0.050, np.abs(y - 0.270) - 0.030)), 0.006) + 1.2 * _past(np.abs(np.maximum(np.abs(p - 0.780) - 0.056, np.abs(y - 0.280) - 0.034)), 0.006) + 1.5 * _past(np.minimum(_reach(p, y, -0.570, 0.170, -0.570, 0.170), _reach(p, y, 0.570, 0.170, 0.570, 0.170)), 0.014) + 1.2 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.180, 0.480, -0.180, 0.480), _reach(p, y, -0.280, 0.520, -0.280, 0.520)), np.minimum(_reach(p, y, -0.360, 0.570, -0.360, 0.570), _reach(p, y, 0.180, 0.480, 0.180, 0.480))), np.minimum(np.minimum(_reach(p, y, 0.280, 0.520, 0.280, 0.520), _reach(p, y, 0.360, 0.570, 0.360, 0.570)), np.minimum(_reach(p, y, -0.180, 0.340, -0.180, 0.340), _reach(p, y, 0.180, 0.340, 0.180, 0.340)))), 0.008)
        return d, lamp
    if kind == 358:                                             # two bats on the washing line, among the socks
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.800, 0.956 * p - 0.294 * y + 0.331), 0 - 0.945 * p - 0.327 * y - 0.154), np.maximum(np.maximum(0 - 0.976 * p - 0.217 * y - 0.256, 0 - 0.743 * p - 0.669 * y + 0.027), 0.938 * p + 0.347 * y + 0.135)), np.minimum(np.maximum(np.maximum(0.982 * p - 0.191 * y + 0.251, 0.781 * p - 0.625 * y + 0.408), 0 - 0.951 * p + 0.310 * y - 0.343), _reach(p, y, -0.270, 0.280, -0.270, 0.280) - 0.070)), np.maximum(np.maximum(0.640 * p + 0.768 * y + 0.012, 0.707 * p - 0.707 * y + 0.339), 0 - 0.978 * p + 0.210 * y - 0.377))
        q = np.minimum(q, np.minimum(np.minimum(np.maximum(np.maximum(0 - 0.640 * p + 0.768 * y - 0.334, 0.978 * p + 0.210 * y + 0.151), 0 - 0.707 * p - 0.707 * y - 0.042), _reach(p, y, -0.340, 0.800, -0.340, 0.880) - 0.012), _reach(p, y, -0.200, 0.800, -0.200, 0.880) - 0.012))
        v = np.minimum(np.minimum(np.minimum(np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.800, 0.949 * p - 0.316 * y - 0.164), 0 - 0.936 * p - 0.351 * y + 0.375), np.maximum(np.maximum(0 - 0.970 * p - 0.243 * y + 0.291, 0 - 0.743 * p - 0.669 * y + 0.455), 0.927 * p + 0.375 * y - 0.393)), np.minimum(np.maximum(np.maximum(0.977 * p - 0.214 * y - 0.259, 0.781 * p - 0.625 * y + 0.011), 0 - 0.942 * p + 0.336 * y + 0.145), _reach(p, y, 0.270, 0.320, 0.270, 0.320) - 0.070)), np.maximum(np.maximum(0.640 * p + 0.768 * y - 0.365, 0.707 * p - 0.707 * y - 0.014), 0 - 0.978 * p + 0.210 * y + 0.142))
        v = np.minimum(v, np.minimum(np.minimum(np.maximum(np.maximum(0 - 0.640 * p + 0.768 * y - 0.019, 0.978 * p + 0.210 * y - 0.386), 0 - 0.707 * p - 0.707 * y + 0.368), _reach(p, y, 0.200, 0.800, 0.200, 0.880) - 0.012), _reach(p, y, 0.340, 0.800, 0.340, 0.880) - 0.012))
        t = np.minimum(np.minimum(np.minimum(np.minimum(np.minimum(_reach(p, y, -1.020, 0.920, -0.500, 0.880), _reach(p, y, -0.500, 0.880, 0.000, 0.870)), np.minimum(_reach(p, y, 0.000, 0.870, 0.500, 0.880), _reach(p, y, 0.500, 0.880, 1.020, 0.920))) - 0.009, _reach(p, y, -1.020, 0.000, -1.020, 1.000) - 0.022), np.minimum(_reach(p, y, 1.020, 0.000, 1.020, 1.000) - 0.022, np.minimum(_reach(p, y, -0.620, 0.800, -0.620, 0.580), _reach(p, y, -0.620, 0.580, -0.740, 0.540)) - 0.040)), np.minimum(_reach(p, y, -0.820, 0.820, -0.820, 0.600), _reach(p, y, -0.820, 0.600, -0.940, 0.560)) - 0.040)
        t = np.minimum(t, np.minimum(np.minimum(np.minimum(np.maximum(np.abs(p - 0.680) - 0.100, np.abs(y - 0.700) - 0.160), _reach(p, y, 0.620, 0.860, 0.560, 0.720) - 0.034), np.minimum(_reach(p, y, 0.740, 0.860, 0.800, 0.720) - 0.034, np.maximum(np.abs(p) - 0.020, np.abs(y - 0.800) - 0.060))), np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.020, 0.651 * p + 0.759 * y - 0.106), 0 - 0.651 * p + 0.759 * y - 0.106)))
        t = np.minimum(t, np.maximum(np.abs(p) - 0.140, np.abs(y - 0.070) - 0.066))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(np.minimum(np.minimum(_reach(p, y, -0.300, 0.280, -0.300, 0.280), _reach(p, y, -0.240, 0.280, -0.240, 0.280)), np.minimum(_reach(p, y, 0.240, 0.320, 0.240, 0.320), _reach(p, y, 0.300, 0.320, 0.300, 0.320))), 0.012) + 1.3 * _past(np.minimum(np.minimum(_reach(p, y, -0.290, 0.320, -0.270, 0.330), _reach(p, y, -0.270, 0.330, -0.250, 0.320)), np.minimum(_reach(p, y, 0.250, 0.360, 0.270, 0.370), _reach(p, y, 0.270, 0.370, 0.290, 0.360))), 0.006) + 1.3 * _past(np.minimum(_reach(p, y, -0.270, 0.760, -0.270, 0.400), _reach(p, y, 0.270, 0.760, 0.270, 0.440)), 0.006) + 1.5 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.340, 0.850, -0.340, 0.920), _reach(p, y, -0.200, 0.850, -0.200, 0.920)), np.minimum(_reach(p, y, 0.200, 0.850, 0.200, 0.920), _reach(p, y, 0.340, 0.850, 0.340, 0.920))), np.minimum(np.minimum(_reach(p, y, -0.620, 0.830, -0.620, 0.920), _reach(p, y, -0.820, 0.850, -0.820, 0.930)), np.minimum(_reach(p, y, 0.620, 0.860, 0.620, 0.920), _reach(p, y, 0.740, 0.860, 0.740, 0.930)))), 0.012) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -0.660, 0.720, -0.580, 0.720), _reach(p, y, -0.660, 0.660, -0.580, 0.660)), np.minimum(_reach(p, y, -0.860, 0.740, -0.780, 0.740), _reach(p, y, -0.860, 0.680, -0.780, 0.680))), 0.007) + 1.2 * _past(np.minimum(_reach(p, y, -0.120, 0.050, 0.120, 0.050), _reach(p, y, -0.120, 0.100, 0.120, 0.100)), 0.006)
        return d, lamp
    if kind == 359:                                             # a lion and his scratching post
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_oval(p + 0.460, y - 0.240, 0.200, 0.150), _reach(p, y, -0.400, 0.300, -0.280, 0.520) - 0.090), np.minimum(_reach(p, y, -0.240, 0.700, -0.240, 0.700) - 0.150, _reach(p, y, -0.130, 0.660, -0.130, 0.660) - 0.060)), _reach(p, y, -0.300, 0.850, -0.300, 0.850) - 0.036)
        q = np.minimum(q, np.minimum(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.240, 0.520, -0.060, 0.620), _reach(p, y, -0.060, 0.620, 0.100, 0.720)) - 0.040, np.minimum(_reach(p, y, -0.280, 0.460, -0.080, 0.480), _reach(p, y, -0.080, 0.480, 0.100, 0.540)) - 0.040), np.minimum(_reach(p, y, -0.400, 0.100, -0.260, 0.050) - 0.050, np.minimum(_reach(p, y, -0.640, 0.180, -0.800, 0.140), _reach(p, y, -0.800, 0.140, -0.900, 0.300)) - 0.014)), _reach(p, y, -0.900, 0.320, -0.900, 0.320) - 0.036))
        v = np.minimum(np.minimum(np.minimum(_reach(p, y, 0.220, 0.100, 0.220, 0.840) - 0.076, np.maximum(np.abs(p - 0.220) - 0.230, np.abs(y - 0.030) - 0.030)), np.minimum(np.maximum(np.abs(p - 0.220) - 0.190, np.abs(y - 0.920) - 0.022), _reach(p, y, 0.360, 0.900, 0.380, 0.660) - 0.008)), _reach(p, y, 0.380, 0.630, 0.380, 0.630) - 0.036)
        t = np.minimum(np.minimum(np.minimum(np.maximum(np.abs(p - 0.800) - 0.200, np.abs(y - 0.200) - 0.100), np.maximum(np.abs(p - 0.800) - 0.200, np.abs(y - 0.360) - 0.080)), np.minimum(_reach(p, y, 0.600, 0.120, 0.600, 0.340) - 0.040, _reach(p, y, 1.000, 0.120, 1.000, 0.340) - 0.040)), _reach(p, y, 0.720, 0.000, 0.720, 0.100) - 0.010)
        t = np.minimum(t, np.minimum(np.minimum(np.minimum(_reach(p, y, 0.900, 0.000, 0.900, 0.100) - 0.010, _reach(p, y, 0.800, 0.620, 0.800, 0.620) - 0.046), np.minimum(_reach(p, y, 0.800, 0.520, 0.800, 0.440) - 0.050, np.minimum(_reach(p, y, 0.780, 0.520, 0.680, 0.600), _reach(p, y, 0.680, 0.600, 0.760, 0.660)) - 0.014)), np.minimum(_reach(p, y, 0.820, 0.520, 0.920, 0.600), _reach(p, y, 0.920, 0.600, 0.840, 0.660)) - 0.014))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, -0.190, 0.730, -0.190, 0.730), 0.012) + 1.3 * _past(np.abs(_oval(p + 0.200, y - 0.690, 0.100, 0.100)), 0.008) + 1.3 * _past(np.minimum(_reach(p, y, -0.110, 0.660, -0.020, 0.680), _reach(p, y, -0.110, 0.640, -0.020, 0.630)), 0.006) + 1.2 * _past(_reach(p, y, -0.080, 0.670, -0.080, 0.670), 0.010) + 1.3 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, 0.150, 0.200, 0.290, 0.240), _reach(p, y, 0.150, 0.280, 0.290, 0.320)), np.minimum(_reach(p, y, 0.150, 0.360, 0.290, 0.400), _reach(p, y, 0.150, 0.440, 0.290, 0.480))), _reach(p, y, 0.150, 0.780, 0.290, 0.820)), 0.007) + 1.6 * _past(np.minimum(np.minimum(_reach(p, y, 0.140, 0.740, 0.260, 0.620), _reach(p, y, 0.160, 0.680, 0.280, 0.560)), _reach(p, y, 0.140, 0.620, 0.260, 0.500)), 0.008) + 1.3 * _past(np.minimum(_reach(p, y, 0.780, 0.630, 0.780, 0.630), _reach(p, y, 0.820, 0.630, 0.820, 0.630)), 0.008) + 1.2 * _past(np.minimum(_reach(p, y, 0.640, 0.300, 0.960, 0.300), _reach(p, y, 0.800, 0.300, 0.800, 0.120)), 0.007)
        return d, lamp
    if kind == 360:                                             # a bear rowing, and the salmon who is telling him when
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_oval(p + 0.100, y - 0.460, 0.150, 0.190), _reach(p, y, -0.040, 0.740, -0.040, 0.740) - 0.110), np.minimum(_reach(p, y, -0.120, 0.840, -0.120, 0.840) - 0.036, _reach(p, y, 0.030, 0.850, 0.030, 0.850) - 0.036)), _oval(p - 0.060, y - 0.710, 0.062, 0.042))
        q = np.minimum(q, np.minimum(np.minimum(_reach(p, y, -0.100, 0.560, 0.060, 0.460), _reach(p, y, 0.060, 0.460, 0.200, 0.440)) - 0.040, np.minimum(_reach(p, y, -0.040, 0.540, 0.100, 0.400), _reach(p, y, 0.100, 0.400, 0.200, 0.420)) - 0.040))
        v = np.minimum(np.minimum(np.minimum(np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.360, 0.682 * p - 0.731 * y - 0.351), 0 - 0.202 * p - 0.979 * y + 0.199), np.maximum(np.maximum(0 - 0.759 * p - 0.651 * y - 0.343, 0.000 * p - 1.000 * y + 0.080), 0.202 * p + 0.979 * y - 0.199)), np.minimum(_reach(p, y, -0.800, 0.370, 0.920, 0.370) - 0.020, np.minimum(_reach(p, y, 0.260, 0.460, 0.020, 0.300), _reach(p, y, 0.020, 0.300, -0.240, 0.060)) - 0.014)), _oval(p + 0.280, y - 0.020, 0.080, 0.026))
        t = np.minimum(np.minimum(np.minimum(_oval(p - 0.600, y - 0.620, 0.090, 0.200), np.maximum(np.maximum(0.000 * p + 1.000 * y - 0.440, 0.486 * p - 0.874 * y + 0.054), 0 - 0.981 * p + 0.196 * y + 0.424)), np.minimum(np.maximum(np.maximum(0 - 0.486 * p - 0.874 * y + 0.637, 0.981 * p + 0.196 * y - 0.753), 0.000 * p + 1.000 * y - 0.440), np.maximum(np.maximum(0.894 * p - 0.447 * y - 0.170, 0 - 0.949 * p - 0.316 * y + 0.607), 0.000 * p + 1.000 * y - 0.660))), _reach(p, y, 0.540, 0.720, 0.440, 0.760) - 0.012)
        t = np.minimum(t, np.minimum(np.minimum(np.maximum(np.maximum(1.000 * p + 0.000 * y - 0.440, 0.447 * p + 0.894 * y - 0.912), 0 - 0.759 * p - 0.651 * y + 0.803), np.maximum(np.maximum(0.164 * p - 0.986 * y + 0.638, 0 - 1.000 * p + 0.000 * y + 0.320), 0.759 * p + 0.651 * y - 0.803)), np.minimum(np.maximum(np.abs(p - 0.600) - 0.080, np.abs(y - 0.840) - 0.020), np.maximum(np.abs(p - 0.600) - 0.050, np.abs(y - 0.870) - 0.030))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.000, 0.770, 0.000, 0.770), 0.011) + 1.4 * _past(_reach(p, y, 0.110, 0.725, 0.110, 0.725), 0.014) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -0.200, 0.500, -0.080, 0.540), _reach(p, y, -0.080, 0.540, 0.020, 0.500)), np.minimum(_reach(p, y, -0.220, 0.420, -0.080, 0.460), _reach(p, y, -0.080, 0.460, 0.040, 0.420))), 0.007) + 1.4 * _past(_reach(p, y, 0.570, 0.730, 0.570, 0.730), 0.012) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, 0.530, 0.620, 0.600, 0.580), _reach(p, y, 0.600, 0.580, 0.670, 0.620)), np.minimum(_reach(p, y, 0.530, 0.540, 0.600, 0.500), _reach(p, y, 0.600, 0.500, 0.670, 0.540))), 0.006) + 1.2 * _past(np.minimum(_reach(p, y, -0.620, 0.280, 0.780, 0.280), _reach(p, y, -0.560, 0.180, 0.700, 0.180)), 0.007) + 1.3 * _past(np.minimum(np.minimum(_reach(p, y, 0.260, 0.900, 0.200, 0.940), _reach(p, y, 0.260, 0.780, 0.180, 0.780)), _reach(p, y, 0.260, 0.680, 0.200, 0.640)), 0.008) + 1.3 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, -1.000, 0.040, -0.920, 0.070), _reach(p, y, -0.920, 0.070, -0.840, 0.040)), _reach(p, y, -0.840, 0.040, -0.760, 0.070)), np.minimum(np.minimum(_reach(p, y, 0.720, 0.040, 0.800, 0.070), _reach(p, y, 0.800, 0.070, 0.880, 0.040)), _reach(p, y, 0.880, 0.040, 0.960, 0.070))), 0.008)
        return d, lamp
    if kind == 361:                                             # a seal bringing in the washing up, all of it at once
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_oval(p + 0.400, y - 0.180, 0.260, 0.120), np.minimum(_reach(p, y, -0.280, 0.220, -0.080, 0.340), _reach(p, y, -0.080, 0.340, -0.040, 0.480)) - 0.090), np.minimum(_reach(p, y, 0.020, 0.560, 0.020, 0.560) - 0.080, np.maximum(np.maximum(0 - 0.857 * p - 0.514 * y + 0.336, 0.894 * p - 0.447 * y + 0.161), 0 - 0.164 * p + 0.986 * y - 0.608))), _reach(p, y, -0.620, 0.140, -0.780, 0.080) - 0.030)
        q = np.minimum(q, np.minimum(np.minimum(np.maximum(np.maximum(0.316 * p + 0.949 * y + 0.120, 0 - 0.919 * p - 0.394 * y - 0.775), 0.555 * p - 0.832 * y + 0.510), np.maximum(np.maximum(0 - 0.832 * p - 0.555 * y - 0.028, 0 - 0.401 * p - 0.916 * y + 0.052), 0.621 * p + 0.784 * y - 0.061)), np.maximum(np.maximum(0 - 0.800 * p - 0.600 * y - 0.168, 0 - 0.141 * p - 0.990 * y + 0.006), 0.447 * p + 0.894 * y + 0.027)))
        v = np.minimum(np.minimum(np.minimum(np.maximum(np.abs(p - 0.150) - 0.130, np.abs(y - 0.660) - 0.016), np.maximum(np.abs(p - 0.140) - 0.110, np.abs(y - 0.700) - 0.014)), np.minimum(np.maximum(np.abs(p - 0.160) - 0.120, np.abs(y - 0.740) - 0.014), np.maximum(np.abs(p - 0.130) - 0.100, np.abs(y - 0.780) - 0.014))), np.maximum(np.abs(p - 0.170) - 0.050, np.abs(y - 0.830) - 0.036))
        v = np.minimum(v, np.minimum(np.minimum(np.minimum(_reach(p, y, 0.220, 0.840, 0.260, 0.830), _reach(p, y, 0.260, 0.830, 0.220, 0.800)) - 0.009, _oval(p - 0.140, y - 0.920, 0.070, 0.050)), np.minimum(_reach(p, y, 0.200, 0.920, 0.280, 0.980) - 0.012, np.minimum(_reach(p, y, 0.080, 0.950, 0.140, 1.010), _reach(p, y, 0.140, 1.010, 0.200, 0.950)) - 0.009)))
        t = np.minimum(np.minimum(np.minimum(np.maximum(np.abs(p - 0.760) - 0.240, np.abs(y - 0.240) - 0.030), _reach(p, y, 0.580, 0.220, 0.580, 0.000) - 0.022), np.minimum(_reach(p, y, 0.940, 0.220, 0.940, 0.000) - 0.022, _reach(p, y, 0.800, 0.280, 0.800, 0.500) - 0.014)), np.minimum(_reach(p, y, 0.800, 0.500, 0.700, 0.500), _reach(p, y, 0.700, 0.500, 0.700, 0.440)) - 0.014)
        t = np.minimum(t, np.minimum(np.minimum(_reach(p, y, 0.980, 0.520, 0.980, 0.520) - 0.046, _reach(p, y, 0.980, 0.420, 0.980, 0.320) - 0.050), np.minimum(_reach(p, y, 0.960, 0.420, 0.860, 0.360) - 0.014, np.maximum(np.abs(p - 0.700) - 0.110, np.abs(y - 0.320) - 0.050))))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.4 * _past(_reach(p, y, 0.040, 0.580, 0.040, 0.580), 0.012) + 1.3 * _past(np.minimum(_reach(p, y, 0.090, 0.560, 0.180, 0.540), _reach(p, y, 0.090, 0.550, 0.170, 0.500)), 0.005) + 1.2 * _past(np.minimum(_reach(p, y, -0.500, 0.220, -0.360, 0.260), _reach(p, y, -0.360, 0.260, -0.220, 0.220)), 0.007) + 1.4 * _past(np.minimum(np.minimum(_reach(p, y, 0.040, 0.680, 0.240, 0.680), _reach(p, y, 0.040, 0.720, 0.240, 0.720)), _reach(p, y, 0.050, 0.760, 0.260, 0.760)), 0.006) + 1.4 * _past(_reach(p, y, 0.140, 0.920, 0.140, 0.920), 0.010) + 1.5 * _past(np.abs(_oval(p - 0.620, y - 0.400, 0.028, 0.028)), 0.007) + 1.5 * _past(np.abs(_oval(p - 0.740, y - 0.400, 0.022, 0.022)), 0.007) + 1.5 * _past(np.abs(_oval(p - 0.680, y - 0.460, 0.018, 0.018)), 0.007) + 1.3 * _past(np.minimum(_reach(p, y, 0.960, 0.530, 0.960, 0.530), _reach(p, y, 1.000, 0.530, 1.000, 0.530)), 0.008) + 1.2 * _past(np.minimum(_reach(p, y, 0.300, 0.600, 0.340, 0.680), _reach(p, y, 0.000, 0.740, -0.040, 0.820)), 0.007)
        return d, lamp
    if kind == 362:                                             # a frog on a lily leaf, with a motor on it
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_oval(p + 0.060, y - 0.360, 0.180, 0.130), _oval(p - 0.100, y - 0.520, 0.120, 0.080)), np.minimum(_reach(p, y, 0.060, 0.610, 0.060, 0.610) - 0.044, _reach(p, y, 0.170, 0.600, 0.170, 0.600) - 0.044)), np.minimum(_reach(p, y, -0.160, 0.320, -0.340, 0.360), _reach(p, y, -0.340, 0.360, -0.220, 0.220)) - 0.036)
        q = np.minimum(q, np.minimum(_reach(p, y, 0.060, 0.320, 0.100, 0.200) - 0.024, np.minimum(_reach(p, y, -0.100, 0.420, -0.360, 0.440), _reach(p, y, -0.360, 0.440, -0.460, 0.400)) - 0.024))
        v = np.minimum(np.minimum(np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.140, 0.781 * p + 0.625 * y - 0.494), 0 - 0.113 * p + 0.994 * y - 0.189), np.maximum(np.maximum(0 - 0.800 * p - 0.600 * y - 0.268, 0 - 0.021 * p + 1.000 * y - 0.231), 0.113 * p - 0.994 * y + 0.189)), np.minimum(_oval(p + 0.020, y - 0.180, 0.460, 0.040), np.maximum(np.abs(p + 0.580) - 0.070, np.abs(y - 0.320) - 0.090))), np.maximum(np.abs(p + 0.580) - 0.024, np.abs(y - 0.180) - 0.120))
        v = np.minimum(v, np.minimum(_reach(p, y, -0.520, 0.380, -0.440, 0.400) - 0.012, _reach(p, y, -0.580, 0.030, -0.580, 0.030) - 0.030))
        t = np.minimum(np.minimum(np.minimum(_reach(p, y, 0.720, 0.050, 0.720, 0.200) - 0.020, np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.160, 0.919 * p + 0.394 * y - 0.835), 0 - 0.919 * p + 0.394 * y + 0.488)), np.minimum(np.maximum(np.maximum(0 - 0.981 * p - 0.196 * y + 0.639, 0.814 * p - 0.581 * y - 0.412), 0 - 0.316 * p + 0.949 * y - 0.057), np.maximum(np.maximum(0.981 * p - 0.196 * y - 0.773, 0 - 0.814 * p - 0.581 * y + 0.760), 0.316 * p + 0.949 * y - 0.512))), _reach(p, y, 0.980, 0.000, 0.980, 0.560) - 0.012)
        t = np.minimum(t, np.minimum(np.minimum(np.minimum(_reach(p, y, 1.060, 0.000, 1.060, 0.400) - 0.012, _reach(p, y, 0.980, 0.560, 0.980, 0.720) - 0.030), np.minimum(_reach(p, y, 1.060, 0.400, 1.060, 0.540) - 0.030, _oval(p - 0.380, y - 0.880, 0.050, 0.030))), np.maximum(np.maximum(0 - 0.781 * p - 0.625 * y + 0.846, 0.196 * p + 0.981 * y - 1.020), 0.970 * p - 0.243 * y - 0.155)))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.5 * _past(np.minimum(_reach(p, y, 0.080, 0.620, 0.080, 0.620), _reach(p, y, 0.190, 0.610, 0.190, 0.610)), 0.014) + 1.3 * _past(np.minimum(_reach(p, y, 0.040, 0.500, 0.140, 0.470), _reach(p, y, 0.140, 0.470, 0.210, 0.520)), 0.007) + 1.3 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.720, 0.100, -0.840, 0.200), _reach(p, y, -0.840, 0.200, -0.980, 0.240)), np.minimum(_reach(p, y, -0.720, 0.060, -0.880, 0.120), _reach(p, y, -0.880, 0.120, -1.040, 0.120))), _reach(p, y, -0.720, 0.020, -0.900, 0.040)), 0.008) + 1.3 * _past(np.minimum(_reach(p, y, -0.630, 0.340, -0.530, 0.340), _reach(p, y, -0.630, 0.290, -0.530, 0.290)), 0.008) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -0.120, 0.400, -0.120, 0.400), _reach(p, y, -0.040, 0.360, -0.040, 0.360)), _reach(p, y, -0.140, 0.320, -0.140, 0.320)), 0.010) + 1.2 * _past(np.minimum(_reach(p, y, 0.680, 0.180, 0.700, 0.300), _reach(p, y, 0.760, 0.180, 0.740, 0.300)), 0.006) + 1.3 * _past(np.minimum(np.minimum(_reach(p, y, 0.520, 0.080, 0.600, 0.050), _reach(p, y, 0.600, 0.050, 0.680, 0.080)), np.minimum(np.minimum(_reach(p, y, -0.200, 0.050, -0.100, 0.080), _reach(p, y, -0.100, 0.080, 0.000, 0.050)), _reach(p, y, 0.000, 0.050, 0.100, 0.080))), 0.008) + 1.3 * _past(_reach(p, y, 0.410, 0.890, 0.410, 0.890), 0.008)
        return d, lamp
    if kind == 363:                                             # a whale under an umbrella, who is making all of the rain
        p = np.where(b < 0.5, x, -x)
        q = np.minimum(np.minimum(np.minimum(_oval(p + 0.140, y - 0.260, 0.420, 0.200), np.maximum(np.maximum(0.868 * p + 0.496 * y + 0.258, 0 - 0.509 * p - 0.861 * y - 0.049), 0.316 * p + 0.949 * y - 0.152)), np.minimum(np.maximum(np.maximum(0 - 0.600 * p - 0.800 * y - 0.160, 0 - 0.848 * p - 0.530 * y - 0.502), 0.774 * p + 0.633 * y + 0.366), np.maximum(np.maximum(0 - 0.928 * p - 0.371 * y - 0.594, 0 - 0.759 * p + 0.651 * y - 0.963), 0.949 * p - 0.316 * y + 0.885))), _reach(p, y, -0.040, 0.440, -0.040, 0.600) - 0.024)
        q = np.minimum(q, _reach(p, y, 0.060, 0.120, -0.040, 0.020) - 0.040)
        v = np.minimum(np.minimum(np.minimum(np.maximum(np.maximum(0.000 * p - 1.000 * y + 0.740, 0.447 * p + 0.894 * y - 0.859), 0 - 0.447 * p + 0.894 * y - 0.894), _oval(p + 0.040, y - 0.780, 0.420, 0.130)), np.minimum(_reach(p, y, -0.040, 0.900, -0.040, 1.020) - 0.012, _reach(p, y, 0.200, 0.740, 0.240, 0.340) - 0.014)), _reach(p, y, 0.240, 0.340, 0.180, 0.180) - 0.014)
        t = np.minimum(np.minimum(np.minimum(_reach(p, y, 0.740, 0.360, 0.740, 0.360) - 0.050, _reach(p, y, 0.740, 0.260, 0.740, 0.140) - 0.054), np.minimum(_reach(p, y, 0.720, 0.120, 0.700, 0.000) - 0.020, _reach(p, y, 0.770, 0.120, 0.790, 0.000) - 0.020)), _reach(p, y, 0.770, 0.260, 0.880, 0.320) - 0.014)
        t = np.minimum(t, np.minimum(np.minimum(np.maximum(np.abs(p - 0.920) - 0.050, np.abs(y - 0.300) - 0.040), np.maximum(np.abs(p - 0.740) - 0.080, np.abs(y - 0.420) - 0.014)), _reach(p, y, -1.040, 0.000, -1.040, 0.300) - 0.012))
        d = np.minimum(np.minimum(q, v), t)
        lamp = 1.5 * _past(_reach(p, y, 0.160, 0.300, 0.160, 0.300), 0.014) + 1.3 * _past(np.minimum(_reach(p, y, 0.260, 0.200, 0.140, 0.160), _reach(p, y, 0.140, 0.160, 0.020, 0.180)), 0.008) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -0.400, 0.140, -0.100, 0.100), _reach(p, y, -0.100, 0.100, 0.160, 0.120)), np.minimum(_reach(p, y, -0.340, 0.200, -0.100, 0.160), _reach(p, y, -0.100, 0.160, 0.000, 0.170))), 0.007) + 1.5 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.040, 0.600, -0.120, 0.670), _reach(p, y, -0.120, 0.670, -0.200, 0.620)), _reach(p, y, -0.200, 0.620, -0.240, 0.520)), np.minimum(np.minimum(_reach(p, y, -0.040, 0.600, 0.040, 0.670), _reach(p, y, 0.040, 0.670, 0.100, 0.620)), _reach(p, y, 0.100, 0.620, 0.130, 0.520))), 0.010) + 1.5 * _past(np.minimum(np.minimum(np.minimum(_reach(p, y, -0.280, 0.600, -0.280, 0.600), _reach(p, y, -0.300, 0.520, -0.300, 0.520)), np.minimum(_reach(p, y, -0.170, 0.560, -0.170, 0.560), _reach(p, y, 0.150, 0.600, 0.150, 0.600))), np.minimum(_reach(p, y, 0.080, 0.540, 0.080, 0.540), _reach(p, y, -0.100, 0.520, -0.100, 0.520))), 0.012) + 1.2 * _past(np.minimum(np.minimum(_reach(p, y, -0.040, 0.900, -0.200, 0.680), _reach(p, y, -0.040, 0.900, 0.120, 0.680)), np.minimum(_reach(p, y, -0.040, 0.900, -0.360, 0.720), _reach(p, y, -0.040, 0.900, 0.280, 0.720))), 0.006) + 1.3 * _past(np.minimum(_reach(p, y, 0.720, 0.370, 0.720, 0.370), _reach(p, y, 0.760, 0.370, 0.760, 0.370)), 0.008) + 1.3 * _past(_reach(p, y, 0.880, 0.300, 0.960, 0.300), 0.007)
        return d, lamp
    # a balloon, some way up
    y = y - 0.95 * b
    q = y - 0.30
    r = np.sqrt(x * x + q * q)
    wide = np.where(q > 0, 0.150, 0.150 * np.sqrt(np.maximum(1 - (q / 0.21) ** 2, 0)) * 0.6 + 0.4 * np.maximum(0.150 + q * 0.62, 0))
    d = np.where(q > 0, r - 0.150, np.maximum(np.abs(x) - wide, -q - 0.19))
    seam = np.abs(np.sin(x / np.maximum(wide, 0.02) * np.where(q > 0, 0.150 / np.sqrt(np.maximum(0.0225 - q * q, 1e-4)), 1.0) * 5.0))
    basket = np.maximum(np.abs(x) - 0.024, np.abs(y - 0.055) - 0.020)
    lines = np.maximum(np.abs(np.abs(x) - 0.022) - 0.002, np.abs(y - 0.095) - 0.024)
    return np.minimum(d, np.minimum(basket, lines)), np.where(d < 0, (0.10 + 0.55 * np.exp(-np.maximum(q + 0.20, 0) / 0.11)) * (0.45 + 0.55 * np.minimum(seam * 1.5, 1)), 0) + np.exp(-np.sqrt(x * x + (y - 0.105) ** 2) / 0.012)


def _stand(m, d):
    """(its light, how much of the sky behind still shows)."""
    light, show = np.zeros_like(d), np.ones(len(d))
    if m["_StandStrength"] < 0.001:
        return light, show
    flat = np.maximum(np.sqrt(d[:, 0] ** 2 + d[:, 2] ** 2), 1e-3)
    up = d[:, 1] / flat - m["_StandHeight"]
    way = m["_StandDirection"]
    toward = (d[:, 0] * way[0] + d[:, 2] * way[2]) / flat / max((way[0] ** 2 + way[2] ** 2) ** 0.5, 1e-4)
    behind = 0.30 + 0.70 * np.maximum(toward * 0.5 + 0.5, 0) ** 3       # the light it all stands against
    glow = m["_StandGlow"] * behind * np.exp(-np.maximum(up, 0) / 0.20 - np.maximum(-up, 0) / 0.03) * 0.62
    cool = glow * 0.55
    warm = glow * m["_StandWarm"] * np.exp(-np.maximum(up, 0) / 0.08)
    lamps = np.zeros(len(d))
    kind = int(np.floor(m["_StandKind"] + 0.5))
    turn = np.arctan2(d[:, 0], d[:, 2] + 1e-6) / 6.2831853 + 0.5
    for k in range(2):                                          # far ones, then near ones in front of them
        if k == 0 and m["_StandFar"] < 0.01:
            continue
        near = 1.0 if k == 1 else 0.0
        many = np.floor(m["_StandCount"] * (1.0 if k == 1 else 1.9) + 0.5)
        size = m["_StandTall"] * (1.0 if k == 1 else 0.42)
        u = turn * many + 0.37 * near
        spot = np.floor(u)
        at = spot - many * np.floor(spot / many)
        roll = lambda n: hash31(np.stack([at, np.full_like(at, k * 7.0 + m["_StandSeed"]), np.full_like(at, n)], -1))
        r1, r2, r3 = roll(1.0), roll(2.0), roll(3.0)
        loose = 1 - m["_StandEven"]
        tall = size * (1 - 0.5 * loose * r1)
        wide = 6.2831853 / many
        x = (u - spot - 0.5 - 0.35 * loose * (r2 - 0.5)) * wide / tall
        away, lamp = _standing(kind, x, up / tall, r2, r3)
        here = ((r3 < 0.93 - 0.35 * loose * (1 - m["_StandFull"])) | (m["_StandEven"] > 0.99)) * 1.0
        away = away * tall + (1 - here) * 9
        lamp = lamp * here
        if kind == 3:                                           # the wires from each to the next
            t = np.abs(u - spot - 0.5)
            for h, w in ((0.62, 0.20), (0.76, 0.25), (0.90, 0.17)):
                e = w * tall / wide
                s = np.clip((t - e) / (0.5 - e), 0, 1)
                away = np.minimum(away, np.abs(up / tall - h + 0.20 * s * (2 - s)) * tall * (0.9) - 0.0002 + 9 * (t < e))
        body = step(0.0016, -0.0010, away) * (up > 0)
        rim = np.exp(-np.abs(away) / 0.0035) * (up > 0)
        edge = rim * (0.05 + 0.40 * behind * m["_StandGlow"]) * (0.55 + 0.45 * near)
        haze = (1 - near) * 0.35
        cool = cool * (1 - body * (1 - haze)) + edge
        warm = warm * (1 - body * (1 - haze)) + edge * m["_StandWarm"] * 0.6
        lamps = lamps * (1 - body) + lamp * (0.45 + 0.55 * near) * (0.55 + 0.45 * r1) * (up > 0)
        show = show * (1 - body * (1 - haze))
    ground = (up < 0) * m["_StandGround"]
    if m["_StandGround"] > 0.001:
        px, pz = d[:, 0] / flat / np.maximum(-up, 1e-3), d[:, 2] / flat / np.maximum(-up, 1e-3)
        fade = np.exp(-np.maximum(-up, 0) * 2.2)
        rough = noise(np.stack([px * 1.6, pz * 1.6, np.zeros(len(d)) + m["_StandSeed"]], -1)) - 0.5
        rough = rough * np.exp(-0.035 / np.maximum(-up, 1e-3))
        lit = (0.022 + 0.17 * behind * m["_StandGlow"] * fade * fade) * (1 + 1.3 * rough)
        cool = cool * (1 - ground) + ground * lit
        warm = warm * (1 - ground) + ground * lit * m["_StandWarm"] * 0.8 * fade
        show = show * (1 - ground)
    pale = float(kind in (28, 37))                              # ice and steam are lit half by the sky, everything else by its own lamps
    cool = cool + m["_StandLamps"] * lamps * pale
    warm = warm + m["_StandLamps"] * lamps * (1 - 0.5 * pale)
    st = m["_StandStrength"]
    return st * (cool[:, None] * m["_CellOverlayColor"] + warm[:, None] * m["_CoreColor"]), 1 + (show - 1) * min(st, 1.0)


def _pen(x, y, seed):
    """How far a point is from a line of joined writing a unit high that runs along x."""
    x = x + 3.4 * hash31(np.stack([np.floor(seed), np.zeros_like(x), np.zeros_like(x) + 3], -1))      # no two rows break in the same place
    word = np.floor(x / 3.4)
    long = 1.2 + 1.8 * hash31(np.stack([word, np.floor(seed), np.zeros_like(x) + 1], -1))
    f = x - word * 3.4
    k = np.floor(x * 1.6)
    h = hash31(np.stack([k, np.floor(seed), np.zeros_like(x) + 2], -1))
    t = (x * 1.6 - k) * 6.2831853
    high = 0.15 + 0.38 * step(0.62, 0.80, h)                    # some letters stand up, some hang down
    drop = 0.36 * step(0.26, 0.12, h)
    wave = -0.10 + high * (0.5 - 0.5 * np.cos(t)) - drop * (0.5 - 0.5 * np.cos(t))
    slope = np.abs(high - drop) * 0.5 * np.abs(np.sin(t)) * 10.05
    d = np.abs(y - wave) / np.sqrt(1 + slope * slope)
    return np.where(f < long, d, 9.0)


def _figure(pick, x, y, a, b):
    """How far a point is from one of the figures people draw on a board. The figure fills about one."""
    r = np.sqrt(x * x + y * y)
    axes = np.minimum(_reach(x, y, -0.40, -0.34, 0.42, -0.34), _reach(x, y, -0.34, -0.40, -0.34, 0.42))
    curve = np.abs(y + 0.30 - 0.62 * np.exp(-((x - 0.02) * 4.2) ** 2)) / np.sqrt(1 + (0.62 * 35.3 * (x - 0.02) * np.exp(-((x - 0.02) * 4.2) ** 2)) ** 2)
    curve = np.where(np.abs(x) < 0.36, curve, 9.0)
    ring = np.minimum(np.abs(r - 0.36), np.minimum(_reach(x, y, 0, 0, 0.36 * np.cos(a * 6), 0.36 * np.sin(a * 6)), _reach(x, y, -0.42, 0, 0.42, 0)))
    tip = -0.2 + 0.5 * a
    three = np.minimum(np.minimum(_reach(x, y, -0.40, -0.30, 0.40, -0.30), _reach(x, y, 0.40, -0.30, tip, 0.36)), _reach(x, y, tip, 0.36, -0.40, -0.30))
    three = np.minimum(three, _reach(x, y, tip, 0.36, tip, -0.30))
    box = np.minimum(np.abs(np.maximum(np.abs(x + 0.06), np.abs(y + 0.06)) - 0.27), np.where((x > -0.33) & (y > -0.33), np.abs(np.maximum(np.abs(x - 0.09), np.abs(y - 0.09)) - 0.27), 9))
    box = np.minimum(box, np.minimum(_reach(x, y, 0.21, 0.21, 0.36, 0.36), np.minimum(_reach(x, y, -0.33, 0.21, -0.18, 0.36), _reach(x, y, 0.21, -0.33, 0.36, -0.18))))
    orbit = np.minimum(np.abs(np.sqrt(x * x + 7 * y * y) - 0.38) * 0.6, np.abs(np.sqrt((x * 0.5 + y * 0.866) ** 2 + 7 * (y * 0.5 - x * 0.866) ** 2) - 0.38) * 0.6)
    orbit = np.minimum(np.minimum(orbit, np.abs(np.sqrt((x * 0.5 - y * 0.866) ** 2 + 7 * (y * 0.5 + x * 0.866) ** 2) - 0.38) * 0.6), np.maximum(r - 0.05, 0))
    return np.where(pick < 1, np.minimum(axes, curve), np.where(pick < 2, ring, np.where(pick < 3, three, np.where(pick < 4, box, orbit))))


def _page(m, d):
    """(its light, how much of the sky behind still shows)."""
    light, show = np.zeros_like(d), np.ones(len(d))
    if m["_PageStrength"] < 0.001:
        return light, show
    flat = np.maximum(np.sqrt(d[:, 0] ** 2 + d[:, 2] ** 2), 1e-3)
    up = d[:, 1] / flat - m["_PageHeight"]
    many = np.floor(m["_PageCount"] + 0.5)
    u = (np.arctan2(d[:, 0], d[:, 2] + 1e-6) / 6.2831853 + 0.5) * many
    v = up * many / 6.2831853
    edge = 1 - step(m["_PageTall"] - 0.02, m["_PageTall"], np.abs(up))
    far = 1 / (1 + up * up)                                     # it shrinks so, above and below
    pen = 0.0022 * many / 6.2831853 / np.maximum(far, 0.15)     # the width of a line, in cells
    cu, cv = np.floor(u), np.floor(v)
    x, y = u - cu - 0.5, v - cv - 0.5
    cu = cu - many * np.floor(cu / many)
    roll = lambda n, i=cu, j=cv: hash31(np.stack([i, j + m["_PageSeed"], np.full_like(i, n)], -1))
    r1, r2, r3 = roll(1.0), roll(2.0), roll(3.0)
    kind = int(np.floor(m["_PageKind"] + 0.5))
    cool, warm, dark = np.zeros(len(d)), np.zeros(len(d)), np.ones(len(d))
    line = lambda e, w=1.0: np.exp(-np.maximum(e, 0) / (pen * w))
    if kind == 0 or kind == 1:                                  # a blackboard, or a drawing office's blue sheet
        fig = _figure(np.floor(r2 * 5), x * 1.12, y * 1.12, r3, r1) / 1.12
        row = np.floor(v * 4)
        words = _pen(u * 6.0, (v * 4 - row - 0.5) * 1.3, row + 40 * np.floor(u / 3) + m["_PageSeed"]) / 5.2
        words = np.where(np.abs(x) < 0.47, words, 9.0)
        d1 = np.where(r1 < 0.45, fig, words)
        if kind == 0:
            dust = noise(np.stack([u * 1.3, v * 2.6, np.zeros(len(d)) + 5], -1)) * 0.6 + noise(np.stack([u * 5.0, v * 9.0, np.zeros(len(d)) + 8], -1)) * 0.4
            grain = 0.45 + 0.9 * noise(np.stack([u * 60, v * 60, np.zeros(len(d)) + 2], -1))
            cool = 0.035 + 0.10 * np.maximum(dust - 0.35, 0) + 0.40 * line(d1, 1.1) * grain
            warm = (0.10 + 0.22 * (r3 > 0.75)) * line(d1, 1.1) * grain
        else:
            g1 = np.minimum(np.abs(x * 8 - np.floor(x * 8 + 0.5)), np.abs(y * 8 - np.floor(y * 8 + 0.5))) / 8
            g2 = 0.5 - np.maximum(np.abs(x), np.abs(y))
            d1 = np.where(r1 < 0.75, fig, 9.0)
            cross = np.minimum(np.where(np.abs(x) < 0.47, np.abs(y), 9), np.where(np.abs(y) < 0.47, np.abs(x), 9))
            cross = np.where(np.sin((x + y) * 90) > -0.3, cross, 9.0)
            cool = 0.10 + 0.05 * line(g1, 0.6) + 0.10 * line(g2, 0.7) + 0.42 * line(d1, 1.1) + 0.10 * line(cross, 0.7) * (r1 < 0.75)
            warm = 0.20 * line(d1, 1.1) + 0.03 * line(g2, 0.7)
    elif kind == 2:                                             # a circuit board
        run = np.where(r1 < 0.36, np.minimum(_reach(x, y, -0.5, 0, 0, 0.5), _reach(x, y, 0.5, 0, 0, -0.5)),
              np.where(r1 < 0.72, np.minimum(_reach(x, y, -0.5, 0, 0, -0.5), _reach(x, y, 0.5, 0, 0, 0.5)), np.minimum(np.abs(x), np.abs(y))))
        pad = np.where(r2 > 0.80, np.abs(np.sqrt(x * x + y * y) - 0.20), 9.0)
        run = np.where((r2 > 0.80) & (np.sqrt(x * x + y * y) < 0.20), 9.0, run)
        big = 6.0
        U, V = np.floor(u / big), np.floor(v / big)
        X, Y = u - (U + 0.5) * big, v - (V + 0.5) * big
        U = U - np.floor(many / big) * np.floor(U / np.floor(many / big))
        c1, c2 = roll(5.0, U, V), roll(6.0, U, V)
        w, h = 0.9 + 1.2 * c2, 0.9 + 1.2 * roll(7.0, U, V)
        body = np.maximum(np.abs(X) - w, np.abs(Y) - h) + (c1 < 0.55) * 9
        pins = np.maximum(np.abs(X) - w - 0.45, np.abs(Y) - h)
        pins = np.maximum(pins, np.abs(Y * 2 - np.floor(Y * 2) - 0.5) / 2 - 0.10) + (c1 < 0.55) * 9
        clear = step(0.4, 0.6, body)
        trace = (line(np.maximum(run - 0.05, 0), 1.0) * 0.26 + line(np.maximum(pad - 0.06, 0), 1.0) * 0.35) * clear
        cool = 0.035 + trace + 0.20 * line(np.maximum(pins, 0), 1.0) * step(-0.01, 0.01, body) + 0.30 * line(np.abs(body), 1.0) + 0.02 * (body < 0)
        dot = np.sqrt((X + w - 0.25) ** 2 + (Y - h + 0.25) ** 2) + (c1 < 0.55) * 9
        warm = 0.9 * line(dot - 0.06, 2.0) * (c2 > 0.4) + 0.12 * line(np.maximum(pad - 0.06, 0), 1.0) * clear
    elif kind == 3:                                             # a chart of the stars
        near, star = np.full(len(d), 9.0), np.full(len(d), 9.0)
        U, V = np.floor(u), np.floor(v)
        def at(i, j):
            I, J = U + i, V + j
            I2 = I - many * np.floor(I / many)
            return I + 0.5 + 0.7 * (roll(1.0, I2, J) - 0.5), J + 0.5 + 0.7 * (roll(2.0, I2, J) - 0.5), roll(3.0, I2, J)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                ax, ay, ah = at(i, j)
                bx, by, _ = at(i + 1, j)
                cx, cy, _ = at(i, j + 1)
                near = np.minimum(near, np.where(ah < 0.62, _reach(u, v, ax, ay, bx, by), 9))
                near = np.minimum(near, np.where((ah > 0.42) & (ah < 0.80), _reach(u, v, ax, ay, cx, cy), 9))
                star = np.minimum(star, np.sqrt((u - ax) ** 2 + (v - ay) ** 2) - 0.03 - 0.05 * ah)
        net = np.minimum(np.abs(u / 3 - np.floor(u / 3 + 0.5)) * 3, np.abs(v / 3 - np.floor(v / 3 + 0.5)) * 3)
        cool = 0.02 + 0.10 * line(net, 0.7) + 0.45 * line(near, 0.9) * step(0.10, 0.16, star) + 0.25 * line(star, 2.5)
        warm = 0.75 * line(star, 1.0) + 0.10 * line(near, 0.9) * step(0.10, 0.16, star)
        dark = np.zeros(len(d)) + 0.75
    elif kind == 4:                                             # tiles
        g = 0.5 - np.maximum(np.abs(x), np.abs(y))
        q = np.sqrt((np.abs(x) - 0.5) ** 2 + (np.abs(y) - 0.5) ** 2)
        lit = d[:, 0] * -0.5 + d[:, 2] * 0.85
        shine = np.maximum(lit * 0.5 + 0.5, 0) ** 3
        tone = 0.04 + 0.07 * r1
        flower = np.minimum(np.abs(q - 0.36), np.abs(np.abs(x) + np.abs(y) - 0.16)) * 1.0
        bevel = np.exp(-g / 0.05) * np.where((x + y) > 0, 1.0, 0.25)
        cool = (tone * (0.5 + 1.2 * shine) + 0.16 * bevel * (0.35 + shine)) * step(0.012, 0.030, g) + 0.22 * line(flower, 1.6) * (r2 > 0.72) * (0.5 + shine)
        warm = (0.06 * r1 * shine + 0.05 * bevel * shine) * step(0.012, 0.030, g) + 0.10 * line(flower, 1.6) * (r2 > 0.72)
    elif kind == 5:                                             # patchwork
        g = 0.5 - np.maximum(np.abs(x), np.abs(y))
        s = np.where(r2 > 0.5, x + y, x - y)
        half = (s > 0) * 1.0
        four = (((x > 0) ^ (y > 0))) * 1.0
        side = np.where(r3 < 0.6, half, np.where(r3 < 0.85, four, 1.0 * (np.abs(x) + np.abs(y) < 0.36)))
        tone = 0.05 + 0.20 * np.abs(side - r1) ** 1.5
        spots = np.sin((x + y * 0.5) * 60) * np.sin((y - x * 0.5) * 60)
        tone = tone * (1 + 0.35 * spots * (roll(4.0) > 0.5)) * (0.75 + 0.5 * step(0, 0.10, g))
        stitch = np.abs(g - 0.05)
        along = np.where(np.abs(x) > np.abs(y), y, x) * 14
        cool = tone + 0.32 * line(stitch, 0.9) * (np.abs(along - np.floor(along) - 0.5) < 0.30)
        warm = 0.30 * tone * (roll(7.0) > 0.70) + 0.08 * line(stitch, 0.9)
    elif kind == 6:                                             # a letter
        row = np.floor(v * 2)
        y2 = v * 2 - row - 0.5
        words = _pen(u * 3.0, y2 * 1.25, row * 3 + np.floor(u / 12) * 7 + m["_PageSeed"]) / 2.6
        gap = u / 12 - np.floor(u / 12)
        words = np.where((gap > 0.08) & (gap < 0.90), words, 9.0)
        margin = np.minimum(np.abs(gap - 0.055), 9) * 12
        cool = 0.05 + 0.03 * noise(np.stack([u * 2, v * 2, np.zeros(len(d)) + 4], -1)) + 0.05 * line(np.abs(y2 + 0.18) / 2, 0.6) + 0.46 * line(words, 1.2) + 0.10 * line(np.minimum(gap, 1 - gap) * 12 - 0.02, 1.0)
        warm = 0.16 * line(margin, 0.8) + 0.13 * line(words, 1.2)
    else:                                                       # a control room
        g = 0.5 - np.maximum(np.abs(x), np.abs(y))
        r = np.sqrt(x * x + y * y)
        t = (roll(4.0) - 0.5) * 4.0
        dial = np.minimum(np.abs(r - 0.34), _reach(x, y, 0, 0, 0.30 * np.sin(t), 0.30 * np.cos(t)))
        a = np.arctan2(x, y + 1e-6) / 6.2831853 * 20
        tick = np.where((r > 0.27) & (r < 0.34) & (np.abs(a) < 7), np.abs(a - np.floor(a + 0.5)) / 20 * 6.2831853 * 0.3, 9.0)
        i, j = np.floor(x * 5), np.floor(y * 5)
        lx, ly = x * 5 - i - 0.5, y * 5 - j - 0.5
        on = hash31(np.stack([cu * 5 + i, cv * 5 + j, np.zeros_like(x) + 9 + m["_PageSeed"]], -1))
        lamp = np.where((np.abs(x) < 0.4) & (np.abs(y) < 0.4), np.sqrt(lx * lx + ly * ly) / 5, 9.0)
        frame = np.abs(np.maximum(np.abs(x) - 0.40, np.abs(y) - 0.30))
        wave = np.abs(y - 0.16 * np.sin(x * (14 + 30 * r2)) * np.exp(-(x * 2.6) ** 2 * r3 * 2)) * 0.45
        wave = np.where((np.abs(x) < 0.38) & (np.abs(y) < 0.28), wave, 9.0)
        lever = np.where(np.abs(x) < 0.4, np.abs(x * 5 - np.floor(x * 5) - 0.5) / 5, 9.0)
        lever = np.where(np.abs(y) < 0.25, lever, 9.0)
        knob = np.maximum(np.abs(lx) / 5 - 0.055, np.abs(y - 0.4 * (hash31(np.stack([cu * 5 + i, cv, np.zeros_like(x) + 3], -1)) - 0.5)) - 0.03)
        thin = np.where(r1 < 0.3, 0.32 * line(dial, 1.0) + 0.2 * line(tick, 0.8), np.where(r1 < 0.6, 0.12 * line(np.abs(lamp - 0.055), 0.8),
               np.where(r1 < 0.8, 0.22 * line(frame, 1.0) + 0.42 * line(wave, 1.4), 0.12 * line(lever, 0.8) + 0.30 * line(np.where(np.abs(x) < 0.4, knob, 9.0), 1.0))))
        cool = 0.04 + 0.03 * r2 + 0.10 * line(np.abs(g - 0.02), 0.8) + thin
        warm = 0.22 * thin + np.where((r1 >= 0.3) & (r1 < 0.6) & (on > 0.80 - 0.35 * r2), (0.35 + 0.6 * r3) * line(lamp - 0.040, 1.4), 0.0)
    bright = 0.35 + 0.65 * far
    show = 1 - edge * dark
    st = m["_PageStrength"]
    cool = cool * edge * bright + 0.25 * np.exp(-np.abs(np.abs(up) - m["_PageTall"]) / 0.012)
    warm = warm * edge * bright * m["_PageWarm"]
    return st * (cool[:, None] * m["_CellOverlayColor"] + warm[:, None] * m["_CoreColor"]), 1 + (show - 1) * min(st, 1.0)


def _over(m, d, soft):
    """The soft part of the sky at the directions `d`, with all that is drawn finely laid in it."""
    back, dust, front = soft
    light, show = _sisters(m, d)
    sky = ((back + _stars(m, d)) * dust + front + _net(m, d) + _currents(m, d)) * show[:, None] + light + _halos(m, d)
    for before in (_globe, _ridges, _clouds, _sea, _town, _trunks, _rock, _panes, _pipe, _stand, _page, _arches, _shelf, _wheels, _grass, _canvas, _drapes):
        light, show = before(m, d)
        sky = sky * show[:, None] + light
    return sky


def whole(m, d):
    """The sky at N directions with nothing worked out coarsely: what the shader gives there."""
    back, dust, front = _soft(m, d)
    return _over(m, d, (back, dust[:, None], front))


def _heat(m, t):
    c = np.broadcast_to(m["_StarColorHot"], (len(t), 3))
    for key, at in (("White", t * 2.5), ("Warm", (t - 0.5) * 3.5), ("Cool", (t - 0.82) * 5.5)):
        k = np.clip(at, 0, 1)[:, None]
        c = c * (1 - k) + m["_StarColor" + key] * k
    return c


def _stars(m, d):
    out = np.zeros_like(d)
    galaxy = unit(m["_GalacticNormal"])
    base, boost, scale = m["_StarBaseProb"], m["_StarGalacticBoost"], m["_StarDensity"]
    p = d * scale
    home = np.floor(p)
    f = p - home - 0.5
    for n in np.ndindex(3, 3, 3):
        n = np.array(n) - 1.0
        at = home + n
        h = hash31(at)
        some = np.flatnonzero(h <= base + max(boost, 0))
        if not len(some):
            continue
        near = np.abs(unit((at[some] + 0.5) / scale) @ galaxy)
        some = some[h[some] <= base + boost * (1 - near) ** m["_StarConcentration"]]
        if not len(some):
            continue
        at, h = at[some], h[some]
        s = n + hash33(at) - 0.5 - f[some]
        r2 = np.sum(s * s, -1)
        r = np.sqrt(r2)
        kind, size, heat = hash31(at + 73.7), hash31(at + 191.3), hash31(at + 127.1)
        axis = unit(hash33(at + 53.0) - 0.5)
        along = np.sum(s * axis, -1)
        off = s - along[:, None] * axis
        perp2 = np.sum(off * off, -1)
        e = np.exp
        # a star with its spikes
        a = unit(np.cross(axis, [0.17, 1.0, 0.31]))
        b = unit(np.cross(axis, a))
        star = e(-r2 * (600 + size * 800)) + 0.35 * e(-r * 12) * (e(-np.sum(np.cross(s, a) ** 2, -1) * 3000) + e(-np.sum(np.cross(s, b) ** 2, -1) * 3000))
        # a galaxy edge on, one face on, one torn, one too far to make out
        long, wide = 3 + size * 5, 10 + size * 8
        edge = e(-(along ** 2 * wide / long + perp2 * wide * long)) + 0.5 * e(-r2 * wide * 2)
        wide = 6 + size * 6
        side = unit(off + 0.001)
        arm = np.arctan2(np.sum(s * unit(np.cross(axis, side)), -1), np.sum(s * side, -1))
        face = e(-r2 * wide) * (np.sin(arm * 2 + r * wide * 0.8) * 0.3 + 0.7) * 0.4 + 0.7 * e(-r2 * wide * 8)
        lean, wide = (hash33(at + 97.3) - 0.5) * 0.15, 8 + size * 12
        torn = e(-np.sum((s + lean) ** 2, -1) * wide) + 0.4 * e(-np.sum((s - lean * 2) ** 2, -1) * wide * 3)
        long, wide = 1.5 + size * 3, 12 + size * 16
        faint = e(-(along ** 2 * wide / long + perp2 * wide * long)) + 0.3 * e(-r2 * wide * 3)
        which = [kind < 0.15, kind < 0.40, kind < 0.60, kind < 0.78]
        shape = np.select(which, [star * (np.sin(h * 80) * 0.25 + 0.75), edge, face, torn], faint)
        heat = np.select(which, [heat, heat * 0.6 + 0.2, heat * 0.5 + 0.25, heat * 0.7 + 0.15], heat * 0.4 + 0.3)
        out[some] += (shape * (0.15 + h * h * 3) * m["_StarBrightness"])[:, None] * _heat(m, heat)
    return out


def _net(m, d):
    if m["_CellOverlayStrength"] < 0.001:
        return 0.0
    p = d * m["_CellOverlayScale"]
    home = np.floor(p)
    f = p - home
    one, two = np.full(len(d), 10.0), np.full(len(d), 10.0)
    for n in np.ndindex(3, 3, 3):
        n = np.array(n) - 1.0
        r = np.sum((n + hash33(home + n) - f) ** 2, -1)
        two = np.where(r < one, one, np.minimum(two, r))
        one = np.minimum(one, r)
    one, two = np.sqrt(one), np.sqrt(two)
    line = 1 - step(0.0, 1 / m["_CellEdgeSharpness"], two - one) + step(0.0, 0.5, one) * 0.15
    return line[:, None] * m["_CellOverlayColor"] * m["_CellOverlayStrength"]


INSIDE = 1120     # a camera further out than this would stand outside the cell's wall, and see only the wall


def stand(shot):
    """A SHOTS entry as a plain camera {pos, target, up, fov}, inside the wall: `look` and `fly.py` both stand here."""
    fov = shot.get("fov", 48)
    if "pos" in shot:
        a, b = list(shot["pos"]), list(shot.get("target", [0, 0, 0]))
    else:
        az, el = np.radians(shot["azimuth"]), np.radians(shot["elevation"])
        far = shot.get("radius", 1000) / np.sin(np.radians(fov) / 2) * shot.get("distance", 1.0)
        a, b = [float(far * x) for x in (np.cos(el) * np.sin(az), np.sin(el), np.cos(el) * np.cos(az))], [0, 0, 0]
    away = float(np.linalg.norm(a))
    if away > INSIDE:
        fov = float(np.degrees(2 * np.arctan(np.tan(np.radians(fov) / 2) * away / INSIDE)))
        a = [x * INSIDE / away for x in a]
    return {"pos": a, "target": b, "up": shot.get("up", [0, 1, 0]), "fov": fov}


def rays(camera, w, h):
    """Renderer.cs Camera.Ray for every pixel centre."""
    at = np.asarray(camera["pos"], float)
    ahead = unit(np.asarray(camera["target"], float) - at)
    right = np.cross(camera.get("up", [0, 1, 0]), ahead)
    right = unit(right if np.linalg.norm(right) > 1e-6 else np.cross([1.0, 0, 0], ahead))
    up = np.cross(ahead, right)
    tan = np.tan(np.radians(camera.get("fov", 40)) / 2)
    x = (2 * (np.arange(w) + 0.5) / w - 1) * tan * w / h
    y = (1 - 2 * (np.arange(h) + 0.5) / h) * tan
    return unit(ahead + x[None, :, None] * right + y[:, None, None] * up)


def backdrop(name, camera, size):
    from PIL import Image
    w, h = size
    m = numbers(name)
    small = _soft(m, rays(camera, w // 4, h // 4))

    def grow(a):
        a = a if a.ndim == 3 else a[..., None]
        return np.stack([np.asarray(Image.fromarray(a[..., k].astype("<f4")).resize((w, h), Image.BICUBIC)) for k in range(a.shape[2])], -1)
    soft = [grow(a).reshape(w * h, -1) for a in small]
    return np.maximum(_over(m, rays(camera, w, h).reshape(-1, 3), soft), 0).reshape(h, w, 3)
