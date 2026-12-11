"""File packs for the map artifact (artifact build only).

The claude.ai artifact that serves the map holds at most 512 files. The Code Atlas alone is ~280 small files (record
shards and inspection-window pictures), so the artifact build ships them inside a few pack files instead:

    packs.json                       {"v": 1, "packs": {"packs/code-shards-00.json": ["code/shards/000.gz.txt", ...]}}
    packs/<group>-<nn>.json          {"code/shards/000.gz.txt": {"t": "<text>"}, "code/views/m/000.webp": {"b": "<base64>", "m": "image/webp"},
                                      "full/0.json": {"z": "<base64 of gzip>", "m": "application/json"}}

Every page carries a small loader (the "File packs" script at the top of froglet.template.html and atlas.template.html)
that answers fetch() and <img src> for a packed path from its pack, and sends everything else to the network. A site
without packs.json (`froglet_atlas build --web`, our own servers) is unchanged: nothing is packed there.

Only files that this build owns outright are packed (code/, full/, meshes.json, and the history views people/time): a packed path is always answered from its pack, so a
path that another session republishes as a loose file must never be packed.
"""
from __future__ import annotations

import base64
import gzip
import json
import mimetypes
from pathlib import Path

# (folder or file under the page, pack group name, target bytes per pack, gzip). Shards are fetched lazily one at a
# time, so their packs stay small enough that opening one costs about a second on a phone. The artifact also holds at
# most 256 MiB, so the model viewer's full meshes (JSON, ~38 MB) ship gzipped (~14 MB), one pack per file.
GROUPS = (
    ("code/shards", "code-shards", 1_400_000, False),
    ("code/views", "code-views", 1_400_000, False),
    ("full", "full", 1, True),
    ("meshes.json", "meshes", 1, True),
)
# Views that only the history build writes (Docs/LoopAtlas/HISTORY.md): their records and lenses (~55 MB of JSON)
# ship gzipped. Nobody else publishes these paths, so packing them is safe.
HISTORY_VIEWS = ("people", "time")


