#!/usr/bin/env python3
"""The arcade contract: does every card a player can launch have the standard arcade architecture?

    python3 Tools/Build/check_arcade_contract.py              # per-game table; exit 1 on a finding not in the baseline
    python3 Tools/Build/check_arcade_contract.py --json       # the same result as JSON on stdout
    python3 Tools/Build/check_arcade_contract.py --findings   # only the findings, one per line
    python3 Tools/Build/check_arcade_contract.py --markdown   # the table as Markdown (Docs/Reports/ARCADE_CONTRACT.md)
    python3 Tools/Build/check_arcade_contract.py --self-test  # a negative control per rule: prove each one fires

WHAT IT READS. Every card on the Arcade and Arena rosters (`GameLists/ArcadeGames.asset`, `ArenaGames.asset`), the
card's scene, the prefabs that scene instances (followed through nested prefabs and variants), the assets its
controller points at, and the C# class hierarchy under `Assets/`. No Unity, no per-game code: a card is covered
the day it is listed, because every rule is derived from the card, its scene and the shared platform.

THE CONTRACT (one column each; `Docs/Reports/ARCADE_CONTRACT.md` says each in plain words):

  panel          the card opens on a configure panel in the menu, and on the right one (Maelstrom, arena, arcade)
  menu           once, on the `(menu)` row, from Menu_Main.unity with its overrides applied: one modal authors the
                 launch panel list; no empty slot, one panel a class, a subclass before its base; every panel's
                 controls wired (name, briefing, Start, four intensity buttons in slots 1-4, three domain tiles, seat
                 lineup, seat card with a tile a playable domain, the AI difficulty row with every level); a host
                 window exactly where the panel lives in its own; no nulling override
  scene          the card's scene exists once and is enabled in the build settings (check_gamelist_scenes' own index)
  card           the card's own numbers are sane: mode declared, a name, hulls, ordered player / domain / intensity
                 ranges inside the engine's limits, an arena card pinned to the arena intensity
  controller     exactly one `MiniGameControllerBase` subclass in the scene
  spawn          `ServerPlayerVesselInitializerWithAI` + `ClientPlayerVesselInitializer`, wired to each other, to the
                 vessel prefab container, the AI player prefab and the AI profile list; AI spawning on
  canvas         one instance of the shared `CORE/GameCanvas.prefab` (or a variant of it, never a copy), with no
                 removed objects or components, and no second HUD / scoreboard living outside it
  hud scoreboard results pause
                 the canvas carries each of them and the scene neither removes nor switches them off
  turns          one `TurnMonitorController` whose list names every turn monitor in the scene, and at least one
  score          the mode scores through a `ScoringRuleSO` its controller points at, or a score tracker in the scene
  platform       the scene has every platform component nine in ten listed scenes have (crystal manager, cell and
                 its network syncs, the elemental comeback, the volume HUD...)
  wiring         no platform reference left empty that nine in ten scenes wire, and no reference to an object the
                 scene no longer contains
  null-override  no scene override that NULLS a reference a shared prefab wires (`objectReference: {fileID: 0}`)
  events         no UnityEvent bound to a concrete controller subclass, and none that calls a method on nothing
  intensity      the card's Min/MaxIntensity against the scene's ladder: an intensity-wise cell with fewer rungs than
                 the card offers, a `...ByIntensity` list shorter than the card offers, or nothing that reads intensity
  domains        the card's Min/MaxDomainsAllowed against the controller family, the one-team rule
                 (`ArcadeGameConfigureModal.NeedsTwoTeams`), a fixed team shape in the scene, and what the results
                 screen can draw
  players        the card's seats (`SO_ArcadeGame.MaxSeats`) against where the scene can stand pilots
  ai             the configure panel offers AI difficulty on every card: the scene's spawner must be the one that
                 stamps it, and a mode listed as carrying its own handicap must be one that has it
  vessels        every hull the card lists has a prefab in the vessel prefab container, and that prefab carries an
                 `AIPilot` (an AI seat in a hull without one sits still)

BASELINE. `Tools/Build/arcade_contract_baseline.txt` holds one line per known finding, with a reason:
`<card asset name>  <rule>  <reason>`. A reason that starts with `OPEN` marks a KNOWN DEFECT nobody has fixed yet:
it is printed on every run and does not fail, so the gate stops NEW defects without hiding the old ones. Any other
reason is an accepted exception. A finding not in the baseline fails; so does a baseline line that no longer matches
anything (a spent line is deleted, not kept).

Exit code 0 when clean against the baseline, 1 on a finding, 2 on a setup error.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_gamelist_scenes as gl  # noqa: E402  (the roster / scene / build-settings index lives there)
import gamecanvas_unification_report as gc  # noqa: E402  (the overrides a canvas instance may carry)

ROOT = gl.ROOT
ROSTERS = ["Assets/_SO_Assets/Games/GameLists/ArcadeGames.asset",
           "Assets/_SO_Assets/Games/GameLists/ArenaGames.asset"]
BASELINE = "Tools/Build/arcade_contract_baseline.txt"
CANVAS_PREFAB = "Assets/_Prefabs/CORE/GameCanvas.prefab"
VESSEL_CONTAINER_SCRIPT = "VesselPrefabContainer"
GAME_MODES_CS = "Assets/_Scripts/Data/Enums/GameModes.cs"
ONE_TEAM_RULE_CS = "Assets/_Scripts/UI/Modals/ArcadeGameConfigureModal.OneTeamRule.cs"
STATS_CS = "Assets/_Scripts/UI/UGSStatsManager.cs"
PLATFORM_ROW = "(platform)"
AI_DIFFICULTY_CS = "Assets/_Scripts/Data/Enums/AIDifficulty.cs"

MENU_SCENE = "Assets/_Scenes/Menu_Main.unity"
MENU_ROW = "(menu)"
DOMAINS_CS = "Assets/_Scripts/Data/Enums/Domains.cs"
PANEL_BASE = "ArcadeLaunchPanel"
MODAL = "ArcadeGameConfigureModal"
# How each launch panel class answers `Handles(card)`; the modal opens the FIRST panel in its list that says yes.
# One line per panel class (three exist), read off the three `Handles` bodies: this is the only per-class knowledge
# the menu rules carry, and a panel class missing here is itself a finding.
PANEL_HANDLES = {
    "MaelstromLaunchPanel": lambda card, mode, on_roster: mode == "Maelstrom",
    "ArenaLaunchPanel": lambda card, mode, on_roster: card["arena"] or on_roster,
    "MinigameLaunchPanel": lambda card, mode, on_roster: mode != "Maelstrom",
}
# The controls every panel must have wired for the configure panel to offer what Yash named.
PANEL_REFS = ["gameNameText", "briefing", "startButton", "seatLineup", "seatCard", "aiDifficultyPicker",
              "waitingForOthersLabel"]

RULES = ["panel", "menu", "scene", "card", "controller", "spawn", "canvas", "hud", "scoreboard", "results", "pause", "turns",
         "score", "platform", "wiring", "null-override", "events", "intensity", "domains", "players", "ai",
         "vessels"]

# Real play (Tools/Build/arcade_fidelity.py --realplay) ends a match that has not ended by itself by raising the
# game's turn-end event. A controller whose turn end ends the match only once its own objective is reached answers
# that with a new round, so real play has to know it: RealPlayRun.EndsOnlyOnItsObjective names those controllers.
REAL_PLAY_RUN_CS = "Assets/_Scripts/System/RealPlayFidelity/RealPlayRun.cs"
TURN_END_RE = re.compile(r"\boverride\s+void\s+OnTurnEndedCustom\s*\(\s*\)")
OBJECTIVE_GATE_RE = re.compile(r"\bif\s*\(\s*!\s*[\w.]+\.IsObjectiveReached\s*\([^;{}]*\)\s*\)\s*\{?\s*return\b")
REAL_PLAY_RACES_RE = re.compile(r"\bbool\s+EndsOnlyOnItsObjective\s*\([^)]*\)\s*=>\s*([^;]+);")

CONTROLLER_BASE = "MiniGameControllerBase"
DOMAIN_CONTROLLER = "MultiplayerDomainGamesController"
# The shared bases every controller sits on: their code is the platform's, so it is not evidence that a MODE
# reads intensity.
PLATFORM_CONTROLLERS = {CONTROLLER_BASE, "MultiplayerMiniGameControllerBase", DOMAIN_CONTROLLER,
                        "SinglePlayerMiniGameControllerBase", "NetworkBehaviour", "MonoBehaviour"}
# The monitors a one-team lobby can never end on (ArcadeGameConfigureModal.OneTeamRule.cs says why).
TWO_TEAM_MONITORS = {"CombatPointTurnMonitorBase", "NetworkJoustCollisionTurnMonitor"}
# What each canvas column needs the shared canvas to carry.
CANVAS_PARTS = {"hud": ["MiniGameHUD"], "scoreboard": ["Scoreboard"],
                "results": ["EndGameSequencer", "Scoreboard"], "pause": ["PauseMenu"]}
# The Scoreboard references that let the results screen draw any number of teams (rows and headers are spawned).
RESULTS_TEAM_REFS = ["playerCardContainer", "playerCardPrefab", "teamHeaderPrefab"]
RESULTS_VERSUS_REFS = ["versusView", "versusRowPrefab"]
CONSENSUS = 0.9          # "nine in ten listed scenes"
CONSENSUS_MIN_SCENES = 10
MAX_INTENSITY, MAX_DOMAINS, MAX_PER_TEAM, ARENA_INTENSITY = 4, 3, 3, 2
ID_MASK = 0x7FFFFFFFFFFFFFFF

REF_RE = re.compile(r"\{fileID: (-?\d+)(?:, guid: ([0-9a-f]{32}), type: \d+)?\}")
DOC_RE = re.compile(r"^--- !u!(\d+) &(-?\d+)( stripped)?\s*$", re.M)
SCRIPT_RE = re.compile(r"m_Script: \{fileID: \d+, guid: ([0-9a-f]{32})")
MOD_RE = re.compile(
    r"- target: \{fileID: (-?\d+), guid: ([0-9a-f]{32}), type: \d+\}\n\s+propertyPath: (.*)\n\s+value: ?(.*)\n"
    r"\s+objectReference: \{fileID: (-?\d+)(?:, guid: ([0-9a-f]{32}), type: \d+)?\}")
CLASS_RE = re.compile(r"\b(?:class|interface|struct)\s+(\w+)\s*(?:<[^>{]*>)?\s*(?::\s*([^{]+?))?\s*(?:where\b[^{]*)?\{")


def find_mods(body: str) -> "list[tuple]":
    """A prefab instance's overrides: (target fileID, target guid, propertyPath, value, reference fileID, reference guid).
    Unity quotes a property path that ends in an index (`'monitors.Array.data[0]'`); the quotes are dropped here."""
    return [(t, g, gl.unquote(prop), value, r, rg) for t, g, prop, value, r, rg in MOD_RE.findall(body)]


def unwrap(text: str) -> str:
    """Unity wraps a long flow map (`{fileID: ..., guid: ...,\\n    type: 3}`) across lines; join them."""
    return re.sub(r",\n\s+(?=[a-z]+: [^\n{}]*\})", ", ", text)


class Doc:
    __slots__ = ("cls", "fid", "stripped", "body", "_fields")

    def __init__(self, cls, fid, stripped, body):
        self.cls, self.fid, self.stripped, self.body, self._fields = cls, fid, stripped, body, None

    @property
    def script(self):
        m = SCRIPT_RE.search(self.body)
        return m.group(1) if m else None

    @property
    def fields(self) -> "dict[str, str]":
        """Top-level `  key: value` blocks of the object, each as its raw text (continuation lines included)."""
        if self._fields is None:
            out, key = {}, None
            for line in self.body.split("\n")[1:]:
                m = re.match(r"^  ([A-Za-z_]\w*):(.*)$", line)
                if m:
                    key = m.group(1)
                    out[key] = m.group(2).strip()
                elif key is not None:
                    out[key] += "\n" + line
            self._fields = out
        return self._fields

    def ref(self, field):
        """(fileID, guid) of a reference field, or None when the field is absent or not a reference."""
        m = REF_RE.match(self.fields.get(field, "").strip())
        return (int(m.group(1)), m.group(2)) if m else None

    def items(self, field) -> "list[str]":
        """The entries of a list field (`[]` and an absent field are both empty)."""
        raw = self.fields.get(field, "")
        return [x for x in re.split(r"\n  - ", "\n" + raw.split("\n", 1)[1])[1:]] if "\n" in raw else []


LOCAL_REF_RE = re.compile(r"\{fileID: (-?\d+)\}")


class ShiftedDoc(Doc):
    """An object inside a nested prefab, as the OUTER file addresses it: its own id and every local reference it
    holds are `(nested instance fileID ^ id) & 0x7FF...`, the same arithmetic Unity uses for a stripped object."""

    def __init__(self, source: Doc, key):
        super().__init__(source.cls, (key ^ source.fid) & ID_MASK, False, source.body)
        self.source, self.key = source, key

    @property
    def fields(self):
        if self._fields is None:
            shift = lambda m: "{fileID: %d}" % ((self.key ^ int(m.group(1))) & ID_MASK if int(m.group(1)) else 0)  # noqa: E731
            self._fields = {k: LOCAL_REF_RE.sub(shift, v) for k, v in self.source.fields.items()}
        return self._fields


class InstanceDoc(Doc):
    """A component that lives inside a prefab instance, as the scene sees it: the prefab's object with the scene's
    overrides applied (scalars, references, and `list.Array.size` / `list.Array.data[i]`)."""

    def __init__(self, source: Doc, instance, mods):
        shifted = ShiftedDoc(source, instance)
        super().__init__(source.cls, shifted.fid, False, source.body)
        self.instance = instance
        fields = dict(shifted.fields)
        source = shifted
        lists = {}
        for _t, _g, prop, value, ref_fid, ref_guid in mods:
            ref = "{fileID: %s%s}" % (ref_fid, ", guid: %s, type: 2" % ref_guid if ref_guid else "")
            new = value.strip() or (ref if int(ref_fid) or prop in fields and REF_RE.match(fields[prop]) else "")
            m = re.match(r"^(\w+)\.Array\.(size|data\[(\d+)\])$", prop)
            if m:
                items = lists.setdefault(m.group(1), source.items(m.group(1)))
                if m.group(2) == "size":
                    n = int(value or 0)
                    items[:] = (items + ["{fileID: 0}"] * n)[:n]
                elif int(m.group(3)) < len(items):
                    items[int(m.group(3))] = new
                else:
                    items.extend(["{fileID: 0}"] * (int(m.group(3)) - len(items)) + [new])
            elif re.match(r"^\w+$", prop):
                fields[prop] = new
        for name, items in lists.items():
            fields[name] = "".join("\n  - " + i for i in items) if items else "[]"
        self._fields = fields


def parse_docs(text: str) -> "list[Doc]":
    text = unwrap(text)
    marks = list(DOC_RE.finditer(text))
    return [Doc(int(m.group(1)), int(m.group(2)), bool(m.group(3)),
                text[m.end():marks[i + 1].start() if i + 1 < len(marks) else len(text)])
            for i, m in enumerate(marks)]


class Repo:
    """The tree as the checker reads it. `overlay` replaces a file's text in memory (the self-test's mutations)."""

    def __init__(self, overlay=None):
        self.overlay = dict(overlay or {})
        self._docs = {}

    def read(self, rel: str) -> str:
        if rel in self.overlay:
            return self.overlay[rel]
        return gl.read(os.path.join(ROOT, rel))

    def exists(self, rel: str) -> bool:
        return rel in self.overlay or os.path.exists(os.path.join(ROOT, rel))

    def docs(self, rel: str) -> "list[Doc]":
        if rel not in self._docs:
            self._docs[rel] = parse_docs(self.read(rel))
        return self._docs[rel]


class Index:
    """What is read once per run from disk: guids, scenes, the build settings and the C# class hierarchy."""

    def __init__(self):
        assets = os.path.join(ROOT, "Assets")
        self.guid_path = gl.index_guids(assets)
        self.scenes = gl.index_scenes(assets)
        self.build = gl.index_build_settings(os.path.join(ROOT, "ProjectSettings", "EditorBuildSettings.asset"))
        self.bases = collections.defaultdict(set)       # class -> every base / interface it names
        self.class_files = collections.defaultdict(list)
        for dirpath, _, files in os.walk(assets):
            for name in files:
                if not name.endswith(".cs"):
                    continue
                path = os.path.join(dirpath, name)
                src = re.sub(r"//[^\n]*", "", gl.read(path))
                for m in CLASS_RE.finditer(src):
                    cls = m.group(1)
                    self.class_files[cls].append(gl.rel_path(path))
                    for base in re.split(r",", m.group(2) or ""):
                        base = re.sub(r"<.*", "", base).strip().split(".")[-1]
                        if base:
                            self.bases[cls].add(base)
        self._src = {}

    def class_of(self, guid):
        """The class a script guid names (Unity: the file's own name), or None for a package / engine script."""
        path = self.guid_path.get(guid or "")
        return os.path.splitext(os.path.basename(path))[0] if path and path.endswith(".cs") else None

    def ancestors(self, cls) -> "set[str]":
        out, todo = set(), [cls]
        while todo:
            for base in self.bases.get(todo.pop(), ()):
                if base not in out:
                    out.add(base)
                    todo.append(base)
        return out

    def derives(self, cls, base) -> bool:
        return bool(cls) and (cls == base or base in self.ancestors(cls))

    def source(self, cls) -> str:
        if cls not in self._src:
            self._src[cls] = "\n".join(gl.read(os.path.join(ROOT, p)) for p in self.class_files.get(cls, ()))
        return self._src[cls]


