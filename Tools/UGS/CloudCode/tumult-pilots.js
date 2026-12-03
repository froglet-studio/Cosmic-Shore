// tumult-pilots.js - UGS Cloud Code script: the pilots this player made in Tumult, for their Cosmic Shore crew
// (Shombith, 2026-12-02: "sign in with my cosmic shore account and voila whenever I create pilots here in tumult they
// will automatically show up in cosmic shore next run"; Docs/Pilots/TUMULT_PILOTS.md).
//
// Tumult (froglet-studio/TumultTTG, a Cloudflare Worker) owns the pilots. A player who signs in to Tumult with this
// game's username and password is linked by their UGS player id. This script asks Tumult's Worker for that player's
// pilots with a shared secret (Secret Manager: TUMULT_SYNC_SECRET; the same value is the Worker's CS_SYNC_SECRET), cleans
// the answer, and returns it. The game (TumultPilotsService.cs) then makes its "tumult" crew slice match: a pilot made
// in Tumult is added, a changed one updated, one deleted or replaced there is removed.
//
// The player id comes from the context, never from params, so a player can only read their own pilots.
// Params: none.  Returns: { linked: bool, pilots: [ { id, name, title, clades, domain, callsign, bio, story } ] }.
// Tests: node Tools/UGS/CloudCode/tumult-pilots.test.cjs   Deploy: Tools/UGS/README.md, "Deploying the scripts".
const axios = require("axios-1.6");

// Tumult's Worker (its server/address.json). Changed here, in a pull request, if the Worker moves.
const TUMULT_API = "https://tumult-api.bitter-dew-611f.workers.dev";
const SECRET_KEY = "TUMULT_SYNC_SECRET";

const RULES = {
  maxPilots: 5,       // Tumult's cap (T.MADE_CAP): the crew takes at most five pilots from Tumult
  nameMax: 24,
  titleMax: 40,
  bioMax: 280,
  storyMax: 280,
  timeoutMs: 5000,
};
// Cosmic Shore's eighteen callsigns (PilotVision). The test checks this list against PilotVision.cs.
const CALLSIGNS = ["ENSIGN", "MANGER", "ANVIL", "VOLT", "ZODIAC", "SUNDIAL", "OPAL", "RAMPART", "CITADEL", "HORNET", "IVY",
  "TALON", "DOE", "WINGMAN", "BANDIT", "NEEDLE", "GALLEON", "FLUME"];
const DOMAINS = ["jade", "ruby", "gold"];

// Printable ASCII on one line, at most n characters: the UI font has no other glyphs.
function text(v, n) {
  return typeof v === "string" ? v.replace(/[‘’]/g, "'").replace(/\s/g, " ").replace(/[^\x20-\x7e]/g, "").replace(/\s+/g, " ").trim().slice(0, n) : "";
}

// Tumult's answer as the game may trust it: at most five pilots, known callsigns, one pilot a callsign, plain text.
function clean(answer) {
  if (!answer || answer.linked !== true) return { linked: false, pilots: [] };
  const used = new Set();
  const pilots = [];
  for (const p of Array.isArray(answer.pilots) ? answer.pilots : []) {
    if (pilots.length >= RULES.maxPilots) break;
    if (!p || typeof p.id !== "string" || !/^made_[a-z0-9]{1,12}$/.test(p.id)) continue;
    const callsign = typeof p.callsign === "string" ? p.callsign.toUpperCase() : "";
    if (!CALLSIGNS.includes(callsign) || used.has(callsign)) continue;
    const name = text(p.name, RULES.nameMax);
    const clades = Array.isArray(p.clades) ? p.clades.filter((c) => typeof c === "string" && /^[a-z_]{1,24}$/.test(c)).slice(0, 2) : [];
    if (!name || clades.length !== 2) continue;
    used.add(callsign);
    pilots.push({
      id: p.id,
      name,
      title: text(p.title, RULES.titleMax),
      clades,
      domain: DOMAINS.includes(p.domain) ? p.domain : "",
      callsign,
      // the painting Tumult shows for this pilot (a key in Tumult's PILOT_ART, e.g. "SIPHON"); empty when none
      art: typeof p.art === "string" && /^[A-Za-z0-9_]{1,16}$/.test(p.art) ? p.art : "",
      bio: text(p.bio, RULES.bioMax),
      story: (Array.isArray(p.story) ? p.story : []).map((s) => text(s, RULES.storyMax)).filter(Boolean).slice(0, 3),
    });
  }
  return { linked: true, pilots };
}

module.exports = async ({ context, logger, secretManager }) => {
  let secret;
  try {
    secret = (await secretManager.getSecret(SECRET_KEY)).value;
  } catch (e) {
    // the Secret Manager's own words (never the value), so a person can tell a missing secret from a refused read
    const detail = String((e && (e.message || e.status)) || "no secret").slice(0, 200);
    logger.warning(`tumult-pilots: could not read ${SECRET_KEY} from the Secret Manager (${detail}); the link is not set up.`);
    return { linked: false, pilots: [], reason: "not_set_up", detail };
  }
  if (!secret) {
    logger.warning(`tumult-pilots: ${SECRET_KEY} is empty; the link is not set up.`);
    return { linked: false, pilots: [], reason: "not_set_up", detail: "empty secret" };
  }
  try {
    const res = await axios.get(`${TUMULT_API}/api/cosmicshore/pilots`, {
      params: { player: context.playerId },
      headers: { Authorization: "Bearer " + secret },
      timeout: RULES.timeoutMs,
    });
    return clean(res.data);
  } catch (e) {
    const status = e && e.response ? e.response.status : 0;
    logger.warning(`tumult-pilots: Tumult answered ${status || "nothing"}.`);
    // the game keeps the crew it has when this fails, so a Tumult outage never removes a pilot
    return { linked: false, pilots: [], reason: "unreachable", detail: status ? "Tumult answered " + status : "no answer" };
  }
};

module.exports._test = { clean, text, CALLSIGNS, RULES, TUMULT_API, SECRET_KEY };
