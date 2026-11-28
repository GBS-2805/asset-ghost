# One folder, two machines

There is **no repository in this folder**. It is a normal folder of files, laid
out like the vault: `10_fonts/`, `20_vector/`, `50_blender/hdri/`, `00_admin/`,
`01_inbox/`, `80_private/`, and so on. Syncthing keeps both copies identical.

No commits, no branches, no `git pull`. You download a file, it lands in the
right folder, both machines have it.

## Where the folder lives

Somewhere plain: `~/Assets/asset-ghost/` is the example used below. **Not**
inside iCloud Drive, OneDrive, or macOS *Desktop & Documents* — those turn files
into placeholders, Syncthing copies the placeholders, and the folder starts
failing in a way that looks like "some files just won't open".

---

## Once, on the desktop

1. Get the layout. On https://github.com/GBS-2805/asset-ghost press
   **Code → Download ZIP**, unzip it, and put the folder where you want it
   (for example `~/Assets/asset-ghost/`). It contains every folder and its
   README, and no repository.
2. Install Syncthing: https://syncthing.net/downloads/ → open http://127.0.0.1:8384
3. **Add Folder**: Folder ID `asset-vault`, Folder Path = that folder,
   Folder Type **Send & Receive**.
4. In that folder's **Options → File Versioning**, choose **Staggered File
   Versioning**, 30 days. This is the undo button: overwritten and deleted files
   are kept in `.stversions/` on this machine. Without it, deleting a folder
   while tidying deletes it from both copies and there is nothing to restore.
5. **Actions → Show ID** and copy the string.

If you already have a clone of this repo on the desktop, you can use it as-is —
just delete the hidden `.git` folder inside it first, so the folder is plain files.

## Once, on the laptop

6. Install Syncthing the same way, open http://127.0.0.1:8384
7. **Add Remote Device** → paste the desktop's ID. Accept the laptop on the desktop.
8. Accept the offered `asset-vault`. Point it at a folder of the same name
   (create it if asked), Folder Type **Receive Only**, and set the same
   **Staggered** versioning on it.
9. Wait for **Up to Date**. That is every folder and file arriving.
10. Set the laptop's folder to **Send & Receive** too, so changes go both ways.

## Daily

Nothing. That is the whole process.

- Download on either machine → put it in the shelf it belongs to → the other
  machine gets it within seconds.
- Add a folder on either machine → it appears on the other.
- Both machines must be on for anything to move. There is no server in between.

**The two-second check:** each UI shows the folder as **Send & Receive** and
**Up to Date**, and neither device row says *paused*. A folder left on **Receive
Only** silently reverts everything you do on that machine — no error, no
`.sync-conflict` file, the edit is simply gone by the next morning.

## If something looks wrong

| Symptom | Cause | Fix |
|---|---|---|
| Laptop folder empty | first sync not finished | wait for *Up to Date*, both machines on |
| New folder missing | created since the last scan | wait a moment, or press *Rescan* |
| File on one machine only | that machine is offline | Syncthing moves files only while both are on |
| `.sync-conflict-…` file | the same file edited on both machines | open both, keep one, delete the other |
| Nothing syncs, both online | folder paths differ and one has wrong ID | check both UIs show the same Folder ID, `asset-vault` |
| Edits on the laptop vanish | that folder is still **Receive Only** | set it to **Send & Receive** |
| Deleted or overwritten by mistake | versioning | folder → **Versions** in the UI, or `.stversions/` on the machine that had it |

## Three things to know

- **Adding a third device**: see **A third device** below. Its own `.stignore`
  with `80_private` in it comes first, so your tokens stay on your own two
  machines.
- **`.stignore` is per-machine.** It is never synced, and an entry only ever
  affects the machine it sits on: writing `50_blender/hdri/` on the desktop does
  not stop the laptop receiving HDRIs — the line has to go on the laptop. Same
  reason a new device starts with no `.stignore` at all.
- **Not a backup.** Both machines hold the same copy, so a deleted file is
  deleted twice. Versioning buys you 30 days; the other two layers are below, in
  **Backups, in three layers**.

## How big this gets

The folder is copied in full to both machines, so every gigabyte counts twice,
and `.stversions/` adds more. Keep the whole thing under roughly **50 GB**, and
treat `50_blender/hdri/` and `50_blender/libraries/` as what will push it over:
an HDRI set is tens of gigabytes on its own.

If one machine runs short of disk, that machine's own `.stignore` can skip the
heaviest shelf — put a dated comment above the line so it is obvious which
machine is short and why:

```
// laptop, 2026-11-28: 12 GB free, HDRIs stay on the desktop
50_blender/hdri/
```

That is a deliberate, one-machine choice, not a rule. The other machine keeps
the files, and a folder ignored on the laptop simply never arrives there.

## A third device

