"""Side-view RGBA targets for the learned ladder, rasterised from the fauna kit's bodies.

Each rung's flagship body is projected on the plane (z, x) or (z, y) that shows more area, z across the image, the
crystal (the body's origin) at the image centre. Wires: soft ~1.25 px lines, colour WIRE. Prisms: discs, HEALTH or
STING (kind 'danger'). Crystal: a 2x2 block of colour CRYSTAL at the centre. Alpha = body.
"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, KIT)

RUNGS = {1: 'shipped/tadpole', 2: '../ladder/larvae/phage', 3: '../ladder/larvae/tripos', 4: 'shipped/clawfish', 5: 'copepod', 6: 'tern',
         7: 'shipped/bee', 8: 'flyingfish', 9: 'ray', 10: 'shipped/shark', 11: 'hornet', 12: 'samara',
         13: 'osprey', 14: 'mola', 15: 'squid', 16: 'nettle', 17: 'manta', 18: 'turtle', 19: 'dandelion', 20: 'plume'}
FALLBACK = {'shipped/bee': 'bee'}   # shipped/bee does not exist in the kit; specs/bee.py does (7 prisms)

WIRE = (0.40, 0.62, 1.00)
HEALTH = (0.30, 1.00, 0.45)
STING = (1.00, 0.25, 0.20)
CRYSTAL = (1.00, 0.88, 0.25)


def load_body(key):
    import celestial as C, body as B
    for k in (key, FALLBACK.get(key)):
        if not k:
            continue
        try:
            return k, B.from_spec(C.load(k))
        except Exception:
            pass
    return None, None


def _segments(b):
    segs = []
    for w in b['wires']:
        V = np.asarray(w['verts'], float)
        E = w.get('edges')
        if E is not None and len(E):
            E = np.asarray(E, int)
            segs.append(np.stack([V[E[:, 0]], V[E[:, 1]]], 1))
        T = w.get('tris')
        if T is not None and len(T):
            T = np.asarray(T, int)
            for a, c in ((0, 1), (1, 2), (2, 0)):
                segs.append(np.stack([V[T[:, a]], V[T[:, c]]], 1))
    return np.concatenate(segs, 0) if segs else np.zeros((0, 2, 3))


def rasterise(b, size=64, margin=3):
    segs = _segments(b)
    P = np.asarray([p['at'] for p in b['prisms']], float).reshape(-1, 3)
    pts = np.concatenate([segs.reshape(-1, 3), P], 0)
    # plane that shows more area: compare the extent of x and y
    ext = pts.max(0) - pts.min(0)
    side = 0 if ext[0] >= ext[1] else 1
    half = size / 2 - margin
    R = np.abs(pts[:, [2, side]]).max() + 1e-6
    s = half / R

    def to_px(q):  # q (..., 3) -> (col, row) pixel coords, crystal at centre
        return np.stack([size / 2 + q[..., 2] * s, size / 2 - q[..., side] * s], -1)

    yy, xx = np.mgrid[0:size, 0:size] + 0.5
    pix = np.stack([xx.ravel(), yy.ravel()], 1)
    img = np.zeros((size * size, 4), np.float32)
    A = to_px(segs[:, 0]); Bp = to_px(segs[:, 1])
    a_w = np.zeros(size * size, np.float32)
    for i in range(0, len(A), 512):
        a, bb = A[i:i + 512], Bp[i:i + 512]
        d = bb - a
        L2 = (d ** 2).sum(-1) + 1e-9
        t = (((pix[:, None, :] - a[None]) * d[None]).sum(-1) / L2[None]).clip(0, 1)
        dist = np.linalg.norm(pix[:, None, :] - (a[None] + t[..., None] * d[None]), axis=-1).min(1)
        a_w = np.maximum(a_w, np.clip(1.25 - dist, 0, 1))
    img[:, :3] = np.asarray(WIRE) * (a_w[:, None] > 0)
    img[:, 3] = a_w
    for p in b['prisms']:
        c = to_px(np.asarray(p['at'], float))
        dist = np.linalg.norm(pix - c, axis=1)
        m = np.clip(2.0 - dist, 0, 1)
        col = STING if p['kind'] == 'danger' else HEALTH
        sel = m > img[:, 3] * 0.5
        img[sel, :3] = col
        img[:, 3] = np.maximum(img[:, 3], m)
    img = img.reshape(size, size, 4)
    c = size // 2
    img[c - 1:c + 1, c - 1:c + 1, :3] = CRYSTAL
    img[c - 1:c + 1, c - 1:c + 1, 3] = 1.0
    img[..., :3] *= img[..., 3:4]   # premultiplied, as in the Distill NCA
    return img, ('x' if side == 0 else 'y')


def build(size=64, only=None):
    out = {}
    for n, k in sorted(RUNGS.items()):
        if only and n not in only:
            continue
        used, b = load_body(k)
        if b is None:
            continue
        img, plane = rasterise(b, size)
        out[n] = dict(key=used, img=img, plane=plane, prisms=len(b['prisms']))
    return out


if __name__ == '__main__':
    from PIL import Image
    size = int(sys.argv[1]) if len(sys.argv) > 1 else 64
    T = build(size)
    tiles = []
    for n, t in T.items():
        im = t['img']; rgb = im[..., :3] + (1 - im[..., 3:4]) * 0.08
        tiles.append((np.clip(rgb, 0, 1) * 255).astype(np.uint8))
        print(n, t['key'], t['plane'], t['prisms'], 'alive px', int((im[..., 3] > 0.1).sum()))
    sheet = np.concatenate(tiles, 1)
    Image.fromarray(sheet).resize((sheet.shape[1] * 3, sheet.shape[0] * 3), Image.NEAREST).save('/tmp/ladder/nca/targets.png')
