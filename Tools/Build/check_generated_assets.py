#!/usr/bin/env python3
"""Audit every Unity asset added or changed since a base ref, against the COMPILED code.

WHY THIS EXISTS
    The Tools/Build/author_*.py generators write prefabs, ScriptableObjects, spawn profiles and
    scene overrides as YAML text that Unity never opened. Unity is lenient in exactly the wrong
    places when it loads that YAML:
      * a serialized key that names no field (a typo, a renamed field) is DROPPED in silence, so
        the feature reads its default and quietly does nothing;
      * an enum int that is not a member loads as that int, which no switch handles;
      * a reference to a guid nobody owns, or to a fileID the target file does not contain,
        loads as None ("Missing");
      * a reference to an asset of the wrong class loads as null ("Type mismatch");
      * an m_Script whose file name is not its class name, or whose class is not a
        MonoBehaviour / ScriptableObject, is "The associated script can not be loaded";
      * a duplicate .meta guid makes Unity re-guid one of the two files on import, which breaks
        every reference to it.
    None of these is a compile error and none shows up until someone opens the asset.

WHAT IT CHECKS (per changed asset; modified files report only findings their base lacked)
    yaml      %YAML 1.1 + %TAG !u! header, `--- !u!<class> &<fileID>` docs, each body parses
    meta      every changed file has a .meta; every .meta guid is unique across Assets/
    guid      every {fileID, guid} resolves to an asset; a fileID into a YAML asset exists there
    local     every {fileID: N} without a guid names a doc in the same file
    script    m_Script -> a .cs whose file name is a non-abstract, non-generic class deriving
              MonoBehaviour (on a GameObject) or ScriptableObject (in an .asset)
    field     every serialized key exists on the class or a base (recursing into [Serializable]
              classes/structs and lists of them, a UnityEvent's persistent calls included;
              [FormerlySerializedAs] names and #if UNITY_EDITOR fields, a package's too, count)
    enum      every enum-typed value is a declared member (not checked for [Flags])
    type      a reference in a field typed as a project class points at an object of that class
    override  PrefabInstance modifications: the target exists in the source prefab and the
              propertyPath's first segment is a field of the target's class
    deleted   no asset references the guid of a file deleted since the base
    swarm     the Swarm cell is in the Cell Selector's catalog, its config points at its spawn
              profile, and every new fauna/flora config-data asset is listed by a spawn profile
              or a Spawn Matrix row (the bench-only configs spawn nowhere else)

    The schema (fields, bases, enums) comes from Roslyn binding Assembly-CSharp exactly as
    Tools/Build/unity_refcompile builds it - run that first (this script says so if you did not).

WHAT IT DOES NOT PROVE
    Field VALUES are not range-checked; references into packages whose .meta files are not in the
    repo (TMP, URP, Input System, ...) cannot be resolved here and are counted, not judged;
    fileIDs into binary/importer assets (FBX, textures, shaders) are not checked.

USAGE
    python3 Tools/Build/check_generated_assets.py [--base origin/bleeding-edge]
    python3 Tools/Build/check_generated_assets.py --self-test
Exit 0 = clean, 1 = findings, 2 = setup problem (no refcompile output).
"""
import argparse
import collections
import glob
import hashlib
import json
import os
import re
import subprocess
import sys

try:
    import yaml
    _Loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
except ImportError:  # pragma: no cover
    sys.exit("check_generated_assets: PyYAML is required (pip install pyyaml)")

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TMP = os.environ.get("TMPDIR", "/tmp")
CACHE = os.environ.get("UNITY_REFCOMPILE_CACHE", os.path.join(TMP, "unity_refcompile_cache"))
DOTNET_ROOT = os.environ.get("DOTNET_ROOT", "/usr/lib/dotnet")
SCHEMA_SRC = os.path.join(ROOT, "Tools", "Build", "unity_refcompile", "Schema", "Program.cs")

YAML_EXT = (".asset", ".prefab", ".unity", ".mat", ".controller", ".anim", ".overrideController",
            ".playable", ".mask", ".physicMaterial", ".physicsMaterial2D", ".renderTexture",
            ".lighting", ".signal", ".preset", ".spriteatlas", ".flare", ".guiskin", ".fontsettings",
            ".mixer", ".cubemap", ".brush", ".terrainlayer")
DOC_RE = re.compile(r"^--- !u!(\d+) &(-?\d+)( stripped)?[ \t]*$", re.M)
BUILTIN_GUIDS = {"0000000000000000e000000000000000", "0000000000000000f000000000000000",
                 "0000000000000000d000000000000000", "0000000000000000c000000000000000"}
MB_STANDARD = {"m_ObjectHideFlags", "m_CorrespondingSourceObject", "m_PrefabInstance", "m_PrefabAsset",
               "m_GameObject", "m_Enabled", "m_EditorHideFlags", "m_Script", "m_Name",
               "m_EditorClassIdentifier", "serializedVersion"}
UNITY_OBJECT = "UnityEngine.Object"
# Package ASSETS (not scripts or shaders) a scene names by guid: Unity resolves them through Library/PackageCache,
# which this audit never sees. Named one by one, because a blanket rule would also excuse a guid that is genuinely
# dangling; each is still counted as unverified, and only while the BASE tree already references it.
PACKAGE_ASSET_GUIDS = {
    # com.unity.inputsystem's DefaultInputActions: every EventSystem's InputSystemUIInputModule names it, so every
    # arena scene cloned from another carries 11 references (m_ActionsAsset and its ten actions).
    "ca9f5fa95ffab41fb9a615ab714db018": "Input System DefaultInputActions",
}


def is_ref_registry(v):
    """Unity's [SerializeReference] registry: a top-level `references:` block (`version` + `RefIds`)
    that Unity writes beside the fields of any object holding managed references, at any depth (the
    drill SOs' MentorTip.Moment / LessonStep.Condition). It is not a field, so the schema never lists
    it; a `references` key without that shape is still checked as an ordinary field."""
    return isinstance(v, dict) and "version" in v and "RefIds" in v


# --------------------------------------------------------------------------------------------
# file access (an overlay lets --self-test inject defects without touching the tree)
# --------------------------------------------------------------------------------------------
class Tree:
    def __init__(self, root, overlay=None, deleted=()):
        self.root = root
        self.overlay = dict(overlay or {})
        self.deleted = set(deleted)
        self._cache = {}

    def abs(self, rel):
        return os.path.join(self.root, rel)

    def exists(self, rel):
        if rel in self.deleted:
            return False
        return rel in self.overlay or os.path.exists(self.abs(rel))

    def read(self, rel):
        if rel in self.overlay:
            return self.overlay[rel]
        if rel not in self._cache:
            with open(self.abs(rel), encoding="utf-8-sig", errors="replace") as f:
                self._cache[rel] = f.read()
        return self._cache[rel]


def git(*args):
    # utf-8, said: with -z git sends a path's raw bytes, and Windows would read them in its own code page
    return subprocess.run(["git"] + list(args), cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          text=True, encoding="utf-8", errors="replace").stdout


# --------------------------------------------------------------------------------------------
# guid index
# --------------------------------------------------------------------------------------------
META_GUID = re.compile(r"^guid: ([0-9a-f]{32})", re.M)


def build_guid_index(tree):
    """-> (guid -> [asset rel path], [(guid, paths)] duplicates)."""
    idx = collections.defaultdict(list)
    for d, dirs, files in os.walk(tree.abs("Assets")):
        for f in files:
            if f.endswith(".meta"):
                rel = os.path.relpath(os.path.join(d, f), tree.root)
                if rel in tree.deleted:
                    continue
                m = META_GUID.search(tree.read(rel))
                if m:
                    idx[m.group(1)].append(rel[:-5])
    for rel, text in tree.overlay.items():
        if rel.endswith(".meta"):
            m = META_GUID.search(text)
            if m and rel[:-5] not in idx[m.group(1)]:
                idx[m.group(1)].append(rel[:-5])
    dups = [(g, sorted(p)) for g, p in idx.items() if len(p) > 1]
    return idx, dups


# --------------------------------------------------------------------------------------------
# schema (Roslyn, via Tools/Build/unity_refcompile/Schema)
# --------------------------------------------------------------------------------------------
def rsp_sources(rsp):
    with open(rsp, errors="replace") as f:
        return [s for s in (l.strip().strip('"') for l in f) if s.endswith(".cs") and not s.startswith("-")]


