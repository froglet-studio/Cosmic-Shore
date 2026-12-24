-- Google sign-in (Shombith, 2026-12-12: "Let google login be there"): the Google account's id (the ID token's `sub`)
-- an atlas account signs in with. Nothing else of the Google account is kept: no email.
ALTER TABLE accounts ADD COLUMN google TEXT;
CREATE UNIQUE INDEX IF NOT EXISTS accounts_google ON accounts (google);