class Prefab:
    """A prefab flattened through its nested prefabs and variant bases.

    Unity addresses an object inside a nested prefab by `(nested instance fileID ^ the object's fileID) & 0x7FF...`,
    which is the id a scene override uses and which appears nowhere in the outer prefab's YAML. Flattening with the
    same arithmetic is what lets an override on the pause panel or the scoreboard rows be resolved at all.
    """

    def __init__(self, repo: Repo, index: Index, rel: str, _seen=()):
        self.rel = rel
        self.objects = {}     # fileID -> Doc
        self.refs = {}        # (fileID, propertyPath) -> bool: the reference an outer prefab's override leaves
        self.classes = set()
        self.base_guids = set()
        if rel in _seen or not repo.exists(rel):
            return
        for doc in repo.docs(rel):
            if doc.cls == 1001:
                src = re.search(r"m_SourcePrefab: \{fileID: \d+, guid: ([0-9a-f]{32})", doc.body)
                path = index.guid_path.get(src.group(1)) if src else None
                if not path or not path.endswith(".prefab"):
                    continue
                self.base_guids.add(src.group(1))
                inner = Prefab(repo, index, path, _seen + (rel,))
                self.base_guids |= inner.base_guids
                for fid, obj in inner.objects.items():
                    self.objects[(doc.fid ^ fid) & ID_MASK] = ShiftedDoc(obj, doc.fid)
                for (fid, path_), wired in inner.refs.items():
                    self.refs[((doc.fid ^ fid) & ID_MASK, path_)] = wired
                removed = re.search(r"m_RemovedComponents:(.*?)\n    m_Removed", doc.body, re.S)
                gone = {(doc.fid ^ int(f)) & ID_MASK for f, _ in REF_RE.findall(removed.group(1))} if removed else set()
                for fid in gone:
                    self.objects.pop(fid, None)
                for fid, _guid, prop, value, ref_fid, _ in find_mods(doc.body):
                    if not value.strip():
                        self.refs[((doc.fid ^ int(fid)) & ID_MASK, prop)] = int(ref_fid) != 0
            elif not doc.stripped:
                self.objects[doc.fid] = doc
        for obj in self.objects.values():
            cls = index.class_of(obj.script)
            if cls:
                self.classes.add(cls)

    def wired(self, fid, prop):
        """True / False when the prefab wires / leaves empty the reference at `prop`; None when it cannot tell."""
        if (fid, prop) in self.refs:
            return self.refs[(fid, prop)]
        obj = self.objects.get(fid)
        if obj is None:
            return None
        m = re.match(r"^(\w+)(?:\.Array\.data\[(\d+)\])?$", prop)
        if not m:
            return None
        if m.group(2) is None:
            ref = obj.ref(m.group(1))
        else:
            items = obj.items(m.group(1))
            hit = REF_RE.match(items[int(m.group(2))].strip()) if int(m.group(2)) < len(items) else None
            ref = (int(hit.group(1)), hit.group(2)) if hit else None
        return None if ref is None else ref[0] != 0

    def component(self, index: Index, base: str):
        """(fileID, Doc) of the first component whose class is, or derives from, `base`."""
        for fid, obj in self.objects.items():
            if index.derives(index.class_of(obj.script), base):
                return fid, obj
        return None, None


