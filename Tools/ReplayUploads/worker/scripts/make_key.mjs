// Make one access key for the replay Worker.
//   node scripts/make_key.mjs <id> <role>      role: upload (a developer's Unity), app (the replay app), admin
// Prints the key (give it to its owner once; it is not stored anywhere) and the REPLAY_KEYS entry to add.
import { randomBytes, createHash } from "node:crypto";

const [id, role] = process.argv.slice(2);
if (!id || !["upload", "app", "admin"].includes(role)) {
  console.error("usage: node scripts/make_key.mjs <id, e.g. dev_shombith> <upload|app|admin>");
  process.exit(1);
}
const key = `csr_${role}_${randomBytes(24).toString("base64url")}`;
const hash = createHash("sha256").update(key).digest("hex");
console.log(`Key for ${id} (give it to them; it is shown only now):\n  ${key}\n`);
console.log(`Add this entry to the REPLAY_KEYS JSON:\n  "${hash}": { "id": "${id}", "role": "${role}" }`);
