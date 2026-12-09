#!/usr/bin/env python3
"""clip_orca_grizzly.py - world-look round R3 side by side (today | the redraw), rendered offline, as an MP4.

    python3 Tools/Build/look_kit/clip_orca_grizzly.py --out /tmp/orca_grizzly_side_by_side.mp4

Two scenes, each at real speed and then at quarter speed, the two panels in lockstep:

  1. The Grizzly bomb (the Orca's bomb seat throws the same prefab) flying at 90 u/s, then frozen (armed). Today: the
     sea-mine core and its twelve spikes, an additive glow quad that breathes, an additive ring quad that pings out and
     collapses when armed, a flat comet ribbon. The redraw keeps the core, the spikes and every beat; the halo and ring
     become twenty prism-cut casing plates (specs/grizzly_bomb_shell.json) and the ribbon a braided faceted comet
     (FacetedWake.cs, ported line for line below).
  2. The Orca's flown missile and its burst. Both panels keep the round-8 missile (body, motor flame, faceted plume);
     today the body vanishes in one frame at the burst, the redraw breaks it into six of its seat's element plates
     thrown on along its course (specs/orca_missile_burst.json, the bomb seat: Charge pentagons). The warhead's own
     blast sphere is the same in both and is left out so the burst can be seen.

NOT the game's renderer: sheet.py's facing two-tone rasteriser plus an additive pass for today's glow sprites. The
missile body is a stand-in (a faceted cylinder and nose), not the skyburst FBX. Judge the beat, the scale and the
motion here; judge the look in the editor.
"""
import argparse
import math
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import effect as E  # noqa: E402
import sheet as S  # noqa: E402

FPS = 15
W, H = 560, 420

DANGER_B, DANGER_D = np.array([1.0, 0.072, 0.105]), np.array([0.12, 0.009, 0.013])   # OrcaCrewConfig bombColor; x0.12 body
SPARK = np.array([1.0, 0.92, 0.7])
TRAIL_B, TRAIL_D = np.array([0.30, 0.85, 0.95]), np.array([0.05, 0.16, 0.22])         # the pilot's trail pair (illustrative)
BODY_B, BODY_D = np.array([0.80, 0.82, 0.88]), np.array([0.18, 0.19, 0.24])

# GrizzlyBombVisual (today's prefab values) and the Orca's bomb
BOMB_D = 3.75                     # OrcaCrewConfig bombScale: the bomb's diameter
BOMB_SPEED = 90.0
OLD = dict(pulseHz=4, haloScale=3, pulseAmplitude=0.22, ringPingHz=1.6, ringMinScale=1.4, ringMaxScale=7,
           armedRingHz=3.5, armedRingMaxScale=6, armedHaloScale=5, armedPulseHz=14, armFlash=1.2, trailSeconds=0.4,
           trailWidthFactor=1.4)
SPIKES = dict(flight=0.8, armed=1.05, deploy=0.22, spin=240, armedSpin=45)


def smoothstep(a, b, x):
    return E.smoothstep(a, b, x)


# --------------------------------------------------------------------------------------------------------------------
# Geometry helpers
# --------------------------------------------------------------------------------------------------------------------

def icosphere(radius, centre):
    phi = (1 + 5 ** 0.5) / 2
    v = np.array([(-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0), (0, -1, phi), (0, 1, phi), (0, -1, -phi),
                  (0, 1, -phi), (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1)], float)
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
         (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7),
         (9, 8, 1)]
    tris = []
    for a, b, c in f:  # one subdivision: smooth enough for a fresnel core
        ab, bc, ca = (v[a] + v[b]) / 2, (v[b] + v[c]) / 2, (v[c] + v[a]) / 2
        tris += [(v[a], ab, ca), (v[b], bc, ab), (v[c], ca, bc), (ab, bc, ca)]
    t = np.array(tris)
    t = t / np.linalg.norm(t, axis=2, keepdims=True) * radius
    return E._outward(t) + centre


