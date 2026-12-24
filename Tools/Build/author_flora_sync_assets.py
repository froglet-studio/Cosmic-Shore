#!/usr/bin/env python3
"""Flora network sync: the per-class audit, the opt-out table, and the late-join payload.

Every flora species replicates its PLACEMENT through the cell's FloraNetworkSync (Docs/ECOSYSTEM_NETWORK_SYNC.md
§4; Docs/Multiplayer/ECOLOGY_SYNC_PLAN.md S3). Since 2026-12-12 FloraConfigurationSO.NetworkSynced defaults to ON,
so a config that says nothing replicates, and every flora family passes the audit (CLASS_AUDIT below, the table in
ECOSYSTEM_NETWORK_SYNC.md §4). This tool owns the one field:

  --check   fails when a config is OFF without a reason in OPT_OUT, a config's FloraPrefab resolves to a flora class
            the audit does not list (a new family must be audited before it replicates), or the C# slot size drifts
            from the one priced here. Run by the ship gates (the author_*_assets.py glob).
  --write   turns ON every config that is OFF without a reason (a config no generator owns; a generator that writes
            `NetworkSynced: 0` must be changed at its template, or its own --check fails).
  --measure prints bytes per slot and the late-join payload of every spawn profile, biggest first.

The payload is priced at the slot's peak: the list grows to the most plants alive at once (a spent slot is reused),
which is bounded by the sum of the profile's per-species caps (MaxLivePopulation x FloraPopulationScale). A species
with no cap (0) is bounded by the cell's Frenzy volume instead; it is priced at its seed floor and listed.
"""
import argparse
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
assert os.path.isdir(os.path.join(ROOT, "Assets")), ROOT

SYNC_CS = "Assets/_Scripts/Controller/Environment/FloraNetworkSync.cs"
CONFIG_CS = "Assets/_Scripts/Utility/DataContainers/FloraConfigurationSO.cs"
PROFILE_CS = "Assets/_Scripts/Utility/DataContainers/SpawnProfileSO.cs"

# The bytes a FloraSlotData costs on the wire (protocol 51): position 8, attitude 8, species 2, up 2, palette 1.
# FloraSlotDataTests measures it through NetworkSerialize; this tool reads the C# constant and fails on drift.
WIRE_BYTES_PER_SLOT = 21
# NetworkList initial sync: the count, then each slot.
LIST_HEADER_BYTES = 4

# The audit (Docs/ECOSYSTEM_NETWORK_SYNC.md §4). A class listed here passes: it plants through the Cell's seam with
# fromReplication honoured, its births register a slot, its death flips the slot, and a puppet client is safe.
# The note is what the audit found; the table in the doc is the full text.
CLASS_AUDIT = {
    "BranchingFlora": "pass - the secondary lifeform (cacti, pine, nerve) is growth, parented to the plant",
    "PhyllotacticFlora": "pass - grows along the replicated site up",
    "MandelbulbFlora": "pass - grows along the replicated site up (all four Mandelbulb species)",
    "AssembledFlora": "pass - lattice colonies (gyroid, Schwarz P, quasicrystal) rebuild as founders on a client; "
                      "their seams are local growth",
    "BorromeanFlora": "pass - stands in the replicated face (was a random face per peer)",
    "LimbMapFlora": "pass - one table a species, stands in the replicated face (the plant maker's species)",
    "NestedGyroidFlora": "pass - founds its frame at the replicated attitude",
    "BreathingCrystalFlora": "pass - stands in the replicated pose, identity included",
    "BeeHiveFlora": "pass - replicated attitude; bees ride the fauna stream (S2), comb past the seed is fed by them",
    "SnapTrapFlora": "pass - replicated axis; a replicated daughter is paid from the rhizome",
    "PhysarumSclerotium": "pass - a replicated daughter is paid from the network's reserve",
}

# Configs that stay OFF, each with its reason. Keyed by the asset path under Assets/. Empty: no class failed.
OPT_OUT = {}


def rel(p):
    return os.path.relpath(p, ROOT)


def read(p):
    with open(p, encoding="utf-8", errors="ignore") as f:
        return f.read()


def guid_of(path):
    m = re.search(r"guid: ([0-9a-f]{32})", read(os.path.join(ROOT, path) + ".meta"))
    assert m, path
    return m.group(1)