def schema_rsps(rsp):
    """Sort the response files beside `rsp` (Assembly-CSharp's) before any reaches the Schema tool,
    which dies with DirectoryNotFoundException on the first source a response file names that is not
    on disk. Returns (others, gone, outdated):
      others   the other assemblies whose sources live under Assets/, every source present: parsed;
      gone     none of its sources exists - an assembly that was deleted (the Obvious.Soap.rsp left
               behind by froglet-studio/Cosmic-Shore#1771): skipped, and named;
      outdated `rsp` itself, or another assembly, lists SOME missing sources - the refcompile output
               predates the tree, so every schema read from it would be wrong: a setup error.
    gone and outdated are lists of (path, [missing sources])."""
    assets = os.path.join(ROOT, "Assets") + os.sep
    others, gone, outdated = [], [], []
    for o in [rsp] + [p for p in sorted(glob.glob(os.path.join(os.path.dirname(rsp), "*.rsp"))) if p != rsp]:
        srcs = rsp_sources(o)
        if o != rsp and not any(s.startswith(assets) for s in srcs):
            continue
        missing = [s for s in srcs if not os.path.exists(s)]
        if not missing:
            if o != rsp:
                others.append(o)
        elif o != rsp and len(missing) == len(srcs):
            gone.append((o, missing))
        else:
            outdated.append((o, missing))
    return others, gone, outdated