def spike_axes():
    phi = 1.618034
    out = []
    for a in (-1, 1):
        for b in (-phi, phi):
            out += [(0, a, b), (a, b, 0), (b, 0, a)]
    v = np.array(out, float)
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def spikes_soup(scale, rot, centre):
    """GrizzlyBombVisual.BuildSpikeMesh in object space (sphere radius 0.5), scaled by the crown and the bomb."""
    tris = []
    for ax in spike_axes():
        u = np.cross(ax, [0, 1, 0] if abs(ax[1]) < 0.9 else [1, 0, 0])
        u /= np.linalg.norm(u)
        w = np.cross(ax, u)
        tip = ax * 1.0
        ring = [ax * 0.42 + (u * math.cos(a) + w * math.sin(a)) * 0.13 for a in np.linspace(0, 2 * math.pi, 7)[:-1]]
        for k in range(6):
            tris.append((tip, ring[(k + 1) % 6], ring[k]))
    t = np.array(tris) * scale * BOMB_D
    return E._outward(t @ rot.T) + centre


def billboard_disc(cam, centre, radius, n=20, inner=0.0):
    r, u = cam.r, cam.u
    tris = []
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        p0, p1 = r * math.cos(a0) + u * math.sin(a0), r * math.cos(a1) + u * math.sin(a1)
        if inner <= 0:
            tris.append((centre, centre + p0 * radius, centre + p1 * radius))
        else:
            tris += [(centre + p0 * inner, centre + p0 * radius, centre + p1 * radius),
                     (centre + p0 * inner, centre + p1 * radius, centre + p1 * inner)]
    return np.array(tris)


def ribbon(cam, path, widths):
    """Today's comet: a camera-facing strip through the path."""
    tris = []
    for i in range(len(path) - 1):
        d = path[i + 1] - path[i]
        side = np.cross(d, cam.eye - path[i])
        n = np.linalg.norm(side)
        if n < 1e-9:
            continue
        side /= n
        a0, a1 = path[i] - side * widths[i] / 2, path[i] + side * widths[i] / 2
        b0, b1 = path[i + 1] - side * widths[i + 1] / 2, path[i + 1] + side * widths[i + 1] / 2
        tris += [(a0, b0, b1), (a0, b1, a1)]
    return np.array(tris) if tris else np.zeros((0, 3, 3))


def faceted_wake(path, ages, seconds, radius, sides, strands, profile, strand_share=0.3, spread=0.7, pitch=22.5):
    """FacetedWake.Build, line for line (oldest first; ages in seconds; distance flown fixes the braid's phase)."""
    n = len(path)
    if n < 2:
        return np.zeros((0, 3, 3))
    dist = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    ups, sides_v = [], []
    up = np.array([0.0, 1.0, 0.0])
    for i in range(n):
        d = path[min(i + 1, n - 1)] - path[max(i - 1, 0)]
        d = d / max(np.linalg.norm(d), 1e-9)
        up = up - d * (up @ d)
        up /= max(np.linalg.norm(up), 1e-9)
        ups.append(up.copy())
        sides_v.append(np.cross(d, up))
    tris = []
    for s in range(strands):
        prev = None
        for i in range(n):
            x = min(1.0, max(0.0, ages[i] / seconds))
            prof = 4 * x * (1 - x) if profile == "plume" else 1 - x
            r = radius * prof * (strand_share if strands > 1 else 1)
            c = path[i].copy()
            if strands > 1:
                ph = 2 * math.pi * (s / strands + dist[i] / pitch)
                c = c + (ups[i] * math.cos(ph) + sides_v[i] * math.sin(ph)) * (radius * spread * x)
            ring = [c + (ups[i] * math.cos(a) + sides_v[i] * math.sin(a)) * r
                    for a in (2 * math.pi * k / sides for k in range(sides))]
            if prev is not None:
                for k in range(sides):
                    k1 = (k + 1) % sides
                    tris += [(prev[k], prev[k1], ring[k1]), (prev[k], ring[k1], ring[k])]
            prev = ring
    t = np.array(tris)
    keep = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-9
    return t[keep]


