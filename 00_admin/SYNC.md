# Both machines, same folder

The vault folder on each machine is the same thing: the repo's layout — `10_fonts/`,
`20_vector/`, `50_blender/hdri/`, `00_admin/`, all of it — with your files in it.
Syncthing keeps the two copies identical. Git is how the desktop publishes.

**One rule:** the desktop holds `.git`. Everything else is a normal file that
syncs both ways.

```
desktop   ~/Assets/asset-ghost/   ← the clone, has .git, commits + pushes
laptop    ~/Assets/asset-ghost/   ← same folder, no .git, never commits
                     ▲
                     └── Syncthing: everything except .git
```

---

## On the desktop

1. Keep your existing clone where it is. That folder is the vault.
2. Install Syncthing: https://syncthing.net/downloads/ → http://127.0.0.1:8384
3. **Add Folder**: Folder ID `asset-vault`, Folder Path = the clone, Folder Type
   **Send & Receive**.
4. **Actions → Show ID**, copy it.

`.stignore` is already in the folder and carries the one exclusion. Do not delete it.

## On the laptop

5. Install Syncthing, open http://127.0.0.1:8384
6. **Add Remote Device** → paste the desktop's ID. Accept the laptop on the desktop.
7. Accept the offered `asset-vault` folder. Point it at a folder of the same name
   (create it if Syncthing asks) and set Folder Type **Receive Only**.
8. Wait for **Up to Date**. That is the whole library arriving, layout and all.
9. Set the laptop's folder to **Send & Receive** too. Now edits flow both ways.

The laptop has no `.git`, so `git status` there does nothing — expected. Its files
are real files; open them, edit them, add to them.

## Daily

- **Files: nothing.** Download, drop into the right shelf, both machines have it.
- **Committing: desktop only.**
  ```
  git add -A          ← no
  git add 00_admin/LICENSES.md 10_fonts/sans/Inter-Regular.otf   ← yes
  git commit -m "Add Inter" && git push
  ```
  Name the paths. `git add -A` would pull fonts and HDRIs into the repository.
- **Layout changes** (a new shelf, a renamed one): make them in the repo, pull on
  the desktop, and Syncthing carries the new folders to the laptop.

## If something looks wrong

| Symptom | Cause | Fix |
|---|---|---|
| Laptop folder empty | first sync not finished | wait for *Up to Date*, both machines on |
| New folder missing on laptop | created after sync started, still scanning | wait, or hit *Rescan* |
| File on one machine only | that machine is offline | Syncthing moves files only while both are on |
| `.sync-conflict-…` file appears | same file edited on both machines | open both, keep one, delete the other |
| Laptop has a `.git` | it was cloned there too | delete it; the desktop owns history |

## Not a backup

Both machines hold the same copy, so a deletion is a deletion twice. Keep Time
Machine or an external drive on the desktop.
