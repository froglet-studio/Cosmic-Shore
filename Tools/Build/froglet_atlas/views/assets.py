"""Assets view: what the game is made of, read from the Unity YAML.

assets > Materials (grouped by the shader they use: each material's colours, numbers, textures, and the prefabs that
use it) ; assets > Shaders (Shader Graphs and .shader files, with the materials on each) ; assets > Models (FBX,
with the prefabs that place them) ; assets > Prefabs (by folder, with the materials and models in them).

Ids are `asset:<repo path>` (VIEWS.md section 2); `x` points at the Code Atlas file (`f:<path>`), so the card's
picture and the file open from the same place. Materials and prefabs are where the material-swap and asset-request
workbenches start (Docs/LoopAtlas/model/workbenches.yaml).
"""
import re

import froglet_atlas as fa

GUID = re.compile(r"guid: ([0-9a-f]{32})")
BUILTIN = "0000000000000000f000000000000000"
SHADER_NAME = re.compile(r'^\s*Shader\s+"([^"]+)"', re.M)
TEX = re.compile(r"^    - (\w+):\n        m_Texture: \{fileID: -?\d+(?:, guid: ([0-9a-f]{32}))?", re.M)
FLOAT = re.compile(r"^    - (\w+): (-?[\d.eE+-]+)$", re.M)
COLOR = re.compile(r"^    - (\w+): \{r: ([-\d.eE]+), g: ([-\d.eE]+), b: ([-\d.eE]+), a: ([-\d.eE]+)\}", re.M)
SKIP_PROPS = re.compile(r"^(unity_|_QueueControl|_QueueOffset|_Surface$|_Blend$|_SrcBlend|_DstBlend|_ZWrite|_Cull$|"
                        r"_AlphaClip$|_AlphaToMask|_ReceiveShadows|_CastShadows|_WorkflowMode|_BlendModePreserveSpecular|"
                        r"_SpecularHighlights|_EnvironmentReflections|_GlossyReflections|_SrcBlendAlpha|_DstBlendAlpha|"
                        r"_XRMotionVectorsPass|_AddPrecomputedVelocity)")
KINDS = {"material": {"label": "Material", "color": "#e66fb2", "shape": "hex"},
         "shader": {"label": "Shader", "color": "#a978f2", "shape": "hex"},
         "model": {"label": "Model", "color": "#4fc1c6", "shape": "hex"},
         "prefab": {"label": "Prefab", "color": "#f39a4f", "shape": "hex"},
         "group": {"label": "Group"}}


def hexcol(r, g, b):
    """An HDR colour as #rrggbb (clamped), plus its intensity when it is brighter than 1."""
    vals = [float(r), float(g), float(b)]
    peak = max(vals + [1.0])
    c = "#" + "".join(f"{max(0, min(255, round(v / peak * 255))):02x}" for v in vals)
    return c if peak <= 1.0001 else f"{c} ×{peak:.1f}"