class Checker:
    def __init__(self, index: Index, repo: Repo = None, consensus=None):
        self.index, self.repo = index, repo or Repo()
        self._prefabs, self._scenes = {}, {}
        self.consensus = consensus
        self.shared = {}        # ("scene", name) / ("mode", id) -> the cards that name it
        self.enum_cache = {}

    # ---- shared readers -------------------------------------------------------------------------------------

    def prefab(self, rel) -> Prefab:
        if rel not in self._prefabs:
            self._prefabs[rel] = Prefab(self.repo, self.index, rel)
        return self._prefabs[rel]

    def game_modes(self) -> "dict[int, str]":
        if "modes" not in self.enum_cache:
            src = re.sub(r"//[^\n]*", "", self.repo.read(GAME_MODES_CS))
            self.enum_cache["modes"] = {int(v): k for k, v in re.findall(r"\b(\w+)\s*=\s*(-?\d+)\s*,", src)}
        return self.enum_cache["modes"]

    def mode_list(self, rel, method) -> "set[str]":
        """The `GameModes.X` members a C# predicate names (`NeedsTwoTeams`, `HasOwnHandicap`)."""
        key = (rel, method)
        if key not in self.enum_cache:
            m = re.search(r"\b%s\(GameModes mode\)\s*=>(.*?);" % method, self.repo.read(rel), re.S) \
                if self.repo.exists(rel) else None
            self.enum_cache[key] = set(re.findall(r"GameModes\.(\w+)", m.group(1))) if m else set()
        return self.enum_cache[key]

    def cards(self) -> "list[tuple[str, str]]":
        """(roster name, card path) for every card on the Arcade and Arena rosters, in roster order."""
        out, seen = [], set()
        for rel in ROSTERS:
            for guid in gl.parse_entries(self.repo.read(rel)):
                path = self.index.guid_path.get(guid or "")
                if path and path not in seen:
                    seen.add(path)
                    out.append((os.path.splitext(os.path.basename(rel))[0], path))
        return out

    def card_facts(self, rel) -> dict:
        doc = [d for d in self.repo.docs(rel) if d.cls == 114][0]
        f = doc.fields

        def num(key, default):
            try:
                return int(float(f.get(key, default)))
            except ValueError:
                return default
        vessels = [REF_RE.match(x.strip()) for x in doc.items("Vessels")]
        return {
            "path": rel, "name": gl.unquote(f.get("m_Name", "")), "display": gl.unquote(f.get("DisplayName", "")),
            "mode": num("Mode", 0), "scene": gl.unquote(f.get("SceneName", "")),
            "vessels": [(v.group(2) if v and int(v.group(1)) else None) for v in vessels],
            "min_players": num("MinPlayersAllowed", 1), "max_players": num("MaxPlayersAllowed", 2),
            "min_domains": num("MinDomainsAllowed", 1), "max_domains": num("MaxDomainsAllowed", 3),
            "min_intensity": num("MinIntensity", 1), "max_intensity": num("MaxIntensity", 4),
            "arena": num("ArenaRules", 0) == 1, "golf": num("GolfScoring", 0) == 1,
        }

    def card_seats(self, card) -> int:
        """`SO_ArcadeGame.MaxSeats`: three a team, and on an arena card one pilot a hull."""
        seats = min(card["max_players"], MAX_PER_TEAM * max(1, card["max_domains"]))
        classes = {self.vessel_class(g)[0] for g in card["vessels"] if g} - {None}
        return min(seats, len(classes)) if card["arena"] and classes else seats

    # ---- the menu -------------------------------------------------------------------------------------------

    def menu(self) -> dict:
        """The configure modal as Menu_Main stands it up: the one modal that authors a launch panel list, that list
        with the scene's overrides applied, and every launch panel in the scene by fileID."""
        if "menu" in self.enum_cache:
            return self.enum_cache["menu"]
        ix = self.index
        out = {"modals": [], "owner": None, "list": [], "panels": {}, "comps": {}, "facts": None}
        if self.repo.exists(MENU_SCENE):
            facts = self.scene_facts(MENU_SCENE)
            out["facts"] = facts
            for cls, doc in facts["comps"]:
                out["comps"][doc.fid] = (cls, doc)
                if ix.derives(cls, PANEL_BASE):
                    out["panels"][doc.fid] = (cls, doc)
                if ix.derives(cls, MODAL):
                    out["modals"].append(doc)
            owners = [d for d in out["modals"] if d.items("launchPanels")]
            out["owners"] = owners
            if len(owners) == 1:
                out["owner"] = owners[0]
                for raw in owners[0].items("launchPanels"):
                    m = REF_RE.match(raw.strip())
                    out["list"].append(int(m.group(1)) if m else 0)
        roster = set()
        for fid in out["list"]:
            cls, doc = out["panels"].get(fid, (None, None))
            ref = doc.ref("roster") if doc is not None else None
            path = ix.guid_path.get(ref[1]) if ref and ref[1] else None
            if path and self.repo.exists(path):
                out["arena_roster"] = path
                roster |= {ix.guid_path.get(g or "") for g in gl.parse_entries(self.repo.read(path))}
        out["roster_cards"] = roster
        self.enum_cache["menu"] = out
        return out

    def handles(self, cls):
        """The `Handles` reading for a panel class: its own, or its nearest known base's."""
        todo, seen = [cls], set()
        while todo:
            c = todo.pop(0)
            if c in PANEL_HANDLES:
                return c
            if c and c not in seen:
                seen.add(c)
                todo += sorted(self.index.bases.get(c, ()))
        return None

    def landing(self, card, mode):
        """(the panel class this card opens on, the class it should open on)."""
        menu = self.menu()
        on_roster = card["path"] in menu["roster_cards"]
        want = "MaelstromLaunchPanel" if mode == "Maelstrom" else \
            "ArenaLaunchPanel" if card["arena"] or on_roster else "MinigameLaunchPanel"
        for fid in menu["list"]:
            cls, _doc = menu["panels"].get(fid, (None, None))
            key = self.handles(cls) if cls else None
            if key and PANEL_HANDLES[key](card, mode, on_roster):
                return cls, want
        return None, want

    def check_menu(self, cards) -> dict:
        """The menu side of the contract: the launch panel list, and every panel's controls as the menu stands them."""
        ix = self.index
        menu = self.menu()
        found = []
        add = found.append
        if menu["facts"] is None:
            add(f"{MENU_SCENE} does not exist")
            return self._menu_result(found)
        owners = menu.get("owners", [])
        if len(owners) != 1:
            add(f"{len(owners)} {MODAL} in {os.path.basename(MENU_SCENE)} author a launch panel list (of "
                f"{len(menu['modals'])} in the scene); the Arcade, Arena and Maelstrom screens share exactly one")
            return self._menu_result(found)
        classes = []
        for i, fid in enumerate(menu["list"]):
            cls, _doc = menu["panels"].get(fid, (None, None))
            if fid == 0:
                add(f"launchPanels[{i}] is empty: the panel a scene override wires there is lost, and its cards open "
                    "on whichever panel answers next, or on none")
            elif cls is None:
                add(f"launchPanels[{i}] points at fileID {fid}, which is not a launch panel in the scene")
            else:
                if cls in classes:
                    add(f"launchPanels holds two {cls}: the second can never open")
                if self.handles(cls) is None:
                    add(f"launchPanels[{i}] is a {cls}, a panel class this checker has no `Handles` reading for: "
                        "add it to PANEL_HANDLES")
                for j, earlier in enumerate(classes):
                    if earlier and earlier != cls and ix.derives(cls, earlier):
                        add(f"launchPanels[{i}] {cls} comes after launchPanels[{j}] {earlier}, its base class: the first "
                            f"panel that handles a card wins, so the {earlier} takes every {cls} card")
            classes.append(cls)
        for need in PANEL_HANDLES:
            if not any(c == need for c in classes):
                add(f"launchPanels holds no {need}")
        if menu.get("arena_roster") and menu["arena_roster"] != ROSTERS[1]:
            add(f"the arena panel's roster is {menu['arena_roster']}, not {ROSTERS[1]}")
        elif not menu.get("arena_roster") and "ArenaLaunchPanel" in classes:
            add("the arena panel's roster is empty: only ArenaRules cards reach it")

        domains = self.enum_values(DOMAINS_CS, "Domains")
        playable = sorted(v for k, v in domains.items() if k != "Blue")     # Blue is the "no team" sentinel
        difficulties = sorted(self.enum_values(AI_DIFFICULTY_CS, "AIDifficulty").values())
        by_panel = collections.defaultdict(list)
        for card in cards:
            mode = self.game_modes().get(card["mode"])
            by_panel[self.landing(card, mode)[0]].append(card)
        comps = menu["comps"]
        hosts = {}
        for fid in menu["list"]:
            cls, doc = menu["panels"].get(fid, (None, None))
            if doc is None:
                continue

            def target(field, base):
                ref = doc.ref(field)
                hit = comps.get(ref[0]) if ref and ref[0] else None
                return hit[1] if hit and ix.derives(hit[0], base) else None
            for field in PANEL_REFS:
                ref = doc.ref(field)
                if not ref or ref[0] == 0:
                    add(f"{cls}.{field} is empty")
            mine = by_panel.get(cls, [])
            top = max([c["max_intensity"] for c in mine] or [MAX_INTENSITY])
            buttons = [REF_RE.match(x.strip()) for x in doc.items("intensityButtons")]
            ids = [int(b.group(1)) if b else 0 for b in buttons]
            # A button's intensity is its INDEX + 1 (ArcadeGameConfigureModal sets it from the list position).
            if len(ids) < top or any(i == 0 for i in ids[:top]) or len(set(ids[:top])) < top:
                add(f"{cls}.intensityButtons does not hold {top} different buttons in its first {top} slots "
                    f"(slot n is intensity n+1): the cards it opens offer up to intensity {top}")
            if any(ids[MAX_INTENSITY:]):
                add(f"{cls}.intensityButtons wires a button past slot {MAX_INTENSITY}: it would be intensity "
                    f"{MAX_INTENSITY + 1} or higher, which no card has")
            tiles = [REF_RE.match(x.strip()) for x in doc.items("domainTiles")]
            tile_ids = [int(t.group(1)) for t in tiles if t and int(t.group(1))]
            if len(tiles) != len(playable) or len(set(tile_ids)) != len(playable):
                add(f"{cls}.domainTiles does not hold {len(playable)} different tiles (one per playable domain)")
            # Own window or the modal's: read from where the panel lives, not from its class.
            own_window = getattr(doc, "instance", None) != getattr(menu["owner"], "instance", None)
            host = doc.ref("hostModal")
            if own_window:
                hit = comps.get(host[0]) if host and host[0] else None
                if not hit or not ix.derives(hit[0], "ModalWindowManager"):
                    add(f"{cls} lives in its own window but its hostModal is empty or not a modal window: the window "
                        "never opens with the panel")
                elif hit[1].fid == menu["owner"].fid or hit[1].fid in hosts.values():
                    add(f"{cls}.hostModal is the arcade modal or another panel's window")
                else:
                    hosts[fid] = hit[1].fid
            elif host and host[0]:
                add(f"{cls} is a child of the arcade modal but sets hostModal: the modal would close itself from inside "
                    "its own close (ArcadeLaunchPanel.cs)")
            seat_card = target("seatCard", "ConfigureSeatCard")
            if seat_card is not None:
                rows = seat_card.items("tiles")
                got = sorted(int(m.group(1)) for m in (re.match(r"Domain: (-?\d+)", r.strip()) for r in rows) if m)
                if got != playable or any("Button: {fileID: 0}" in r for r in rows):
                    add(f"{cls}'s seat card does not have one wired team tile per playable domain "
                        f"(wants Domain {playable}, has {got})")
            picker = target("aiDifficultyPicker", "AIDifficultyPicker")
            if picker is not None:
                rows = picker.items("options")
                got = [int(m.group(1)) for m in (re.match(r"Difficulty: (-?\d+)", r.strip()) for r in rows) if m]
                if got != difficulties or any(re.search(r"(Button|Label): \{fileID: 0\}", r) for r in rows):
                    add(f"{cls}'s AI difficulty row does not offer every AIDifficulty once, easiest first, each with "
                        f"a button and a label (wants {difficulties}, has {got})")
            lineup = target("seatLineup", "ConfigureSeatLineup")
            if lineup is not None and mine:
                pedestals = [REF_RE.match(x.strip()) for x in lineup.items("pedestals")]
                n = sum(1 for x in pedestals if x and int(x.group(1)))
                most = max(self.card_seats(c) for c in mine)
                if n < most:
                    worst = max(mine, key=self.card_seats)["name"]
                    add(f"{cls}'s seat lineup has {n} pedestals but {worst} seats {most} pilots")
        # No scene override nulls a reference a panel (or the modal) wires in its prefab.
        holders = {getattr(d, "instance", None) for _c, d in list(menu["panels"].values())} | \
                  {getattr(menu["owner"], "instance", None)}
        for inst in menu["facts"]["instances"]:
            if inst["fid"] not in holders or not inst["path"]:
                continue
            prefab = self.prefab(inst["path"])
            for tfid, _g, prop, value, ref_fid, _ in inst["mods"]:
                if not value.strip() and int(ref_fid) == 0 and prefab.wired(int(tfid), prop):
                    obj = prefab.objects.get(int(tfid))
                    add(f"{os.path.basename(MENU_SCENE)} nulls {ix.class_of(obj.script) if obj else tfid}.{prop} on its "
                        f"{os.path.basename(inst['path'])} instance (the prefab wires it)")
        return self._menu_result(found)

    @staticmethod
    def _menu_result(found) -> dict:
        return {"card": MENU_ROW, "display": "(the configure panels)", "roster": "-", "path": MENU_SCENE, "scene": None,
                "mode": None, "facts": {},
                "rules": {r: ("finding" if r == "menu" and found else "ok" if r == "menu" else "skipped") for r in RULES},
                "findings": [{"rule": "menu", "message": m} for m in found]}

    def enum_values(self, rel, name) -> "dict[str, int]":
        key = ("enum", rel, name)
        if key not in self.enum_cache:
            m = re.search(r"\benum %s\b[^{]*\{(.*?)\}" % name, re.sub(r"//[^\n]*", "", self.repo.read(rel)), re.S)
            self.enum_cache[key] = {k: int(v) for k, v in re.findall(r"\b(\w+)\s*=\s*(-?\d+)", m.group(1))} if m else {}
        return self.enum_cache[key]

    def vessel_class(self, guid):
        path = self.index.guid_path.get(guid or "")
        if not path or not self.repo.exists(path):
            return None, path
        m = re.search(r"^\s*Class: (-?\d+)", self.repo.read(path), re.M)
        return (int(m.group(1)) if m else None), path

    def hull_prefabs(self, container_rel) -> "dict[int, str]":
        """vessel class -> hull prefab path, read off the vessel prefab container the scene's spawner points at."""
        key = ("hulls", container_rel)
        if key not in self.enum_cache:
            out = {}
            for _fid, guid in REF_RE.findall(self.repo.read(container_rel).split("_shipPrefabs:")[-1]):
                path = self.index.guid_path.get(guid or "")
                if not path:
                    continue
                for obj in self.prefab(path).objects.values():
                    m = re.match(r"-?\d+", obj.fields.get("vesselType", ""))
                    if m and self.index.derives(self.index.class_of(obj.script), "VesselStatus"):
                        out[int(m.group())] = path
            self.enum_cache[key] = out
        return self.enum_cache[key]

    # ---- the scene ------------------------------------------------------------------------------------------

    def scene_facts(self, rel) -> dict:
        if rel in self._scenes:
            return self._scenes[rel]
        ix = self.index
        docs = self.repo.docs(rel)
        by_id = {d.fid: d for d in docs}
        comps = []          # (class, Doc) for every first-party component placed in the scene itself
        for d in docs:
            if d.cls == 114 and not d.stripped:
                cls = ix.class_of(d.script)
                if cls:
                    comps.append((cls, d))
        instances = []
        for d in docs:
            if d.cls != 1001:
                continue
            src = re.search(r"m_SourcePrefab: \{fileID: \d+, guid: ([0-9a-f]{32})", d.body)
            path = ix.guid_path.get(src.group(1)) if src else None
            removed = []
            for key in ("m_RemovedComponents", "m_RemovedGameObjects"):
                block = re.search(key + r":(.*?)\n    m_(?:Removed|Added)", d.body, re.S)
                removed += [int(f) for f, _ in REF_RE.findall(block.group(1))] if block else []
            added = re.search(r"m_AddedComponents:(.*?)\n  m_SourcePrefab", d.body, re.S)
            added_ids = [int(x) for x in re.findall(r"addedObject: \{fileID: (-?\d+)\}", added.group(1))] if added else []
            instances.append({"fid": d.fid, "guid": src.group(1) if src else None, "path": path,
                              "mods": find_mods(d.body), "removed": removed, "added": added_ids})
        canvas_guid = self.canvas_guid()
        for inst in instances:
            if not inst["path"] or inst["guid"] == canvas_guid or canvas_guid in self.prefab(inst["path"]).base_guids:
                continue    # the canvas is read through its own columns
            for fid, obj in self.prefab(inst["path"]).objects.items():
                cls = ix.class_of(obj.script)
                if cls:
                    comps.append((cls, InstanceDoc(obj, inst["fid"], [m for m in inst["mods"] if int(m[0]) == fid])))
                    comps[-1][1].target = fid       # the id a scene override addresses this object by
        facts = {"path": rel, "docs": by_id, "comps": comps, "instances": instances, "text": self.repo.read(rel)}
        self._scenes[rel] = facts
        return facts

    def controller_golf(self, cls):
        """The nearest `UseGolfRules => true|false` up the controller's own line of bases; None when not a literal."""
        todo, seen = [cls], set()
        while todo:
            c = todo.pop(0)
            if not c or c in seen:
                continue
            seen.add(c)
            m = re.search(r"\bbool UseGolfRules\s*=>\s*([^;]+);", self.index.source(c))
            if m:
                return {"true": True, "false": False}.get(m.group(1).strip())
            todo += sorted(self.index.bases.get(c, ()))
        return None

    def objective_gated(self, cls):
        """The first class up the controller's own line of bases whose OnTurnEndedCustom returns unless the mode's
        objective is reached (`if (!rule.IsObjectiveReached(...)) return;`), or None: there a turn end nobody
        finished sets up a new round instead of ending the match."""
        todo, seen = [cls], set()
        while todo:
            c = todo.pop(0)
            if not c or c in seen:
                continue
            seen.add(c)
            src = re.sub(r"//[^\n]*", "", self.index.source(c))
            for m in TURN_END_RE.finditer(src):
                start = src.find("{", m.end())
                depth, end = 0, start
                while start != -1 and end < len(src):
                    depth += {"{": 1, "}": -1}.get(src[end], 0)
                    if depth == 0:
                        break
                    end += 1
                if start != -1 and OBJECTIVE_GATE_RE.search(src[start:end]):
                    return c
            todo += sorted(self.index.bases.get(c, ()))
        return None

    def real_play_races(self) -> "set[str]":
        """The controllers real play never raises a turn end in (RealPlayRun.EndsOnlyOnItsObjective)."""
        if not self.repo.exists(REAL_PLAY_RUN_CS):
            return set()
        m = REAL_PLAY_RACES_RE.search(self.repo.read(REAL_PLAY_RUN_CS))
        return set(re.findall(r"\b[A-Z]\w*", m.group(1))) if m else set()

    def scoring_rule_of(self, scene_rel):
        """(rule asset path, controller class) for a scene, for the shared-rule check."""
        ix = self.index
        for cls, doc in self.scene_facts(scene_rel)["comps"]:
            if not ix.derives(cls, CONTROLLER_BASE):
                continue
            for field in doc.fields:
                ref = doc.ref(field)
                path = ix.guid_path.get(ref[1]) if ref and ref[1] else None
                if path and path.endswith(".asset") and self.repo.exists(path):
                    m = SCRIPT_RE.search(self.repo.read(path))
                    if m and ix.derives(ix.class_of(m.group(1)), "ScoringRuleSO"):
                        return path, cls
        return None, None

    def canvas_guid(self):
        if "canvas" not in self.enum_cache:
            hit = [g for g, p in self.index.guid_path.items() if p == CANVAS_PREFAB]
            self.enum_cache["canvas"] = hit[0] if hit else None
        return self.enum_cache["canvas"]

    def family(self, cls) -> str:
        """The key a class shares its platform fields under: every controller is one family, every monitor one."""
        for base in (CONTROLLER_BASE, "TurnMonitor", "ServerPlayerVesselInitializer", "BaseScoreTracker"):
            if self.index.derives(cls, base):
                return base
        return cls

    def build_consensus(self, scene_rels):
        """What nine in ten listed scenes have: which platform components, and which of their references are wired."""
        present, wired, seen = collections.Counter(), collections.Counter(), collections.Counter()
        n = 0
        for rel in scene_rels:
            n += 1
            fams = collections.defaultdict(list)
            for cls, doc in self.scene_facts(rel)["comps"]:
                fams[self.family(cls)].append(doc)
            for fam, ds in fams.items():
                present[fam] += 1
                keys = set()
                for d in ds:
                    for field in d.fields:
                        if field.startswith("m_"):
                            continue
                        ref = d.ref(field)
                        if ref is not None:
                            keys.add((fam, field, ref[0] != 0))
                for fam_, field in {(k[0], k[1]) for k in keys}:
                    seen[(fam_, field)] += 1
                    if (fam_, field, True) in keys and (fam_, field, False) not in keys:
                        wired[(fam_, field)] += 1
        need = max(CONSENSUS_MIN_SCENES, 1)
        self.consensus = {
            "scenes": n,
            "present": sorted(f for f, c in present.items() if n >= need and c >= CONSENSUS * n),
            "wired": sorted((f, k) for (f, k), c in wired.items()
                            if present[f] >= need and seen[(f, k)] >= CONSENSUS * present[f]
                            and c >= CONSENSUS * seen[(f, k)]),
        }
        return self.consensus

    # ---- the rules ------------------------------------------------------------------------------------------

    def check_card(self, roster, card_rel) -> dict:
        ix = self.index
        card = self.card_facts(card_rel)
        found = collections.defaultdict(list)
        note = {}

        def add(rule, msg):
            found[rule].append(msg)

        # scene
        scene_rel = None
        paths = ix.scenes.get(card["scene"], [])
        if not card["scene"]:
            add("scene", "the card names no scene (SceneName is empty)")
        elif not paths:
            add("scene", f"no scene named '{card['scene']}' exists under Assets/")
        elif len(paths) > 1:
            add("scene", f"{len(paths)} scenes are named '{card['scene']}': {', '.join(paths)}")
        else:
            scene_rel = paths[0]
            twins = [c for c in self.shared.get(("scene", card["scene"]), []) if c != card["name"]]
            if twins:
                add("scene", f"{', '.join(twins)} launches the same scene: one scene holds one controller, so one mode")
            if not self._in_build(scene_rel):
                add("scene", f"{scene_rel} is not enabled in ProjectSettings/EditorBuildSettings.asset")

        # card
        modes = self.game_modes()
        mode = modes.get(card["mode"])
        if card["mode"] == 0 or mode is None:
            add("card", f"Mode {card['mode']} is not a declared, launchable GameModes member")
        twins = [c for c in self.shared.get(("mode", card["mode"]), []) if c != card["name"]]
        if twins:
            add("card", f"{', '.join(twins)} names the same Mode ({mode}): two cards, one set of per-mode config")
        if not card["display"]:
            add("card", "DisplayName is empty")
        if not card["vessels"] or any(v is None for v in card["vessels"]):
            add("card", "Vessels is empty or holds an empty slot")
        lo, hi = card["min_intensity"], card["max_intensity"]
        if not 1 <= lo <= hi <= MAX_INTENSITY:
            add("card", f"MinIntensity {lo} / MaxIntensity {hi} is not an ordered range inside 1-{MAX_INTENSITY}")
        if card["arena"] and (lo != ARENA_INTENSITY or hi != ARENA_INTENSITY):
            add("card", f"an ArenaRules card plays at intensity {ARENA_INTENSITY} only, this one offers {lo}-{hi}")
        dlo, dhi = card["min_domains"], card["max_domains"]
        if not 1 <= dlo <= dhi <= MAX_DOMAINS:
            add("card", f"MinDomainsAllowed {dlo} / MaxDomainsAllowed {dhi} is not an ordered range inside 1-{MAX_DOMAINS}")
        plo, phi = card["min_players"], card["max_players"]
        if not 1 <= plo <= phi:
            add("card", f"MinPlayersAllowed {plo} / MaxPlayersAllowed {phi} is not an ordered range from 1")
        classes = []
        for guid in card["vessels"]:
            cls, path = self.vessel_class(guid) if guid else (None, None)
            if guid and cls is None:
                add("card", f"a Vessels entry ({path or guid}) is not a vessel asset with a Class")
            elif cls is not None:
                classes.append(cls)
        seats = min(phi, MAX_PER_TEAM * max(1, dhi))
        if card["arena"] and classes:
            seats = min(seats, len(set(classes)))
        note.update(mode=mode, seats=seats, scene=scene_rel)
        if plo > seats:
            add("card", f"the launch screen opens with {plo} seats but the card can seat only {seats} (MaxSeats)")

        # panel: which configure panel this card opens on
        landed, want = self.landing(card, mode)
        note["panel"] = landed
        if landed is None:
            add("panel", "no launch panel in the menu's configure modal handles this card: its configure screen opens blank")
        elif landed != want:
            add("panel", f"the card opens on the {landed}, not the {want}")
        on_roster = card["path"] in self.menu()["roster_cards"]
        if card["arena"] != on_roster and self.menu()["list"]:
            add("panel", "ArenaRules and the arena panel's roster disagree: the card "
                         + ("has ArenaRules but is not on the roster the arena panel draws"
                            if card["arena"] else "is on the arena panel's roster without ArenaRules"))

        if scene_rel is None:
            for rule in RULES[4:]:
                note.setdefault("skipped", []).append(rule)
            return self._result(roster, card, found, note)

        scene = self.scene_facts(scene_rel)
        comps = scene["comps"]

        def of(base):
            return [(c, d) for c, d in comps if ix.derives(c, base)]

        # controller
        controllers = of(CONTROLLER_BASE)
        controller_cls = controllers[0][0] if controllers else None
        if len(controllers) != 1:
            add("controller", f"the scene holds {len(controllers)} MiniGameControllerBase components"
                              + (f" ({', '.join(c for c, _ in controllers)})" if controllers else "")
                              + "; the HUD, the scoreboard and the spawner each resolve exactly one")
        note["controller"] = controller_cls
        chain = ({controller_cls} | ix.ancestors(controller_cls)) if controller_cls else set()

        # spawn
        servers = of("ServerPlayerVesselInitializerWithAI")
        clients = of("ClientPlayerVesselInitializer")
        spawner = servers[0][1] if servers else None
        if len(servers) != 1:
            other = [c for c, _ in of("ServerPlayerVesselInitializer")]
            add("spawn", f"{len(servers)} ServerPlayerVesselInitializerWithAI in the scene"
                         + (f" (it uses {', '.join(other)})" if other and not servers else ""))
        if len(clients) != 1:
            add("spawn", f"{len(clients)} ClientPlayerVesselInitializer in the scene")
        container_rel = None
        if spawner is not None:
            link = spawner.ref("clientPlayerVesselInitializer")
            if not link or link[0] == 0 or (clients and link[0] != clients[0][1].fid):
                add("spawn", "the spawner's clientPlayerVesselInitializer does not point at the scene's client initializer")
            for field in ("vesselPrefabContainer", "aiPlayerPrefab", "aiProfileList"):
                ref = spawner.ref(field)
                if not ref or ref[0] == 0:
                    add("spawn", f"the spawner's {field} is empty")
                elif ref[1] and ref[1] not in ix.guid_path:
                    add("spawn", f"the spawner's {field} points at an asset that does not exist ({ref[1]})")
            ref = spawner.ref("vesselPrefabContainer")
            container_rel = ix.guid_path.get(ref[1]) if ref and ref[1] else None
            if spawner.fields.get("spawnAIOnServerReady", "1").strip() != "1":
                add("spawn", "spawnAIOnServerReady is off: the AI seats the configure panel fills never spawn")

        # canvas + its four parts
        canvas_guid = self.canvas_guid()
        canvases = [i for i in scene["instances"]
                    if i["path"] and (i["guid"] == canvas_guid or canvas_guid in self.prefab(i["path"]).base_guids)]
        canvas = self.prefab(canvases[0]["path"]) if canvases else None
        if len(canvases) != 1:
            add("canvas", f"{len(canvases)} instances of {CANVAS_PREFAB} (or a variant of it) in the scene")
        for inst in canvases:
            if inst["removed"]:
                add("canvas", f"the canvas instance removes {len(inst['removed'])} prefab object(s) / component(s) in the scene")
            # The same allow-list the GameCanvas unification gate holds its fifteen migrated scenes to, on every card:
            # root placement is Unity's own default override set; anything else is a per-scene value.
            roots = {t for t, _g, prop, _v, _r, _ in inst["mods"] if prop.startswith("m_LocalPosition")}
            extra = sorted({prop for t, _g, prop, _v, _r, _ in inst["mods"]
                            if not prop.startswith(gc.ALLOWED_OVERRIDE_PREFIXES)
                            and not (t in roots and prop.startswith(gc.ROOT_RECT_DEFAULT_OVERRIDES))})
            if extra:
                add("canvas", f"{len(extra)} scene override(s) on the canvas instance ({', '.join(extra[:4])}"
                              f"{'...' if len(extra) > 4 else ''}): a value for every mode goes in the prefab, a "
                              "per-mode value in config or code")
        ui_bases = ("MiniGameHUD", "Scoreboard", "PauseMenu")
        strays = [c for c, _ in comps if any(ix.derives(c, b) for b in ui_bases)]
        for inst in scene["instances"]:
            if inst in canvases or not inst["path"]:
                continue
            strays += sorted(c for c in self.prefab(inst["path"]).classes if any(ix.derives(c, b) for b in ui_bases))
        if strays:
            add("canvas", f"a HUD / scoreboard / pause menu outside the shared canvas: {', '.join(sorted(set(strays)))} "
                          "(a copy of the canvas, or a component added in the scene)")
        for rule, parts in CANVAS_PARTS.items():
            if canvas is None:
                add(rule, "no shared canvas in the scene to carry it")
                continue
            for base in parts:
                fid, obj = canvas.component(ix, base)
                if obj is None:
                    add(rule, f"the canvas carries no {base}")
                    continue
                go = obj.ref("m_GameObject")
                for tfid, _g, prop, value, _r, _ in canvases[0]["mods"]:
                    if int(tfid) == fid and prop == "m_Enabled" and value.strip() == "0":
                        add(rule, f"the scene switches the canvas's {base} off (m_Enabled 0)")
                    if go and int(tfid) == go[0] and prop == "m_IsActive" \
                            and value.strip() == "0" and base != "PauseMenu":
                        add(rule, f"the scene deactivates the object that carries the canvas's {base}")

        # turns
        tmcs = of("TurnMonitorController")
        monitors = of("TurnMonitor")
        if len(tmcs) != 1:
            add("turns", f"{len(tmcs)} TurnMonitorController in the scene")
        listed = set()
        for _c, d in tmcs:
            entries = [REF_RE.match(x.strip()) for x in d.items("monitors")]
            listed = {int(m.group(1)) for m in entries if m}
            if not listed:
                add("turns", "the TurnMonitorController lists no monitor: the turn can never end")
            monitor_ids = {d2.fid for _c2, d2 in monitors}
            for fid in sorted(listed - monitor_ids):
                add("turns", f"monitors names fileID {fid}, which is not a turn monitor in the scene")
            for c2, d2 in monitors:
                if d2.fid not in listed:
                    add("turns", f"{c2} is in the scene but not in the TurnMonitorController's list, so it never runs")
        note["monitors"] = sorted({c for c, _ in monitors})
        gated = self.objective_gated(controller_cls)
        note["ends_on_objective"] = gated
        if gated and not chain & self.real_play_races():
            add("turns", f"{gated} ends the match only once its objective is reached (its OnTurnEndedCustom returns "
                         "unless IsObjectiveReached), and real play does not know it: its raised turn end would "
                         "restart this match instead of ending it. Name the controller in "
                         "RealPlayRun.EndsOnlyOnItsObjective")

        # score
        how, rule_golf, rule_path = [], None, None
        if controllers:
            for field in controllers[0][1].fields:
                ref = controllers[0][1].ref(field)
                path = ix.guid_path.get(ref[1]) if ref and ref[1] else None
                if path and path.endswith(".asset") and self.repo.exists(path):
                    m = SCRIPT_RE.search(self.repo.read(path))
                    if m and ix.derives(ix.class_of(m.group(1)), "ScoringRuleSO"):
                        how.append("rule")
                        rule_path = path
                        g = re.search(r"^  golfRules: (\d)", self.repo.read(path), re.M)
                        rule_golf = (g.group(1) == "1") if g else None
        if of("BaseScoreTracker"):
            how.append("tracker")
        note["score"] = "+".join(dict.fromkeys(how))
        # Lower-is-better is said in three places a player meets: the card (the leaderboard's sign), the scoring rule
        # (the results screen and the comeback) and the controller (the order the scoreboard sorts in).
        ctrl_golf = self.controller_golf(controller_cls)
        said = {"the card's GolfScoring": card["golf"], f"{os.path.basename(rule_path or '')}'s golfRules": rule_golf,
                f"{controller_cls}.UseGolfRules": ctrl_golf}
        said = {k: v for k, v in said.items() if v is not None}
        if len(set(said.values())) > 1:
            add("score", "lower-is-better disagrees: " + ", ".join(f"{k} = {str(v).lower()}" for k, v in said.items()))
        note["golf"] = card["golf"]
        if rule_path:
            others = sorted(c for c, k in self.shared.get(("rule", rule_path), []) if c != card["name"] and k != controller_cls)
            if others:
                add("score", f"{os.path.basename(rule_path)} is also the scoring rule of {', '.join(others)}, a different "
                             "controller: a cloned scene still scoring by its donor's rule")
        if not how:
            add("score", "no ScoringRuleSO on the controller and no score tracker in the scene: nothing the scoreboard, "
                         "the comeback and the results screen share decides who won")

        # platform + wiring (what nine in ten listed scenes have)
        cons = self.consensus or {"present": [], "wired": []}
        fams = collections.defaultdict(list)
        for cls, doc in comps:
            fams[self.family(cls)].append((cls, doc))
        handled = {CONTROLLER_BASE, "TurnMonitor", "ServerPlayerVesselInitializer", "TurnMonitorController",
                   "ClientPlayerVesselInitializer"}
        chain_src = "".join(ix.source(c) for c in chain)
        for fam in cons["present"]:
            if fam in fams or fam in handled:
                continue
            # A component the controller's own family installs at spawn is present at runtime without being authored.
            if re.search(r"\b%s\.EnsureExists\b|AddComponent<%s>" % (fam, fam), chain_src):
                continue
            add("platform", f"no {fam} in the scene (nine in ten listed scenes have one)")
        for fam, field in cons["wired"]:
            for cls, doc in fams.get(fam, ()):
                ref = doc.ref(field)
                if ref is not None and ref[0] == 0 and not (fam == "ServerPlayerVesselInitializer" and field in
                                                             ("vesselPrefabContainer", "aiPlayerPrefab", "aiProfileList",
                                                              "clientPlayerVesselInitializer", "cellData")):
                    # (the four the `spawn` column owns, and cellData, which `players` asks for when it is used)
                    add("wiring", f"{cls}.{field} is empty (nine in ten listed scenes wire it)")

        ids = scene["docs"]
        for cls, doc in comps:
            if isinstance(doc, InstanceDoc):
                continue    # a prefab's own references are prefab-local ids, not scene ids
            for field, raw in doc.fields.items():
                if field.startswith("m_"):
                    continue
                for fid, guid in REF_RE.findall(raw):
                    if not guid and int(fid) != 0 and int(fid) not in ids:
                        add("wiring", f"{cls}.{field} points at fileID {fid}, which the scene does not contain")

        # null-override
        for inst in scene["instances"]:
            if not inst["path"]:
                continue
            prefab = self.prefab(inst["path"])
            for tfid, _g, prop, value, ref_fid, _ in inst["mods"]:
                if value.strip() or int(ref_fid) != 0:
                    continue
                if prefab.wired(int(tfid), prop):
                    obj = prefab.objects.get(int(tfid))
                    owner = ix.class_of(obj.script) if obj else None
                    add("null-override", f"the scene nulls {owner or 'object ' + tfid}.{prop} on its "
                                         f"{os.path.basename(inst['path'])} instance (the prefab wires it)")

        # events
        names = re.findall(r"m_TargetAssemblyTypeName: ([\w.+]+), Assembly-CSharp", unwrap(scene["text"]))
        for inst in scene["instances"]:
            names += [v.split(",")[0].strip() for _t, _g, prop, v, _r, _ in inst["mods"]
                      if prop.endswith("m_TargetAssemblyTypeName") and "Assembly-CSharp" in v]
        for full in sorted(set(names)):
            cls = full.split(".")[-1].split("+")[-1]
            if ix.derives(cls, CONTROLLER_BASE) and cls != CONTROLLER_BASE:
                add("events", f"a UnityEvent is bound to the concrete controller {cls}; bind {CONTROLLER_BASE}")
        for _cls, doc in comps:
            for m in re.finditer(r"- m_Target: \{fileID: 0\}\n\s+m_TargetAssemblyTypeName: (.*)\n\s+m_MethodName: (\w+)",
                                 doc.body):
                add("events", f"a UnityEvent calls {m.group(2)} on nothing (m_Target is empty)")

        # intensity
        evidence, ladders = [], []
        if not card["arena"]:
            for _c, d in of("Cell"):
                if d.fields.get("cellTypeChoiceOptions", "").strip() == "1":
                    configs = [REF_RE.match(x.strip()) for x in d.items("CellConfigs")]
                    n = len(configs)
                    if n >= 2:
                        evidence.append(f"cell ladder {n}")
                        ladders.append(("the intensity-wise cell's CellConfigs", n))
                    if any(c is None or int(c.group(1)) == 0 for c in configs[:hi]):
                        add("intensity", f"the intensity-wise cell has an empty CellConfigs slot inside I1-I{hi}")
            holders = [(c, d.fields) for c, d in comps]
            if controllers:
                for field in controllers[0][1].fields:
                    ref = controllers[0][1].ref(field)
                    path = ix.guid_path.get(ref[1]) if ref and ref[1] else None
                    if path and path.endswith(".asset") and self.repo.exists(path):
                        for d in self.repo.docs(path):
                            if d.cls == 114:
                                holders.append((os.path.basename(path), d.fields))
                                script = ix.class_of(d.script)
                                if script and re.search(r"[Ii]ntensity", ix.source(script)):
                                    evidence.append(f"{script}")
            for owner, fields in holders:
                for field, raw in fields.items():
                    if re.search(r"(By|Per)Intensity$", field) or re.match(r"^intensity\w*(Levels|Rungs|Ladder)$", field):
                        n = len(re.findall(r"\n  - ", raw))
                        if n:
                            evidence.append(f"{field} {n}")
                            ladders.append((f"{owner}.{field}", n))
            own = "".join(ix.source(c) for c in chain - PLATFORM_CONTROLLERS)
            if re.search(r"\bSelectedIntensity\b|\b[Ii]ntensity\b", own):
                evidence.append("controller code")
            for what, n in ladders:
                if n < hi:
                    add("intensity", f"the card offers intensity {hi} but {what} has {n} rung(s)")
            if hi > lo and not evidence:
                add("intensity", f"the card offers I{lo}-I{hi} but nothing in the scene or the controller reads "
                                 "intensity: every rung plays the same arena (only the platform's AI skill and "
                                 "starting elements change)")
        note["intensity"] = "arena: pinned" if card["arena"] else ", ".join(dict.fromkeys(evidence))

        # domains
        if controller_cls and DOMAIN_CONTROLLER not in chain and dhi > 1:
            add("domains", f"the card allows {dhi} domains but {controller_cls} is not a "
                           f"{DOMAIN_CONTROLLER}: it has no team scoring")
        two_team = self.mode_list(ONE_TEAM_RULE_CS, "NeedsTwoTeams")
        duel = sorted(c for c, _ in monitors if ({c} | ix.ancestors(c)) & TWO_TEAM_MONITORS)
        if duel and mode not in two_team:
            add("domains", f"{duel[0]} ends only on a score against a rival, but {mode} is not in "
                           "ArcadeGameConfigureModal.NeedsTwoTeams: a one-team lobby starts a match that cannot end")
        if mode in two_team and dhi < 2:
            add("domains", f"{mode} needs two teams (NeedsTwoTeams) but the card allows at most {dhi} domain")
        if mode in two_team and (dlo < 2 or plo < 2) and mode != "Maelstrom":
            add("domains", f"{mode} cannot end with one team, but the card opens with {plo} seat(s) and a minimum of "
                           f"{dlo} domain(s): a duel is 2 / 2 (arcadegame skill, section 1)")
        shapes = {}
        for cls, d in comps:
            fields = set(re.findall(r"\bDomains\s+(\w+)\s*(?:=[^;]*)?;", ix.source(cls)))
            for field in fields & set(d.fields):
                shapes.setdefault((cls, field), []).append(d.fields[field].strip())
        for (cls, field), values in shapes.items():
            teams = {v for v in values if v not in ("0", "")}
            if len(values) >= 2 and len(teams) >= 2 and (dhi > len(teams) or dlo < len(teams)):
                add("domains", f"the scene places {len(values)} {cls} for {len(teams)} domains ({field}), but the card "
                               f"allows {dlo}-{dhi} domains: pin Min/MaxDomainsAllowed to {len(teams)}")
        if canvas is not None:
            fid, board = canvas.component(ix, "Scoreboard")
            if board is not None:
                need = RESULTS_TEAM_REFS + (RESULTS_VERSUS_REFS if dhi >= 2 else [])
                empty = [f for f in need if not canvas.wired(fid, f)]
                nulled = {prop for tfid, _g, prop, v, r, _ in canvases[0]["mods"]
                          if int(tfid) == fid and not v.strip() and int(r) == 0}
                empty += [f for f in need if f in nulled and f not in empty]
                if empty:
                    add("domains", f"the results screen cannot draw this card's {dhi} team(s): Scoreboard."
                                   f"{', '.join(empty)} is empty")

        # players
        if spawner is not None:
            arranged = spawner.fields.get("arrangeSpawnPointsAroundCell", "0").strip() == "1"
            points = [REF_RE.match(x.strip()) for x in spawner.items("playerSpawnPoints")]
            points = [int(p.group(1)) for p in points if p and int(p.group(1))]
            line = any("IPlayerSpawnLine" in ({c} | ix.ancestors(c)) for c in chain)
            if line:
                note["seating"] = "start line"
            elif arranged:
                note["seating"] = "cell ring"
                cell = spawner.ref("cellData")
                if not of("Cell") or not cell or cell[0] == 0:
                    add("players", "spawn points are arranged around the cell, but the scene has no Cell or the "
                                   "spawner's cellData is empty")
            else:
                note["seating"] = f"{len(points)} points"
                if len(points) < seats:
                    add("players", f"the card seats up to {seats} pilots but the scene has {len(points)} spawn point(s) "
                                   "and no cell ring or start line: pilots past that spawn on top of one another")
            if plo > 1 and not arranged and not line and len(points) < plo:
                add("players", f"the launch screen opens with {plo} seats, more than the scene's {len(points)} spawn point(s)")
        if dlo > seats:
            add("players", f"the card needs {dlo} domains but seats only {seats} pilot(s)")

        # ai
        own_handicap = self.mode_list(AI_DIFFICULTY_CS, "HasOwnHandicap")
        if spawner is None:
            add("ai", "the configure panel offers AI difficulty, but the scene has no spawner that stamps it on an AI seat")
        elif mode in own_handicap and "GateRaceController" not in chain and mode != "SkimRace":
            add("ai", f"{mode} is listed in AIDifficultyRules.HasOwnHandicap, so the platform gives its AI no belief, "
                      f"but {controller_cls} is not a gate race with a handicap of its own: the AI difficulty the "
                      "panel offers is read by nothing")
        note["ai"] = ("own handicap" if mode in own_handicap else
                      "gate-race handicap" if "GateRaceController" in chain else "pilot belief")

        # vessels
        if container_rel and self.repo.exists(container_rel):
            hulls = self.hull_prefabs(container_rel)
            for cls in dict.fromkeys(classes):
                path = hulls.get(cls)
                if path is None:
                    add("vessels", f"the card lists vessel class {cls}, which has no prefab in {os.path.basename(container_rel)}")
                elif not any(ix.derives(c, "AIPilot") for c in self.prefab(path).classes):
                    add("vessels", f"{os.path.basename(path)} carries no AIPilot: an AI seat in this hull cannot fly")
        elif spawner is not None:
            add("vessels", "the spawner's vessel prefab container cannot be read, so the card's hulls cannot be checked")

        return self._result(roster, card, found, note)

    def _in_build(self, scene_rel) -> bool:
        if "ProjectSettings/EditorBuildSettings.asset" in self.repo.overlay:
            text = self.repo.overlay["ProjectSettings/EditorBuildSettings.asset"]
            return any(e == "1" and p.strip() == scene_rel for e, p in gl.BUILD_ENTRY_RE.findall(text))
        return bool(self.index.build.get(scene_rel))

    @staticmethod
    def _result(roster, card, found, note) -> dict:
        skipped = set(note.pop("skipped", []))
        return {"card": card["name"], "display": card["display"], "roster": roster, "path": card["path"],
                "scene": note.get("scene"), "mode": note.get("mode"), "facts": note,
                "rules": {r: ("skipped" if r in skipped or r == "menu" else "finding" if found.get(r) else "ok")
                          for r in RULES},
                "findings": [{"rule": r, "message": m} for r in RULES for m in found.get(r, [])]}


