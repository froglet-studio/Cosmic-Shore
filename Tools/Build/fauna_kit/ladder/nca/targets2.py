"""Emoji-like side-view targets for the learned ladder (round 2).

Each rung's flagship (ladder.rungs()[n][0], read with ladder.load) is drawn in the side view (z across, y up), the
crystal (heart) on the seed cell (row grid//2, column int(0.65*grid)), scaled by its own span (largest scale that keeps it inside
the central BODY x BODY box); the box sits in the middle of a GRID x GRID canvas (padding, as in Mordvintsev et al. 2020).
  - each limb (wire): its convex hull FILLED when its 2.5 px stroke covers >= 45% of that hull (cores, spars,
    membranes), else drawn as a 2.5 px stroke (feelers, whips); 4x supersampled, alpha = coverage
  - body colour: one hue per rung, value 0.55 (min channel <= 0.25, never "bright")
  - each prism: a solid 2x2 block (health (0.85,1,0.85), danger (1,0.8,0.8): every channel >= 0.8 = "bright"),
    nudged on a spiral until it touches no other block (8-neighbour gap) and not the crystal: the bright-blob count of
    the target equals the prism count exactly (checked)
  - crystal: a 3x3 yellow (1, 0.85, 0.2) block on the seed cell (min channel 0.2: not bright)
Premultiplied RGBA float32.  python3 targets2.py [GRID] [BODY]  -> /tmp/ladder/nca/targets2_<GRID>_<BODY>.png
"""
import os, sys, colorsys
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))          # ladder/
import ladder                                       # noqa: E402
import body as B                                    # noqa: E402  (kit, on ladder's path)

HEALTH = (0.85, 1.0, 0.85)
DANGER = (1.0, 0.8, 0.8)
CRYSTAL = (1.0, 0.85, 0.2)
BRIGHT = 0.7          # a pixel is "bright" (prism) when alpha > 0.1 and every premultiplied channel >= BRIGHT
SS = 4                # supersampling
SEED_X = 0.65         # the seed cell (the crystal) sits at row grid//2, column int(SEED_X*grid): most bodies trail behind


def seed_cell(grid):
    return grid // 2, int(SEED_X * grid)


def hull(p):
    p = sorted(set(map(tuple, np.round(p, 3))))
    if len(p) < 3:
        return p
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for q in p:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], q) <= 0: lo.pop()
        lo.append(q)
    for q in reversed(p):
        while len(up) >= 2 and cross(up[-2], up[-1], q) <= 0: up.pop()
        up.append(q)
    return lo[:-1] + up[:-1]


def blobs(mask):
    """Connected components (4-neighbour) of a bool image -> count."""
    from scipy import ndimage
    return int(ndimage.label(mask)[1])


def bright_mask(img):
    """img (..., H, W, 4) premultiplied -> bright (prism) pixels."""
    return (img[..., 3] > 0.1) & (img[..., :3].min(-1) >= BRIGHT)


def flagships():
    r = ladder.rungs()
    return {n: r[n][0] for n in range(1, 21) if r.get(n)}


def rasterise(spec, n, grid=48, body=40):
    b = B.from_spec(spec)
    o = np.asarray(b['heart']['at'], float)
    proj = lambda q: (np.asarray(q, float) - o)[..., [2, 1]]          # (z, y)
    wires = [proj(np.asarray(w['verts'], float)) for w in b['wires'] if len(w['verts'])]
    P = proj(np.asarray([p['at'] for p in b['prisms']], float).reshape(-1, 3))
    pts = np.concatenate(wires + [P], 0)
    sy, sx = seed_cell(grid)
    m = (grid - body) / 2 + 1.0                           # padding: the body stays inside the central BODY box
    room = dict(l=sx + 0.5 - m, r=grid - m - sx - 0.5, u=sy + 0.5 - m, d=grid - m - sy - 0.5)
    ext = dict(l=max(1e-6, -pts[:, 0].min()), r=max(1e-6, pts[:, 0].max()), u=max(1e-6, pts[:, 1].max()),
               d=max(1e-6, -pts[:, 1].min()))
    s = min(room[k] / ext[k] for k in room)
    to_hi = lambda q: np.stack([(sx + 0.5 + q[:, 0] * s) * SS, (sy + 0.5 - q[:, 1] * s) * SS], -1)
    A = Image.new('L', (grid * SS, grid * SS), 0)
    dA = ImageDraw.Draw(A)
    for wi, w in enumerate(b['wires']):
        V = wires[wi] if wi < len(wires) else None
        if V is None or not len(V):
            continue
        hv = to_hi(V)
        E = w.get('edges'); T = w.get('tris')
        segs = []
        if E is not None and len(E):
            segs += [(tuple(hv[i]), tuple(hv[j])) for i, j in np.asarray(E, int)]
        if T is not None and len(T):
            for t in np.asarray(T, int):
                dA.polygon([tuple(hv[k]) for k in t], fill=255)
        if not segs and (T is None or not len(T)):
            segs = [(tuple(hv[i]), tuple(hv[i + 1])) for i in range(len(hv) - 1)]
        st = Image.new('L', A.size, 0); ds = ImageDraw.Draw(st)
        for a, bb in segs:
            ds.line([a, bb], fill=255, width=int(2.5 * SS))
        H = hull(hv)
        if len(H) >= 3:
            hm = Image.new('L', A.size, 0); ImageDraw.Draw(hm).polygon([tuple(q) for q in H], fill=255)
            ha = np.asarray(hm) > 0; sa = np.asarray(st) > 0
            if sa[ha].mean() >= 0.45:
                dA.polygon([tuple(q) for q in H], fill=255)
        A.paste(255, (0, 0), st)
    alpha = np.asarray(A.resize((grid, grid), Image.BOX), np.float32) / 255.0
    hue = (n * 0.137) % 1.0
    col = np.asarray(colorsys.hsv_to_rgb(hue, 0.75, 0.55), np.float32)
    img = np.zeros((grid, grid, 4), np.float32)
    img[..., :3] = col; img[..., 3] = alpha
    # crystal 3x3 on the seed cell
    taken = np.zeros((grid, grid), bool)
    img[sy - 1:sy + 2, sx - 1:sx + 2, :3] = CRYSTAL; img[sy - 1:sy + 2, sx - 1:sx + 2, 3] = 1
    taken[sy - 2:sy + 3, sx - 2:sx + 3] = True
    spiral = sorted([(dy, dx) for dy in range(-6, 7) for dx in range(-6, 7)], key=lambda d: d[0] ** 2 + d[1] ** 2)
    order = np.argsort([np.hypot(*q) for q in P])
    for k in order:
        p = b['prisms'][k]
        x0 = int(round(sx + 0.5 + P[k, 0] * s - 1)); y0 = int(round(sy + 0.5 - P[k, 1] * s - 1))
        for dy, dx in spiral:
            xx, yy = x0 + dx, y0 + dy
            if xx < 1 or yy < 1 or xx + 3 > grid or yy + 3 > grid:
                continue
            if not taken[yy:yy + 2, xx:xx + 2].any():
                break
        img[yy:yy + 2, xx:xx + 2, :3] = DANGER if p['kind'] == 'danger' else HEALTH
        img[yy:yy + 2, xx:xx + 2, 3] = 1
        taken[max(0, yy - 1):yy + 3, max(0, xx - 1):xx + 3] = True
    img[..., :3] *= img[..., 3:4]
    return img


