#!/usr/bin/env python3
"""Make one access key for the replay Worker (same as make_key.mjs, for a machine without Node).

    python scripts/make_key.py <id> <role>      role: upload (a developer's Unity), app (the replay app), admin

Prints the key (give it to its owner once; it is not stored anywhere) and the REPLAY_KEYS entry to add.
"""
import base64
import hashlib
import secrets
import sys

if len(sys.argv) != 3 or sys.argv[2] not in ("upload", "app", "admin"):
    sys.exit("usage: python scripts/make_key.py <id, e.g. dev_shombith> <upload|app|admin>")
ident, role = sys.argv[1], sys.argv[2]
key = "csr_%s_%s" % (role, base64.urlsafe_b64encode(secrets.token_bytes(24)).decode().rstrip("="))
digest = hashlib.sha256(key.encode()).hexdigest()
print("Key for %s (give it to them; it is shown only now):\n  %s\n" % (ident, key))
print('Add this entry to the REPLAY_KEYS JSON:\n  "%s": { "id": "%s", "role": "%s" }' % (digest, ident, role))
