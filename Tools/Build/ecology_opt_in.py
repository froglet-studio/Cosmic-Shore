#!/usr/bin/env python3
"""
Every creature the fauna stream can carry is on it: the opt-in coverage half of the ecology sync gate.

    python3 Tools/Build/ecology_opt_in.py              # list the gaps; exit 1 when a config is off the stream unexplained
    python3 Tools/Build/ecology_opt_in.py --self-test  # planted cases: a gap is caught, a listed one passes, a stale entry fails

WHY (Yash, 2026-12-19). `FaunaConfigurationSO.NetworkSynced` defaults to false, so a new creature config ships OFF the
stream unless its generator copies the opt-in from an opted-in donor. On 2026-12-19, 29 configs added in the days after
the ecology sync merged (the Murmurations cell's four flocks, the Shifting Sea showcase cell's shapeshifters and kaiju,
the Swift and Dragonfly species) had landed without it: on a guest each peer seeded its own copy, so a guest saw other
creatures in other places, and a guest's local shapeshifters merged into colonies of their own beside the host's. No
check caught it; this one does.

WHAT IT CHECKS. For every FaunaConfigurationSO asset under Assets/: the class of its FaunaPrefab, read from the prefab's
scripts and the C# inheritance under Assets/_Scripts. If that class is one the stream flies (the `prefab is X` terms of
`FaunaNetworkSync.StreamFlies` and `StreamFliesVirtualBody`, read from the source, so a class the stream learns is
covered the day it learns it), the config must say `NetworkSynced: 1`, or be listed in LOCAL_BY_DESIGN below with the
reason it stays local. A listed config that is now opted in, or no longer exists, is a stale entry and fails too.

The fix for a gap is in the config's GENERATOR, not the asset: most clone a donor config (QuadFish for a ported species,
a Lifeforms config for a cell's copy), so re-running it after the donor is opted in carries the line over; a generator
that writes its own text should write `NetworkSynced: 1` (author_shapeshifter_cell.network_synced does).
"""
from __future__ import annotations

import glob
import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STREAM_SOURCE = "Assets/_Scripts/Controller/Environment/FloraAndFauna/FaunaNetworkSync.cs"
FAUNA_CONFIG_SCRIPT = "Assets/_Scripts/Utility/DataContainers/FaunaConfigurationSO.cs"

# Configs the stream could carry that stay local on purpose: path -> why. Each was decided by the slice named.
LOCAL_BY_DESIGN = {
    "Assets/_SO_Assets/Cell Configs/Skim Race Cell/Skim Race Shark Fauna Config Data.asset":
        "an orphan config nothing spawns (S2, 2026-12-12)",
    "Assets/_SO_Assets/Cell Configs/Tandava Cell/Tandava Swarm Fauna Config Data.asset":
        "a directed swarm: the arcade mode's director names its forms on the peer that runs it "
        "(S5, Docs/ECOSYSTEM_NETWORK_SYNC.md 3.8)",
    "Assets/_SO_Assets/Cell Configs/Tandava Severing Cell/Tandava Severing Swarm Fauna Config Data.asset":
        "a directed swarm: the arcade mode's director names its forms on the peer that runs it "
        "(S5, Docs/ECOSYSTEM_NETWORK_SYNC.md 3.8)",
}


def read(path):
    with open(path, encoding="utf-8", errors="ignore") as f:
        return f.read()


def meta_guid(path):
    m = re.search(r"^guid: (\w+)", read(path), re.M)
    return m.group(1) if m else None


def stream_classes(source_text):
    """The classes FaunaNetworkSync.StreamFlies (and its virtual-body half) names with `prefab is X`."""
    found = set()
    for name in ("StreamFlies", "StreamFliesVirtualBody"):
        m = re.search(r"static bool " + name + r"\(Fauna prefab\)\s*=>(.*?);", source_text, re.S)
        if m:
            found.update(re.findall(r"prefab is (\w+)", m.group(1)))
    return found


def inheritance(root):
    base = {}
    for cs in glob.glob(os.path.join(root, "Assets/_Scripts/**/*.cs"), recursive=True):
        for m in re.finditer(r"\bclass\s+(\w+)\s*(?:<[^>]*>)?\s*:\s*([\w.]+)", read(cs)):
            base.setdefault(m.group(1), m.group(2).split(".")[-1])
    return base


def lineage(cls, base):
    out = []
    while cls and cls not in out:
        out.append(cls)
        cls = base.get(cls)
    return out


