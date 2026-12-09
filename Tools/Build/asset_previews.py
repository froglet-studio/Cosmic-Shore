#!/usr/bin/env python3
"""asset_previews.py - pictures of the assets themselves for the atlas's asset cards: every FBX model as a shaded still
and a light 3D mesh you can turn on the card, and every material as a lit sphere in its own colours and texture.

    python3 Tools/Build/asset_previews.py build [--out Docs/LoopAtlas/previews-out] [--only models|materials]
    python3 Tools/Build/asset_previews.py self-test

Writes (git-ignored) previews/<slug>.png (256 px) and meshes/<slug>.json ({"b": [lo, hi], "v": [x,y,z quantised to
0..1023, ...], "t": [i, j, k, ...]}, at most ~6,000 triangles by vertex clustering) under --out. The assets view
(Tools/Build/froglet_atlas/views/assets.py) names them on the records (`img`, `mesh`, and a material's texture as `tx`)
when they exist, and `froglet_atlas build --html` bundles them beside the page as previews.json and meshes.json, each
fetched the first time a card or a zoomed-in circle needs one. Materials are an approximation (a lit sphere from the colours and texture the
material's own shader declares; particle and additive materials show their texture as a sprite), not the shader. A READER of Assets/: it never
writes an asset. Models are read with the repo's FBX codec (icon_kit/hull_view.polygons: geometry in its own space,
node transforms not applied, so a multi-part model can sit as authored in its file rather than as placed).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "Docs" / "LoopAtlas" / "previews-out"
sys.path.insert(0, str(Path(__file__).resolve().parent / "icon_kit"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
TRI_BUDGET = 6000


def slug(rel: str) -> str:
    base = re.sub(r"[^A-Za-z0-9]+", "-", rel.rsplit("/", 1)[-1].rsplit(".", 1)[0]).strip("-")[:40]
    return f"{base}-{hashlib.md5(rel.encode()).hexdigest()[:6]}"


# ---------------------------------------------------------------------------------------------------- models
def triangles(polys) -> tuple[np.ndarray, np.ndarray]:
    """Fan-triangulate the polygons into (vertices, triangle indices), sharing nothing (decimation welds them)."""
    tris = []
    for p in polys:
        q = np.asarray(p, dtype=float)
        for i in range(1, len(q) - 1):
            tris.append((q[0], q[i], q[i + 1]))
    T = np.asarray(tris, dtype=float).reshape(-1, 3, 3)
    return T


def cluster(T: np.ndarray, budget: int = TRI_BUDGET) -> tuple[np.ndarray, np.ndarray]:
    """Vertex clustering: weld vertices onto a grid, drop collapsed and repeated triangles, coarsen until in budget."""
    lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
    ext = float((hi - lo).max()) or 1.0
    for cells in (1024, 256, 160, 112, 80, 56, 40, 28):
        q = np.floor((T.reshape(-1, 3) - lo) / ext * (cells - 1) + 0.5).astype(np.int32)
        keys, inv = np.unique(q, axis=0, return_inverse=True)
        tri = inv.reshape(-1, 3)
        ok = (tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])
        tri = tri[ok]
        _, first = np.unique(np.sort(tri, axis=1), axis=0, return_index=True)
        tri = tri[np.sort(first)]  # drop repeats, keep each survivor's winding
        if len(tri) <= budget or cells == 28:
            if len(tri) > budget:  # still over: keep an even spread (holes beat a page that will not turn)
                tri = tri[np.linspace(0, len(tri) - 1, budget).astype(int)]
            V = lo + keys.astype(float) / (cells - 1) * ext
            used = np.unique(tri)
            remap = -np.ones(len(V), dtype=np.int64)
            remap[used] = np.arange(len(used))
            return V[used], remap[tri]
    raise AssertionError("unreachable")


def to_view(V: np.ndarray) -> np.ndarray:
    """File frame (+Z up in Unity's FBX export, +Y nose) to the viewer's (+Y up): x, z, -y."""
    return np.stack([V[:, 0], V[:, 2], -V[:, 1]], axis=1)


def mesh_json(V: np.ndarray, tri: np.ndarray) -> dict:
    W = to_view(V)
    lo, hi = W.min(0), W.max(0)
    ext = np.where(hi - lo > 0, hi - lo, 1.0)
    q = np.round((W - lo) / ext * 1023).astype(int)
    return {"b": [lo.round(4).tolist(), hi.round(4).tolist()], "v": q.reshape(-1).tolist(), "t": tri.reshape(-1).tolist()}


def render_mesh(V: np.ndarray, tri: np.ndarray, size: int = 256, yaw: float = 35, pitch: float = 22,
                base=(200, 210, 228)) -> Image.Image:
    """A shaded still: painter's order, one key light and a rim, three-quarter view."""
    W = to_view(V)
    c = (W.min(0) + W.max(0)) / 2
    W = W - c
    ya, pa = math.radians(yaw), math.radians(pitch)
    Ry = np.array([[math.cos(ya), 0, math.sin(ya)], [0, 1, 0], [-math.sin(ya), 0, math.cos(ya)]])
    Rx = np.array([[1, 0, 0], [0, math.cos(pa), -math.sin(pa)], [0, math.sin(pa), math.cos(pa)]])
    P = W @ (Rx @ Ry).T
    r = float(np.abs(P[:, :2]).max()) or 1.0
    k = size * 0.44 / r
    S = 3
    im = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0))  # transparent: the map and the card lay their own plate
    d = ImageDraw.Draw(im)
    A, B, C = P[tri[:, 0]], P[tri[:, 1]], P[tri[:, 2]]
    n = np.cross(B - A, C - A)
    nl = np.linalg.norm(n, axis=1, keepdims=True)
    n = n / np.where(nl > 0, nl, 1)
    n = np.where(n[:, 2:3] < 0, -n, n)  # two-sided
    light = np.array([-0.4, 0.6, 0.7]); light /= np.linalg.norm(light)
    lam = np.clip(n @ light, 0, 1)
    rim = np.clip(1 - np.abs(n[:, 2]), 0, 1) ** 2
    shade = 0.28 + 0.62 * lam + 0.25 * rim
    order = np.argsort((A[:, 2] + B[:, 2] + C[:, 2]))  # far first (+z toward the viewer)
    for i in order:
        pts = [((p[0] * k + size / 2) * S, (-p[1] * k + size / 2) * S) for p in (A[i], B[i], C[i])]
        col = tuple(int(min(255, ch * shade[i])) for ch in base) + (255,)
        d.polygon(pts, fill=col)
    return im.resize((size, size), Image.LANCZOS)


