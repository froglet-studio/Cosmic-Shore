// Tests for tumult-pilots.js: node Tools/UGS/CloudCode/tumult-pilots.test.cjs
const assert = require("node:assert/strict");
const fs = require("node:fs");
const Module = require("node:module");
const path = require("node:path");

const ROOT = path.resolve(__dirname, "../../..");
const calls = [];
let reply = { status: 200, data: { linked: false } };
const realLoad = Module._load;
Module._load = function (req) {
  if (req === "axios-1.6")
    return {
      get: async (url, opts) => {
        calls.push({ url, opts });
        if (reply.status !== 200) throw Object.assign(new Error("http"), { response: { status: reply.status } });
        return { data: reply.data };
      },
    };
  return realLoad.apply(this, arguments);
};
const script = require(path.join(__dirname, "tumult-pilots.js"));
const { clean, CALLSIGNS, TUMULT_API } = script._test;
const logger = { info() {}, warning() {} };
const secrets = { getSecret: async (k) => (k === "TUMULT_SYNC_SECRET" ? { value: "s3cret" } : Promise.reject(new Error("none"))) };
const run = (playerId, sm = secrets) => script({ params: { player: "someone-else" }, context: { projectId: "p", playerId }, logger, secretManager: sm });

const pilot = (over) => Object.assign({ id: "made_abc1", name: "Tessa Reedward", title: "", clades: ["otter", "eel"], domain: "jade",
  callsign: "WINGMAN", bio: "Tessa sees who flies beside her.", story: ["On the Ark.", "", "Her sister."] }, over);

(async () => {
  // the callsign list is the game's PilotVision, in order
  const enumSrc = fs.readFileSync(path.join(ROOT, "Assets/_Scripts/Data/Enums/PilotVision.cs"), "utf8");
  const words = [...enumSrc.matchAll(/^\s*([A-Z][a-z]+)\s*=\s*([1-9]\d*),/gm)].map((m) => m[1].toUpperCase());
  assert.deepEqual(CALLSIGNS, words, "CALLSIGNS matches PilotVision.cs");

  // the player's own id goes to Tumult with the secret; params are ignored
  reply = { status: 200, data: { linked: true, pilots: [pilot()] } };
  const got = await run("ugs-ana");
  assert.equal(calls.at(-1).url, TUMULT_API + "/api/cosmicshore/pilots");
  assert.equal(calls.at(-1).opts.params.player, "ugs-ana");
  assert.equal(calls.at(-1).opts.headers.Authorization, "Bearer s3cret");
  assert.equal(got.linked, true);
  assert.deepEqual(got.pilots[0].story, ["On the Ark.", "Her sister."]);

  // cleaning: five at most, known callsigns, one pilot a callsign, plain text, well-formed ids and clades
  const many = clean({ linked: true, pilots: [
    pilot({ id: "made_a", callsign: "VOLT" }),
    pilot({ id: "made_b", callsign: "VOLT" }),
    pilot({ id: "made_c", callsign: "NOPE" }),
    pilot({ id: "bad id", callsign: "IVY" }),
    pilot({ id: "made_d", callsign: "ivy", name: "Ré’s \u{1F600} pilot", clades: ["owl"] }),
    pilot({ id: "made_e", callsign: "doe", name: "Ré’s \u{1F600} pilot" }),
    pilot({ id: "made_f", callsign: "TALON" }),
    pilot({ id: "made_g", callsign: "HORNET" }),
    pilot({ id: "made_h", callsign: "FLUME" }),
    pilot({ id: "made_i", callsign: "NEEDLE" }),
  ] });
  assert.deepEqual(many.pilots.map((p) => p.callsign), ["VOLT", "DOE", "TALON", "HORNET", "FLUME"]);
  assert.equal(many.pilots[1].name, "R's pilot");
  // the painting Tumult shows passes as a plain key; anything else is dropped
  const art = clean({ linked: true, pilots: [pilot({ id: "made_x", callsign: "BANDIT", art: "SIPHON" }), pilot({ id: "made_y", callsign: "IVY", art: "<img>" }), pilot({ id: "made_z", callsign: "DOE" })] });
  assert.deepEqual(art.pilots.map((p) => p.art), ["SIPHON", "", ""]);
  assert.deepEqual(clean({ linked: false }), { linked: false, pilots: [] });
  assert.deepEqual(clean(null), { linked: false, pilots: [] });

  // Tumult down, or the secret missing: not linked, so the game keeps the crew it has
  reply = { status: 503 };
  assert.deepEqual(await run("ugs-ana"), { linked: false, pilots: [], reason: "unreachable", detail: "Tumult answered 503" });
  const before = calls.length;
  const missing = await run("ugs-ana", { getSecret: async () => { throw new Error("none"); } });
  assert.equal(missing.reason, "not_set_up");
  assert.equal(missing.detail, "none", "the Secret Manager's own words reach the game");
  assert.equal((await run("ugs-ana", { getSecret: async () => ({ value: "" }) })).detail, "empty secret");
  assert.equal(calls.length, before, "nothing is sent without the secret");
  console.log("tumult-pilots: all tests passed");
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