def audit(root, local_by_design):
    """(gaps, stale, counted): gaps are (path, class) off the stream unexplained; stale are listed paths that no longer
    need listing (opted in, gone, or not a class the stream flies)."""
    flies = stream_classes(read(os.path.join(root, STREAM_SOURCE)))
    if not flies:
        raise SystemExit(f"ecology_opt_in: found no `prefab is X` in StreamFlies ({STREAM_SOURCE}): the check cannot run")
    config_guid = meta_guid(os.path.join(root, FAUNA_CONFIG_SCRIPT + ".meta"))
    script_class = {}
    for meta in glob.glob(os.path.join(root, "Assets/**/*.cs.meta"), recursive=True):
        g = meta_guid(meta)
        if g:
            script_class[g] = os.path.basename(meta)[:-len(".cs.meta")]
    prefab_path = {}
    for meta in glob.glob(os.path.join(root, "Assets/**/*.prefab.meta"), recursive=True):
        g = meta_guid(meta)
        if g:
            prefab_path[g] = meta[:-len(".meta")]
    base = inheritance(root)

    gaps, seen_streamable, counted = [], {}, 0
    for path in glob.glob(os.path.join(root, "Assets/**/*.asset"), recursive=True):
        text = read(path)
        if f"guid: {config_guid}" not in text[:3000]:
            continue
        counted += 1
        rel = os.path.relpath(path, root).replace(os.sep, "/")
        pm = re.search(r"^  FaunaPrefab: \{fileID: \d+, guid: (\w+)", text, re.M)
        if not pm or pm.group(1) not in prefab_path:
            continue
        klass = None
        for g in re.findall(r"m_Script: \{fileID: 11500000, guid: (\w+)", read(prefab_path[pm.group(1)])):
            c = script_class.get(g)
            if c and flies & set(lineage(c, base)):
                klass = c
                break
        if not klass:
            continue
        synced = bool(re.search(r"^  NetworkSynced: 1\s*$", text, re.M))
        seen_streamable[rel] = synced
        if not synced and rel not in local_by_design:
            gaps.append((rel, klass))
    stale = [p for p in local_by_design if seen_streamable.get(p) is not False]
    return sorted(gaps), sorted(stale), counted


def report(root=ROOT, local_by_design=LOCAL_BY_DESIGN, out=print):
    gaps, stale, counted = audit(root, local_by_design)
    for rel, klass in gaps:
        out(f"  FAIL off the stream: {rel} ({klass}): opt it in through its generator, or list it in "
            f"Tools/Build/ecology_opt_in.py LOCAL_BY_DESIGN with the reason")
    for rel in stale:
        out(f"  FAIL stale LOCAL_BY_DESIGN entry: {rel} (opted in, gone, or no longer a class the stream flies): remove it")
    verdict = "PASS" if not gaps and not stale else "FAIL"
    out(f"OPT-IN: {verdict}  {counted} fauna configs, {len(gaps)} off the stream unexplained, "
        f"{len(local_by_design) - len(stale)} local by design, {len(stale)} stale entries")
    return 0 if verdict == "PASS" else 1


def self_test():
    """A tiny project: one streamed class, a config opted in, one not, one listed; each planted defect must fail."""
    def project(tmp, synced_b, listed):
        def w(rel, text):
            p = os.path.join(tmp, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                f.write(text)
        w(STREAM_SOURCE, "class FaunaNetworkSync { public static bool StreamFlies(Fauna prefab) =>\n"
                         "    prefab && (prefab is LightFauna || prefab is Boid);\n}\n")
        w(FAUNA_CONFIG_SCRIPT, "class FaunaConfigurationSO {}")
        w(FAUNA_CONFIG_SCRIPT + ".meta", "guid: cfg0\n")
        w("Assets/_Scripts/A/LightFauna.cs", "class LightFauna : Fauna {}")
        w("Assets/_Scripts/A/LightFauna.cs.meta", "guid: light\n")
        w("Assets/_Scripts/A/GrownFauna.cs", "public sealed class GrownFauna : LightFauna {}")
        w("Assets/_Scripts/A/GrownFauna.cs.meta", "guid: grown\n")
        w("Assets/_Scripts/A/Rock.cs", "class Rock : Fauna {}")
        w("Assets/_Scripts/A/Rock.cs.meta", "guid: rock\n")
        for name, script in (("Fish", "grown"), ("Stone", "rock")):
            w(f"Assets/P/{name}.prefab", f"  m_Script: {{fileID: 11500000, guid: {script}, type: 3}}\n")
            w(f"Assets/P/{name}.prefab.meta", f"guid: p{name}\n")
        def cfg(name, prefab, synced):
            w(f"Assets/C/{name}.asset", "  m_Script: {fileID: 11500000, guid: cfg0, type: 3}\n"
              f"  FaunaPrefab: {{fileID: 1, guid: p{prefab}, type: 3}}\n" + ("  NetworkSynced: 1\n" if synced else ""))
        cfg("A", "Fish", True)
        cfg("B", "Fish", synced_b)
        cfg("L", "Fish", False)
        cfg("S", "Stone", False)        # a class the stream does not fly: never a gap
        return {"Assets/C/L.asset": "planted"} if listed else {}

    cases = [
        ("a grown fauna config off the stream is caught", False, True, 1),
        ("every config on the stream or listed passes", True, True, 0),
        ("an unlisted local config is caught", True, False, 1),
    ]
    for label, synced_b, listed, want in cases:
        with tempfile.TemporaryDirectory() as tmp:
            local = project(tmp, synced_b, listed)
            got = report(tmp, local, out=lambda *_: None)
            if got != want:
                print(f"ecology_opt_in self-test: FAIL, {label} (exit {got}, wanted {want})")
                return 1
    with tempfile.TemporaryDirectory() as tmp:
        local = project(tmp, True, True)
        local["Assets/C/A.asset"] = "listed but opted in"
        if report(tmp, local, out=lambda *_: None) != 1:
            print("ecology_opt_in self-test: FAIL, a stale LOCAL_BY_DESIGN entry passed")
            return 1
    print("ecology_opt_in self-test: ok (4 planted cases)")
    return 0


if __name__ == "__main__":
    sys.exit(self_test() if "--self-test" in sys.argv[1:] else report())