def build_models(out: Path, only_rel: list[str] | None = None) -> dict:
    import hull_view
    done = {}
    files = sorted(p for p in (REPO / "Assets").rglob("*") if p.suffix.lower() == ".fbx")
    for p in files:
        rel = str(p.relative_to(REPO))
        if only_rel and rel not in only_rel:
            continue
        try:
            polys, _ = hull_view.polygons(str(p))
            if not polys:
                continue
            T = triangles(polys)
            V, tri = cluster(T)
        except Exception as e:  # noqa: BLE001  an ASCII or odd FBX: no preview, the card says so
            print(f"  skip {rel}: {str(e)[:80]}")
            continue
        s = slug(rel)
        (out / "meshes").mkdir(parents=True, exist_ok=True)
        (out / "previews").mkdir(parents=True, exist_ok=True)
        (out / "meshes" / f"{s}.json").write_text(json.dumps(mesh_json(V, tri), separators=(",", ":")))
        render_mesh(V, tri).save(out / "previews" / f"{s}.png", optimize=True)
        done[rel] = {"img": f"previews/{s}.png", "mesh": f"meshes/{s}.json", "tris": int(len(T)), "shown": int(len(tri))}
    return done


# ---------------------------------------------------------------------------------------------------- materials
COLOR = re.compile(r"^    - (\w+): \{r: ([-\d.eE]+), g: ([-\d.eE]+), b: ([-\d.eE]+), a: ([-\d.eE]+)\}", re.M)
TEX = re.compile(r"^    - (\w+):\n        m_Texture: \{fileID: -?\d+(?:, guid: ([0-9a-f]{32}))?", re.M)
BASE_NAMES = ("_BaseColor", "_Color", "_MainColor", "_FrontColor", "_Tint", "_TintColor", "_Albedo")
TEX_NAMES = ("_BaseMap", "_MainTex", "_Albedo", "_AlbedoMap", "_Texture")
RIM = re.compile(r"Fresnel|Rim|Edge|Back", re.I)


# particle, additive and UI-sprite materials: their look is the texture's coverage, not a lit surface
SPRITE_HINT = re.compile(r"_AB\b|Particle|Additive|_SrcBlend: 5\b[\s\S]*_DstBlend: 1\b|_Blend: 2\b")