Two machines that sync to each other are a copy, not a backup: one theft, fire
or spilled coffee takes both, and neither is any help when you are away from
home. A third Syncthing device fixes both. An old laptop, a Raspberry Pi or a
mini PC left switched on is enough — it needs no screen, only power, a disk big
enough for the library, and Syncthing running.

1. Install Syncthing on it, then add it as a device on the desktop — paste the ID
   the new machine shows under **Actions → Show ID**, and accept the desktop on
   the new machine. Same pairing as step 7, just the other way round.
2. Accept the offered `asset-vault` into a folder with room, Folder Type
   **Receive Only**.
3. In *that device's* `.stignore` — a new machine starts without one, since the
   file is never synced — put `80_private` first, so the tokens never land
   there. Add `50_blender/hdri/` too if the disk is small.
4. Wait for **Up to Date**, then leave it alone. There is no other maintenance.

Receive Only is what stops you working on a backup by accident. On a day you
actually want to work away from home, flip that folder to **Send & Receive** for
the session and back afterwards — and put the versioning on it as well, since a
copy that overwrites something is the one place you want an undo.

**A phone or tablet is a fourth device with strings attached.** Syncthing's
official Android app was archived in December 2024 — the maintained client is
Syncthing-Fork — and there is no official iOS app at all. Add one only for the
shelves you browse away from a desk (fonts, vector), with `80_private` ignored,
and expect it to sync only while the other devices are awake.

## Backups, in three layers

Two synced machines are not a backup: both copies obey the same mistake, and one
theft takes both. These three layers cover the three different ways you lose
something. None of them is optional.

1. **Versioning — the last 30 days.** On since step 4. Restores what you deleted
   or overwrote: **Versions** in the folder's UI, or `.stversions/` on the
   machine that had it. It is the only layer that needs no remembering, and the
   only one that fills the disk, so it is a safety net and not an archive.
2. **One copy that isn't a machine — the assets.** A Time Machine backup on the
   desktop, or an external drive the folder gets copied to, monthly-ish: drag it
   across, or `rsync -a ~/Assets/asset-ghost/ /Volumes/Drive/asset-ghost/`. This
   is what survives a stolen bag, a dead SSD or a fire. If the drive is not
   encrypted, leave `80_private/` out of the copy. **A third device** covers this
   layer too and needs no remembering, but it sits in the same building, so the
   drive still earns its place.
3. **The admin files, off the machine — the ledger.** The one thing in the folder
   that cannot be rebuilt from anywhere.

Once a month: open https://github.com/GBS-2805/asset-ghost →
`00_admin/LICENSES.md` → pencil icon → paste the current contents → **Commit
changes**. No git, no client, one minute. Do the same for `SOURCES.md` and
`WISHLIST.md` when they have changed.

The copy in the repo is at worst a month out of date, which is still enough to
rebuild the ledger if both machines are lost. A ledger that only exists on the
two machines it describes is one theft away from gone. This is why the admin
files get a layer of their own: the assets in layer 2 can be downloaded again,
and this one cannot.

`80_private/` splits off layer 2 and is covered in `80_private/README.md`.

**Test it once a year.** An untested backup is a belief, and a failure found
while the machines still work is cheaper than the same failure on the day a
laptop dies. The trigger is the **yearly** line in the checklist in `README.md`;
the steps are here.

### The yearly restore drill

1. **Versioning — restore a deletion.** On the desktop, copy any shelf file to a
test name in the same folder (for example `10_fonts/sans/_restore-test.woff2`),
let both machines reach **Up to Date**, then delete it. Open the folder's
**Versions** view, find that file, restore it. If it comes back, layer 1 works.
Delete the test file when you are done.
2. **The drive — open something from it.** Plug in the backup drive on a machine
that is not the vault, open the vault copy on it, and open one real file from a
shelf: a `.woff2`, a `.blend`, an image. If it opens, the copy is real. Check
the date of the newest file there too — a drive whose last file is months old is
not receiving anything.
3. **The ledger — read it off-site.** On a device that is not the vault (a phone
is fine), open
`https://github.com/GBS-2805/asset-ghost/blob/main/00_admin/LICENSES.md` and
compare the last few lines with the copy in the folder. More than a month behind
means the monthly tick is being skipped.
4. **Write it down.** Add a row to the log below. Whatever failed is the layer to
fix before the year turns over again.

| Date | Versioning | Drive | Ledger | Fixed afterwards |
|---|---|---|---|---|
| _not yet run_ | | | | |

## What the GitHub repo is for

Three jobs: the starting layout (the ZIP), the online store page, and the monthly
copy of the admin files above. It is **not a mirror of this folder**, and chasing
it as one is not worth doing.

The layout it ships is a snapshot taken the day you download it. Folders you
invent later — `15_motion/`, a new shelf, a README of your own — exist only on
your machines, and that is fine: re-creating a missing folder and its one-line
README takes a minute, while a half-maintained blueprint looks authoritative and
is not. So never unzip a fresh download over a live folder. If you ever do need
the layout again, take the folders you are missing from the ZIP and nothing else.