def index_guids():
    g2p = {}
    for meta in glob.glob(os.path.join(ROOT, "Assets", "**", "*.meta"), recursive=True):
        try:
            head = read(meta)[:400]
        except OSError:
            continue
        m = re.search(r"guid: ([0-9a-f]{32})", head)
        if m:
            g2p[m.group(1)] = meta[:-5]
    return g2p


def script_class(g2p, script_guid):
    p = g2p.get(script_guid)
    return os.path.splitext(os.path.basename(p))[0] if p and p.endswith(".cs") else None


def prefab_flora_class(g2p, prefab_path, file_id, depth=0):
    """The class of the MonoBehaviour `file_id` names in a prefab (following a variant to its source)."""
    text = read(prefab_path)
    m = re.search(r"--- !u!114 &%s\n(?:.*\n)*?  m_Script: \{fileID: \d+, guid: ([0-9a-f]{32})" % re.escape(file_id), text)
    if m:
        return script_class(g2p, m.group(1))
    # A component a variant inherits: the variant's own block is stripped; the source names the class.
    src = re.search(r"m_SourcePrefab: \{fileID: \d+, guid: ([0-9a-f]{32})", text)
    if src and depth < 8 and src.group(1) in g2p:
        stripped = re.search(r"--- !u!114 &%s stripped\n(?:.*\n)*?  m_CorrespondingSourceObject: "
                             r"\{fileID: (\d+), guid: ([0-9a-f]{32})" % re.escape(file_id), text)
        if stripped:
            return prefab_flora_class(g2p, g2p[stripped.group(2)], stripped.group(1), depth + 1)
    return None


def flora_configs(g2p):
    script = guid_of(CONFIG_CS)
    out = []
    for p in glob.glob(os.path.join(ROOT, "Assets", "**", "*.asset"), recursive=True):
        text = read(p)
        if f"guid: {script}, type: 3" not in text[:800]:
            continue
        synced = re.search(r"^  NetworkSynced: (\d)$", text, re.M)
        prefab = re.search(r"^  FloraPrefab: \{fileID: (-?\d+)(?:, guid: ([0-9a-f]{32}))?", text, re.M)
        cls = None
        if prefab and prefab.group(2) and prefab.group(2) in g2p:
            cls = prefab_flora_class(g2p, g2p[prefab.group(2)], prefab.group(1))
        cap = re.search(r"^  MaxLivePopulation: (\d+)$", text, re.M)
        floor = re.search(r"^  PopulationSize: (\d+)$", text, re.M)
        out.append({
            "path": rel(p),
            "guid": guid_of(rel(p)),
            # absent key = the C# default, which is ON
            "synced": synced is None or synced.group(1) == "1",
            "explicit_off": synced is not None and synced.group(1) == "0",
            "has_prefab": bool(prefab and prefab.group(2)),
            "class": cls,
            "cap": int(cap.group(1)) if cap else 0,
            "floor": int(floor.group(1)) if floor else 0,
        })
    return out


def spawn_profiles(g2p):
    script = guid_of(PROFILE_CS)
    out = []
    for p in glob.glob(os.path.join(ROOT, "Assets", "**", "*.asset"), recursive=True):
        text = read(p)
        if f"guid: {script}, type: 3" not in text[:800]:
            continue
        m = re.search(r"^  SupportedFloras:\n((?:  - .*\n)*)", text, re.M)
        floras = re.findall(r"guid: ([0-9a-f]{32})", m.group(1)) if m else []
        scale = re.search(r"^  FloraPopulationScale: ([\d.eE+-]+)$", text, re.M)
        out.append({"path": rel(p), "floras": floras, "scale": float(scale.group(1)) if scale else 1.0})
    return out


def scaled(authored, scale):
    # SpawnProfileSO.ScaleFloraPopulation, half rounded UP
    if authored <= 0 or scale <= 0 or abs(scale - 1.0) < 1e-6:
        return authored
    return max(1, int(authored * scale + 0.5))


