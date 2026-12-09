// titles.js - UGS Cloud Code script: the server keeps every player's match titles (Docs/Titles/TITLE_CODEX.md).
//
// A title's count, its rarity (Common once, Rare at 10, Epic at 50) and the ten-in-a-row Unbroken title (Legendary,
// which pays 5 omni crystals once per title) are written only here, in a PROTECTED Cloud Save key, TITLE_DATA, that a
// player can never write. The game picks the titles of a finished arcade or arena match on every peer (they read the
// same synced stats) and each human sends the match's titles; this script counts the caller's own.
//
// One endpoint, one parameter `action`:
//   state                          the caller's TITLE_DATA
//   record  matchId, mode, awards  awards = [{ id, key, value }], every pilot's title; counts the caller's own once
//                                  per match, moves the ten-in-a-row run, and answers what was newly earned
//
// The Unbroken reward is paid into the crystal wallet economy.js keeps (PLAYER_ECONOMY), under the reward id
// "title-unbroken:<key>" in its unlockedRewardIds, so it is paid once per title even if a save is retried. Before the
// wallet exists the amount is owed (TITLE_DATA owedIds) and paid on a later record.
//
// NOT DEPLOYED. Anything posted to the live backend goes through Shombith first; the game's TitleReportGate stays off
// until it is. Deploy steps: Tools/UGS/README.md. Tests: node Tools/UGS/CloudCode/titles.test.cjs
// The match keys and counts below must agree with Assets/Resources/Titles/TitleCatalog.asset:
// python3 Tools/Build/author_title_catalog.py --check

const { DataApi } = require("@unity-services/cloud-save-1.4");

const TITLES_KEY = "TITLE_DATA";
const ECONOMY_KEY = "PLAYER_ECONOMY";
const SCHEMA = 1;
const REWARD_PREFIX = "title-unbroken:";

// <keys> the catalog's match titles, in order (author_title_catalog.py --check compares them)
const MATCH_KEYS = ["mvp", "photo", "drifter", "burner", "shave", "needle", "clean", "jouster", "sharp", "petal", "wrecker", "hunter", "fuse", "architect", "thief", "mender", "goal", "magpie", "omni", "keeper", "scenic", "neverquit", "wingman", "busy", "first"];
// </keys>

const RULES = {
  RARE_AT: 10,
  EPIC_AT: 50,
  STREAK_LENGTH: 10,
  STREAK_OMNI: 5,
  // A match takes minutes; a record every few seconds is not a match.
  minIntervalSeconds: 20,
  dailyCap: 300,
  // Match ids remembered, so the same match is never counted twice.
  recentMatches: 50,
  maxAwards: 16,
};

function emptyTitles() {
  return { schema: SCHEMA, titles: {}, runKey: "", runLength: 0, matches: [], lastAt: 0, day: "", today: 0, owedIds: [], omniPaid: 0 };
}

function isId(s) {
  return typeof s === "string" && s.length > 0 && s.length <= 80;
}

function dayKey(ms) {
  return new Date(ms).toISOString().slice(0, 10);
}

function rarityOf(count, unbroken) {
  if (unbroken) return 3;
  if (count >= RULES.EPIC_AT) return 2;
  if (count >= RULES.RARE_AT) return 1;
  return 0;
}

// What the client reads (Assets/_Scripts/Game/Titles/TitleData.cs).
function view(rec, ok, reason, earned) {
  return {
    ok,
    reason: reason || "",
    data: {
      schema: SCHEMA,
      titles: Object.entries(rec.titles).map(([key, t]) => ({ key, count: t.count, unbroken: !!t.unbroken })),
      runKey: rec.runKey,
      runLength: rec.runLength,
      omniPaid: rec.omniPaid,
      omniOwed: rec.owedIds.length * RULES.STREAK_OMNI,
    },
    earned: earned || [],
  };
}

// Pure: applies one record to one player's TITLE_DATA. Returns { ok, reason, earned, changed }.
function apply(rec, params, nowMs, playerId) {
  if (params.action === "state") return { ok: true, earned: [], changed: false };
  if (params.action !== "record") return { ok: false, reason: "unknown_action" };

  if (!isId(params.matchId)) return { ok: false, reason: "bad_match" };
  if (typeof params.mode !== "string" || params.mode.length === 0 || params.mode.length > 48) return { ok: false, reason: "bad_mode" };
  if (!Array.isArray(params.awards) || params.awards.length === 0 || params.awards.length > RULES.maxAwards) return { ok: false, reason: "bad_awards" };
  if (rec.matches.includes(params.matchId)) return { ok: false, reason: "already_recorded" };
  if (rec.lastAt && nowMs - rec.lastAt < RULES.minIntervalSeconds * 1000) return { ok: false, reason: "too_soon" };

  const today = dayKey(nowMs);
  if (rec.day !== today) { rec.day = today; rec.today = 0; }
  if (rec.today >= RULES.dailyCap) return { ok: false, reason: "daily_cap" };

  const mine = params.awards.find((a) => a && a.id === playerId);
  if (!mine) return { ok: false, reason: "no_title_for_caller" };
  const key = mine.key;
  if (!MATCH_KEYS.includes(key)) return { ok: false, reason: "unknown_title" };

  rec.matches.push(params.matchId);
  if (rec.matches.length > RULES.recentMatches) rec.matches.splice(0, rec.matches.length - RULES.recentMatches);
  rec.lastAt = nowMs;
  rec.today++;

  const t = rec.titles[key] || (rec.titles[key] = { count: 0, unbroken: false, firstAt: nowMs, lastAt: 0 });
  const before = rarityOf(t.count, t.unbroken), wasEarned = t.count > 0;
  t.count++;
  t.lastAt = nowMs;

  if (rec.runKey === key) rec.runLength++;
  else { rec.runKey = key; rec.runLength = 1; }

  const earned = [];
  let becameUnbroken = false;
  if (!t.unbroken && rec.runLength >= RULES.STREAK_LENGTH) {
    t.unbroken = true;
    becameUnbroken = true;
    const id = REWARD_PREFIX + key;
    if (!rec.owedIds.includes(id)) rec.owedIds.push(id);
  }
  const after = rarityOf(t.count, t.unbroken);
  if (!wasEarned || after > before) earned.push({ key, rarity: after, unbroken: becameUnbroken, omniPaid: 0 });
  return { ok: true, earned, changed: true };
}

