"""Assets view: what the game is made of, read from the Unity YAML.

assets > Materials (grouped by the shader they use: each material's colours, numbers, textures, and the prefabs that
use it) ; assets > Shaders (Shader Graphs and .shader files, with the materials on each) ; assets > Models (FBX,
with the prefabs that place them) ; assets > Prefabs (by folder, with the materials and models in them).

Models carry `img` (a still) and `mesh` (a light 3D mesh the card turns and zooms); materials carry `img` (a lit
sphere, or a sprite for particle materials) and `tx` (their texture), when `asset_previews.py build` has run.

Ids are `asset:<repo path>` (VIEWS.md section 2); `x` points at the Code Atlas file (`f:<path>`), so the card's
picture and the file open from the same place. Materials and prefabs are where the material-swap and asset-request
workbenches start (Docs/LoopAtlas/model/workbenches.yaml).
"""
import json
import re

import froglet_atlas as fa

# stills, 3D meshes and material previews from Tools/Build/asset_previews.py (gitignored; read as data, so CI and the
# check need neither numpy nor PIL)
PREVIEWS = fa.ATLAS / "previews-out" / "index.json"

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
         "icon": {"label": "Icon", "color": "#dfe6f0", "shape": "hex"},
         "kit": {"label": "A vessel's assets", "color": "#4fc1c6"},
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

    pv = json.loads(PREVIEWS.read_text()) if PREVIEWS.exists() else {}
    if not pv:
        print("  assets: no previews (run `python3 Tools/Build/asset_previews.py build` before publishing)")

    # models
    for p in sorted(x for x in assets.rglob("*") if x.suffix.lower() == ".fbx"):
        rel = ctx.rel(p)
        look = pv.get(rel) or {}
        facts = [["File", rel], ["Size", f"{p.stat().st_size / 1024:,.0f} KB"]]
        if look.get("tris"):
            facts.append(["Triangles", f"{look['tris']:,}" + (f" (viewer shows {look['shown']:,})" if look.get("shown") and look["shown"] < look["tris"] else "")])
        extra = {k: look[k] for k in ("img", "mesh") if look.get(k)}
        v.add(aid(rel), "model", short(rel), v.bucket("assets/models", "f/" + fa.slug(folder(rel)), folder(rel)),
              path=rel, x=[f"f:{rel}"], m={"kb": round(p.stat().st_size / 1024)},
              f=facts, tg=[short(rel), "model"], **extra)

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
        extra = {k: (pv.get(rel) or {})[k] for k in ("img", "tx") if (pv.get(rel) or {}).get(k)}
        v.add(aid(rel), "material", short(rel), gid, path=rel, x=[f"f:{rel}"], f=facts, **extra,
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
    # icons: every ability-row icon, drawn from its own PNG, with the HUD that binds it
    import sys
    sys.path.insert(0, str(ctx.repo / "Tools" / "Build"))
    try:
        import hud_icons
        hud = hud_icons.icons()
    except Exception:  # noqa: BLE001  the view still builds without the HUD reader
        hud_icons, hud = None, {}
    bound = {}
    for h, row in hud.items():
        for el, x in row.items():
            for pth in [x.get("sprite"), x.get("upgraded")] + list(x.get("parts") or []):
                if pth:
                    bound.setdefault(pth, []).append((h, el, x["prefab"]))
    v.add("assets/icons", "group", "Icons", "assets", d="Every ability-row icon, and the icons the HUDs bind from elsewhere.")
    pngs = sorted(p for p in (assets / "_Graphics/Icons/AbilityIcons").rglob("*.png")) if (assets / "_Graphics/Icons/AbilityIcons").exists() else []
    extra = [ctx.repo / pth for pth in bound if "/AbilityIcons/" not in pth and (ctx.repo / pth).exists()]
    for p in pngs + extra:
        rel = ctx.rel(p)
        hull = rel.split("/AbilityIcons/", 1)[1].split("/", 1)[0] if "/AbilityIcons/" in rel else "Bound from elsewhere"
        uses = bound.get(rel, [])
        facts = [["Shown for", ", ".join(f"{h} {el}" for h, el, _ in uses) or "nothing binds it"], ["File", rel]]
        if "PLACEHOLDER" in rel:
            facts.insert(0, ["Status", "placeholder art"])
        rec = v.add(aid(rel), "icon", short(rel), v.bucket("assets/icons", "h/" + fa.slug(hull), hull), path=rel,
                    x=[f"f:{rel}"], img="icons/" + rel[len("Assets/"):], f=facts, tg=[short(rel), hull, "icon"],
                    st="unbound" if not uses else ("borrowed" if any(f"/AbilityIcons/{h}/" not in rel for h, _, _ in uses) else None),
                    d=("The HUD shows it for " + ", ".join(f"the {h}'s {el}" for h, el, _ in uses) + ".") if uses else
                      "No HUD binds it: unused, or a part a view swaps in by name.")
        for _, _, pf in uses:
            if v.has(aid(pf)):
                v.rel(aid(pf), "uses", aid(rel))
    v.status.update({"unbound": "#9aa7b8", "borrowed": "#f7c948"})
    # a vessel's assets, together: its prefab, HUD, ability map and icons, so each is inspected where it is used
    v.add("assets/kits", "group", "By vessel", "assets", d="Everything one vessel is made of, in one place.")
    for vp in sorted((assets / "_Prefabs/Spacevessels").glob("*.prefab")) if (assets / "_Prefabs/Spacevessels").exists() else []:
        name = vp.stem
        h = hud_icons.hud_of_vessel(name) if hud_icons else None
        ids = [aid(ctx.rel(vp))]
        row = hud.get(h) or {}
        hp = next((x["prefab"] for x in row.values()), None)
        if hp:
            ids.append(aid(hp))
        for el in ("Charge", "Mass", "Space", "Time", "Omni"):
            x = row.get(el) or {}
            ids += [aid(pth) for pth in [x.get("sprite"), x.get("upgraded")] + list(x.get("parts") or []) if pth]
        ids = [i for i in dict.fromkeys(ids) if v.has(i)]
        if len(ids) < 2:
            continue
        kid = f"kit:{name}"
        v.add(kid, "kit", name, "assets/kits", x=[f"V:{name}"], tg=[name],
              d=f"What the {name} is made of: its prefab, its HUD and the icons the HUD and the Hangar show.")
        v.rel(kid, "uses", ids, reverse=False)
    return v
