# One folder, two machines

There is **no repository in this folder**. It is a normal folder of files, laid
out like the vault: `10_fonts/`, `20_vector/`, `50_blender/hdri/`, `00_admin/`,
`01_inbox/`, `80_private/`, and so on. Syncthing keeps both copies identical.

No commits, no branches, no `git pull`. You download a file, it lands in the
right folder, both machines have it.

---

## Once, on the desktop

1. Get the layout. On https://github.com/GBS-2805/asset-ghost press
   **Code → Download ZIP**, unzip it, and put the folder where you want it
   (for example `~/Assets/asset-ghost/`). It contains every folder and its
   README, and no repository.
2. Install Syncthing: https://syncthing.net/downloads/ → open http://127.0.0.1:8384
3. **Add Folder**: Folder ID `asset-vault`, Folder Path = that folder,
   Folder Type **Send & Receive**.
4. **Actions → Show ID** and copy the string.

If you already have a clone of this repo on the desktop, you can use it as-is —
just delete the hidden `.git` folder inside it first, so the folder is plain files.

## Once, on the laptop

5. Install Syncthing the same way, open http://127.0.0.1:8384
6. **Add Remote Device** → paste the desktop's ID. Accept the laptop on the desktop.
7. Accept the offered `asset-vault`. Point it at a folder of the same name
   (create it if asked), Folder Type **Receive Only**.
8. Wait for **Up to Date**. That is every folder and file arriving.
9. Set the laptop's folder to **Send & Receive** too, so changes go both ways.

## Daily

Nothing. That is the whole process.

- Download on either machine → put it in the shelf it belongs to → the other
  machine gets it within seconds.
- Add a folder on either machine → it appears on the other.
- Both machines must be on for anything to move. There is no server in between.

## If something looks wrong

| Symptom | Cause | Fix |
|---|---|---|
| Laptop folder empty | first sync not finished | wait for *Up to Date*, both machines on |
| New folder missing | created since the last scan | wait a moment, or press *Rescan* |
| File on one machine only | that machine is offline | Syncthing moves files only while both are on |
| `.sync-conflict-…` file | the same file edited on both machines | open both, keep one, delete the other |
| Nothing syncs, both online | folder paths differ and one has wrong ID | check both UIs show the same Folder ID, `asset-vault` |

## Two things to know

- **Adding a third device** (a phone, a work laptop): before you do, add
  `80_private` to `.stignore` in the folder root, so your tokens stay on your own
  two machines only. That file ships inside the ZIP, so it is already on the
  desktop; it is never synced itself, so a new device starts without it.
- **Not a backup.** Both machines hold the same copy, so a deleted file is
  deleted twice. Keep Time Machine or an external drive on the desktop.

## What the GitHub repo is for

It is the blueprint for this layout and the home of the online store page. It is
not connected to the folder and never needs to be. If you ever want the layout on
GitHub to match the folder, download the ZIP again and copy across whatever
folders or READMEs are missing — a manual job you may never need.