# ---- baseline, running, printing --------------------------------------------------------------------------------

def read_baseline(text: str) -> "dict[tuple[str, str], str]":
    out = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 2)
        if len(parts) < 3 or parts[1] not in RULES:
            raise ValueError(f"baseline line is not '<card> <rule> <reason>': {line}")
        out[(parts[0], parts[1])] = parts[2]
    return out


def run(index: Index, repo: Repo = None, baseline=None) -> dict:
    checker = Checker(index, repo)
    cards = checker.cards()
    scenes = []
    for _roster, rel in cards:
        paths = index.scenes.get(checker.card_facts(rel)["scene"], [])
        if len(paths) == 1:
            scenes.append(paths[0])
    checker.build_consensus(list(dict.fromkeys(scenes)))
    for _roster, rel in cards:
        facts = checker.card_facts(rel)
        checker.shared.setdefault(("scene", facts["scene"]), []).append(facts["name"])
        checker.shared.setdefault(("mode", facts["mode"]), []).append(facts["name"])
        paths = index.scenes.get(facts["scene"], [])
        if len(paths) == 1:
            rule, cls = checker.scoring_rule_of(paths[0])
            if rule:
                checker.shared.setdefault(("rule", rule), []).append((facts["name"], cls))
    results = [checker.check_card(roster, rel) for roster, rel in cards]
    # One platform-wide reader of the same fact: the per-mode best score (UGSStatsManager.LowerIsBetter) keeps the
    # LOWEST score only for the modes its switch names, so a golf card missing from it records its worst as its best.
    stats = checker.mode_list(STATS_CS, "LowerIsBetter")
    golf = sorted(r["mode"] for r in results if r["facts"].get("golf") and r["mode"] and r["mode"] not in stats)
    if stats and golf:
        results.append({"card": PLATFORM_ROW, "display": "(every card)", "roster": "-", "path": STATS_CS, "scene": None,
                        "mode": None, "facts": {}, "rules": {r: ("ok" if r == "score" else "skipped") for r in RULES},
                        "findings": [{"rule": "score", "message":
                                      f"{len(golf)} lower-is-better card(s) are missing from UGSStatsManager.LowerIsBetter, "
                                      "which keeps a mode's best score: any of them that reports a score through "
                                      f"ReportModeResult has its HIGHEST (worst) result kept as its best: {', '.join(golf)}"}]})
    results.append(checker.check_menu([checker.card_facts(rel) for _roster, rel in cards]))
    baseline = baseline or {}
    used = set()
    for res in results:
        for f in res["findings"]:
            key = (res["card"], f["rule"])
            f["baselined"] = baseline.get(key)
            f["known_open"] = bool(f["baselined"]) and f["baselined"].startswith("OPEN")
            if key in baseline:
                used.add(key)
        for rule in RULES:
            mine = [f for f in res["findings"] if f["rule"] == rule]
            if mine:
                res["rules"][rule] = "open" if any(f["known_open"] for f in mine) else "baselined"
        for rule in RULES:      # a rule with one finding outside the baseline is still a finding
            if any(f["rule"] == rule and not f["baselined"] for f in res["findings"]):
                res["rules"][rule] = "finding"
    stale = sorted(k for k in baseline if k not in used)
    open_ = [(r["card"], f) for r in results for f in r["findings"] if not f["baselined"]]
    return {"cards": results, "consensus": checker.consensus, "stale_baseline": [list(k) for k in stale],
            "summary": {"cards": sum(1 for r in results if r["card"] not in (PLATFORM_ROW, MENU_ROW)), "open": len(open_),
                        "baselined": sum(1 for r in results for f in r["findings"]
                                         if f["baselined"] and not f["known_open"]),
                        "known_open": sum(1 for r in results for f in r["findings"] if f["known_open"]),
                        "clean_cards": sum(1 for r in results if not r["findings"] and r["card"] not in (PLATFORM_ROW, MENU_ROW))},
            "checker": checker}


