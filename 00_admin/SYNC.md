# How the files get to both machines

One method. Two tools doing one job each:

- **Syncthing** copies the files (`10_fonts/`, `50_blender/hdri/`, textures, everything).
- **git** copies the docs (`*.md`, `00_admin/`, the store page).

Cells below are what you type. Menus are what you click.

---

## 1. On the desktop — the machine that already has the files

1. Install it: https://syncthing.net/downloads/ then open http://127.0.0.1:8384
2. **Add Folder**:

   | Field | Value |
   |---|---|
   | Folder ID | `asset-vault` |
   | Folder Path | your vault clone |
   | Folder Type | **Send Only** |

3. **Actions → Show ID** and copy the long string. The laptop needs it in step 5.

Send Only means this machine pushes and never pulls. Until step 9 that is
deliberate: the desktop is the only truth while the laptop catches up.

## 2. On the laptop — the empty one

4. Install Syncthing the same way, open http://127.0.0.1:8384
5. **Add Remote Device**: paste the desktop's ID from step 3.
   The desktop will ask to accept the laptop — accept it there.
6. Clone the docs, anywhere you like (the path does not have to match):
   ```
   git clone https://github.com/GBS-2805/asset-ghost.git
   ```
7. The desktop now offers the folder `asset-vault`. Accept it, point it at the
   clone from step 6, Folder Type **Receive Only**.
8. Leave it alone until the folder shows **Up to Date**. That is the first full
   copy. Do not edit files on either machine while it runs.

## 3. Once the laptop says Up to Date

9. Set **both** folders to **Send & Receive** in their UIs. From now on changes
   flow both ways. (A Send Only folder never pulls, which is why this step matters.)
10. Prove the split still holds, on each machine:
    ```
    node 00_admin/sync-check.mjs --check
    ```
    Want `ok: Syncthing ignores every kind git tracks`.
11. Prove files move: put any file in `01_inbox/` on the laptop. It should appear
    on the desktop within seconds.

## From then on

- **Files: nothing.** Download, drop it in a shelf, it is on both machines.
  No commit, no action.
- **Docs: commit from the desktop, pull on the laptop.**
  ```
  git pull
  ```
- **Never `git add -A`.** It would put fonts and HDRIs into the repository
  history, where they cannot be removed without a rewrite.

## If something looks wrong

| Symptom | Cause | Fix |
|---|---|---|
| Laptop folder empty | accepted the share but never finished | wait for *Up to Date*; check both machines are on |
| Desktop shows *Out of Sync* | desktop is still Send Only | step 9 |
| Laptop shows *Out of Sync* | laptop is still Receive Only | step 9 |
| File on one machine only | that machine is offline | Syncthing only moves files while both are on |
| `sync-check` prints FAIL | a doc got tracked that Syncthing also syncs | read the FAIL line, fix `.stignore` or untrack the file |

## Why `.stignore` exists at all

Syncthing is told to skip every path git tracks. Without that, both tools write
the same files and a stale copy can overwrite a fresh one. `.stignore` and
`sync-check.mjs` are that boundary; you do not have to think about them daily.

## What this method does not do

It is not a backup. Both machines hold the same copy, so a deleted file is
deleted twice. Keep Time Machine or an external drive running on the desktop.