SHADER_GUID = re.compile(r"m_Shader: \{fileID: -?\d+, guid: ([0-9a-f]{32})")
GRAPH_REF = re.compile(r'"m_(?:Override|Default)ReferenceName":\s*"(_\w+)"')
SHADER_REF = re.compile(r"^\s*\[?[^\n(]*?(_\w+)\s*\(\s*\"", re.M)
# a body/rim pair a custom shader reads instead of _BaseColor (the stale _BaseColor stays white in the file)
PAIRS = (("_DarkColor", "_BrightColor"), ("_DullCrystalColor", "_BrightCrystalColor"), ("_Color2", "_Color1"),
         ("_FaceColor", "_RimColor"), ("_InnerColor", "_OuterColor"))
_DECLARED: dict = {}


def declared(shader_path) -> set | None:
    """The property names a shader or shader graph declares (None when unknown: keep every colour)."""
    if not shader_path:
        return None
    if shader_path not in _DECLARED:
        try:
            t = (REPO / shader_path).read_text(errors="replace")
            names = set(GRAPH_REF.findall(t)) if shader_path.endswith(".shadergraph") else set(SHADER_REF.findall(t))
            _DECLARED[shader_path] = names or None
        except OSError:
            _DECLARED[shader_path] = None
    return _DECLARED[shader_path]


def material_look(text: str, guid_paths: dict) -> dict:
    cols = {n: tuple(float(x) for x in rgba) for n, *rgba in COLOR.findall(text)}
    m = SHADER_GUID.search(text)
    shader = guid_paths.get(m.group(1)) if m else None
    names = declared(shader)
    if names:
        cols = {n: c for n, c in cols.items() if n in names} or cols
    base = rim = None
    for body, edge in PAIRS:
        if body in cols and edge in cols:
            base, rim = cols[body], cols[edge]
            break
    if base is None:
        base = next((cols[n] for n in BASE_NAMES if n in cols), None)
    if base is None:
        base = next((c for n, c in cols.items() if not n.startswith(("unity_", "_Emission", "_Spec"))), (0.8, 0.8, 0.8, 1))
    emis = cols.get("_EmissionColor", (0, 0, 0, 1))
    if rim is None:
        rim = next((c for n, c in cols.items() if RIM.search(n) and c is not base), None)
    texs = {n: guid_paths.get(g) for n, g in TEX.findall(text) if g}
    if names:
        texs = {n: t for n, t in texs.items() if n in names} or texs
    tex = next((texs[n] for n in TEX_NAMES if texs.get(n)), None) or next((t for t in texs.values() if t), None)
    sprite = bool(tex) and bool(SPRITE_HINT.search(text))
    return {"base": base, "emis": emis, "rim": rim, "tex": tex, "sprite": sprite, "shader": shader}


