// Tests for titles.js: node Tools/UGS/CloudCode/titles.test.cjs
const assert = require("node:assert/strict");
const Module = require("node:module");
const path = require("node:path");

const store = new Map(); // "player/key" -> { value, writeLock }
let lock = 0;
class FakeDataApi {
  async getProtectedItems(_p, player, keys) {
    return { data: { results: keys.filter((k) => store.has(player + "/" + k)).map((k) => ({ key: k, ...JSON.parse(JSON.stringify(store.get(player + "/" + k))) })) } };
  }
  async setProtectedItem(_p, player, body) {
    const id = player + "/" + body.key, cur = store.get(id);
    if (cur && body.writeLock !== cur.writeLock) { const e = new Error("conflict"); e.response = { status: 409 }; throw e; }
    store.set(id, { value: JSON.parse(JSON.stringify(body.value)), writeLock: "w" + ++lock });
  }
}
const realLoad = Module._load;
Module._load = function (req) {
  if (req === "@unity-services/cloud-save-1.4") return { DataApi: FakeDataApi };
  return realLoad.apply(this, arguments);
};
const script = require(path.join(__dirname, "titles.js"));
const { apply, settle, rarityOf, emptyTitles, RULES } = script._test;

const logger = { info() {}, warning() {} };
let tests = 0;
function test(name, fn) { tests++; return Promise.resolve().then(fn).then(() => console.log("ok", name), (e) => { console.error("FAIL", name); throw e; }); }

function rec(params, rec0, at) { return apply(rec0, { action: "record", mode: "SkimRace", ...params }, at, "me"); }
const T0 = Date.parse("2026-12-09T12:00:00Z");

(async () => {
  await test("rarity: once Common, 10 Rare, 50 Epic, Unbroken Legendary", () => {
    assert.equal(rarityOf(1, false), 0);
    assert.equal(rarityOf(10, false), 1);
    assert.equal(rarityOf(50, false), 2);
    assert.equal(rarityOf(2, true), 3);
  });

  await test("record counts the caller's own title once per match", () => {
    const r = emptyTitles();
    const res = rec({ matchId: "m1", awards: [{ id: "me", key: "jouster" }, { id: "you", key: "mvp" }] }, r, T0);
    assert.equal(res.ok, true);
    assert.equal(r.titles.jouster.count, 1);
    assert.equal(r.titles.mvp, undefined);
    assert.deepEqual(res.earned, [{ key: "jouster", rarity: 0, unbroken: false, omniPaid: 0 }]);
    const again = rec({ matchId: "m1", awards: [{ id: "me", key: "jouster" }] }, r, T0 + 60000);
    assert.equal(again.reason, "already_recorded");
  });

  await test("refuses a caller with no title, an unknown title, a spam rate", () => {
    const r = emptyTitles();
    assert.equal(rec({ matchId: "m1", awards: [{ id: "you", key: "mvp" }] }, r, T0).reason, "no_title_for_caller");
    assert.equal(rec({ matchId: "m1", awards: [{ id: "me", key: "god" }] }, r, T0).reason, "unknown_title");
    assert.equal(rec({ matchId: "m1", awards: [{ id: "me", key: "mvp" }] }, r, T0).ok, true);
    assert.equal(rec({ matchId: "m2", awards: [{ id: "me", key: "mvp" }] }, r, T0 + 1000).reason, "too_soon");
    assert.equal(apply(r, { action: "nope" }, T0, "me").reason, "unknown_action");
  });

  await test("a rarity step is reported only when reached", () => {
    const r = emptyTitles();
    let at = T0, earnedSteps = [];
    for (let i = 0; i < RULES.RARE_AT; i++) {
      // alternate so no streak forms
      const key = i % 2 === 0 ? "magpie" : "omni";
      const res = rec({ matchId: "m" + i, awards: [{ id: "me", key }] }, r, (at += 60000));
      earnedSteps.push(...res.earned.map((e) => e.key + ":" + e.rarity));
    }
    assert.deepEqual(earnedSteps, ["magpie:0", "omni:0"]);
    for (let i = 0; i < 20; i++) rec({ matchId: "x" + i, awards: [{ id: "me", key: i % 2 ? "magpie" : "omni" }] }, r, (at += 60000));
    assert.equal(r.titles.magpie.count, 15);
    assert.equal(rarityOf(r.titles.magpie.count, false), 1);
  });

  await test("ten in a row makes it Unbroken once, and owes the omni once", () => {
    const r = emptyTitles();
    let at = T0, last;
    for (let i = 0; i < RULES.STREAK_LENGTH; i++) last = rec({ matchId: "s" + i, awards: [{ id: "me", key: "wrecker" }] }, r, (at += 60000));
    assert.equal(r.titles.wrecker.unbroken, true);
    assert.deepEqual(last.earned, [{ key: "wrecker", rarity: 3, unbroken: true, omniPaid: 0 }]);
    assert.deepEqual(r.owedIds, ["title-unbroken:wrecker"]);
    for (let i = 0; i < RULES.STREAK_LENGTH; i++) rec({ matchId: "t" + i, awards: [{ id: "me", key: "wrecker" }] }, r, (at += 60000));
    assert.deepEqual(r.owedIds, ["title-unbroken:wrecker"]);
    rec({ matchId: "u", awards: [{ id: "me", key: "mvp" }] }, r, (at += 60000));
    assert.equal(r.runKey, "mvp");
    assert.equal(r.runLength, 1);
  });

  await test("settle pays each owed id once into the wallet", () => {
    const r = emptyTitles();
    r.owedIds = ["title-unbroken:wrecker"];
    const econ = { crystalBalance: 10, lifetimeCrystalsEarned: 10, unlockedRewardIds: [] };
    assert.deepEqual(settle(r, econ), { paid: ["title-unbroken:wrecker"], amount: 5 });
    assert.equal(econ.crystalBalance, 15);
    settle(r, econ);
    assert.equal(econ.crystalBalance, 15);
    assert.deepEqual(settle(r, null), { paid: [], amount: 0 });
  });

  await test("end to end: owed until the wallet exists, then paid once", async () => {
    store.clear();
    const ctx = { projectId: "p", playerId: "me" };
    const realNow = Date.now;
    let now = T0;
    Date.now = () => (now += 60000);
    try {
      let res;
      for (let i = 0; i < RULES.STREAK_LENGTH; i++) res = await script({ params: { action: "record", matchId: "e" + i, mode: "Joust", awards: [{ id: "me", key: "jouster" }] }, context: ctx, logger });
      assert.equal(res.ok, true);
      assert.equal(res.data.omniOwed, 5);
      store.set("me/PLAYER_ECONOMY", { value: { crystalBalance: 0, lifetimeCrystalsEarned: 0, unlockedRewardIds: [] }, writeLock: "w0" });
      res = await script({ params: { action: "record", matchId: "e99", mode: "Joust", awards: [{ id: "me", key: "jouster" }] }, context: ctx, logger });
      assert.equal(res.data.omniOwed, 0);
      assert.equal(res.data.omniPaid, 5);
      assert.equal(store.get("me/PLAYER_ECONOMY").value.crystalBalance, 5);
      const state = await script({ params: { action: "state" }, context: ctx, logger });
      assert.equal(state.data.titles.find((t) => t.key === "jouster").count, 11);
      assert.equal(state.data.titles.find((t) => t.key === "jouster").unbroken, true);
    } finally { Date.now = realNow; }
  });

  console.log(`titles.js: ${tests} tests passed`);
})().catch((e) => { console.error(e); process.exit(1); });
