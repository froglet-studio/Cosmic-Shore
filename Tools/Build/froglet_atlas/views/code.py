"""Code view: the Code Atlas build (Docs/LoopAtlas/code-out/, `code_atlas.py build`) as one view of the atlas.

Its records are the Code Atlas shards, published beside the page as `code/`; this generator only writes the manifest.
It also turns the code index into lenses every other view can use (lines per file reach loops, vessels and docs
through their `path` and `code` relations).
"""
import froglet_atlas as fa

KINDS = {
    "root": "The whole codebase", "dir": "Folder", "cs": "C# file", "md": "Doc", "asset": "Asset", "prefab": "Prefab",
    "unity": "Scene", "type": "Type", "member": "Member", "go": "GameObject", "comp": "Component",
    "pi": "Prefab instance", "sec": "Doc section", "img": "Picture", "ns": "Namespace", "loop": "Loop",
    "group": "Group",
}
COLORS = {"dir": "#9aa7b8", "cs": "#58b4f0", "md": "#f7c948", "asset": "#5bd38a", "prefab": "#a978f2",
          "unity": "#e478c0", "type": "#4fc1c6", "member": "#6c8cff", "img": "#f39a4f", "loop": "#4fc1c6"}


def build(ctx):
    idx = ctx.code_index()
    v = fa.View("code", "Code", "code", order=20, root_name="The whole codebase",
                blurb="The Code Atlas: every folder, file, type, member, asset, prefab, scene and serialized value.",
                kinds={k: {"label": lbl, **({"color": COLORS[k]} if k in COLORS else {})} for k, lbl in KINDS.items()},
                rels={"code": "Code", "loops": "Loops", "base": "Base", "derived": "Derived", "type": "Type",
                      "usedBy": "Used by", "uses": "Uses", "refs": "Refers to", "refBy": "Referred to by",
                      "script": "Script", "instances": "Instances", "mentions": "Mentions",
                      "mentionedBy": "Mentioned by"},
                src=["Docs/LoopAtlas/code-out/ (Tools/Build/code_atlas.py)"], color="#58b4f0")
    v.external = {"shards": (idx or {}).get("shards", 0), "file": "code/" + (idx or {}).get("shardFile", "{n}.gz.txt")
                  .replace("{n}", "shards/{n}"), "hash": "fnv1a32", "format": "code-atlas", "index": "code/index.json"}
    if not idx:
        v.external_meta = {"missing": "Run `python3 Tools/Build/code_atlas.py build --strict` first."}
        return v
    v.external_meta = {"nodes": idx.get("nodes"), "values": idx.get("values"), "codeKinds": idx.get("kinds")}
    # lenses from the repo itself: lines and file counts per folder and file (cheap, no shards needed)
    lines, files = {}, {}
    exts = (".cs", ".md", ".py", ".shader", ".hlsl", ".asset", ".prefab", ".unity", ".json", ".yaml", ".yml")
    for top in ("Assets", "Docs", "Tools", "Port", ".claude", ".github"):
        for p in ctx.files(top):
            if not p.is_file() or not p.name.endswith(exts) or "/Plugins/" in str(p) or "/ThirdParty" in str(p):
                continue
            rel = ctx.rel(p)
            try:
                n = sum(1 for _ in p.open("rb"))
            except OSError:
                continue
            if p.suffix in (".asset", ".prefab", ".unity") and n > 20000:
                n = 20000  # baked meshes and huge scenes would drown every other number
            lines["f:" + rel] = n
            parts = rel.split("/")
            for i in range(1, len(parts)):
                d = "d:" + "/".join(parts[:i])
                lines[d] = lines.get(d, 0) + n
                files[d] = files.get(d, 0) + 1
    v.lens_add("lines", "Lines", lines, unit="lines", rollup="none", scale="sqrt",
               src="line counts of first-party files (assets capped at 20,000)")
    v.lens_add("files", "Files", files, unit="files", rollup="none", scale="sqrt")
    v.lens = "lines"
    return v