def render_sprite(look: dict, size: int = 160) -> Image.Image:
    """A particle or additive material: its texture tinted by the base colour, its coverage as the alpha."""
    try:
        t = Image.open(REPO / look["tex"]).convert("RGBA").resize((int(size * 0.9),) * 2)
    except Exception:  # noqa: BLE001
        return render_material({**look, "sprite": False, "tex": None}, size)
    a = np.asarray(t, dtype=float) / 255
    base = np.array(look["base"][:3], dtype=float); base = base / max(1.0, base.max())
    rgb, al = a[..., :3] * base, a[..., 3:4]
    if al.min() > 0.98:  # no alpha: treat brightness as coverage (additive textures)
        al = rgb.max(-1, keepdims=True)
    o = (size - t.width) // 2
    arr = np.zeros((size, size, 4), dtype=np.uint8)
    arr[o:o + t.height, o:o + t.width] = (np.clip(np.concatenate([rgb, al], -1), 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def render_material(look: dict, size: int = 160) -> Image.Image:
    """A lit sphere: base colour x texture (wrapped by longitude and latitude), key light, emission, a rim colour."""
    if look.get("sprite"):
        return render_sprite(look, size)
    yy, xx = np.mgrid[0:size, 0:size].astype(float)
    nx, ny = (xx - size / 2) / (size * 0.42), -(yy - size / 2) / (size * 0.42)
    nz = np.sqrt(np.clip(1 - nx ** 2 - ny ** 2, 0, 1))
    hdr = lambda c: np.array(c[:3], dtype=float)  # noqa: E731
    base = hdr(look["base"])
    peak = max(1.0, base.max())
    col = np.broadcast_to(base / peak, (size, size, 3)).copy()
    if look.get("tex"):
        try:
            t = Image.open(REPO / look["tex"]).convert("RGB").resize((256, 128))
            ta = np.asarray(t, dtype=float) / 255
            u = ((np.arctan2(nx, nz) / (2 * math.pi) + 0.5) * 255).astype(int) % 256
            v = ((0.5 - np.arcsin(np.clip(ny, -1, 1)) / math.pi) * 127).astype(int).clip(0, 127)
            col = col * ta[v, u]
        except Exception:  # noqa: BLE001  a texture PIL cannot read: colour only
            pass
    L = np.array([-0.45, 0.55, 0.7]); L /= np.linalg.norm(L)
    lam = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    spec = np.clip(nx * 0.0 + ny * 0.3 + nz * 0.95, 0, 1) ** 40 * 0.35
    out = col * (0.22 + 0.85 * lam)[..., None] + spec[..., None]
    out += np.clip(hdr(look["emis"]), 0, 4)[None, None, :] * 0.5
    if look.get("rim") is not None:
        r = hdr(look["rim"]); r = r / max(1.0, r.max())
        out += (1 - nz)[..., None] ** 2.5 * r[None, None, :] * 0.9
    out = np.clip(out, 0, 1)
    cover = np.clip((1 - np.sqrt(nx ** 2 + ny ** 2)) * size * 0.42 + 0.5, 0, 1)  # an anti-aliased edge
    img = np.concatenate([out, cover[..., None]], -1)
    return Image.fromarray((img * 255).astype(np.uint8), "RGBA")


def build_materials(out: Path) -> dict:
    import hud_icons
    gp = hud_icons.guid_paths()
    done = {}
    for p in sorted((REPO / "Assets").rglob("*.mat")):
        rel = str(p.relative_to(REPO))
        try:
            look = material_look(p.read_text(errors="replace"), gp)
            s = slug(rel)
            (out / "previews").mkdir(parents=True, exist_ok=True)
            render_material(look).save(out / "previews" / f"{s}.png", optimize=True)
            done[rel] = {"img": f"previews/{s}.png", "tex": look.get("tex"), "shader": look.get("shader")}
            if look.get("tex"):  # the texture itself, small, as PNG (the files are often .tga or .psd)
                try:
                    t = Image.open(REPO / look["tex"]).convert("RGBA")
                    t.thumbnail((128, 128))
                    t.save(out / "previews" / f"{s}-tex.png", optimize=True)
                    done[rel]["tx"] = f"previews/{s}-tex.png"
                except Exception:  # noqa: BLE001  PIL cannot read it: the sphere alone
                    pass
        except Exception as e:  # noqa: BLE001
            print(f"  skip {rel}: {str(e)[:80]}")
    return done


def index(out: Path = OUT) -> dict:
    """{repo path: {img, mesh?, tris?, shown?, tx?}} of what the last build wrote (the assets view reads it)."""
    p = out / "index.json"
    return json.loads(p.read_text()) if p.exists() else {}


def self_test() -> int:
    ok = True
    T = np.array([[[0, 0, 0], [1, 0, 0], [0, 1, 0]], [[0, 0, 0], [0, 1, 0], [0, 0, 1]], [[1e-9, 0, 0], [1, 0, 0], [0, 1, 0]]], float)
    V, tri = cluster(T, budget=10)
    good = len(tri) == 2 and len(V) == 4
    print(("  ok   " if good else "  FAIL ") + "welds a duplicate triangle away and keeps the rest")
    ok &= good
    big = np.random.default_rng(1).random((20000, 3, 3))
    V, tri = cluster(big, budget=500)
    good = len(tri) <= 500
    print(("  ok   " if good else "  FAIL ") + "coarsens a big mesh into the triangle budget")
    ok &= good
    im = render_material({"base": (1, 0, 0, 1), "emis": (0, 0, 0, 1), "rim": None, "tex": None})
    r, g, b, _ = im.getpixel((70, 70))
    good = r > g + 60 and r > b + 60 and im.getpixel((2, 2))[3] == 0
    print(("  ok   " if good else "  FAIL ") + "a red material renders a red sphere on a transparent plate")
    ok &= good
    return 0 if ok else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["build", "self-test"])
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--only", choices=["models", "materials"])
    a = ap.parse_args(argv)
    if a.cmd == "self-test":
        return self_test()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    idx = index(out)
    if a.only != "materials":
        m = build_models(out)
        idx.update(m)
        print(f"models: {len(m)} stills and meshes")
    if a.only != "models":
        m = build_materials(out)
        idx.update(m)
        print(f"materials: {len(m)} spheres")
    (out / "index.json").write_text(json.dumps(idx, indent=0, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