def history_groups(html_dir: Path) -> tuple:
    """Pack groups for the history views' files, read from views/atlas.json (one gzipped pack per file)."""
    html_dir = Path(html_dir)
    try:
        idx = json.loads((html_dir / "views" / "atlas.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ()
    out = []
    for v in idx.get("views", []):
        if v.get("id") in HISTORY_VIEWS and (html_dir / "views" / v["id"]).is_dir():
            out.append((f"views/{v['id']}", f"hist-{v['id']}", 1, True))
    for lens in idx.get("lenses", []):
        if lens.get("view") in HISTORY_VIEWS and (html_dir / lens["file"]).is_file():
            out.append((lens["file"], f"hist-lens-{lens['id']}", 1, True))
    return tuple(out)


TEXT = {".json", ".txt", ".svg", ".js", ".css", ".html", ".md"}


def _entry(f: Path, gz: bool = False) -> dict:
    if gz:  # gzip then base64: the page inflates it with DecompressionStream
        mime = "application/json" if f.suffix.lower() == ".json" else (mimetypes.guess_type(f.name)[0] or "application/octet-stream")
        return {"z": base64.b64encode(gzip.compress(f.read_bytes(), 9, mtime=0)).decode("ascii"), "m": mime}
    if f.suffix.lower() in TEXT:
        return {"t": f.read_text(encoding="utf-8")}
    mime = mimetypes.guess_type(f.name)[0] or ("image/webp" if f.suffix.lower() == ".webp" else "application/octet-stream")
    return {"b": base64.b64encode(f.read_bytes()).decode("ascii"), "m": mime}


def pack(html_dir: Path, groups=GROUPS) -> dict:
    """Move the files of each group into packs/<group>-<nn>.json and write packs.json. Returns the manifest."""
    html_dir = Path(html_dir)
    out = html_dir / "packs"
    for old in out.glob("*.json") if out.exists() else []:
        old.unlink()
    manifest: dict = {"v": 1, "packs": {}}
    for folder, name, target, gz in groups:
        src = html_dir / folder
        if src.is_symlink():
            raise SystemExit(f"packs: {src} is a symlink; copy it into the page folder before packing")
        files = [src] if src.is_file() else sorted(p for p in src.rglob("*") if p.is_file()) if src.is_dir() else []
        if not files:
            continue
        files = [f for f in files if f.name != "view.json"]  # a view's manifest stays loose: atlas.json points at it
        chunk: dict = {}
        size = 0
        n = 0

        def flush():
            nonlocal chunk, size, n
            if not chunk:
                return
            out.mkdir(parents=True, exist_ok=True)
            pf = f"packs/{name}-{n:02d}.json"
            (html_dir / pf).write_text(json.dumps(chunk, separators=(",", ":")), encoding="utf-8")
            manifest["packs"][pf] = list(chunk)
            chunk, size, n = {}, 0, n + 1

        for f in files:
            rel = f.relative_to(html_dir).as_posix()
            e = _entry(f, gz)
            sz = len(e.get("t") or e.get("b") or e.get("z") or "")
            if chunk and size + sz > target:
                flush()
            chunk[rel] = e
            size += sz
        flush()
        for f in files:
            f.unlink()
        if not src.exists():
            print(f"packed {folder} into packs/{name}-00.json" + (" (gzip)" if gz else ""))
            continue
        for d in sorted((p for p in src.rglob("*") if p.is_dir()), key=lambda p: -len(p.parts)):
            if not any(d.iterdir()):
                d.rmdir()
        if src.exists() and not any(src.iterdir()):
            src.rmdir()
        total = sum(len(v) for k, v in manifest["packs"].items() if k.startswith(f"packs/{name}-"))
        print(f"packed {total} files of {folder}/ into {n} packs/{name}-<nn>.json" + (" (gzip)" if gz else ""))
    (html_dir / "packs.json").write_text(json.dumps(manifest, separators=(",", ":")), encoding="utf-8")
    return manifest


def self_test() -> list[str]:
    """Pack a tiny tree and read it back."""
    import tempfile
    errs = []
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        (d / "code" / "shards").mkdir(parents=True)
        (d / "code" / "views" / "m").mkdir(parents=True)
        for i in range(5):
            (d / "code" / "shards" / f"{i:03d}.gz.txt").write_text("H4s" + "x" * 400, encoding="utf-8")
        (d / "code" / "views" / "m" / "000.webp").write_bytes(b"RIFF\x00\x01webp")
        (d / "meshes.json").write_text('{"a":[1,2,3]}', encoding="utf-8")
        m = pack(d, (("code/shards", "s", 1000, False), ("code/views", "v", 1000, False), ("meshes.json", "m", 1, True)))
        paths = [p for v in m["packs"].values() for p in v]
        if sorted(paths) != sorted([f"code/shards/{i:03d}.gz.txt" for i in range(5)] + ["code/views/m/000.webp", "meshes.json"]):
            errs.append(f"packs: wrong paths {paths}")
        if len([k for k in m["packs"] if k.startswith("packs/s-")]) < 2:
            errs.append("packs: target size not honoured")
        if (d / "code" / "shards").exists():
            errs.append("packs: packed files left behind")
        v = json.loads((d / "packs" / "v-00.json").read_text())["code/views/m/000.webp"]
        if base64.b64decode(v["b"]) != b"RIFF\x00\x01webp" or v["m"] != "image/webp":
            errs.append("packs: binary entry does not round-trip")
        z = json.loads((d / "packs" / "m-00.json").read_text())["meshes.json"]
        if gzip.decompress(base64.b64decode(z["z"])) != b'{"a":[1,2,3]}' or (d / "meshes.json").exists():
            errs.append("packs: gzip entry does not round-trip, or the packed file was left behind")
    return errs