def build(grid=48, body=40, only=None):
    out = {}
    for n, k in flagships().items():
        if only and n not in only:
            continue
        spec, why = ladder.load(k)
        if spec is None:
            print('skip', n, k, why); continue
        img = rasterise(spec, n, grid, body)
        nb = blobs(bright_mask(img))
        out[n] = dict(key=k, img=img, prisms=len(spec['prisms']), blobs=nb)
    return out


def lizard(grid=48, body=40):
    """The calibration target: a filled lizard-like silhouette (body, head, tail, four legs), emoji-like, green."""
    A = Image.new('L', (grid * SS, grid * SS), 0); d = ImageDraw.Draw(A)
    c = grid / 2; u = body / 40.0 * SS
    X = lambda v: (c * SS + v * u)
    d.ellipse([X(-9), X(-4), X(9), X(4)], fill=255)                      # body
    d.ellipse([X(8), X(-4), X(17), X(3)], fill=255)                      # head
    d.polygon([(X(-8), X(-2)), (X(-19), X(4)), (X(-18), X(7)), (X(-7), X(3))], fill=255)   # tail
    for lx, sgn in ((-5, 1), (5, 1), (-5, -1), (5, -1)):                 # legs
        d.line([(X(lx), X(0)), (X(lx + 3), X(sgn * 9)), (X(lx + 6), X(sgn * 9))], fill=255, width=int(2.5 * u))
    alpha = np.asarray(A.resize((grid, grid), Image.BOX), np.float32) / 255.0
    img = np.zeros((grid, grid, 4), np.float32)
    img[..., :3] = (0.25, 0.65, 0.2); img[..., 3] = alpha
    ci = grid // 2; img[ci - 1:ci + 2, ci + 12:ci + 14, :3] = 0.05   # an eye, as an emoji has
    img[..., :3] *= img[..., 3:4]
    return img


def sheet(imgs, path, scale=4, labels=None):
    tiles = []
    for im in imgs:
        rgb = im[..., :3] + (1 - im[..., 3:4]) * 0.12
        tiles.append((np.clip(rgb, 0, 1) * 255).astype(np.uint8))
    sh = np.concatenate(tiles, 1)
    Image.fromarray(sh).resize((sh.shape[1] * scale, sh.shape[0] * scale), Image.NEAREST).save(path)


if __name__ == '__main__':
    grid = int(sys.argv[1]) if len(sys.argv) > 1 else 48
    body = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    T = build(grid, body)
    bad = 0
    for n, t in T.items():
        ok = t['blobs'] == n
        bad += not ok
        print(f'{n:3d} {t["key"]:12s} prisms {t["prisms"]:2d} blobs {t["blobs"]:2d} alive {int((t["img"][..., 3] > 0.1).sum()):4d}', '' if ok else '<-- MISMATCH')
    ims = [t['img'] for t in T.values()]
    sheet(ims[:10], f'/tmp/ladder/nca/targets2_{grid}_{body}_a.png')
    sheet(ims[10:], f'/tmp/ladder/nca/targets2_{grid}_{body}_b.png')
    sheet([lizard(grid, body)], f'/tmp/ladder/nca/lizard_{grid}_{body}.png', 6)
    print('mismatches', bad)