MARK = {"ok": ".", "finding": "X", "open": "o", "baselined": "b", "skipped": "-"}
SHORT = {"null-override": "null", "scoreboard": "board", "controller": "ctrl", "intensity": "inten",
         "platform": "platf", "results": "result", "domains": "doms", "players": "seats", "vessels": "hulls"}


def print_table(out: dict, markdown=False):
    heads = [SHORT.get(r, r) for r in RULES]
    if markdown:
        print("| Game | Scene | " + " | ".join(heads) + " |")
        print("|---|---|" + "|".join(":-:" for _ in RULES) + "|")
        for r in out["cards"]:
            scene = os.path.splitext(os.path.basename(r["scene"]))[0] if r["scene"] else "(none)"
            marks = [{"ok": "ok", "finding": "**X**", "open": "**o**", "baselined": "b", "skipped": "-"}[r["rules"][x]]
                     for x in RULES]
            print(f"| {r['display'] or r['card']} | {scene} | " + " | ".join(marks) + " |")
        return
    width = max(len(r["card"]) for r in out["cards"]) + 1
    print("legend: . ok   X new finding   o known open defect   b accepted exception   - not checked (no scene)")
    print(" " * width + " ".join(h[:6].ljust(6) for h in heads))
    for r in out["cards"]:
        print(r["card"].ljust(width) + " ".join(MARK[r["rules"][x]].ljust(6) for x in RULES))


