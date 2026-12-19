"""Import a FigJam board into an editable atlas flow chart (Docs/LoopAtlas/flows/<slug>.yaml).

A flow chart in the atlas is the board itself, not a link to it: every shape, sticky, text, section and connector with
its position, size, shape and fill, so the flow editor (flows.html) draws it the way FigJam did and people edit it
there from then on. The importer reads two things a Claude session can get from the Figma connector:

  1. the board's node tree, from `get_figjam` (fileKey, nodeId 0:1): XML-like text with ids, kinds, shapes, text,
     positions (section children are relative to their section, group children are not) and connector end points;
  2. a screenshot of the whole page (`get_screenshot`, nodeId 0:1, `enableBase64Response`): the tree carries no
     colours, so each shape's fill is sampled from the picture at the shape's place.

    python3 Tools/Build/froglet_atlas/import_figjam.py <tree.txt> --png <page.png> --slug <slug> --name "<name>" \
        --key <fileKey> [--first YYYY-MM-DD --last YYYY-MM-DD] [--out Docs/LoopAtlas/flows/<slug>.yaml]

Re-importing a board that people already edited in the atlas overwrites their edits: the atlas copy is the source of
truth once imported (FigJam is retired for it), so run this once per board. `--keep` merges instead: nodes and edges
already in the flow keep their text, place and links; only nodes the flow lacks are added.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from datetime import date
from pathlib import Path

TOK = re.compile(r'<(/?)([a-z-]+)((?:\s+[a-zA-Z-]+="[^"]*")*)\s*(/?)>|([^<]+)', re.S)
ATTR = re.compile(r'([a-zA-Z-]+)="([^"]*)"')

# FigJam's own palette (shape fills and stickies), by the name FigJam gives it. The sampled colour snaps to the
# nearest entry, so the flow names colours the way a FigJam user would and a re-sample never drifts by a pixel.
PALETTE = {
    "gray": "#757575", "light-gray": "#d9d9d9", "lighter-gray": "#e6e6e6", "white": "#ffffff", "black": "#1e1e1e",
    "red": "#f24822", "light-red": "#ffc7c2", "orange": "#ff9e42", "light-orange": "#ffe0c2",
    "yellow": "#ffcd29", "light-yellow": "#ffecbd", "lime": "#a5e86b", "green": "#66d575", "light-green": "#cdf4d3",
    "dark-green": "#14ae5c", "teal": "#5ad8cc", "light-teal": "#c6faf6", "blue": "#3dadff", "light-blue": "#c2e5ff",
    "deep-blue": "#0d99ff", "violet": "#874fff", "light-violet": "#dcccff", "pink": "#ff24bd", "light-pink": "#ffc2ec",
    "section-gray": "#f5f5f5", "medium-gray": "#b3b3b3",
}
STICKY = {"STICKY_RED": "light-red", "STICKY_ORANGE": "light-orange", "STICKY_YELLOW": "light-yellow",
          "STICKY_GREEN": "light-green", "STICKY_TEAL": "light-teal", "STICKY_BLUE": "light-blue",
          "STICKY_VIOLET": "light-violet", "STICKY_PINK": "light-pink", "STICKY_GRAY": "light-gray",
          "STICKY_WHITE": "white"}


def parse(src: str) -> tuple[list[dict], list[dict]]:
    """The node tree as absolute-position nodes and connector edges."""
    stack = [{"id": None, "x": 0.0, "y": 0.0}]
    nodes: list[dict] = []
    edges: list[dict] = []
    open_text = None
    for m in TOK.finditer(src):
        close, tag, attrs, selfclose, text = m.groups()
        if text is not None:
            if open_text is not None and text.strip():
                open_text["t"] = (open_text.get("t", "") + html.unescape(text)).strip()
            continue
        if close:
            stack.pop()
            open_text = None
            continue
        a = {k: html.unescape(v) for k, v in ATTR.findall(attrs)}
        parent = stack[-1]
        if tag == "connector":
            edges.append({"id": a["id"], "a": a.get("connectorStart"), "b": a.get("connectorEnd"),
                          "ca": a.get("connectorStartCap", "NONE"), "cb": a.get("connectorEndCap", "NONE")})
            node = {"id": a["id"], "x": parent["x"], "y": parent["y"]}
        else:
            x = parent["x"] + float(a.get("x", 0) or 0)
            y = parent["y"] + float(a.get("y", 0) or 0)
            node = {"id": a.get("id"), "tag": tag, "x": x, "y": y, "w": float(a.get("width", 0) or 0),
                    "h": float(a.get("height", 0) or 0), "in": parent["id"]}
            if tag == "shape-with-text":
                node["s"] = a.get("name") or "SQUARE"
            elif tag == "sticky":
                node["s"] = "STICKY"
                node["fill"] = STICKY.get(a.get("color", ""), "light-yellow")
                if a.get("author"):
                    node["by"] = a["author"]
            elif tag == "text":
                node["s"] = "TEXT"
                node["t"] = a.get("name", "")
            elif tag in ("section", "frame"):
                node["name"] = a.get("name", "")
            if a.get("hidden") == "true":
                node["hidden"] = True
            if tag != "canvas":
                nodes.append(node)
            open_text = node if tag in ("shape-with-text", "sticky") else None
            if tag == "frame":  # a FigJam group: its children keep their parent's frame of reference
                node = dict(node, x=parent["x"], y=parent["y"])
        if not selfclose:
            stack.append(node)
    return nodes, edges


def snap(rgb: tuple[int, int, int]) -> str:
    def d(hexc: str) -> int:
        r, g, b = int(hexc[1:3], 16), int(hexc[3:5], 16), int(hexc[5:7], 16)
        return (r - rgb[0]) ** 2 + (g - rgb[1]) ** 2 + (b - rgb[2]) ** 2
    return min(PALETTE, key=lambda k: d(PALETTE[k]))


def sample_fills(nodes: list[dict], png: Path, origin: tuple[float, float] | None = None,
                 scale: float | None = None) -> None:
    """Fill each shape and section with the colour the screenshot shows at its place.

    The screenshot covers the page's bounds, which are the nodes' bounds unless something the tree does not list
    (a drawn line, a connector's elbow) reaches further: then pass `origin`, the page point at the picture's top left.
    """
    from collections import Counter
    from PIL import Image
    im = Image.open(png).convert("RGB")
    W, H = im.size
    px = im.load()
    shown = [n for n in nodes if not n.get("hidden")]
    x0 = min(n["x"] for n in shown)
    y0 = min(n["y"] for n in shown)
    x1 = max(n["x"] + n["w"] for n in shown)
    y1 = max(n["y"] + n["h"] for n in shown)
    if origin:
        x0, y0 = origin
    sc = scale or min(W / max(1.0, x1 - x0), H / max(1.0, y1 - y0))

    def mode(box: tuple[float, float, float, float], skip_dark: bool) -> tuple[int, int, int] | None:
        c: Counter = Counter()
        bx0, by0, bx1, by1 = (int((box[0] - x0) * sc), int((box[1] - y0) * sc),
                              int((box[2] - x0) * sc), int((box[3] - y0) * sc))
        step = max(1, (bx1 - bx0) // 24)
        for i in range(max(0, bx0), min(W, bx1 + 1), step):
            for j in range(max(0, by0), min(H, by1 + 1), step):
                r, g, b = px[i, j]
                if skip_dark and r + g + b < 200:
                    continue
                c[(r // 4 * 4, g // 4 * 4, b // 4 * 4)] += 1
        return c.most_common(1)[0][0] if c else None

    for n in nodes:
        if n.get("fill") or n["tag"] == "text" or n.get("hidden"):
            continue
        x, y, w, h = n["x"], n["y"], n["w"], n["h"]
        s = n.get("s")
        if n["tag"] in ("section",):
            box = (x + w * 0.02, y + h * 0.5, x + w * 0.06, y + h * 0.9)  # the edge strip, clear of content
        elif n["tag"] == "frame":
            continue
        elif s in ("TRIANGLE_UP",):
            box = (x + w * 0.35, y + h * 0.62, x + w * 0.65, y + h * 0.9)
        elif s in ("TRIANGLE_LEFT", "TRIANGLE_RIGHT", "CHEVRON"):
            box = (x + w * 0.4, y + h * 0.4, x + w * 0.6, y + h * 0.6)
        elif s in ("STAR", "HEXAGON", "OCTAGON", "ELLIPSE", "SHIELD", "SPEECH_BUBBLE"):
            box = (x + w * 0.3, y + h * 0.15, x + w * 0.7, y + h * 0.85)
        else:
            box = (x + w * 0.08, y + h * 0.08, x + w * 0.92, y + h * 0.92)
        rgb = mode(box, skip_dark=True)
        if rgb is None:
            rgb = mode(box, skip_dark=False)
        if rgb is not None:
            n["fill"] = snap(rgb)


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def to_flow(nodes: list[dict], edges: list[dict], args) -> dict:
    ids = {n["id"] for n in nodes}
    sections, items = [], []
    for n in nodes:
        r = lambda v: round(v, 1)
        if n["tag"] in ("section", "frame"):
            sec = {"id": n["id"], "name": n.get("name", ""), "x": r(n["x"]), "y": r(n["y"]), "w": r(n["w"]),
                   "h": r(n["h"])}
            if n["tag"] == "frame":
                sec["group"] = True
            if n.get("fill"):
                sec["fill"] = n["fill"]
            if n["in"] not in (None, "0:1"):
                sec["in"] = n["in"]
            sections.append(sec)
            continue
        it = {"id": n["id"], "s": n["s"], "t": n.get("t", ""), "x": r(n["x"]), "y": r(n["y"]), "w": r(n["w"]),
              "h": r(n["h"])}
        if n.get("fill"):
            it["fill"] = n["fill"]
        if n["in"] not in (None, "0:1"):
            it["in"] = n["in"]
        if n.get("hidden"):
            it["hidden"] = True
        if n.get("by"):
            it["by"] = n["by"]
        items.append(it)
    out_edges = []
    for e in edges:
        if e["a"] not in ids or e["b"] not in ids or e["a"] == e["b"]:
            continue  # an end left loose on the canvas: FigJam draws it to a point we do not have
        cap = {("NONE", "NONE"): "none", ("NONE", "ARROW_LINES"): "end", ("ARROW_LINES", "NONE"): "start"}.get(
            (e["ca"], e["cb"]), "both")
        ed = {"id": e["id"], "a": e["a"], "b": e["b"]}
        if cap != "end":
            ed["cap"] = cap
        out_edges.append(ed)
    flow = {
        "schema": 1,
        "id": args.slug,
        "name": args.name,
        "section": "planning",
        "origin": {"tool": "figjam", "key": args.key, "url": f"https://www.figma.com/board/{args.key}",
                   "authored": [args.first, args.last], "imported": date.today().isoformat(),
                   "note": "Recreated from the FigJam board. The atlas copy is the one to edit; FigJam is retired for it."},
        "sections": sections,
        "nodes": items,
        "edges": out_edges,
    }
    return flow


from flows import dump  # noqa: E402  one writer for every chart (flows.py)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("tree")
    ap.add_argument("--png")
    ap.add_argument("--slug")
    ap.add_argument("--name", required=True)
    ap.add_argument("--key", required=True)
    ap.add_argument("--first")
    ap.add_argument("--last")
    ap.add_argument("--out")
    ap.add_argument("--keep", action="store_true")
    ap.add_argument("--origin", help="x,y: the page point at the screenshot's top left, when the nodes do not reach it")
    ap.add_argument("--scale", type=float, help="screenshot pixels per page unit (width / the page width Figma reports)")
    args = ap.parse_args(argv)
    args.slug = args.slug or slugify(args.name)
    nodes, edges = parse(Path(args.tree).read_text(encoding="utf-8"))
    if args.png:
        sample_fills(nodes, Path(args.png), tuple(float(v) for v in args.origin.split(",")) if args.origin else None,
                     args.scale)
    flow = to_flow(nodes, edges, args)
    out = Path(args.out or f"Docs/LoopAtlas/flows/{args.slug}.yaml")
    if args.keep and out.exists():
        import yaml
        old = yaml.safe_load(out.read_text(encoding="utf-8"))
        for k in ("sections", "nodes", "edges"):
            have = {r["id"] for r in old.get(k, [])}
            old[k] = old.get(k, []) + [r for r in flow[k] if r["id"] not in have]
        flow = old
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(dump(flow), encoding="utf-8")
    print(f"{out}: {len(flow['sections'])} sections, {len(flow['nodes'])} nodes, {len(flow['edges'])} edges")
    return 0


if __name__ == "__main__":
    sys.exit(main())
