"""Studio subjects: what part of the game or studio a tool, skill, workflow, doc or artifact serves.

One ordered table, so every view that sorts the studio's machinery by subject says the same thing (Tools view first).
`subject_of(name, text)` matches the thing's own name first (words split on _ - / and camelCase), then the first
lines of its description; the first subject whose words match wins. Vessel and creature names count as their subject.
"""
import re

# (slug, title, what it holds, words that mark it). Order matters: the first match wins.
SUBJECTS = [
    ("atlas", "Froglet Atlas", "The atlas itself: views, the loop model, its builders, keepers and pages.",
     r"atlas|loop_atlas|loopatlas|froglet_atlas|code_atlas|history_atlas|glossary|flows?|figjam|notion|shelves|"
     r"keeper|steward|ledger_loop|onboarding|lillypad|canon|lore"),
    ("ai", "AI", "Vessel AIs: drives, trainers, learners, genes, difficulty and their tests.",
     r"ai|drive|drives|trainer|learner|genes?|difficulty|bot|bots|autopilot|policy|imitation"),
    ("ecology", "Ecology", "The living world: flora, fauna, cells, crystals, spindles, swarms and creature bodies.",
     r"flora|fauna|cells?|cellconfig|spindles?|swarm|nca|bioform|bestiary|ecology|ecosystem|lifeforms?|creatures?|"
     r"crystals?|substrate|cytoplasm|membrane|nucleus|alpine|kelpwood|arboretum|plant|plants|"
     r"heron|copepod|beetle|nettle|lantern|ammon|glasscud|plowsnout|worm|bee|bees|predator|prey|spawn|spawns"),
    ("vessels", "Vessels", "The fleet: hulls, abilities, elements, trails, HUDs, models, pilots and crews.",
     r"vessels?|hulls?|fleet|abilit(y|ies)|elements?|elemental|trails?|pilots?|crew|squad|hangar|petal|petals|"
     r"angler|brittle|brittlestar|dolphin|goby|grizzly|honeyguide|jacks?|jewel|wasp|manta|meerkat|orca|rhino|scarab|"
     r"serpent|shrike|sparrow|squirrel|starling|stoat|swordfish|thresher|tiger|moth|urchin|wrasse|falcon|butterfly|"
     r"fulmen|skimmer"),
    ("games", "Games and modes", "Arcade, arena and party games: cards, intensities, courses, scoring, voyages, the Ark.",
     r"arcade|arena|regatta|minigames?|games?|modes?|gamemodes?|intensit(y|ies)|course|courses|scoring|score|race|"
     r"voyages?|ark|maelstrom|joust|skim|skimrace|broadside|brood|breach|blastline|bends|boneyard|corona|flatline|"
     r"harvest|jackstraw|shatterplane|yard|missions?|episodes?|cataclysm|toybox|party"),
    ("ui", "UI and menus", "Screens, menus, HUD, icons, cards, Frogma boards and the style guide.",
     r"ui|menus?|hud|icons?|panels?|screens?|frogma|buttons?|layout|fonts?|glyphs?|cards?|codex|profile|title|titles|"
     r"store|lava|lamp|style|tide|home|ftue|tutorial|dialogue|dialog"),
    ("look", "Look: art, shaders, models", "How the world looks: shaders, materials, models, renders, previews, video.",
     r"shaders?|materials?|look|models?|fbx|blender|renders?|render|art|portraits?|previews?|stills?|clips?|video|"
     r"flipbooks?|backdrop|colou?rs?|palette|textures?|morph|prism|prisms|blast|wormhole|sky|world"),
    ("audio", "Audio", "FMOD events, banks, slots and sound briefs.", r"audio|sound|sounds|fmod|banks?|music|sfx"),
    ("net", "Multiplayer and backend", "Netcode, lobbies, parties, friends, UGS, accounts, analytics.",
     r"multiplayer|netcode|network|lobby|lobbies|relay|party|friends|ugs|cloud|account|accounts|analytics|telemetry|"
     r"presence|backend|leaderboard|save"),
    ("build", "Build, CI and launch", "Unity builds, compile checks, CI, platforms, stores and releases.",
     r"amoebius|build|builds|android|ios|webgl|windows|steam|unity|refcompile|compile|ci|workflows?|launch|release|releases|"
     r"store|stores|deploy|signing|apk|aab|xcode|play|version|guard|trunk|merge|gates?|verify|editor|asmdef|"
     r"conditional|perf|performance|profiler|alloc"),
    ("compute", "Compute and research", "Searches, sims, sweeps, harnesses and lab rigs.",
     r"compute|sim|sims|simulation|sweep|sweeps|harness|lab|labs|search|pareto|cmaes|elites|evolve|evolution|"
     r"experiment|experiments|research|budget|measure|measures|benchmark"),
    ("team", "Team and process", "Lanes, hand-offs, approvals, reports, QA, bugs and skills about skills.",
     r"team|approvals?|swimlanes?|lanes?|handoffs?|who|works|report|reports|qa|bugs?|ledger|skills?|claude|docs?|"
     r"session|sessions|deck|story|playtest|playtests|tests?|tester"),
]
_RX = [(slug, title, about, re.compile(r"\b(?:" + words + r")\b", re.I)) for slug, title, about, words in SUBJECTS]
TITLES = {slug: title for slug, title, _, _ in SUBJECTS}
ABOUT = {slug: about for slug, _, about, _ in SUBJECTS}


def words(name: str) -> str:
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", name)
    return re.sub(r"[_\-/.]+", " ", s)


def subject_of(name: str, text: str = "") -> str | None:
    """The slug of the first subject the name matches, else the first the text's opening matches, else None."""
    n = words(name)
    for slug, _, _, rx in _RX:
        if rx.search(n):
            return slug
    t = words(text[:300])
    hits = {}
    for i, (slug, _, _, rx) in enumerate(_RX):
        c = len(rx.findall(t))
        if c:
            hits[slug] = (c, -i)
    return max(hits, key=hits.get) if hits else None