# --------------------------------------------------------------------------------------------------------------------
# The renderer: sheet.py's two-tone, plus an additive pass for today's glow sprites
# --------------------------------------------------------------------------------------------------------------------

def render(cam, items):
    """items: (soup, bright, dull, opacity, mode) with mode 'solid', 'double' or 'add'."""
    img = np.tile(S.BG, (H, W, 1))
    zbuf = np.full((H, W), np.inf)
    bayer = np.tile(S.BAYER, (H // 4 + 1, W // 4 + 1))[:H, :W]
    for soup, bright, dull, opacity, mode in sorted(items, key=lambda it: it[4] == "add"):
        if opacity <= 0 or len(soup) == 0:
            continue
        n = E.face_normals(soup)
        view = cam.eye - soup.mean(axis=1)
        view /= np.linalg.norm(view, axis=1, keepdims=True)
        facing = np.einsum("ij,ij->i", n, view)
        scr = cam.project(soup.reshape(-1, 3)).reshape(-1, 3, 3)
        for t in range(len(soup)):
            fa = facing[t]
            if fa <= 0 and mode == "solid":
                continue
            col = np.clip(dull + (bright - dull) * min(1.0, abs(fa)), 0, None)
            p = scr[t]
            if (p[:, 2] <= 0.1).any():
                continue
            x0, x1 = int(max(0, math.floor(p[:, 0].min()))), int(min(W - 1, math.ceil(p[:, 0].max())))
            y0, y1 = int(max(0, math.floor(p[:, 1].min()))), int(min(H - 1, math.ceil(p[:, 1].max())))
            if x1 < x0 or y1 < y0:
                continue
            xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = p
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-9:
                continue
            w0 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / den
            w1 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / den
            w2 = 1 - w0 - w1
            inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            z = w0 * az + w1 * bz + w2 * cz
            sub = zbuf[y0:y1 + 1, x0:x1 + 1]
            if mode == "add":
                keep = inside & (z < sub)
                img[y0:y1 + 1, x0:x1 + 1][keep] += bright * opacity
                continue
            keep = inside & (z < sub) & (bayer[y0:y1 + 1, x0:x1 + 1] < opacity)
            sub[keep] = z[keep]
            img[y0:y1 + 1, x0:x1 + 1][keep] = np.clip(col, 0, 1)
    return np.clip(img, 0, 1)


class Cam(S.Camera):
    def __init__(self, eye, target, zoom=1.0):
        super().__init__(eye, target, frame_h=1080)
        self.focal = (1080 / 2) / math.tan(math.radians(60) / 2) * (H / 1080) * zoom

    def project(self, p):
        d = p - self.eye
        z = d @ self.f
        return np.stack([W / 2 + self.focal * (d @ self.r) / z, H / 2 - self.focal * (d @ self.u) / z, z], axis=-1)


def rot(axis, ang):
    return E._rot(np.asarray(axis, float), ang)


# --------------------------------------------------------------------------------------------------------------------
# Scene 1: the bomb
# --------------------------------------------------------------------------------------------------------------------

class Bomb:
    FLY, ARMED = 1.1, 1.1
    total = FLY + ARMED

    def __init__(self):
        self.spec = E.load_spec("grizzly_bomb_shell")
        self.R = BOMB_D / 2

    def pos(self, t):
        return np.array([0.0, 0.0, BOMB_SPEED * min(t, self.FLY)])

    def cam(self, t):
        p = self.pos(t)
        return Cam(p + np.array([22.0, 6.0, -2.0]), p + np.array([0.0, 0.0, -7.0]), zoom=1.0)

    def frame(self, t, redraw):
        cam = self.cam(t)
        c = self.pos(t)
        frozen = t >= self.FLY
        ta = t - self.FLY
        deploy = min(1.0, ta / SPIKES["deploy"]) if frozen else 0.0
        breath = 0.5 + 0.5 * math.sin(2 * math.pi * (OLD["pulseHz"] * min(t, self.FLY) + (OLD["armedPulseHz"] * ta if frozen else 0)))
        spin = math.radians(SPIKES["spin"] * min(t, self.FLY) + (SPIKES["armedSpin"] * ta if frozen else 0))
        R = rot([0.35, 1, 0.2], spin)
        if frozen:
            c1, c3, u = 1.70158, 2.70158, deploy - 1
            sc = SPIKES["flight"] + (SPIKES["armed"] - SPIKES["flight"]) * (1 + c3 * u ** 3 + c1 * u ** 2)
        else:
            sc = SPIKES["flight"]
        rim = DANGER_B + (SPARK - DANGER_B) * 0.45 * breath
        items = [(icosphere(self.R, c), DANGER_D, rim, 1.0, "solid"),     # fresnel: dark centre, bright rim
                 (spikes_soup(sc, R, c), DANGER_D, rim, 1.0, "solid")]
        # the comet's path: the bomb's positions over the last 0.4 s (it stops emitting when frozen)
        ts = np.linspace(max(0.0, t - OLD["trailSeconds"]), min(t, self.FLY), 24)
        path = np.array([self.pos(x) for x in ts])
        ages = t - ts
        live = ages < OLD["trailSeconds"]
        path, ages = path[live], ages[live]
        if not redraw:
            if len(path) >= 2:
                widths = OLD["trailWidthFactor"] * BOMB_D * (1 - ages / OLD["trailSeconds"])
                items.append((ribbon(cam, path, widths), DANGER_B * 0.55, DANGER_B * 0.55, 1.0, "add"))
            size = OLD["armedHaloScale"] if frozen else OLD["haloScale"]
            if frozen:
                size *= 1 + OLD["armFlash"] * (1 - deploy) ** 2
            size *= 1 + OLD["pulseAmplitude"] * breath
            items.append((billboard_disc(cam, c, size * BOMB_D * 0.32), rim * 0.22, rim, 1.0, "add"))
            if frozen:
                u = (ta * OLD["armedRingHz"]) % 1
                scale, bright = OLD["armedRingMaxScale"] + (OLD["ringMinScale"] - OLD["armedRingMaxScale"]) * u * u, u
            else:
                u = (t * OLD["ringPingHz"]) % 1
                scale = OLD["ringMinScale"] + (OLD["ringMaxScale"] - OLD["ringMinScale"]) * (1 - (1 - u) ** 2)
                bright = (1 - u) ** 2
            rr = scale * BOMB_D * 0.42
            items.append((billboard_disc(cam, c, rr, n=28, inner=rr * 0.82), DANGER_B * 0.9 * bright, DANGER_B, 1.0, "add"))
        else:
            if len(path) >= 2:
                wake = faceted_wake(path, ages, OLD["trailSeconds"], OLD["trailWidthFactor"] * BOMB_D / 2, 4, 3, "comet",
                                    pitch=6 * BOMB_D)
                items.append((wake, DANGER_B, DANGER_D, 1.0, "solid"))
            fh, ah = self.spec["shell"]["beats"]["flight"]["hz"], self.spec["shell"]["beats"]["armed"]["hz"]
            # a ping already out finishes before the collapses start (GrizzlyBombVisual.Update)
            end = (math.floor(self.FLY * fh) + 1) / fh
            if frozen and t >= end:
                u, coll = ((t - end) * ah) % 1, True
            else:
                u, coll = (t * fh) % 1, False
            flash = 1 + self.spec["shell"]["arm_flash"] * (1 - deploy) ** 2 if frozen else 1.0
            face = np.clip(DANGER_B * flash, 0, 1.6)   # the HDR face clipped as a display would before bloom
            for soup, _ in E.pose_shell(self.spec, u, coll, owner_radius=self.R, centre=c):
                items.append((soup, face, DANGER_D, 1.0, "solid"))
        return cam, items


# --------------------------------------------------------------------------------------------------------------------
# Scene 2: the missile
# --------------------------------------------------------------------------------------------------------------------

class Missile:
    BURST = 0.9
    total = BURST + 0.6
    SPEED, LENGTH = 180.0, 7.0

    def __init__(self):
        self.spec = E.load_spec("orca_missile_burst")
        self.rows = E.layout(self.spec)
        self.shapes = E.shard_shapes(self.spec, "Charge")

    def heading(self, t):
        a = 0.35 * math.sin(1.6 * t)        # a gentle weave: the gunner's stick
        return np.array([math.sin(a), 0.0, math.cos(a)]), -0.6 * math.cos(1.6 * t)

    def pos(self, t):
        ts = np.linspace(0, t, max(2, int(t * 60)))
        h = np.array([self.heading(x)[0] for x in ts])
        return (((h[1:] + h[:-1]) / 2) * np.diff(ts)[:, None]).sum(axis=0) * self.SPEED if t > 0 else np.zeros(3)

    def cam(self, t):
        tt = min(t, self.BURST)
        p, (f, _) = self.pos(tt), self.heading(tt)
        side = np.cross(np.array([0.0, 1.0, 0.0]), f)
        return Cam(p - side * 26 + np.array([0, 7.0, 0]) - f * 10, p - f * 8, zoom=1.0)

    def body(self, t):
        p, (f, yaw) = self.pos(t), self.heading(t)
        up = np.array([0.0, 1.0, 0.0])
        right = np.cross(up, f)
        right /= np.linalg.norm(right)
        bank = rot(f, math.radians(45) * yaw)
        frame = bank @ np.column_stack([right, up, f])
        tris = []
        n, r, L = 8, 0.38, self.LENGTH
        ring = lambda z, rr: [np.array([math.cos(a) * rr, math.sin(a) * rr, z]) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]  # noqa: E731
        back, front = ring(-L / 2, r), ring(L * 0.25, r)
        nose = np.array([0, 0, L / 2])
        for k in range(n):
            k1 = (k + 1) % n
            tris += [(back[k], front[k], front[k1]), (back[k], front[k1], back[k1]), (front[k], nose, front[k1]),
                     (np.array([0, 0, -L / 2]), back[k], back[k1])]
            if k % 2 == 0:   # four fins
                d = back[k] / r
                tris.append((back[k], back[k] + d * 1.1 + np.array([0, 0, 0.4]), back[k] + np.array([0, 0, 1.6])))
        body = E._outward(np.array(tris)) @ frame.T + p
        flame = []
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            b0 = np.array([math.cos(a0), math.sin(a0), 0]) * 0.11 * L
            b1 = np.array([math.cos(a1), math.sin(a1), 0]) * 0.11 * L
            flame.append((b0, np.array([0, 0, -L]), b1))
        flame = E._outward(np.array(flame)) + np.array([0, 0, -L / 2])
        return body, flame @ frame.T + p, f

    def frame(self, t, redraw):
        cam = self.cam(t)
        items = []
        ts = np.arange(0, min(t, self.BURST), 6.0 / self.SPEED)   # missileTrailSpacing 6 u
        nozzle = lambda x: self.pos(x) - self.heading(x)[0] * self.LENGTH / 2  # noqa: E731
        path = [nozzle(x) for x in ts]
        ages = [t - x for x in ts]
        if t < self.BURST:
            path.append(nozzle(t))
            ages.append(0.0)
            body, flame, _ = self.body(t)
            items += [(body, BODY_B, BODY_D, 1.0, "solid"), (flame, np.array([1.0, 0.95, 0.8]), TRAIL_B, 1.0, "solid")]
        if len(path) >= 2:
            items.append((faceted_wake(np.array(path), np.array(ages), 3.0, 0.7, 6, 1, "plume"), TRAIL_B, TRAIL_D, 1.0, "solid"))
        if redraw and t >= self.BURST:
            u = (t - self.BURST) / self.spec["motion"]["life_seconds"]
            if u < 1:
                p, f = self.pos(self.BURST), self.heading(self.BURST)[0]
                for row, shape in zip(self.rows, self.shapes):
                    off, R, scale, op = E.shard_state(self.spec, row, u)
                    scale *= op     # the orca material has no _opacity: CrystalShardBurst fades by scale
                    if scale <= 0:
                        continue
                    # the burst's -Z is handed the missile's course, so its plates fly on along it
                    fr = E._look_rotation(-f)
                    soup = (E.shard_mesh(self.spec, shape) * scale) @ R.T + off
                    items.append(((soup @ fr.T) * (self.LENGTH / 2) + p, TRAIL_B, TRAIL_D, 1.0, "solid"))
        return cam, items


# --------------------------------------------------------------------------------------------------------------------

def compose(left, right, title, sub, t, speed):
    pad, top = 10, 54
    im = Image.new("RGB", (W * 2 + pad * 3, H + top + 26), (14, 16, 24))
    im.paste(S.to_image(left), (pad, top))
    im.paste(S.to_image(right), (W + 2 * pad, top))
    d = ImageDraw.Draw(im)
    d.text((pad, 8), title, fill=(235, 235, 235))
    d.text((pad, 26), sub, fill=(170, 170, 170))
    d.text((pad, top + H + 6), "TODAY", fill=(225, 200, 200))
    d.text((W + 2 * pad, top + H + 6), "R3 REDRAW", fill=(200, 225, 160))
    d.text((W * 2 + pad * 3 - 210, top + H + 6), f"t = {t:4.2f} s   {speed}", fill=(170, 170, 170))
    return im


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--frames-dir")
    ap.add_argument("--still", help="write one side-by-side PNG per scene at these times instead (e.g. 0.5,1.3)")
    a = ap.parse_args(argv)
    bomb, missile = Bomb(), Missile()
    scenes = [
        (bomb, "1. The Grizzly bomb (also the Orca's bomb seat): 1.1 s flying at 90 u/s, then frozen (armed)",
         "right: same core, spikes and beats; the glow and ring quads become 20 prism-cut casing plates, the ribbon a "
         "braided faceted comet"),
        (missile, "2. The Orca's flown missile and its burst (the warhead's blast sphere, the same in both, left out)",
         "right: the same missile; at the burst the body breaks into 6 of its seat's element plates, gone in 0.32 s, "
         "instead of vanishing in one frame"),
    ]
    if a.still:
        times = [float(x) for x in a.still.split(",")]
        for i, (scene, title, sub) in enumerate(scenes):
            for t in times:
                cam, li = scene.frame(t, False)
                _, ri = scene.frame(t, True)
                compose(render(cam, li), render(cam, ri), title, sub, t, "still").save(
                    a.out.replace(".png", f"_{i + 1}_{t:.2f}.png"))
        return 0
    tmp = a.frames_dir or tempfile.mkdtemp(prefix="r3clip_")
    os.makedirs(tmp, exist_ok=True)
    n = 0
    for scene, title, sub in scenes:
        for speed, label in ((1.0, "real speed"), (0.25, "1/4 speed")):
            steps = int(scene.total / speed * FPS)
            for k in range(steps):
                t = k * speed / FPS
                cam, li = scene.frame(t, False)
                _, ri = scene.frame(t, True)
                compose(render(cam, li), render(cam, ri), title, sub, t, label).save(os.path.join(tmp, f"f{n:05d}.png"))
                n += 1
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "f%05d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", a.out], check=True)
    if not a.frames_dir:
        shutil.rmtree(tmp)
    print(f"wrote {a.out}: {n} frames, {n / FPS:.1f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
