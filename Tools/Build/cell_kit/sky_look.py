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
VECTORS = {"_GalacticNormal", "_CoreDirection", "_AndromedaDirection"}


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
    return c, dust, front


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
    back, dust, front = map(grow, small)
    d = rays(camera, w, h).reshape(-1, 3)
    shape = (h, w, 3)
    net = _net(m, d)
    return np.maximum((back + _stars(m, d).reshape(shape)) * dust + front + (net if np.isscalar(net) else net.reshape(shape)), 0)
