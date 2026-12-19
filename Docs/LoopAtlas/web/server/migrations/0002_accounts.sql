-- Froglet accounts, kept by the atlas Worker itself (src/accounts.js; Shombith, 2026-12-12: "first create it here and
-- then we will move it"). An account signs in with a username and password, or with its Cosmic Shore account.
CREATE TABLE IF NOT EXISTS accounts (
  id         TEXT PRIMARY KEY,              -- a_<random>, the id roles, notes and chat name a person by
  username   TEXT UNIQUE,                   -- lowercase; empty for an account that only signs in with Cosmic Shore
  name       TEXT NOT NULL,                 -- shown to others
  pass       TEXT,                          -- pbkdf2-sha256$<iterations>$<salt>$<hash>; never the password itself
  cs         TEXT UNIQUE,                   -- the Cosmic Shore (Unity) player id, when it signs in that way
  role       TEXT,                          -- view | propose | plan | initiate (Guest, Tadpole, Froglet, Frog); null: Guest
  role_by    TEXT,
  role_at    INTEGER,
  created_at INTEGER NOT NULL,
  seen_at    INTEGER
);
CREATE TABLE IF NOT EXISTS sessions (
  token_hash TEXT PRIMARY KEY,              -- SHA-256 of the cookie's token: a stolen table signs nobody in
  account    TEXT NOT NULL,
  expires_at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS sessions_account ON sessions (account);
CREATE TABLE IF NOT EXISTS signin_fails (
  key        TEXT PRIMARY KEY,              -- u:<username>, a wrong password's count and when it may try again
  n          INTEGER NOT NULL,
  until      INTEGER NOT NULL
);