def print_findings(out: dict, state="new"):
    for r in out["cards"]:
        for f in r["findings"]:
            mine = "open" if f["known_open"] else "accepted" if f["baselined"] else "new"
            if mine == state:
                tail = f"   [{f['baselined']}]" if f["baselined"] else ""
                print(f"  {r['card']}  {f['rule']}: {f['message']}{tail}")


# ---- self-test ------------------------------------------------------------------------------------------------

def self_test(index: Index) -> int:
    """A negative control per rule: mutate one shipped card / scene / prefab in memory and watch the rule fire."""
    base = run(index)
    cons = base["consensus"]
    pool = [r for r in base["cards"] if r["scene"] and not r["facts"].get("skipped")]
    if not any(r["card"] == PLATFORM_ROW for r in run(index, Repo({STATS_CS: Repo().read(STATS_CS).replace(
            "GameModes.Joust => true,", "")}))["cards"]):
        print("SELF-TEST FAIL  score: a golf mode dropped from UGSStatsManager.LowerIsBetter was not reported")
        return 1
    failures, ran, controlled = [], 0, set()

    def pick(pred):
        for r in pool:
            if pred(r):
                return r
        return None

    def control(rule, card, edits, expect=None, shared=None):
        """`edits`: {path: fn(text) -> text}. The mutated run must add a `rule` finding the clean run lacks."""
        nonlocal ran
        ran += 1
        controlled.add(rule)
        if card is None:
            failures.append(f"{rule}: no shipped card fits this control")
            return
        overlay = {}
        for path, fn in edits.items():
            before = Repo().read(path)
            after = fn(before)
            if after == before:
                failures.append(f"{rule}: the mutation did not change {path}")
                return
            overlay[path] = after
        checker = Checker(index, Repo(overlay), consensus=cons)
        checker.shared = {**base["checker"].shared, **(shared or {})}
        roster = card["roster"]
        got = checker.check_card(roster, card["path"])
        old = {f["message"] for f in card["findings"] if f["rule"] == rule}
        new = [f["message"] for f in got["findings"] if f["rule"] == rule and f["message"] not in old]
        if not edits and not shared:
            failures.append(f"{rule}: the control changes nothing")
        elif not new or (expect and not any(expect in m for m in new)):
            failures.append(f"{rule}: mutating {card['card']} did not raise it"
                            + (f" (wanted '{expect}', got {new})" if expect else ""))

    def sub(pattern, repl, count=1, flags=re.M):
        return lambda t: re.sub(pattern, repl, t, count=count, flags=flags)

    checker = base["checker"]
    any_card = pick(lambda r: True)
    scene_of = lambda r: r["scene"]                       # noqa: E731
    facts = lambda r: checker.scene_facts(r["scene"])     # noqa: E731

    def comp_doc(r, basecls):
        for c, d in facts(r)["comps"]:
            if index.derives(c, basecls) and not isinstance(d, InstanceDoc):
                return d
        return None

    def in_doc(doc, pattern, repl):
        """Edit only inside one scene object (its `&fileID` block)."""
        def fn(text):
            m = re.search(r"^--- !u!\d+ &%d\b.*?(?=^--- |\Z)" % doc.fid, text, re.M | re.S)
            return text[:m.start()] + re.sub(pattern, repl, m.group(0), count=1, flags=re.M) + text[m.end():]
        return fn

    # scene / card
    control("scene", any_card, {"ProjectSettings/EditorBuildSettings.asset":
            lambda t: t.replace("path: " + any_card["scene"], "path: Assets/_gone.unity")})
    control("card", any_card, {any_card["path"]: sub(r"^  MaxIntensity: \d+", "  MaxIntensity: 9")}, "MaxIntensity")
    control("card", any_card, {any_card["path"]: sub(r"^  Mode: \d+", "  Mode: 0")}, "Mode 0")

    control("scene", any_card, {}, "same scene",
            shared={("scene", checker.card_facts(any_card["path"])["scene"]): [any_card["card"], "ArcadeGameTwin"]})
    control("card", any_card, {}, "same Mode",
            shared={("mode", checker.card_facts(any_card["path"])["mode"]): [any_card["card"], "ArcadeGameTwin"]})
    duel = pick(lambda r: r["mode"] in checker.mode_list(ONE_TEAM_RULE_CS, "NeedsTwoTeams") and r["mode"] != "Maelstrom")
    if duel:
        control("domains", duel, {duel["path"]: sub(r"^  MinPlayersAllowed: \d+", "  MinPlayersAllowed: 1")}, "2 / 2")

    # controller: the controller's script becomes a non-controller one
    c = pick(lambda r: comp_doc(r, CONTROLLER_BASE) is not None and comp_doc(r, "TurnMonitorController") is not None)
    if c:
        ctrl, tmc = comp_doc(c, CONTROLLER_BASE), comp_doc(c, "TurnMonitorController")
        control("controller", c, {scene_of(c): in_doc(ctrl, r"guid: " + ctrl.script, "guid: " + tmc.script)})
        # turns: an empty monitor list
        control("turns", c, {scene_of(c): in_doc(tmc, r"  monitors:\n(  - [^\n]*\n)+", "  monitors: []\n")}, "lists no monitor")
    else:
        control("controller", None, {})
    # turns: a race real play does not know (its raised turn end would restart the race instead of ending the match)
    race = pick(lambda r: r["facts"].get("ends_on_objective") == "GateRaceController")
    control("turns", race, {REAL_PLAY_RUN_CS: lambda t: t.replace("controller is GateRaceController or ", "controller is ")},
            "RealPlayRun.EndsOnlyOnItsObjective")

    # spawn / ai / players / vessels
    s = pick(lambda r: comp_doc(r, "ServerPlayerVesselInitializerWithAI") is not None)
    if s:
        sp = comp_doc(s, "ServerPlayerVesselInitializerWithAI")
        control("spawn", s, {scene_of(s): in_doc(sp, r"  aiPlayerPrefab: \{[^}]*\}", "  aiPlayerPrefab: {fileID: 0}")},
                "aiPlayerPrefab")
        base_guid = [g for g, p in index.guid_path.items()
                     if p.endswith("/ClientPlayerVesselInitializer.cs")][0]
        control("ai", s, {scene_of(s): in_doc(sp, r"guid: " + sp.script, "guid: " + base_guid)})
    else:
        control("spawn", None, {})
    p = pick(lambda r: r["facts"].get("seating") == "cell ring" and r["facts"]["seats"] > 4)
    if p:
        sp = comp_doc(p, "ServerPlayerVesselInitializerWithAI")
        control("players", p, {scene_of(p): in_doc(sp, r"  arrangeSpawnPointsAroundCell: 1",
                                                    "  arrangeSpawnPointsAroundCell: 0")}, "spawn point")
    else:
        control("players", None, {})
    v = pick(lambda r: not r["rules"]["vessels"] == "finding")
    if v:
        vguid = checker.card_facts(v["path"])["vessels"][0]
        vpath = index.guid_path[vguid]
        control("vessels", v, {vpath: sub(r"^(\s*)Class: -?\d+", r"\1Class: 9999")}, "no prefab")
    else:
        control("vessels", None, {})

    # canvas and its parts: the instance is repointed at another prefab; a part is switched off; an object removed
    k = pick(lambda r: r["rules"]["canvas"] == "ok" and r["rules"]["hud"] == "ok")
    if k:
        cg = [g for g, p in index.guid_path.items() if p == CANVAS_PREFAB][0]
        other = [g for g, p in index.guid_path.items() if p.endswith("/ContainerScope.prefab")][0]
        control("canvas", k, {scene_of(k): lambda t: t.replace(cg, other)})
        canvas = checker.prefab(CANVAS_PREFAB)
        inst = [i for i in facts(k)["instances"] if i["guid"] == cg][0]

        def add_mod(fid, prop, value="", ref="{fileID: 0}"):
            entry = (f"    - target: {{fileID: {fid}, guid: {cg}, type: 3}}\n      propertyPath: {prop}\n"
                     f"      value: {value}\n      objectReference: {ref}\n")

            def fn(text):
                m = re.search(r"^--- !u!1001 &%d\b.*?m_Modifications:\n" % inst["fid"], text, re.M | re.S)
                return text[:m.end()] + entry + text[m.end():]
            return fn
        for rule, parts in CANVAS_PARTS.items():
            fid, _obj = canvas.component(index, parts[0])
            control(rule, k, {scene_of(k): add_mod(fid, "m_Enabled", "0")}, "switches")
        fid, _obj = canvas.component(index, "Scoreboard")
        control("canvas", k, {scene_of(k): add_mod(fid, "wireButtonsInCode", "0")}, "override")
        control("null-override", k, {scene_of(k): add_mod(fid, "endGameObject")}, "endGameObject")
        control("domains", k, {scene_of(k): add_mod(fid, "playerCardContainer")}, "results screen")
        control("canvas", k, {scene_of(k): sub(
            r"(^--- !u!1001 &%d\b.*?)m_RemovedComponents: \[\]" % inst["fid"],
            r"\1m_RemovedComponents:\n    - {fileID: %d, guid: %s, type: 3}" % (fid, cg), flags=re.M | re.S)},
            "removes")
    else:
        control("canvas", None, {})

    # score: the controller loses its rule
    sc = pick(lambda r: r["facts"].get("score") == "rule")
    if sc:
        ctrl = comp_doc(sc, CONTROLLER_BASE)
        rule_field = [f for f in ctrl.fields if ctrl.ref(f) and ctrl.ref(f)[1]
                      and "Scoring Rules" in index.guid_path.get(ctrl.ref(f)[1], "")]
        if rule_field:
            control("score", sc, {scene_of(sc): in_doc(ctrl, r"  %s: \{[^}]*\}" % rule_field[0],
                                                       "  %s: {fileID: 0}" % rule_field[0])})
        else:
            control("score", None, {})
    else:
        control("score", None, {})

    control("score", sc, {sc["path"]: sub(r"^  GolfScoring: (\d)", lambda m: "  GolfScoring: %d" % (1 - int(m.group(1))))},
            "lower-is-better") if sc else control("score", None, {})
    if sc:
        rule_path, cls = checker.scoring_rule_of(sc["scene"])
        control("score", sc, {}, "donor", shared={("rule", rule_path): [(sc["card"], cls), ("ArcadeGameTwin", "OtherController")]})

    # platform: a consensus component leaves the scene; wiring: a consensus reference is emptied, a local one dangles
    fam = next((f for f in cons["present"] if f not in (CONTROLLER_BASE, "TurnMonitor", "TurnMonitorController",
                                                         "ServerPlayerVesselInitializer", "ClientPlayerVesselInitializer")), None)
    pf = pick(lambda r: fam and comp_doc(r, fam) is not None and comp_doc(r, "TurnMonitorController") is not None)
    if pf:
        doc, tmc = comp_doc(pf, fam), comp_doc(pf, "TurnMonitorController")
        control("platform", pf, {scene_of(pf): in_doc(doc, r"guid: " + doc.script, "guid: " + tmc.script)}, fam)
    else:
        control("platform", None, {})
    wired = next(((f, k2) for f, k2 in cons["wired"] if f == "TurnMonitorController"), None)
    wf = pick(lambda r: wired and comp_doc(r, wired[0]) is not None and r["rules"]["wiring"] == "ok")
    if wf:
        doc = comp_doc(wf, wired[0])
        control("wiring", wf, {scene_of(wf): in_doc(doc, r"  %s: \{[^}]*\}" % wired[1], "  %s: {fileID: 0}" % wired[1])},
                "is empty")
        control("wiring", wf, {scene_of(wf): in_doc(doc, r"  monitors:\n  - \{fileID: \d+\}",
                                                    "  monitors:\n  - {fileID: 987654321}")}, "does not contain")
    else:
        control("wiring", None, {})

    # events: a listener bound to the concrete controller
    ev = pick(lambda r: "m_TargetAssemblyTypeName: CosmicShore" in facts(r)["text"] and r["facts"].get("controller"))
    if ev:
        control("events", ev, {scene_of(ev): sub(r"m_TargetAssemblyTypeName: [\w.]+, Assembly-CSharp",
                "m_TargetAssemblyTypeName: CosmicShore.Gameplay.%s, Assembly-CSharp" % ev["facts"]["controller"])},
                "concrete controller")
        control("events", ev, {scene_of(ev): sub(r"- m_Target: \{[^}]*\}(\n\s+m_TargetAssemblyTypeName: [\w.]+, Assembly-CSharp)",
                                                 r"- m_Target: {fileID: 0}\1")}, "on nothing")
    else:
        control("events", None, {})

    # intensity: the cell ladder loses a rung
    # (a cell the scene owns: a prefab instance's ladder is overrides, with no block of its own to edit, as Skim Race's)
    it = pick(lambda r: "cell ladder 4" in (r["facts"].get("intensity") or "") and r["rules"]["intensity"] == "ok"
              and comp_doc(r, "Cell") is not None)
    if it:
        cell = comp_doc(it, "Cell")
        control("intensity", it, {scene_of(it): in_doc(cell, r"(  CellConfigs:\n(?:  - [^\n]*\n)*?)  - [^\n]*\n(?!  - )", r"\1")},
                "rung")
    else:
        control("intensity", None, {})

    # domains: a duel mode drops out of NeedsTwoTeams
    du = pick(lambda r: r["mode"] in checker.mode_list(ONE_TEAM_RULE_CS, "NeedsTwoTeams")
              and any(({m} | index.ancestors(m)) & TWO_TEAM_MONITORS for m in r["facts"].get("monitors", [])))
    if du:
        control("domains", du, {ONE_TEAM_RULE_CS: lambda t: re.sub(r"GameModes\.%s\b( or)?" % du["mode"], "", t)},
                "NeedsTwoTeams")
    else:
        control("domains", None, {})

    # ---- the menu: the launch panel list, the routing, each panel's controls ----
    menu = checker.menu()
    clean_menu = {f["message"] for r in base["cards"] if r["card"] == MENU_ROW for f in r["findings"]}
    all_cards = [checker.card_facts(rel) for _roster, rel in checker.cards()]
    inst_guid = {i["fid"]: i["guid"] for i in menu["facts"]["instances"]} if menu["facts"] else {}

    def menu_mod(doc, prop, value="", ref="{fileID: 0}"):
        """Add one scene override on a component that lives in a prefab instance of the menu scene."""
        entry = (f"    - target: {{fileID: {doc.target}, guid: {inst_guid[doc.instance]}, type: 3}}\n"
                 f"      propertyPath: {prop}\n      value: {value}\n      objectReference: {ref}\n")

        def fn(text):
            m = re.search(r"^--- !u!1001 &%d\b.*?m_Modifications:\n" % doc.instance, text, re.M | re.S)
            return text[:m.end()] + entry + text[m.end():]
        return fn

    def menu_control(label, edits, expect, card=None):
        """The mutated menu must raise a `menu` finding (or, with `card`, a `panel` finding on that card)."""
        nonlocal ran
        ran += 1
        controlled.add("panel" if card else "menu")
        overlay = {}
        for path, fn in edits.items():
            before = Repo().read(path)
            overlay[path] = fn(before)
            if overlay[path] == before:
                failures.append(f"menu ({label}): the mutation did not change {path}")
                return
        mutated = Checker(index, Repo(overlay), consensus=cons)
        mutated.shared = base["checker"].shared
        if card:
            got = [f["message"] for f in mutated.check_card(card["roster"], card["path"])["findings"] if f["rule"] == "panel"]
        else:
            got = [f["message"] for f in mutated.check_menu(all_cards)["findings"] if f["message"] not in clean_menu]
        if not any(expect in m for m in got):
            failures.append(f"menu ({label}): not raised (wanted '{expect}', got {got})")

    by_class = {cls: doc for cls, doc in menu["panels"].values()} if menu["owner"] is not None else {}
    arena, arcade, mael = (by_class.get(k) for k in ("ArenaLaunchPanel", "MinigameLaunchPanel", "MaelstromLaunchPanel"))
    arena_card = pick(lambda r: r["facts"].get("panel") == "ArenaLaunchPanel")
    arcade_card = pick(lambda r: r["facts"].get("panel") == "MinigameLaunchPanel")
    if not (arena and arcade and mael and arena_card and arcade_card):
        failures.append("menu: the shipped menu does not have the three panels the controls mutate")
    else:
        lost = lambda t: t.replace("objectReference: {fileID: %d}" % arena.fid, "objectReference: {fileID: 0}", 1)  # noqa: E731
        menu_control("a lost panel override", {MENU_SCENE: lost}, "is empty")
        menu_control("a lost panel override, per card", {MENU_SCENE: lost}, "not the ArenaLaunchPanel", card=arena_card)
        swap = lambda t: t.replace("{fileID: %d}" % arena.fid, "{fileID: SWAP}").replace(  # noqa: E731
            "objectReference: {fileID: %d}" % mael.fid, "objectReference: {fileID: %d}" % arena.fid, 1).replace(
            "objectReference: {fileID: SWAP}", "objectReference: {fileID: %d}" % mael.fid, 1).replace(
            "{fileID: SWAP}", "{fileID: %d}" % arena.fid)
        menu_control("the arena panel after the arcade panel", {MENU_SCENE: swap}, "its base class")
        menu_control("a second list", {MENU_SCENE: sub(r"^  launchPanels: \[\]", "  launchPanels:\n  - {fileID: %d}" % mael.fid)},
                     "author a launch panel list")
        menu_control("an arcade card with ArenaRules", {arcade_card["path"]: lambda t: re.sub(
            r"^  ArenaRules: \d\n", "", t, flags=re.M).rstrip("\n") + "\n  ArenaRules: 1\n"}, "disagree", card=arcade_card)
        menu_control("no Start button", {MENU_SCENE: menu_mod(arena, "startButton")}, "startButton is empty")
        menu_control("a nulled reference", {MENU_SCENE: menu_mod(arena, "startButton")}, "nulls ArenaLaunchPanel.startButton")
        menu_control("no window", {MENU_SCENE: sub(
            r"(propertyPath: hostModal\n\s+value: ?\n\s+objectReference: )\{fileID: %d\}" % arena.ref("hostModal")[0],
            r"\1{fileID: 0}")}, "own window")
        menu_control("a host modal on the arcade panel", {MENU_SCENE: menu_mod(
            arcade, "hostModal", ref="{fileID: %d}" % menu["owner"].fid)}, "child of the arcade modal")
        menu_control("a missing intensity button", {MENU_SCENE: menu_mod(mael, "'intensityButtons.Array.data[1]'")},
                     "intensityButtons")
        menu_control("an intensity button past slot 4", {MENU_SCENE: menu_mod(
            arcade, "'intensityButtons.Array.data[5]'", ref="{fileID: %d}" % arcade.fid)}, "past slot")
        menu_control("two domain tiles", {MENU_SCENE: menu_mod(arena, "domainTiles.Array.size", "2")}, "domainTiles")
        parts = {}
        for field, basecls in (("seatCard", "ConfigureSeatCard"), ("aiDifficultyPicker", "AIDifficultyPicker"),
                               ("seatLineup", "ConfigureSeatLineup")):
            hit = menu["comps"].get(arcade.ref(field)[0])
            parts[field] = hit[1] if hit else None
        if all(parts.values()):
            menu_control("two team tiles", {MENU_SCENE: menu_mod(parts["seatCard"], "tiles.Array.size", "2")}, "team tile")
            menu_control("three difficulties", {MENU_SCENE: menu_mod(parts["aiDifficultyPicker"], "options.Array.size", "3")},
                         "AI difficulty row")
            menu_control("two pedestals", {MENU_SCENE: menu_mod(parts["seatLineup"], "pedestals.Array.size", "2")},
                         "pedestals")
        else:
            failures.append("menu: the arcade panel's seat card, difficulty row or lineup is not in the scene")

    # the baseline: a line that matches nothing is itself a failure
    ran += 1
    probe = run(index, baseline={("NoSuchCard", "scene"): "a spent exception"})
    if probe["stale_baseline"] != [["NoSuchCard", "scene"]]:
        failures.append("baseline: a line that matches no finding was not reported as stale")

    for rule in RULES:
        if rule not in controlled:
            failures.append(f"{rule}: the self-test has no negative control for this rule")
    for line in failures:
        print("SELF-TEST FAIL  " + line)
    if failures:
        return 1
    print(f"arcade contract self-test: OK ({ran} negative controls over {len(RULES)} rules and the baseline)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--findings", action="store_true")
    ap.add_argument("--markdown", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--no-baseline", action="store_true", help="report every finding, accepted or not")
    args = ap.parse_args()

    index = Index()
    if args.self_test:
        return self_test(index)
    try:
        baseline = {} if args.no_baseline else read_baseline(Repo().read(BASELINE)) if Repo().exists(BASELINE) else {}
    except ValueError as err:
        print(f"arcade contract: {err}", file=sys.stderr)
        return 2
    out = run(index, baseline=baseline)
    out.pop("checker")
    if not out["cards"]:
        print("arcade contract: no cards found on the Arcade / Arena rosters", file=sys.stderr)
        return 2
    s = out["summary"]
    failed = bool(s["open"] or out["stale_baseline"])
    if args.json:
        json.dump(out, sys.stdout, indent=1)
        print()
        return 1 if failed else 0
    if args.markdown:
        print_table(out, markdown=True)
        return 1 if failed else 0
    if not args.findings:
        print_table(out)
        print()
    if s["open"]:
        print(f"FINDINGS ({s['open']}):")
        print_findings(out)
    if s["known_open"]:
        print(f"KNOWN OPEN DEFECTS ({s['known_open']}, listed in {BASELINE}; they do not fail the gate):")
        print_findings(out, "open")
    if s["baselined"] and not args.findings:
        print(f"accepted exceptions ({s['baselined']}, {BASELINE}):")
        print_findings(out, "accepted")
    for card, rule in out["stale_baseline"]:
        print(f"STALE BASELINE: '{card} {rule}' matches no finding - delete the line from {BASELINE}")
    print(f"arcade contract: {s['cards']} cards, {s['clean_cards']} with no finding at all, "
          f"{s['baselined']} accepted exception(s), {s['known_open']} known open defect(s), "
          f"{s['open']} new finding(s) - {'FAILED' if failed else 'OK'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