def check_constants(errors):
    cs = read(os.path.join(ROOT, SYNC_CS))
    m = re.search(r"WireBytesPerSlot = ([\d +]+);", cs)
    got = sum(int(x) for x in m.group(1).split("+")) if m else None
    if got != WIRE_BYTES_PER_SLOT:
        errors.append(f"{SYNC_CS}: WireBytesPerSlot is {got}, this tool prices {WIRE_BYTES_PER_SLOT}; "
                      "re-measure the payload and update WIRE_BYTES_PER_SLOT")
    if not re.search(r"public bool NetworkSynced = true;", read(os.path.join(ROOT, CONFIG_CS))):
        errors.append(f"{CONFIG_CS}: NetworkSynced no longer defaults to true - every config that omits the key "
                      "would silently stop replicating")


def audit(configs, errors):
    for c in configs:
        if c["explicit_off"] and c["path"] not in OPT_OUT:
            errors.append(f"{c['path']}: NetworkSynced is OFF with no reason in OPT_OUT "
                          "(run --write, or change the generator that writes it)")
        if c["has_prefab"] and c["synced"] and c["class"] not in CLASS_AUDIT:
            errors.append(f"{c['path']}: its prefab's flora class '{c['class']}' is not in CLASS_AUDIT - audit "
                          "it against the replication seam (Docs/ECOSYSTEM_NETWORK_SYNC.md §4) before it replicates")
    for p in OPT_OUT:
        if not os.path.exists(os.path.join(ROOT, p)):
            errors.append(f"OPT_OUT names {p}, which does not exist")


def measure(configs, profiles):
    by_guid = {c["guid"]: c for c in configs}
    rows = []
    for prof in profiles:
        slots, uncapped, n = 0, [], 0
        for g in prof["floras"]:
            c = by_guid.get(g)
            if not c or not c["synced"]:
                continue
            n += 1
            if c["cap"] > 0:
                slots += scaled(c["cap"], prof["scale"])
            else:
                slots += scaled(c["floor"], prof["scale"])
                uncapped.append(os.path.basename(c["path"]))
        if n:
            rows.append((slots, prof["path"], n, uncapped))
    rows.sort(reverse=True)
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--measure", action="store_true")
    ap.add_argument("--top", type=int, default=12)
    args = ap.parse_args()

    g2p = index_guids()
    configs = flora_configs(g2p)
    errors = []
    check_constants(errors)

    if args.write:
        for c in configs:
            if c["explicit_off"] and c["path"] not in OPT_OUT:
                p = os.path.join(ROOT, c["path"])
                text = re.sub(r"^  NetworkSynced: 0$", "  NetworkSynced: 1", read(p), count=1, flags=re.M)
                with open(p, "w", encoding="utf-8", newline="\n") as f:
                    f.write(text)
                print(f"opted in {c['path']}")
        configs = flora_configs(g2p)

    audit(configs, errors)

    synced = sum(1 for c in configs if c["synced"])
    classes = {}
    for c in configs:
        classes.setdefault(c["class"] or "(no prefab)", [0, 0])
        classes[c["class"] or "(no prefab)"][0 if c["synced"] else 1] += 1
    print(f"flora configs: {len(configs)}; replicated {synced}; off {len(configs) - synced} "
          f"(OPT_OUT {len(OPT_OUT)})")
    for k in sorted(classes):
        print(f"  {k:24s} on {classes[k][0]:4d}  off {classes[k][1]:3d}  {CLASS_AUDIT.get(k, '')}")

    if args.measure or not args.check:
        rows = measure(configs, spawn_profiles(g2p))
        print(f"\nbytes per slot: {WIRE_BYTES_PER_SLOT} (was 33 before protocol 51: Vector3 12 + Quaternion 16 + 5)")
        print(f"late-join payload, peak slots = sum of the profile's caps (top {args.top} of {len(rows)} profiles):")
        for slots, path, n, uncapped in rows[:args.top]:
            payload = LIST_HEADER_BYTES + slots * WIRE_BYTES_PER_SLOT
            old = LIST_HEADER_BYTES + slots * 33
            note = f"  (uncapped, priced at the floor: {', '.join(uncapped)})" if uncapped else ""
            print(f"  {slots:5d} slots  {payload:7d} B (was {old:7d})  {n:2d} species  "
                  f"{os.path.basename(path)}{note}")

    if errors:
        print("\nFAIL")
        for e in errors:
            print("  " + e)
        return 1
    print("\nOK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
