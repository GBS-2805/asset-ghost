# Two machines, one vault

Git carries the documentation and the folder structure. It does **not** carry the
asset files — `10_fonts/`, `50_blender/hdri/`, textures and the rest are too big
for a repository, and the old plan (`.exr`/`.hdr` "disk-only") left them on
whichever machine downloaded them.

Syncthing carries the files. It is free, runs on macOS and Windows, and needs no
account: the two machines find each other directly.

- Download: https://syncthing.net/downloads/
- Docs for the ignore file: https://docs.syncthing.net/users/ignoring.html

| Carrier | Holds | Reaches the other machine by |
|---|---|---|
| **git** | `*.md`, `.gitkeep`, `00_admin/`, `tools/`, `index.html` | `git pull` |
| **Syncthing** | every asset file you downloaded | peer-to-peer, automatically |
| **neither** | nothing, on purpose | — |

The rule that makes this safe: **the two sets never overlap.** Syncthing is told
to leave every git-tracked path alone, so a doc can never be overwritten by a
stale copy from the other machine, and an asset can never sneak into a commit.
`.stignore` at the vault root does that work, and `sync-check.mjs` proves it.

---

## Once per machine

Do this on the desktop **and** the laptop, in this order.

1. **Clone the vault first.** Syncthing needs `.stignore` in place *before* the
   first sync, or the first version of everything goes across.
   ```
   git clone https://github.com/GBS-2805/asset-ghost.git
   ```
   Put it wherever you keep work. The path may differ on the two machines —
   only the folder ID has to match.

2. **Install Syncthing** and open its web UI (usually http://127.0.0.1:8384/).

3. **Copy the Device ID** from *Actions → Show ID* on each machine, and add the
   other one under *Actions → Settings → Devices → +*. Both machines get each
   other; Syncthing is peer-to-peer, so there is no server in the middle.

4. **Add the vault as a folder**, on the first machine only — *Add Folder*:

   | Field | Value |
   |---|---|
   | Folder ID | `asset-vault` |
   | Folder Path | the clone from step 1 |
   | Folder Type | Send & Receive |
   | File Versioning | Simple File Versioning, keep **5** |

   Share it with the other device from the same dialog's *Sharing* tab. The
   other machine will offer to accept it — accept, and point it at **its own**
   clone. The folder ID must be exactly `asset-vault` on both.

5. **Check it.** On each machine:
   ```
   node 00_admin/sync-check.mjs --check
   ```
   `ok: Syncthing ignores every kind git tracks` is the line you want. A
   `FAIL` means a tracked file would be carried by Syncthing too.

6. **Prove it moves.** Drop a test file in `01_inbox/` on the desktop. It should
   appear on the laptop within seconds, and `git status` should stay clean on
   both.

---

## Daily habits

- **Files: do nothing.** Put a download in `01_inbox/`, file it into a shelf, it
  is on both machines. No commit.
- **Docs: commit as before.** A line in `00_admin/LICENSES.md` travels by
  `git pull`, not by Syncthing — that is why `*.md` is in `.stignore`.
- **Never `git add -A`.** It bypasses the whole split and can put a 40 MB font
  into the repository history, where it cannot be removed without a rewrite.
  Add doc paths by name.
- **Pull before you log.** Both machines push to `main` and nothing protects it,
  so `LICENSES.md` is the one file both machines write. Pull first, then add
  your line.

## When a file changes on both machines at once

Syncthing keeps both copies and names one
`something.sync-conflict-20261128-101500-ABCDEF.txt`. It is excluded from git,
so it can never be committed. Open both, keep the right one, delete the other.

## If a folder looks empty on the laptop

Check, in order: Syncthing shows the folder as *Up to Date*; the path in the
folder settings points at that machine's own clone; `80_private/` has not been
sent to a third device. Then run `node 00_admin/sync-check.mjs` and look at the
`syncthing:` line — 0 asset files means the shelf is genuinely empty, not failing.

## What deliberately does not travel

- `.git`, `00_admin/`, `tools/`, `index.html` — git's job.
- `.DS_Store`, `Thumbs.db`, `desktop.ini`, `*.sync-conflict-*` — junk.
- `.exr` / `.hdr` still do not enter git. They *do* sync now; that is the point
  of this setup.