def load_schema(rsp):
    sys.path.insert(0, os.path.join(ROOT, "Tools", "Build", "unity_refcompile"))
    import build as refcompile  # noqa: E402  (the toolchain helpers; importing has no side effects)
    tools = os.path.join(CACHE, "tools")
    if not os.path.exists(os.path.join(tools, "Microsoft.CodeAnalysis.dll")):
        return None, "no Roslyn tools in %s - run `bash Tools/Build/unity_refcompile/run.sh` first" % tools
    try:
        csc, (ref, rt, tfm) = refcompile.csc_path(), refcompile.netcore_toolchain()
    except SystemExit as e:  # no SDK / no usable reference pack: the message says which
        return None, str(e.code)
    dll = os.path.join(tools, "Schema.dll")
    # rebuilt when the source or the .NET it targets changes (a runtimeconfig naming an uninstalled
    # runtime cannot start)
    fp = hashlib.sha1(open(SCHEMA_SRC, "rb").read() + (ref + rt).encode()).hexdigest()
    if not os.path.exists(dll + ".stamp") or open(dll + ".stamp").read() != fp:
        r = subprocess.run([os.path.join(DOTNET_ROOT, "dotnet"), csc, "-nologo", "-noconfig", "-nostdlib",
                            "-langversion:latest", "-out:" + dll, SCHEMA_SRC,
                            "-r:" + os.path.join(tools, "Microsoft.CodeAnalysis.dll"),
                            "-r:" + os.path.join(tools, "Microsoft.CodeAnalysis.CSharp.dll")]
                           + ["-r:" + x for x in glob.glob(os.path.join(ref, "*.dll"))],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        if r.returncode != 0:
            return None, "Schema tool failed to build:\n" + r.stdout
        json.dump({"runtimeOptions": {"tfm": tfm, "framework": {"name": "Microsoft.NETCore.App", "version": rt}}},
                  open(os.path.join(tools, "Schema.runtimeconfig.json"), "w"))
        open(dll + ".stamp", "w").write(fp)
    out = os.path.join(os.path.dirname(rsp), "schema.json")
    # Assembly-CSharp first (its references bring the package types), then every other assembly
    # whose sources live in Assets/ - parsed from SOURCE so their editor-only fields are seen too
    others, gone, outdated = schema_rsps(rsp)
    for o, missing in gone:
        print("check_generated_assets: skipping %s - none of its %d source file(s) is on disk (e.g. %s): an "
              "assembly that no longer exists; the next unity_refcompile run deletes it"
              % (os.path.basename(o), len(missing), os.path.relpath(missing[0], ROOT)))
    if outdated:
        return None, "the refcompile output is older than the tree - %s - rerun `bash Tools/Build/unity_refcompile/run.sh`" % (
            "; ".join("%s lists %d source file(s) that are not on disk (e.g. %s)"
                      % (os.path.basename(o), len(m), os.path.relpath(m[0], ROOT)) for o, m in outdated))
    r = subprocess.run([os.path.join(DOTNET_ROOT, "dotnet"), dll, out, rsp] + others, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True)
    if r.returncode != 0:
        return None, "Schema tool failed:\n" + r.stdout[-2000:]
    return Schema(json.load(open(out))), None


class Schema:
    def __init__(self, types):
        self.types = types
        self.by_file = collections.defaultdict(list)
        for full, t in types.items():
            for f in t["files"]:
                self.by_file[os.path.relpath(f, ROOT)].append(full)

    def get(self, full):
        return self.types.get(full)

    def derives(self, full, base):
        t = self.types.get(full)
        return bool(t) and (full == base or base in t["bases"])

    def fields(self, full):
        """name -> field info over the class and its bases (+ FormerlySerializedAs aliases)."""
        out = {}
        for n in [full] + list(self.types.get(full, {}).get("bases", [])):
            t = self.types.get(n)
            if not t:
                continue
            for f in t["fields"]:
                out.setdefault(f["name"], f)
                for old in f.get("former") or []:
                    out.setdefault(old, f)
        return out

    def script_class(self, cs_rel):
        """The class Unity binds to a script file: the one named like the file."""
        stem = os.path.splitext(os.path.basename(cs_rel))[0]
        cands = [n for n in self.by_file.get(cs_rel, []) if self.types[n]["name"] == stem
                 and self.types[n]["kind"] == "Class"]
        return cands[0] if cands else None

    def complex_type(self, full):
        """A [Serializable] class/struct Unity serializes inline (not a UnityEngine.Object)."""
        t = self.types.get(full)
        if not t or t["kind"] not in ("Class", "Struct") or UNITY_OBJECT in t["bases"]:
            return None
        return t if t["serializable"] or t["kind"] == "Struct" else None


# --------------------------------------------------------------------------------------------
# Unity YAML
# --------------------------------------------------------------------------------------------
class Doc:
    __slots__ = ("cls", "fid", "stripped", "line", "body", "kind", "data", "error")


def parse_unity_yaml(text, only=None):
    """-> (header_error or None, [Doc]). `only`: parse just these fileIDs' bodies (others: data None)."""
    lines = text.split("\n", 2)
    err = None
    if len(lines) < 2 or lines[0].strip() != "%YAML 1.1" or lines[1].strip() != "%TAG !u! tag:unity3d.com,2011:":
        err = "missing `%YAML 1.1` / `%TAG !u! tag:unity3d.com,2011:` header"
    docs = []
    heads = list(DOC_RE.finditer(text))
    # any `--- ` line that is not a well-formed Unity doc header
    for m in re.finditer(r"^---.*$", text, re.M):
        if not DOC_RE.match(m.group(0)):
            err = err or "malformed document header %r at line %d" % (m.group(0)[:60], text.count("\n", 0, m.start()) + 1)
    line, pos = 1, 0
    for i, m in enumerate(heads):
        d = Doc()
        d.cls, d.fid, d.stripped = int(m.group(1)), m.group(2), bool(m.group(3))
        line += text.count("\n", pos, m.start())
        pos = m.start()
        d.line = line
        d.body = text[m.end():heads[i + 1].start() if i + 1 < len(heads) else len(text)]
        d.kind, d.data, d.error = None, None, None
        if only is not None and d.fid not in only:
            docs.append(d)
            continue
        try:
            v = yaml.load(d.body, Loader=_Loader)
            if isinstance(v, dict) and len(v) == 1:
                d.kind, d.data = next(iter(v.items()))
                if d.data is None:
                    d.data = {}
            elif v is not None:
                d.error = "document body is not a single `ClassName:` mapping"
        except yaml.YAMLError as e:
            d.error = "YAML does not parse: %s" % str(e).replace("\n", " ")[:200]
        docs.append(d)
    return err, docs


class LazyDoc:
    def __init__(self, text, m, end):
        self.cls, self.fid, self.stripped = int(m.group(1)), m.group(2), bool(m.group(3))
        self._text, self._start, self._end, self._data = text, m.end(), end, False

    @property
    def data(self):
        if self._data is False:
            try:
                v = yaml.load(self._text[self._start:self._end], Loader=_Loader)
                self._data = next(iter(v.values())) if isinstance(v, dict) and len(v) == 1 else None
            except yaml.YAMLError:
                self._data = None
        return self._data


def iter_refs(node, path=""):
    """Yield (path, ref dict) for every {fileID: ...} mapping."""
    if isinstance(node, dict):
        if "fileID" in node and set(node) <= {"fileID", "guid", "type"}:
            yield path, node
            return
        for k, v in node.items():
            yield from iter_refs(v, path + "." + str(k) if path else str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from iter_refs(v, "%s[%d]" % (path, i))


# --------------------------------------------------------------------------------------------
# the audit
# --------------------------------------------------------------------------------------------
class Audit:
    def __init__(self, tree, schema, guids, external=frozenset()):
        self.tree, self.schema, self.guids = tree, schema, guids
        self.external = external  # package-script guids the base tree already references (see external_script_guids)
        self._docs = {}
        self.unverified = collections.Counter()

    def docs(self, rel):
        if rel not in self._docs:
            text = self.tree.read(rel)
            self._docs[rel] = parse_unity_yaml(text) if text.startswith("%YAML") else (None, None)
        return self._docs[rel]

    def anchors(self, rel):
        """fid -> Doc for a REFERENCED file; bodies parse lazily (only the docs actually looked at)."""
        if rel in self._docs:
            _, docs = self._docs[rel]
            return None if docs is None else {d.fid: d for d in docs}
        key = ("anchors", rel)
        if key not in self._docs:
            text = self.tree.read(rel)
            if not text.startswith("%YAML"):
                self._docs[key] = None
            else:
                heads = list(DOC_RE.finditer(text))
                self._docs[key] = {m.group(2): LazyDoc(text, m, heads[i + 1].start() if i + 1 < len(heads) else len(text))
                                   for i, m in enumerate(heads)}
        return self._docs[key]

    def resolve(self, guid):
        p = self.guids.get(guid)
        return p[0] if p else None

    def has_object(self, rel, fid, depth=0):
        """True when `fid` names an object of prefab/scene `rel`: one of its own documents, OR an
        object it inherits through a PrefabInstance that it never writes out. Unity gives such an
        object the id `(instanceFileID XOR sourceFileID) & INT64_MAX` - so a variant of a variant
        references, and overrides, ids that appear in no document of its source. Checking anchors
        alone reported every one of those as missing (the Skim Race ring crystal, a variant of
        BigCrystalVariant, which is itself a variant of Crystal.prefab)."""
        anchors = self.anchors(rel)
        if anchors is None or fid in anchors:
            return True
        if depth > 8:
            return False
        try:
            want = int(fid)
        except ValueError:
            return False
        for inst_fid, doc in anchors.items():
            if doc.cls != 1001:
                continue
            src = (doc.data or {}).get("m_SourcePrefab") if isinstance(doc.data, dict) else None
            src_rel = self.resolve(src.get("guid")) if isinstance(src, dict) else None
            if not src_rel or not src_rel.endswith(YAML_EXT) or not self.tree.exists(src_rel):
                continue
            sid = ((want & 0xFFFFFFFFFFFFFFFF) ^ (int(inst_fid) & 0xFFFFFFFFFFFFFFFF)) & 0x7FFFFFFFFFFFFFFF
            if self.has_object(src_rel, str(sid), depth + 1):
                return True
        return False

    def class_of(self, rel, doc):
        """Full schema name of a MonoBehaviour doc's script class, or None."""
        if doc.cls != 114 or not isinstance(doc.data, dict):
            return None
        s = doc.data.get("m_Script") or {}
        if not isinstance(s, dict) or not s.get("guid"):
            return None
        cs = self.resolve(s["guid"])
        return self.schema.script_class(cs) if cs and cs.endswith(".cs") else None

    # ---- one file -------------------------------------------------------------------------
    def check_file(self, rel, only=None):
        """`only`: audit just these docs (a modified file's changed documents)."""
        out = []
        if not self.tree.exists(rel + ".meta"):
            out.append(("meta", rel, "has no .meta (Unity would mint a new guid and break every reference)"))
        if not rel.endswith(YAML_EXT):
            return out
        text = self.tree.read(rel)
        if not text.startswith("%YAML"):
            return out  # binary-serialized asset
        herr, docs = self.docs(rel) if only is None else parse_unity_yaml(text, only)
        if herr:
            out.append(("yaml", rel, herr))
        own = {d.fid for d in docs}
        seen = set()
        for d in docs:
            if d.fid in seen:
                out.append(("yaml", rel, "duplicate fileID &%s (line %d)" % (d.fid, d.line)))
            seen.add(d.fid)
            if d.error:
                out.append(("yaml", rel, "doc &%s (line %d): %s" % (d.fid, d.line, d.error)))
                continue
            if d.stripped or not isinstance(d.data, dict):
                continue
            where = "%s &%s" % (d.kind, d.fid)
            for path, ref in iter_refs(d.data):
                out += self.check_ref(rel, where, path, ref, own)
            if d.cls == 114:
                out += self.check_monobehaviour(rel, d, where)
            if d.cls == 1001:
                out += self.check_prefab_instance(rel, d, where)
        return out

    def check_ref(self, rel, where, path, ref, own):
        fid, guid = str(ref.get("fileID")), ref.get("guid")
        if not guid:
            if fid not in ("0",) and fid not in own:
                return [("local", rel, "%s.%s -> fileID %s is not a document in this file" % (where, path, fid))]
            return []
        if guid in BUILTIN_GUIDS:
            return []
        target = self.resolve(guid)
        if path.endswith("m_SourcePrefab") and fid == "100100000":
            return [] if target else [("guid", rel, "%s.%s -> source prefab guid %s resolves to no asset" % (where, path, guid))]
        if not target and guid in self.external:
            # a script in a package (UGUI Button/Image, TextMeshPro, Netcode...): Unity resolves it
            # through Library/PackageCache, which this audit never sees. The base tree already
            # references it, so the project depends on it either way.
            kind = ("asset" if guid in PACKAGE_ASSET_GUIDS else
                    "shader" if path.endswith("m_Shader") else "script")
            self.unverified["%s in a package (guid %s)" % (kind, guid)] += 1
            return []
        if not target:
            return [("guid", rel, "%s.%s -> guid %s resolves to no asset in Assets/" % (where, path, guid))]
        if target.endswith(YAML_EXT) and self.tree.exists(target):
            if not self.has_object(target, fid):
                return [("guid", rel, "%s.%s -> fileID %s does not exist in %s" % (where, path, fid, target))]
        return []

    def check_monobehaviour(self, rel, d, where):
        out = []
        s = d.data.get("m_Script")
        if not isinstance(s, dict) or not s.get("guid"):
            out.append(("script", rel, "%s has no m_Script (missing script)" % where))
            return out
        target = self.resolve(s["guid"])
        if not target:
            return out  # reported by check_ref
        if not target.endswith(".cs"):
            self.unverified["script in a DLL (%s)" % os.path.basename(target)] += 1
            return out
        if str(s.get("fileID")) != "11500000":
            out.append(("script", rel, "%s m_Script fileID %s is not 11500000 for a .cs script" % (where, s.get("fileID"))))
        full = self.schema.script_class(target)
        stem = os.path.splitext(os.path.basename(target))[0]
        if not full:
            if any(t in self.schema.by_file for t in [target]) or self.tree.exists(target):
                out.append(("script", rel, "%s m_Script %s declares no class named %s (Unity: 'The associated "
                            "script can not be loaded')" % (where, target, stem)))
            return out
        t = self.schema.get(full)
        on_go = isinstance(d.data.get("m_GameObject"), dict) and str(d.data["m_GameObject"].get("fileID")) != "0"
        need = "UnityEngine.MonoBehaviour" if on_go else "UnityEngine.ScriptableObject"
        if need not in t["bases"]:
            out.append(("script", rel, "%s m_Script class %s does not derive %s" % (where, full, need)))
        if t["isAbstract"] or t["isGeneric"]:
            out.append(("script", rel, "%s m_Script class %s is abstract or generic" % (where, full)))
        out += self.check_fields(rel, where, full, d.data, MB_STANDARD)
        return out

    def check_fields(self, rel, where, full, data, standard=frozenset(), depth=0):
        out = []
        fields = self.schema.fields(full)
        for k, v in data.items():
            if k in standard:
                continue
            if depth == 0 and k == "references" and is_ref_registry(v):
                continue
            f = fields.get(k)
            if f is None:
                out.append(("field", rel, "%s: `%s` is not a serialized field of %s (Unity drops it silently)"
                            % (where, k, full)))
                continue
            if f.get("serializeReference") or depth > 6:
                continue
            ftype, is_list = f["info"]["type"], f["info"]["array"]
            items = v if (is_list and isinstance(v, list)) else ([v] if not is_list else [])
            ft = self.schema.get(ftype)
            for i, item in enumerate(items):
                w = "%s.%s%s" % (where, k, "[%d]" % i if is_list else "")
                if ft and ft["kind"] == "Enum":
                    if isinstance(item, int) and item == 0 and 0 not in ft["enumMembers"].values():
                        # default(T): what Unity itself writes for an unset enum (the flora prefabs'
                        # `domain: 0`, assigned by the spawner at runtime)
                        self.unverified["enum left at default 0 with no 0 member"] += 1
                    elif not ft["flags"] and isinstance(item, int) and item not in ft["enumMembers"].values():
                        out.append(("enum", rel, "%s = %d is not a member of %s (members: %s)" % (
                            w, item, ftype, ", ".join("%s=%d" % kv for kv in sorted(ft["enumMembers"].items(), key=lambda x: x[1])))))
                elif self.schema.complex_type(ftype) and isinstance(item, dict) and not set(item) <= {"fileID", "guid", "type"}:
                    out += self.check_fields(rel, w, ftype, item, {"serializedVersion"}, depth + 1)
                elif ft and UNITY_OBJECT in ft["bases"] and isinstance(item, dict) and "fileID" in item:
                    out += self.check_ref_type(rel, w, ftype, item)
        return out

    def check_ref_type(self, rel, where, ftype, ref):
        guid, fid = ref.get("guid"), str(ref.get("fileID"))
        if fid == "0":
            return []
        target = self.resolve(guid) if guid else rel
        if not target or not target.endswith(YAML_EXT) or not self.tree.exists(target):
            return []
        anchors = self.anchors(target)
        doc = anchors.get(fid) if anchors else None
        if doc is None or doc.cls != 114:
            return []
        cls = self.class_of(target, doc)
        if cls and not self.schema.derives(cls, ftype):
            return [("type", rel, "%s references %s (%s) but the field is typed %s - Unity loads it as null "
                     "(Type mismatch)" % (where, target, cls, ftype))]
        return []

    def check_prefab_instance(self, rel, d, where):
        out = []
        mod = d.data.get("m_Modification") or {}
        src = d.data.get("m_SourcePrefab") or {}
        src_rel = self.resolve(src.get("guid")) if isinstance(src, dict) else None
        for m in mod.get("m_Modifications") or []:
            t = m.get("target") or {}
            pp = str(m.get("propertyPath", ""))
            trel = self.resolve(t.get("guid")) if t.get("guid") else None
            if not trel or not trel.endswith(YAML_EXT) or not self.tree.exists(trel):
                continue
            anchors = self.anchors(trel)
            tdoc = anchors.get(str(t.get("fileID"))) if anchors else None
            if tdoc is None:
                # objects of a prefab nested inside the source prefab have derived ids
                self.unverified["override target inside a nested prefab"] += 1
                continue
            cls = self.class_of(trel, tdoc)
            if not cls:
                continue
            head = pp.split(".")[0]
            if head in MB_STANDARD or head.startswith("m_"):
                continue
            if head not in self.schema.fields(cls):
                out.append(("override", rel, "%s: modification `%s` on %s (%s) names no field of that class"
                            % (where, pp, trel, cls)))
        return out


# --------------------------------------------------------------------------------------------
# project rules: the Swarm cell
# --------------------------------------------------------------------------------------------
SWARM_CELL = "Assets/_SO_Assets/Cell Configs/Swarm Cell/Swarm Cell Config.asset"
SWARM_PROFILE = "Assets/_SO_Assets/Cell Configs/Swarm Cell/Swarm Cell Spawn Profile.asset"
SPAWN_MATRIX_TOY = "Assets/_SO_Assets/Toys/Toy_SpawnMatrix.asset"
# The wildlife standards (WildlifeStandardSO: ChargeWildlifeSO, MassSpaceWildlifeSO; Garrett 2026-12-09) are the
# third spawn path: Cell.ChargeWildlifeRoster swaps an arcade game's arena species for the standard's Species list.
# A vessel's crystal effect releases one exact fauna config when the vessel collects a crystal (Jacks' omni worm).
SPAWN_FAUNA_EFFECT_SCRIPT = "1652fc4c50694c5c9ed22cc8ad7014cf"   # VesselSpawnFaunaByCrystalEffectSO
WILDLIFE_STANDARDS = ("Assets/Resources/ChargeWildlife.asset", "Assets/Resources/MassSpaceWildlife.asset")
# The shapeshifters' library asset (ShapeshifterLibraryAsset) names the configs its own code spawns in play: the colony
# a swarm merges into or a mother buds (colonyConfig) and the free shapeshifter a colony member becomes (freeConfigs).
SHAPESHIFTER_SHAPES = "Assets/_SO_Assets/Shapeshifters/Shapeshifter Shapes.asset"
# The Cell Selector offers the menu Cell's worlds, which are this catalog's keys (author_cell_catalog.py): until
# 2026-12-28 they were a list of references in Menu_Main, which loaded every world with the menu.
CELL_SELECTOR_CATALOG = "Assets/_SO_Assets/Cell Catalogs/Menu Cell Catalog.asset"
CELL_SELECTOR_SCENE = "Assets/_Scenes/Menu_Main.unity"


def meta_guid(tree, rel):
    if not tree.exists(rel + ".meta"):
        return None
    m = META_GUID.search(tree.read(rel + ".meta"))
    return m.group(1) if m else None


def check_swarm(audit, changed):
    tree, out = audit.tree, []
    cell, prof = meta_guid(tree, SWARM_CELL), meta_guid(tree, SWARM_PROFILE)
    if not cell or not prof:
        return [("swarm", SWARM_CELL, "Swarm cell config or spawn profile is missing")]
    # 1. the Cell Selector lists the Swarm cell (a key of the menu Cell's catalog)
    text = tree.read(CELL_SELECTOR_CATALOG) if tree.exists(CELL_SELECTOR_CATALOG) else ""
    keys = re.search(r"(?m)^  cells:\n    keys:\n((?:    - .*\n)*)", text)
    if not keys or ("    - %s\n" % cell) not in keys.group(1):
        out.append(("swarm", CELL_SELECTOR_CATALOG, "no key of the menu Cell's catalog is the Swarm cell config (%s) - "
                    "the Cell Selector cannot reach it" % cell))
    # 2. the cell config points at its spawn profile
    if prof not in tree.read(SWARM_CELL):
        out.append(("swarm", SWARM_CELL, "does not reference the Swarm Cell Spawn Profile"))
    # 3. every new fauna/flora config-data asset is listed by some spawn profile
    _, pdocs = audit.docs(SWARM_PROFILE)
    pcls = audit.class_of(SWARM_PROFILE, pdocs[0]) if pdocs else None
    if not pcls:
        return out + [("swarm", SWARM_PROFILE, "spawn profile has no resolvable script class")]
    lists = {k: f["info"]["type"] for k, f in audit.schema.fields(pcls).items()
             if f["info"]["array"] and k in ("SupportedFaunas", "SupportedFloras")}
    listed = set()
    for rel in changed + [SWARM_PROFILE]:
        if not rel.endswith(".asset") or not tree.exists(rel):
            continue
        _, docs = audit.docs(rel)
        for d in docs or []:
            if audit.class_of(rel, d) and audit.schema.derives(audit.class_of(rel, d), pcls):
                for k in lists:
                    for r in (d.data.get(k) or []):
                        if isinstance(r, dict) and r.get("guid"):
                            listed.add(r["guid"])
    # ...and every spawn profile already in the tree: a MODIFIED config (a generator re-tuning a
    # biome's species) is listed by a profile nobody touched, which the changed-files scan
    # above cannot see. Read straight from the profiles' list blocks, through the tree so a
    # self-test overlay still applies.
    so_root = os.path.join(ROOT, "Assets", "_SO_Assets")
    for dirpath, _, names in os.walk(so_root):
        for name in names:
            if not name.endswith(".asset"):
                continue
            rel = os.path.relpath(os.path.join(dirpath, name), ROOT)
            if not tree.exists(rel):
                continue
            text = tree.read(rel)
            for key in ("SupportedFaunas:", "SupportedFloras:"):
                if key not in text:
                    continue
                block = re.match(r"(?:\n  [- ] .*)*", text.split(key, 1)[1])
                listed.update(re.findall(r"guid: ([0-9a-f]{32})", block.group(0)))
    # The Spawn Matrix toy is the other way a config spawns: its species rows release one exact
    # config on demand, and some configs exist ONLY for it (the bench swarm models in
    # Swarm Fauna/Bench/, authored by author_spawn_matrix_roster.py).
    if tree.exists(SPAWN_MATRIX_TOY):
        listed.update(re.findall(r"^    - \{fileID: 11400000, guid: ([0-9a-f]{32}), type: 2\}$",
                                 tree.read(SPAWN_MATRIX_TOY), re.M))
        # A creature row names its configs by KEY (the config's guid, loaded on demand: Tools/Build/on_demand.py).
        listed.update(re.findall(r"^    - ([0-9a-f]{32})$", tree.read(SPAWN_MATRIX_TOY), re.M))
    # ...and a wildlife standard's Species list releases its configs into every arcade game it lists.
    for std in WILDLIFE_STANDARDS:
        if tree.exists(std) and "Species:" in tree.read(std):
            block = re.match(r"(?:\n  [- ] .*)*", tree.read(std).split("Species:", 1)[1])
            listed.update(re.findall(r"guid: ([0-9a-f]{32})", block.group(0)))
    # ...and the shapeshifters' library asset spawns its colonyConfig and its freeConfigs in play.
    if tree.exists(SHAPESHIFTER_SHAPES):
        shapes = tree.read(SHAPESHIFTER_SHAPES)
        listed.update(re.findall(r"(?m)^  colonyConfig: \{fileID: 11400000, guid: ([0-9a-f]{32}), type: 2\}$", shapes))
        if "freeConfigs:" in shapes:
            block = re.match(r"(?:\n  [- ] .*)*", shapes.split("freeConfigs:", 1)[1])
            listed.update(re.findall(r"guid: ([0-9a-f]{32})", block.group(0)))
    # ...and a vessel crystal effect (VesselSpawnFaunaByCrystalEffectSO) releases its `fauna` config in play.
    for dirpath, _, names in os.walk(os.path.join(ROOT, "Assets", "_SO_Assets")):
        for name in names:
            rel = os.path.relpath(os.path.join(dirpath, name), ROOT)
            if not name.endswith(".asset") or not tree.exists(rel):
                continue
            text = tree.read(rel)
            if SPAWN_FAUNA_EFFECT_SCRIPT in text:
                listed.update(re.findall(r"(?m)^  fauna: \{fileID: 11400000, guid: ([0-9a-f]{32}), type: 2\}$", text))
    for rel in changed:
        if not rel.endswith(".asset") or not tree.exists(rel):
            continue
        _, docs = audit.docs(rel)
        if not docs:
            continue
        cls = audit.class_of(rel, docs[0])
        for k, etype in lists.items():
            if cls and audit.schema.derives(cls, etype) and meta_guid(tree, rel) not in listed:
                out.append(("swarm", rel, "is a %s (%s) but neither a spawn profile's %s nor a Spawn "
                            "Matrix row lists it - it never spawns" % (etype.split(".")[-1], cls, k)))
    return out


# --------------------------------------------------------------------------------------------
# driver
# --------------------------------------------------------------------------------------------
PARKED = "Parked/"      # where a WAITING cell's files are kept, outside what Unity imports (Tools/Build/cell_kit/parked.py)


def changed_assets(base):
    """(added, modified, deleted, renames, parked). A RENAME (git's -M) is a modification of the file at its old path,
    judged against that base copy: `git mv` keeps the guid, so a renamed scene is not a new asset, and auditing it as added
    reported every reference it already had (the Input System's UI actions on every arena scene) as new (2026-11-09,
    Serpent Gulag renamed to Hood). `renames` maps each new path to its old one, for the base read.

    Parked/ is not part of the project: Unity imports nothing there. A file that moved from Assets/ into it has left the
    project with its guid (`parked`: the .meta paths as they were on the base, for the reference check), and a file that
    moved out of it into Assets/ is audited as ADDED, because this is the first time the project holds it."""
    # -z: without it git quotes a path that holds a non-ASCII letter, a quote or a backslash, and such a row was then
    # read as a file that does not exist and skipped (a cell called "Café" left the parked-reference check unseen).
    cols = iter(git("diff", "--name-status", "-M", "-z", base + "...HEAD", "--", "Assets", PARKED.rstrip("/"), ":!*.cs").split("\0"))
    added, modified, deleted, renames, parked = [], [], [], {}, []
    for st in cols:
        if not st:
            continue
        path = next(cols)
        if st.startswith("R"):
            old, path = path, next(cols)
            if path.startswith(PARKED):
                if old.startswith("Assets/") and old.endswith(".meta"):
                    parked.append(old)
                continue
            if old.startswith(PARKED):
                st = "A"
            else:
                renames[path] = old
                st = "M"
        if path.startswith(PARKED):
            continue
        # Unity never imports a folder/file whose name ends in "~" or starts with "." (no .meta needed)
        if any(seg.endswith("~") or seg.startswith(".") for seg in path.split("/")):
            continue
        if path.endswith(".meta"):
            if st == "D":
                deleted.append(path)
            continue
        (added if st == "A" else modified if st == "M" else deleted if st == "D" else added).append(path)
    return added, modified, deleted, renames, parked


def base_guids(base, metas):
    """[(meta, guid)] of .meta files as the base holds them, read in one git process: a move of a hundred thousand
    files is a hundred thousand of these."""
    if not metas:
        return []
    out = subprocess.run(["git", "cat-file", "--batch"], cwd=ROOT, input="".join("%s:%s\n" % (base, m) for m in metas).encode(),
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
    found, at = [], 0
    for m in metas:
        end = out.index(b"\n", at)
        head = out[at:end].split()
        at = end + 1
        if head[-1:] == [b"missing"] or len(head) != 3:
            continue
        size = int(head[2])
        g = META_GUID.search(out[at:at + size].decode("utf-8", "replace"))
        at += size + 1
        if g:
            found.append((m, g.group(1)))
    return found


def parked_references(tree, parked_metas):
    """Findings for every file under Assets/ that still names the guid of a file now kept in Parked/. Unity does not
    import Parked/, so in the editor and in a build such a reference is Missing.

    One pass reads every guid-sized token the project's text files hold, with the file that holds it (27 s on 130,000
    files, however many guids moved). Searching for each moved guid, or for all of them as fixed strings in one
    `git grep`, does not finish: the first move was 67,567 guids, at half a CPU second each."""
    if not parked_metas:
        return []
    owner = {guid: meta[:-5] for meta, guid in parked_metas}
    # -w: without it the long hex blobs in YAML give 104 million tokens. -z: `path NUL guid` a line, and no quoted path.
    held = subprocess.run(["git", "grep", "-z", "-o", "-I", "-w", "-E", "[0-9a-f]{32}", "--", "Assets"], cwd=tree.root,
                          stdout=subprocess.PIPE, text=True, encoding="utf-8", errors="replace").stdout
    hits = {row.rsplit("\0", 1)[0] for row in held.split("\n") if row[-32:] in owner}
    hits |= {k for k in tree.overlay if k.startswith("Assets/")}
    findings = []
    for h in sorted(hits):
        if not tree.exists(h):
            continue
        for guid in sorted(set(re.findall(r"[0-9a-f]{32}", tree.read(h))) & set(owner)):
            findings.append(("parked", h, "references %s (guid %s), which is kept in %s where Unity imports nothing: "
                             "list the cell (cell.py list <key>) or drop the reference" % (owner[guid], guid, PARKED)))
    return findings


def external_script_guids(base, guids):
    """m_Script and m_Shader guids the BASE tree references that resolve to nothing under Assets/ on the
    base: scripts and shaders that live in a package (UGUI, TextMeshPro, Netcode, Cinemachine, ...; URP's
    Lit shader). Unity resolves those through Library/PackageCache, which this audit never sees, so a NEW
    document that names one is not a dangling reference - the project already depends on it. A guid
    that DID resolve under Assets/ on the base and no longer does is deliberately not in this set, so the
    orphaned references of a deleted script or shader still surface as findings."""
    def grep(pattern, *pathspec):
        r = subprocess.run(["git", "grep", "-h", "-o", "-E", pattern, base, "--", *pathspec],
                           cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        return set(re.findall(r"[0-9a-f]{32}", r.stdout))
    referenced = grep(r"m_(Script|Shader): \{fileID: -?[0-9]+, guid: [0-9a-f]{32}", "Assets")
    referenced |= grep(r"guid: (%s)" % "|".join(PACKAGE_ASSET_GUIDS), "Assets") & set(PACKAGE_ASSET_GUIDS)
    in_base_assets = grep(r"^guid: [0-9a-f]{32}", "Assets/*.meta")
    return frozenset(referenced - in_base_assets - set(guids))


def run_audit(tree, schema, base, added, modified, deleted_metas, base_text, parked_metas=()):
    guids, dups = build_guid_index(tree)
    external = external_script_guids(base, guids)
    audit = Audit(tree, schema, guids, external)
    findings = [("meta", "Assets/", "guid %s is shared by %s" % (g, ", ".join(p))) for g, p in dups]
    for rel in added:
        if tree.exists(rel):
            findings += audit.check_file(rel)
    for rel in modified:
        if not tree.exists(rel):
            continue
        old_text = base_text(rel)
        if old_text is None:
            findings += audit.check_file(rel)
            continue
        # only the documents this change added or edited, and only findings their base lacked
        only = None
        if rel.endswith(YAML_EXT) and old_text.startswith("%YAML"):
            def bodies(t):
                hs = list(DOC_RE.finditer(t))
                return {m.group(2): t[m.start():hs[i + 1].start() if i + 1 < len(hs) else len(t)] for i, m in enumerate(hs)}
            b_old, b_new = bodies(old_text), bodies(tree.read(rel))
            only = {f for f, b in b_new.items() if b_old.get(f) != b}
        now = audit.check_file(rel, only)
        before_tree = Tree(tree.root, {rel: old_text}, tree.deleted)
        before_tree.overlay.update({k: v for k, v in tree.overlay.items() if k != rel})
        old = set(Audit(before_tree, schema, guids, external).check_file(rel, only))
        findings += [f for f in now if f not in old]
    # nothing may still reference a deleted file's guid
    for meta, guid in deleted_metas:
        # A MOVED file (git mv: same guid, new path) is not deleted: its guid still has an owner, so every reference
        # to it still resolves. Without this the moved file's own .meta was reported as referencing itself.
        if guids.get(guid):
            continue
        # -z and a split on NUL: split on spaces, this lost every file with a space in its path, and so both cell
        # catalogs and every cell's folder (2026-12-30: 1,353 files name one prefab; none of them was ever reported).
        hits = [h for h in subprocess.run(["git", "grep", "-l", "-z", guid, "--", "Assets"], cwd=tree.root, stdout=subprocess.PIPE,
                                          text=True, encoding="utf-8", errors="replace").stdout.split("\0") if h]
        hits += [k for k, v in tree.overlay.items() if guid in v]
        for h in sorted(set(hits)):
            if h != meta and tree.exists(h) and guid in tree.read(h):
                findings.append(("deleted", h, "references %s (guid %s), deleted since the base" % (meta[:-5], guid)))
    findings += parked_references(tree, parked_metas)
    findings += check_swarm(audit, added + modified)
    return findings, audit


def report(findings, audit, label):
    by = collections.defaultdict(list)
    for kind, rel, msg in findings:
        by[kind].append((rel, msg))
    for kind in sorted(by):
        print("[%s] %d" % (kind, len(by[kind])))
        for rel, msg in sorted(set(by[kind])):
            print("    %s: %s" % (rel, msg))
    for k, v in sorted(audit.unverified.items()):
        print("    (not judged: %d x %s)" % (v, k))
    print("%s: %s" % (label, "OK" if not findings else "%d FINDING(S)" % len(findings)))


def setup(args):
    if not args.refcompile_out:
        sys.path.insert(0, os.path.join(ROOT, "Tools", "Build", "unity_refcompile"))
        import build as refcompile  # noqa: E402  (tree_key only; importing has no side effects)
        args.refcompile_out = os.path.join(TMP, "unity_refcompile_out", refcompile.tree_key(), "player")
    rsp = os.path.join(args.refcompile_out, "Assembly-CSharp.rsp")
    if not os.path.exists(rsp):
        print("check_generated_assets: no %s - run `bash Tools/Build/unity_refcompile/run.sh` first "
              "(the field/enum/script checks need the compiled schema)" % rsp)
        sys.exit(2)
    srcs = [l.strip().strip('"') for l in open(rsp) if l.strip().endswith('.cs"') or l.strip().endswith(".cs")]
    if srcs and not all(os.path.abspath(x).startswith(ROOT + os.sep) for x in srcs[:50]):
        print("check_generated_assets: %s was built from another working tree - rerun unity_refcompile here" % rsp)
        sys.exit(2)
    schema, err = load_schema(rsp)
    if err:
        print("check_generated_assets: " + err)
        sys.exit(2)
    return schema


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--base", default="origin/bleeding-edge")
    ap.add_argument("--refcompile-out", default=None, help="default: unity_refcompile's player output for this tree")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    schema = setup(args)
    if args.self_test:
        return self_test(schema, args.base)
    added, modified, deleted, renames, parked = changed_assets(args.base)
    deleted_metas = base_guids(args.base, [m for m in deleted if m.endswith(".meta")])
    parked_metas = base_guids(args.base, parked)

    def base_text(rel):
        r = subprocess.run(["git", "show", "%s:%s" % (args.base, renames.get(rel, rel))], cwd=ROOT, stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL)
        return r.stdout.decode("utf-8-sig", "replace") if r.returncode == 0 else None

    tree = Tree(ROOT)
    findings, audit = run_audit(tree, schema, args.base, added, modified, deleted_metas, base_text, parked_metas)
    print("audited %d added + %d modified assets, %d deleted file(s), %d file(s) moved to %s, since %s"
          % (len(added), len(modified), len(deleted_metas), len(parked_metas), PARKED, args.base))
    report(findings, audit, "generated-asset audit")
    return 1 if findings else 0


# --------------------------------------------------------------------------------------------
# --self-test: each control injects ONE defect into the real tonight's assets and must be caught
# --------------------------------------------------------------------------------------------
def self_test(schema, base):
    cfg = "Assets/_SO_Assets/Swarm Fauna/SwarmFaunaConfig.asset"
    tad = "Assets/_Prefabs/FloraAndFauna/SwarmTadpole.prefab"
    species = "Assets/_SO_Assets/Cell Configs/Swarm Cell/Swarm Inner Mass Swarm Fauna Config Data.asset"
    tree0 = Tree(ROOT)
    added = [cfg, tad, SWARM_PROFILE, SWARM_CELL, species]
    plain_cs = None  # a script file whose same-named class is NOT a MonoBehaviour/ScriptableObject
    for full, t in schema.types.items():
        if t["kind"] == "Class" and t["files"] and UNITY_OBJECT not in t["bases"] and not t["isGeneric"]:
            f = os.path.relpath(t["files"][0], ROOT)
            if os.path.basename(f) == t["name"] + ".cs" and os.path.exists(os.path.join(ROOT, f + ".meta")):
                plain_cs = f
                break
    plain_guid = META_GUID.search(open(os.path.join(ROOT, plain_cs + ".meta")).read()).group(1)
    member = "  - {fileID: 11400000, guid: %s, type: 2}\n" % meta_guid(tree0, species)
    cell_guid = meta_guid(tree0, SWARM_CELL)

    def sub(rel, old, new, count=1):
        t = tree0.read(rel)
        assert old in t, "self-test fixture drifted: %r not in %s" % (old, rel)
        return {rel: t.replace(old, new, count)}

    # Every spawn path check_swarm reads for `species`: each SupportedFaunas block that lists it and its
    # Spawn Matrix row. Other cells' profiles copy the Swarm cell's species (the Ark Escort cell's Escort
    # Swarm Spawn Profile lists this one), so dropping it from the Swarm profile alone leaves a real
    # spawn path and is rightly no finding; the control drops it from all of them.
    fauna_profiles = []
    for dirpath, _, names in os.walk(os.path.join(ROOT, "Assets", "_SO_Assets")):
        fauna_profiles += [os.path.relpath(os.path.join(dirpath, n), ROOT) for n in names if n.endswith(".asset")]
    fauna_profiles = sorted(r for r in fauna_profiles if "SupportedFaunas:" in tree0.read(r))
    unlisted, row = {}, "\n" + member.rstrip("\n")
    for rel in fauna_profiles:
        head, rest = tree0.read(rel).split("SupportedFaunas:", 1)
        block = re.match(r"(?:\n  [- ] .*)*", rest).group(0)
        if row in block:
            unlisted[rel] = head + "SupportedFaunas:" + block.replace(row, "", 1) + rest[len(block):]
    assert SWARM_PROFILE in unlisted, "self-test fixture drifted: %s does not list %s" % (SWARM_PROFILE, species)
    key_row = "    - %s\n" % meta_guid(tree0, species)
    if ("  " + member) in tree0.read(SPAWN_MATRIX_TOY) or key_row in tree0.read(SPAWN_MATRIX_TOY):
        unlisted[SPAWN_MATRIX_TOY] = tree0.read(SPAWN_MATRIX_TOY).replace("  " + member, "").replace(key_row, "")

    controls = [
        ("field", "renamed serialized key", sub(cfg, "  TickHz:", "  TickHertz:")),
        ("enum", "enum value out of range", sub(cfg, "  Model: 0", "  Model: 97")),
        ("guid", "reference to an unknown guid", sub(cfg, "guid: d45a23e6bd2da304988606fba6c97628", "guid: 0123456789abcdef0123456789abcdef")),
        ("guid", "cross-file fileID missing in the target prefab", sub(cfg, "{fileID: 5945480239701989318,", "{fileID: 5945480239701989319,")),
        ("script", "m_Script whose class is not a MonoBehaviour/ScriptableObject",
         sub(cfg, "guid: d4e318482672e4a9533d4a2ac8c4bc10", "guid: " + plain_guid)),
        ("type", "reference to an asset of the wrong class",
         sub(cfg, "Theme: {fileID: 11400000, guid: d45a23e6bd2da304988606fba6c97628", "Theme: {fileID: 11400000, guid: " + meta_guid(tree0, SWARM_PROFILE))),
        ("local", "in-file fileID that names no document", {tad: re.sub(r"m_GameObject: \{fileID: (\d+)\}", "m_GameObject: {fileID: 42}", tree0.read(tad), 1)}),
        ("yaml", "broken YAML", sub(cfg, re.search(r"  UnitScale: [^\n]*\n", tree0.read(cfg)).group(0), "  UnitScale: [2\n")),
        ("yaml", "missing %TAG header", sub(cfg, "%TAG !u! tag:unity3d.com,2011:\n", "")),
        ("meta", "duplicate guid", {"Assets/_SO_Assets/Swarm Fauna/Dup.asset.meta": tree0.read(cfg + ".meta")}),
        # Dropped from every spawn profile AND the Spawn Matrix: a matrix row is a spawn path too.
        ("swarm", "species config dropped from the spawn profile and the Spawn Matrix", unlisted),
        ("swarm", "Swarm cell removed from the Cell Selector", sub(CELL_SELECTOR_CATALOG, "    - " + cell_guid, "    - " + "f" * 32)),
    ]
    ok = True
    clean, _ = run_audit(Tree(ROOT), schema, base, added, [], [], lambda r: None)
    if clean:
        ok = False
        print("self-test: baseline is not clean:")
        for f in clean[:10]:
            print("    ", f)
    for kind, label, overlay in controls:
        found, _ = run_audit(Tree(ROOT, overlay), schema, base, added, [], [], lambda r: None)
        hit = [f for f in found if f[0] == kind]
        print("  [%s] %-60s %s" % ("ok" if hit else "MISSED", label, (hit[0][2][:110] if hit else "")))
        ok &= bool(hit)
    # ...and the same species still on ANOTHER cell's spawn profile does spawn, so it is not a finding
    other = next(r for r in fauna_profiles if r != SWARM_PROFILE and "SupportedFaunas:\n  - " in tree0.read(r))
    relisted = {**unlisted, other: unlisted.get(other, tree0.read(other)).replace(
        "SupportedFaunas:\n", "SupportedFaunas:\n" + member, 1)}
    found, _ = run_audit(Tree(ROOT, relisted), schema, base, added, [], [], lambda r: None)
    hit = [f for f in found if f[0] == "swarm" and f[1] == species]
    print("  [%s] %-60s %s" % ("FALSE HIT" if hit else "ok", "species another cell's spawn profile lists is NOT a finding",
                               hit[0][2][:110] if hit else ""))
    ok &= not hit
    # a scene override (modified file, so the per-document baseline path) naming no field
    def base_scene(rel):
        r = subprocess.run(["git", "show", "%s:%s" % (base, rel)], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        return r.stdout.decode("utf-8-sig", "replace") if r.returncode == 0 else None
    ov = sub(CELL_SELECTOR_SCENE, "propertyPath: cellCatalog\n", "propertyPath: cellCatalogue\n")
    found, _ = run_audit(Tree(ROOT, ov), schema, base, [], [CELL_SELECTOR_SCENE], [], base_scene)
    hit = [f for f in found if f[0] == "override"]
    print("  [%s] %-60s %s" % ("ok" if hit else "MISSED", "scene override naming no field (modified file)", hit[0][2][:110] if hit else ""))
    ok &= bool(hit)
    clean_scene, _ = run_audit(Tree(ROOT), schema, base, [], [CELL_SELECTOR_SCENE], [], base_scene)
    if [f for f in clean_scene if f[0] != "swarm"]:
        ok = False
        print("self-test: the unmodified scene reports findings:", clean_scene[:3])
    # a package script (UGUI Image, which lives in Library/PackageCache, never under Assets/) named by a
    # NEW document is not a dangling guid; the "reference to an unknown guid" control above proves a
    # guid the base tree never saw is still one
    ugui_image = "fe87c0e1cc204ed48ad3b37840f39efc"
    pkg = sub(tad, "m_Script: {fileID: 11500000, guid: ", "m_Script: {fileID: 11500000, guid: " + ugui_image + "}  # ", 1)
    found, _ = run_audit(Tree(ROOT, pkg), schema, base, added, [], [], lambda r: None)
    hit = [f for f in found if f[0] == "guid" and ugui_image in f[2]]
    print("  [%s] %-60s %s" % ("MISSED" if hit else "ok", "package script guid on a new document is NOT a finding", hit[0][2][:110] if hit else ""))
    ok &= not hit
    # the same for a named package ASSET (the Input System's DefaultInputActions, which every arena scene's
    # EventSystem names) on a new document; an unnamed guid in the same field is still a finding
    actions = next(iter(PACKAGE_ASSET_GUIDS))
    pkg_asset = sub(tad, "m_Script: {fileID: 11500000, guid: ", "m_ActionsAsset: {fileID: -944628639613478452, guid: "
                    + actions + ", type: 3}\n  m_Script: {fileID: 11500000, guid: ", 1)
    found, _ = run_audit(Tree(ROOT, pkg_asset), schema, base, added, [], [], lambda r: None)
    hit = [f for f in found if f[0] == "guid" and actions in f[2]]
    print("  [%s] %-60s %s" % ("MISSED" if hit else "ok", "named package asset guid on a new document is NOT a finding", hit[0][2][:110] if hit else ""))
    ok &= not hit
    stray = "fedcba9876543210fedcba9876543210"
    found, _ = run_audit(Tree(ROOT, sub(tad, "m_Script: {fileID: 11500000, guid: ", "m_ActionsAsset: {fileID: -944628639613478452, guid: "
                    + stray + ", type: 3}\n  m_Script: {fileID: 11500000, guid: ", 1)), schema, base, added, [], [], lambda r: None)
    hit = [f for f in found if f[0] == "guid" and stray in f[2]]
    print("  [%s] %-60s %s" % ("ok" if hit else "MISSED", "an UNNAMED guid in the same field is still a finding", hit[0][2][:110] if hit else ""))
    ok &= bool(hit)
    # the same for a package SHADER (URP's Lit, which Resources/OrcaCrewLit.mat already names) on a new material
    urp_lit = "933532a4fcc9baf4fa0491de14d08ed7"
    mat_rel = "Assets/Resources/__SelfTestPackageShader.mat"
    mat = ("%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n--- !u!21 &2100000\nMaterial:\n  serializedVersion: 8\n"
           "  m_Name: __SelfTestPackageShader\n  m_Shader: {fileID: 4800000, guid: " + urp_lit + ", type: 3}\n")
    found, _ = run_audit(Tree(ROOT, {mat_rel: mat}), schema, base, [mat_rel], [], [], lambda r: None)
    hit = [f for f in found if f[0] == "guid" and urp_lit in f[2]]
    print("  [%s] %-60s %s" % ("MISSED" if hit else "ok", "package shader guid on a new material is NOT a finding", hit[0][2][:110] if hit else ""))
    ok &= not hit
    unknown_shader = "0123456789abcdef0123456789abcdef"
    found, _ = run_audit(Tree(ROOT, {mat_rel: mat.replace(urp_lit, unknown_shader)}), schema, base, [mat_rel], [], [], lambda r: None)
    hit = [f for f in found if f[0] == "guid" and unknown_shader in f[2]]
    print("  [%s] %-60s %s" % ("ok" if hit else "MISSED", "a shader guid nothing knows is still a finding", hit[0][2][:110] if hit else ""))
    ok &= bool(hit)
    # Unity's [SerializeReference] registry is not a field; a `references` key without its shape is
    registry = "  references:\n    version: 2\n    RefIds: []\n"
    found, _ = run_audit(Tree(ROOT, {cfg: tree0.read(cfg).rstrip("\n") + "\n" + registry}),
                         schema, base, added, [], [], lambda r: None)
    quiet = not [f for f in found if f[0] == "field" and "`references`" in f[2]]
    print("  [%s] %-60s" % ("ok" if quiet else "FALSE HIT", "SerializeReference registry is not reported"))
    ok &= quiet
    found, _ = run_audit(Tree(ROOT, {cfg: tree0.read(cfg).rstrip("\n") + "\n  references: 3\n"}),
                         schema, base, added, [], [], lambda r: None)
    hit = [f for f in found if f[0] == "field" and "`references`" in f[2]]
    print("  [%s] %-60s %s" % ("ok" if hit else "MISSED", "a plain `references` key is still a dead field", hit[0][2][:110] if hit else ""))
    ok &= bool(hit)
    # Fields the schema reads from outside the project: a one-component prefab on a PROJECT script (a
    # package script's fields are never judged) must be clean, and a defect planted in it still caught.
    def project_script(base_cls, unless=None):
        for full, t in schema.types.items():
            if (t["kind"] == "Class" and t["files"] and base_cls in t["bases"] and unless not in t["bases"]
                    and not (t["isAbstract"] or t["isGeneric"])):
                f = os.path.relpath(t["files"][0], ROOT)
                if os.path.basename(f) == t["name"] + ".cs" and os.path.exists(os.path.join(ROOT, f + ".meta")):
                    return full, META_GUID.search(open(os.path.join(ROOT, f + ".meta")).read()).group(1)
        raise AssertionError("self-test fixture drifted: no project class derives " + base_cls)

    def one_component(guid, body):
        return ("%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n"
                "--- !u!1 &100\nGameObject:\n  m_Component:\n  - component: {fileID: 200}\n  m_Name: Fixture\n"
                "--- !u!114 &200\nMonoBehaviour:\n  m_GameObject: {fileID: 100}\n  m_Enabled: 1\n"
                "  m_Script: {fileID: 11500000, guid: " + guid + ", type: 3}\n" + body)
    # 1. a Button's m_OnClick: the persistent-call body is declared on the engine's UnityEventBase (CoreModule)
    btn = project_script("UnityEngine.UI.Button")
    call_yaml = one_component(btn[1],
                              "  m_OnClick:\n    m_PersistentCalls:\n      m_Calls:\n"
                              "      - m_Target: {fileID: 200}\n"
                              "        m_TargetAssemblyTypeName: " + btn[0] + ", Assembly-CSharp\n"
                              "        m_MethodName: set_interactable\n        m_Mode: 6\n        m_Arguments:\n"
                              "          m_ObjectArgument: {fileID: 0}\n"
                              "          m_ObjectArgumentAssemblyTypeName: UnityEngine.Object, UnityEngine\n"
                              "          m_IntArgument: 0\n          m_FloatArgument: 0\n          m_StringArgument: \n"
                              "          m_BoolArgument: 0\n        m_CallState: 2\n")
    # 2. a package's #if UNITY_EDITOR [SerializeField] (NetworkBehaviour.ShowTopMostFoldoutHeaderGroup): the
    #    editor writes it, so it is a field - of its own class only (NetworkTransformExpanded is not one here)
    net = project_script("Unity.Netcode.NetworkBehaviour", unless="Unity.Netcode.Components.NetworkTransform")
    net_yaml = one_component(net[1], "  ShowTopMostFoldoutHeaderGroup: 1\n")
    fixture = "Assets/_Prefabs/SelfTestFixture.prefab"
    for kind, needle, label, text in [
            (None, None, "a valid persistent call on a Button's m_OnClick", call_yaml),
            ("field", "`m_MethodNam`", "misspelled key inside a persistent call", call_yaml.replace("m_MethodName:", "m_MethodNam:")),
            ("field", "`m_PersistentCals`", "misspelled m_PersistentCalls under m_OnClick", call_yaml.replace("m_PersistentCalls:", "m_PersistentCals:")),
            ("enum", "m_CallState = 7", "persistent call state out of range", call_yaml.replace("m_CallState: 2", "m_CallState: 7")),
            (None, None, "a package's editor-only field on a NetworkBehaviour", net_yaml),
            ("field", "`NetworkTransformExpanded`", "another package class's editor-only field",
             net_yaml.replace("ShowTopMostFoldoutHeaderGroup:", "NetworkTransformExpanded:"))]:
        found, _ = run_audit(Tree(ROOT, {fixture: text, fixture + ".meta": "fileFormatVersion: 2\nguid: " + "5e1f7e57" * 4 + "\n"}),
                             schema, base, [fixture], [], [], lambda r: None)
        mine = [f for f in found if f[1] == fixture]
        if kind is None:
            print("  [%s] %-60s %s" % ("FALSE HIT" if mine else "ok", label, mine[0][2][:110] if mine else ""))
            ok &= not mine
        else:
            hit = [f for f in mine if f[0] == kind and needle in f[2]]
            print("  [%s] %-60s %s" % ("ok" if hit else "MISSED", label, hit[0][2][:110] if hit else ""))
            ok &= bool(hit)
    # a deleted file still referenced
    found, _ = run_audit(Tree(ROOT, deleted=[cfg + ".meta"]), schema, base, added[2:], [],
                         [(cfg + ".meta", meta_guid(tree0, cfg))], lambda r: None)
    hit = [f for f in found if f[0] == "deleted"]
    print("  [%s] %-60s %s" % ("ok" if hit else "MISSED", "reference to a deleted asset", hit[0][2][:110] if hit else ""))
    ok &= bool(hit)
    # a file moved to Parked/ that the project still names: Unity would show it Missing
    found, _ = run_audit(Tree(ROOT), schema, base, [], [], [], lambda r: None, [(cfg + ".meta", meta_guid(tree0, cfg))])
    hit = [f for f in found if f[0] == "parked"]
    print("  [%s] %-60s %s" % ("ok" if hit else "MISSED", "reference to a file kept in Parked/", hit[0][2][:110] if hit else ""))
    ok &= bool(hit)
    found, _ = run_audit(Tree(ROOT), schema, base, [], [], [], lambda r: None, [("Assets/Nowhere.asset.meta", "0f" * 16)])
    hit = [f for f in found if f[0] == "parked"]
    print("  [%s] %-60s %s" % ("FALSE HIT" if hit else "ok", "a parked file nothing names", hit[0][2][:110] if hit else ""))
    ok &= not hit
    # an object a variant inherits without writing it out: its derived id must resolve, and a
    # neighbouring id must not (BigCrystalVariant -> Crystal.prefab; root Transform 5535990081244205889)
    audit = Audit(Tree(ROOT), schema, build_guid_index(Tree(ROOT))[0])
    variant = "Assets/_Prefabs/Environment/BigCrystalVariant.prefab"
    derived_ok = audit.has_object(variant, str(5535990081244205889 ^ 1710552517093063004))
    bogus_ok = not audit.has_object(variant, str((5535990081244205889 ^ 1710552517093063004) - 1))
    print("  [%s] %-60s" % ("ok" if derived_ok else "MISSED", "variant-derived fileID resolves"))
    print("  [%s] %-60s" % ("ok" if bogus_ok else "MISSED", "a fileID derivable from nothing is still missing"))
    ok &= derived_ok and bogus_ok
    ok &= stale_rsp_controls()
    print("self-test " + ("passed" if ok else "FAILED"))
    return 0 if ok else 1


def stale_rsp_controls():
    """A response file left by an assembly that is gone (the Obvious.Soap.rsp after #1771) must neither
    reach the Schema tool nor survive the next refcompile run. Planted in a scratch directory, never in
    the shared refcompile output."""
    import tempfile
    sys.path.insert(0, os.path.join(ROOT, "Tools", "Build", "unity_refcompile"))
    import build as refcompile  # noqa: E402
    real = os.path.join(ROOT, "Assets", "_Scripts", "Data", "TemplateText.cs")
    ghost_cs = os.path.join(ROOT, "Assets", "Plugins", "Ghost", "Runtime", "GhostBinding.cs")
    assert os.path.exists(real) and not os.path.exists(ghost_cs), "self-test fixture drifted: " + real
    ok = True
    with tempfile.TemporaryDirectory() as d:
        def plant(name, sources, own_out=True):
            with open(os.path.join(d, name + ".rsp"), "w") as f:
                f.write("-nologo -target:library\n")
                if own_out:
                    f.write('-out:"%s"\n' % os.path.join(d, name + ".dll"))
                f.writelines('"%s"\n' % s for s in sources)
            for ext in ([".dll", ".dll.stamp"] if own_out else []):
                open(os.path.join(d, name + ext), "w").close()
        plant("Assembly-CSharp", [real])
        plant("Ghost", [ghost_cs])
        plant("Live", [real])
        main_rsp = os.path.join(d, "Assembly-CSharp.rsp")
        others, gone, outdated = schema_rsps(main_rsp)
        hit = ([os.path.basename(o) for o, _ in gone] == ["Ghost.rsp"] and not outdated
               and [os.path.basename(o) for o in others] == ["Live.rsp"])
        print("  [%s] %-60s %s" % ("ok" if hit else "MISSED", "Ghost.rsp naming a missing source is skipped, not parsed",
                                   [os.path.basename(o) for o in others]))
        ok &= hit
        plant("Partial", [real, ghost_cs])
        _, _, outdated = schema_rsps(main_rsp)
        hit = [os.path.basename(o) for o, _ in outdated] == ["Partial.rsp"]
        print("  [%s] %-60s" % ("ok" if hit else "MISSED", "an assembly with SOME sources missing is a setup error"))
        ok &= hit
        os.remove(os.path.join(d, "Partial.rsp"))
        plant("Foreign", [ghost_cs], own_out=False)   # not written by build.py: never deleted
        removed = refcompile.prune_stale_outputs(d, {"Assembly-CSharp", "Live"})
        left = sorted(os.listdir(d))
        hit = (removed == ["Ghost"] and "Ghost.rsp" not in left and "Ghost.dll" not in left
               and "Ghost.dll.stamp" not in left and {"Live.rsp", "Live.dll", "Foreign.rsp"} <= set(left))
        print("  [%s] %-60s %s" % ("ok" if hit else "MISSED", "refcompile deletes Ghost's outputs, keeps the rest", left))
        ok &= hit
    return ok


if __name__ == "__main__":
    sys.exit(main())
