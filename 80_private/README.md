# 80_private — tokens, keys, license files

**This folder is never published, and nothing carries it anywhere automatic.** It
syncs between your two machines, and a third device is told to skip it with
`.stignore`. The only copies that leave are the deliberate ones in rule 2.

## What lives here
- `plasticity-license-token.txt` — the token from the academic license email
- Plasticity installer copies (so reinstalls don't depend on an email that dies)
- Blender add-on tokens, any paid font/asset license keys, activation files

## Rules
1. **Secrets never get published** — keep them in this folder, never paste one into a chat, an issue or a README.
2. **Two copies outside the machines** — a password manager secure note (Bitwarden/1Password) and an encrypted USB drive or encrypted disk image. Both, not one: the password manager survives the house, the USB survives the vendor locking your account. Never a plain USB stick, a screenshot or a note in the vault.
3. **File naming**: `app-role_token.txt` (e.g. `plasticity-academic_token.txt`).
4. If a school email is about to die: move the token here + request the contact email change with the vendor support.

The vault-wide backup plan — versioning, the drive, the monthly admin paste — is
in `00_admin/SYNC.md`, **Backups, in three layers**. This folder is the exception
to layer 2: a Time Machine disk or an external drive that is not encrypted should
not be holding these, which is why its copies go through rule 2 instead.

## Disaster-recovery order
1. Token file here → 2. password manager copy → 3. encrypted USB → 4. vendor support reissue (worst case, last resort).