// Pure: pays what is owed into a wallet (economy.js's record). Returns { paid: [ids], amount }.
function settle(rec, econ) {
  const paid = [];
  if (!econ) return { paid, amount: 0 };
  econ.unlockedRewardIds = Array.isArray(econ.unlockedRewardIds) ? econ.unlockedRewardIds : [];
  for (const id of rec.owedIds) {
    if (!econ.unlockedRewardIds.includes(id)) {
      econ.crystalBalance = (econ.crystalBalance || 0) + RULES.STREAK_OMNI;
      econ.lifetimeCrystalsEarned = (econ.lifetimeCrystalsEarned || 0) + RULES.STREAK_OMNI;
      econ.unlockedRewardIds.push(id);
    }
    paid.push(id);
  }
  return { paid, amount: paid.length * RULES.STREAK_OMNI };
}

async function load(api, projectId, playerId, key) {
  const res = await api.getProtectedItems(projectId, playerId, [key]);
  const row = res && res.data && res.data.results ? res.data.results.find((r) => r.key === key) : null;
  return row ? { value: row.value, writeLock: row.writeLock } : { value: null, writeLock: undefined };
}

async function save(api, projectId, playerId, key, value, writeLock) {
  const body = { key, value };
  if (writeLock) body.writeLock = writeLock;
  await api.setProtectedItem(projectId, playerId, body);
}

function isConflict(e) {
  return e && e.response && e.response.status === 409;
}

module.exports = async ({ params, context, logger }) => {
  const api = new DataApi(context);
  const { projectId, playerId } = context;

  let rec = null, result = null;
  for (let attempt = 0; attempt < 3; attempt++) {
    const loaded = await load(api, projectId, playerId, TITLES_KEY);
    rec = Object.assign(emptyTitles(), loaded.value || {});
    result = apply(rec, params, Date.now(), playerId);
    if (!result.ok || !result.changed) return view(rec, result.ok, result.reason, []);
    try {
      await save(api, projectId, playerId, TITLES_KEY, rec, loaded.writeLock);
      break;
    } catch (e) {
      if (isConflict(e) && attempt < 2) continue;
      throw e;
    }
  }

  if (rec.owedIds.length > 0) {
    try { await payOwed(api, projectId, playerId, result.earned); }
    catch (e) { logger.warning(`titles recorded; streak reward left owed: ${e.message}`); }
    const reloaded = await load(api, projectId, playerId, TITLES_KEY);
    if (reloaded.value) rec = Object.assign(emptyTitles(), reloaded.value);
  }
  return view(rec, true, "", result.earned);
};

// Pays the owed streak rewards into the wallet, then clears them from TITLE_DATA. The wallet's reward ids make a
// retry pay nothing twice. No wallet yet: the reward stays owed.
async function payOwed(api, projectId, playerId, earned) {
  for (let attempt = 0; attempt < 3; attempt++) {
    const wallet = await load(api, projectId, playerId, ECONOMY_KEY);
    if (!wallet.value) return;
    const titles = await load(api, projectId, playerId, TITLES_KEY);
    const rec = Object.assign(emptyTitles(), titles.value || {});
    const econ = wallet.value;
    const { paid, amount } = settle(rec, econ);
    if (paid.length === 0) return;
    try {
      await save(api, projectId, playerId, ECONOMY_KEY, econ, wallet.writeLock);
    } catch (e) {
      if (isConflict(e) && attempt < 2) continue;
      throw e;
    }
    rec.owedIds = rec.owedIds.filter((id) => !paid.includes(id));
    rec.omniPaid += amount;
    for (const x of earned) if (paid.includes(REWARD_PREFIX + x.key)) x.omniPaid = RULES.STREAK_OMNI;
    try { await save(api, projectId, playerId, TITLES_KEY, rec, titles.writeLock); }
    catch (e) { if (!isConflict(e)) throw e; }  // paid; the ids make the next settle a no-op
    return;
  }
}

module.exports.params = {
  action: { type: "String", required: true },
  matchId: { type: "String", required: false },
  mode: { type: "String", required: false },
  awards: { type: "JSON", required: false },
};

// For the tests only; Cloud Code reads the default export and `params`.
module.exports._test = { apply, settle, view, rarityOf, emptyTitles, RULES, MATCH_KEYS, REWARD_PREFIX };