def build(ctx):
    v = fa.View("assets", "Assets", "assets", order=35, root_name="What the game is made of",
                blurb="Materials, shaders, models and prefabs from the Unity files: what each looks like, what it is "
                      "made of and where it is used. Start a material swap or an asset request from a card.",
                kinds=KINDS, rels={"uses": "Made with", "usedBy": "Used by", "code": "Files"},
                src=["Assets/**/*.mat", "Assets/**/*.shadergraph", "Assets/**/*.shader", "Assets/**/*.fbx",
                     "Assets/**/*.prefab"], color="#e66fb2")
    assets = ctx.repo / "Assets"
    if not assets.exists():
        return v
    # every guid to its asset path, from the .meta files
    guid = {}
    for meta in assets.rglob("*.meta"):
        try:
            head = meta.read_text(errors="replace")[:400]
        except OSError:
            continue
        m = GUID.search(head)
        if m:
            guid[m.group(1)] = ctx.rel(meta)[:-5]

    def aid(path):
        return f"asset:{path}"

    def short(path):
        return path.rsplit("/", 1)[-1].rsplit(".", 1)[0]

    def folder(path):
        parts = path.split("/")
        return "/".join(parts[1:3]) if len(parts) > 3 else (parts[1] if len(parts) > 2 else "Assets")

    v.add("assets/materials", "group", "Materials, by shader", "assets",
          d="Every .mat, grouped by the shader it uses, so materials that can stand in for each other sit together.")
    v.add("assets/shaders", "group", "Shaders", "assets", d="Shader Graphs and hand-written shaders.")
    v.add("assets/models", "group", "Models", "assets", d="FBX models, with the prefabs that place them.")
    v.add("assets/prefabs", "group", "Prefabs", "assets", d="Prefabs by folder, with what they are made of.")

    # shaders
    shader_name = {}
    for p in sorted(list(assets.rglob("*.shadergraph")) + list(assets.rglob("*.shader"))):
        rel = ctx.rel(p)
        name = short(rel)
        if p.suffix == ".shader":
            m = SHADER_NAME.search(p.read_text(errors="replace")[:2000])
            if m:
                name = m.group(1)
        shader_name[rel] = name
        v.add(aid(rel), "shader", name, v.bucket("assets/shaders", "f/" + fa.slug(folder(rel)), folder(rel)),
              path=rel, x=[f"f:{rel}"], f=[["Kind", "Shader Graph" if p.suffix == ".shadergraph" else "Shader"],
                                          ["File", rel]], tg=[name, "shader"])

    # models
    for p in sorted(x for x in assets.rglob("*") if x.suffix.lower() == ".fbx"):
        rel = ctx.rel(p)
        v.add(aid(rel), "model", short(rel), v.bucket("assets/models", "f/" + fa.slug(folder(rel)), folder(rel)),
              path=rel, x=[f"f:{rel}"], m={"kb": round(p.stat().st_size / 1024)},
              f=[["File", rel], ["Size", f"{p.stat().st_size / 1024:,.0f} KB"]], tg=[short(rel), "model"])

    # materials
    for p in sorted(assets.rglob("*.mat")):
        rel = ctx.rel(p)
        text = p.read_text(errors="replace")
        sm = re.search(r"m_Shader: \{fileID: -?\d+(?:, guid: ([0-9a-f]{32}))?", text)
        sg = sm.group(1) if sm else None
        spath = guid.get(sg) if sg else None
        sname = shader_name.get(spath) or ("Built-in shader" if sg == BUILTIN else (short(spath) if spath else ("A package shader (URP or other)" if sg else "No shader")))
        facts = [["Shader", sname]]
        cols = [(n, hexcol(r, g, b)) for n, r, g, b, _ in COLOR.findall(text) if not SKIP_PROPS.match(n)]
        facts += [[n.lstrip("_"), c] for n, c in cols[:12]]
        floats = [(n, x) for n, x in FLOAT.findall(text) if not SKIP_PROPS.match(n)]
        facts += [[n.lstrip("_"), x] for n, x in floats[:14]]
        texs = []
        for n, tg in TEX.findall(text):
            if tg and tg in guid and not SKIP_PROPS.match(n):
                texs.append(guid[tg])
                facts.append([n.lstrip("_"), guid[tg].rsplit("/", 1)[-1]])
        facts.append(["File", rel])
        gid = v.bucket("assets/materials", "s/" + fa.slug(sname), sname, d=f"Materials on {sname}.")
        v.add(aid(rel), "material", short(rel), gid, path=rel, x=[f"f:{rel}"], f=facts,
              d=f"A material on {sname}" + (f", {len(cols)} colours" if cols else "") +
                (f", {len(texs)} textures" if texs else "") + ".",
              m={"colours": len(cols), "textures": len(texs)}, tg=[short(rel), sname, "material"])
        if spath and v.has(aid(spath)):
            v.rel(aid(rel), "uses", aid(spath))
        if texs:
            v.rel(aid(rel), "code", [f"f:{t}" for t in texs], reverse=False)

    # prefabs: what they are made of (materials, models) and so where each material and model is used
    for p in sorted(assets.rglob("*.prefab")):
        rel = ctx.rel(p)
        try:
            text = p.read_text(errors="replace")
        except OSError:
            continue
        used = []
        for g in dict.fromkeys(GUID.findall(text)):
            t = guid.get(g)
            if t and (t.endswith(".mat") or t.lower().endswith(".fbx")) and v.has(aid(t)):
                used.append(aid(t))
        mats = sum(1 for u in used if u.endswith(".mat"))
        v.add(aid(rel), "prefab", short(rel), v.bucket("assets/prefabs", "f/" + fa.slug(folder(rel)), folder(rel)),
              path=rel, x=[f"f:{rel}"], m={"materials": mats, "models": len(used) - mats},
              f=[["File", rel], ["Materials", str(mats)], ["Models", str(len(used) - mats)]], tg=[short(rel), "prefab"])
        if used:
            v.rel(aid(rel), "uses", used)
    return v
