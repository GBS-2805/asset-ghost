#!/usr/bin/env python3
"""fetch - pull the vault's downloads straight into their shelves, and log them.

    python 00_admin/fetch.py                 (run from the vault folder)
    python 00_admin/fetch.py --dry-run       say what would happen, touch nothing
    python 00_admin/fetch.py --only Lucide   fetch a subset, by name, comma list
    python 00_admin/fetch.py --queue         on the laptop: queue ledger lines
    python 00_admin/fetch.py --serial        one at a time, with a progress bar
    python 00_admin/fetch.py fonts           one shelf: fonts, vector, ui, raster, blender, cad, poster
    python 00_admin/fetch.py --list          what each shelf holds, fetchable and by hand

Needs nothing but Python 3. One row per asset in ITEMS: name, url, shelf,
licence, version. To add an asset later, add a row; to drop one, delete the
row. A row may also name the folder to unpack into ("into"), for an archive
with no single top folder of its own; without it the archive's own top folder
is kept, so a shelf never fills with loose files a later addition could hide
among. Anything whose download needs a browser instead of a URL goes in MANUAL
and is printed, never fetched.

Downloads run three at a time and each gets one retry. Re-running is cheap:
the folder an item unpacks to is checked against the shelf before anything is
downloaded, and if it is already there the item is skipped (delete the folder
to fetch it again).

The ledger is written too. After a set lands, its line - the schema at the top
of LICENSES.md, with the file count read off the unpack - is appended to
00_admin/LICENSES.md, unless that file already carries the set's source URL.
On the laptop pass --queue, and the lines land in LAPTOP-QUEUE.md instead,
keeping one writer on the ledger.
"""

import argparse
import concurrent.futures
import datetime
import sys
import threading
import time
import urllib.request
import zipfile
from pathlib import Path

ITEMS = [
    # ---- 10_fonts ----
    {
        "name": "Inter 4.1",
        "url": "https://github.com/rsms/inter/releases/download/v4.1/Inter-4.1.zip",
        "shelf": "10_fonts/sans",
        "license": "SIL OFL 1.1",
        "version": "4.1",
        # this release unpacks flat - web/, extras/ and five files at its root -
        # so it gets a folder of its own, or a new font dropped in sans/ could
        # hide among its files
        "into": "Inter-4.1",
    },
    {
        "name": "JetBrains Mono 2.304",
        "url": "https://github.com/JetBrains/JetBrainsMono/releases/download/v2.304/JetBrainsMono-2.304.zip",
        "shelf": "10_fonts/mono",
        "license": "SIL OFL 1.1",
        "version": "2.304",
        # this release unpacks to a folder plainly called fonts/, renamed to the
        # set name the ledger already carries
        "into": "JetBrainsMono-2.304",
    },
    {
        "name": "Overused Grotesk",
        "url": "https://github.com/RandomMaerks/Overused-Grotesk/archive/refs/heads/main.zip",
        "shelf": "10_fonts/display",
        "license": "SIL OFL 1.1",
        "version": "n/a, branch main",
    },
    # ---- 20_vector ----
    {
        "name": "Lucide icons 1.75.0",
        "url": "https://github.com/lucide-icons/lucide/releases/download/1.75.0/lucide-icons-1.75.0.zip",
        "shelf": "20_vector/icons",
        "license": "ISC",
        "version": "1.75.0",
    },
    {
        "name": "Fluent Emoji",
        "url": "https://github.com/microsoft/fluentui-emoji/archive/refs/heads/main.zip",
        "shelf": "20_vector/illustrations",
        "license": "MIT",
        "version": "n/a, branch main",
    },
    {
        "name": "SuperTinyIcons",
        "url": "https://github.com/edent/SuperTinyIcons/archive/refs/heads/master.zip",
        "shelf": "20_vector/logos",
        "license": "MIT",
        "version": "n/a, branch master",
    },
    {
        "name": "Simple Icons",
        "url": "https://github.com/simple-icons/simple-icons/archive/refs/heads/develop.zip",
        "shelf": "20_vector/logos",
        "license": "CC0 1.0 copyright with brand trademarks excluded, see DISCLAIMER.md",
        "version": "n/a, branch develop",
    },
    # ---- 30_ui ----
    {
        "name": "Carbon Design Kit",
        "url": "https://github.com/carbon-design-system/carbon-design-kit/archive/refs/heads/master.zip",
        "shelf": "30_ui/exports",
        "license": "Apache-2.0",
        "version": "n/a, branch master",
    },
    # ---- 40_raster ----
    {
        "name": "PSD sticker mockup",
        "url": "https://github.com/dennisreimers/sticker-mockup-freebie/archive/refs/heads/master.zip",
        "shelf": "40_raster/mockups",
        "license": "GraphicBurger royalty-free freebie, no redistribution; the repo's MIT covers only the repo",
        "version": "n/a, branch master",
    },
    # ---- 50_blender ----
    {
        "name": "Kenney assets",
        "url": "https://github.com/shorepine/kenney/archive/refs/heads/main.zip",
        "shelf": "50_blender/libraries/models",
        "license": "CC0 1.0, stated in its README",
        "version": "n/a, branch main",
    },
    # ---- 60_cad ----
    {
        "name": "Gridfinity extended",
        "url": "https://github.com/ostat/gridfinity_extended_openscad/archive/refs/heads/main.zip",
        "shelf": "60_cad/step-library",
        "license": "GPL-3.0",
        "version": "n/a, branch main",
    },
    {
        "name": "Robot duck (printable walker, non-commercial)",
        "url": "https://github.com/LuwuDynamics/xgoduck_hardware/archive/refs/heads/master.zip",
        "shelf": "60_cad/step-library",
        "license": "CC BY-NC-SA 4.0, non-commercial only, credit Luwu Dynamics",
        "version": "n/a, branch master",
    },
]

# Marked NO LICENCE in GRAB-LIST, so rule 2 bars them: NatGrayYes/TVA-Tempad
# (also a licensed-IP prop), nidorx/matcaps (its README names no licence), and
# Rakurri/rakurri-brush-set-for-blender. Everything else on GRAB-LIST is a
# browse-first tree (KiCad, FreeCAD, NASA, Tabler, the ambientCG dump) or a
# picker page, so it has no stable one-click URL to carry here.

# picker pages, not files - no stable URL to fetch
MANUAL = [
    {"name": "Fraunces (Google Fonts)", "shelf": "10_fonts/serif",
     "url": "https://fonts.google.com/specimen/Fraunces",
     "license": "SIL OFL 1.1"},
    {"name": "ambientCG material, 2K", "shelf": "40_raster/textures",
     "url": "https://ambientcg.com/",
     "license": "CC0 1.0"},
    {"name": "Poly Haven HDRI, 1K-2K studio", "shelf": "50_blender/hdri",
     "url": "https://polyhaven.com/hdris",
     "license": "CC0 1.0"},
    {"name": "PAROL6 robot arm, STL folder", "shelf": "60_cad/step-library",
     "url": "https://github.com/Source-Robotics/PAROL6-Desktop-robot-arm/tree/main/STL"},
    # mockup shelves, picked by user Dec 1 2026 - grab the PSDs by hand in the browser
    {"name": "Mockups-Design sticker & tape mockups", "shelf": "40_raster/mockups",
     "url": "https://mockups-design.com/stickers/",
     "license": "free personal + commercial (site licence page)"},
    {"name": "Good Mockups hang-tag shelf", "shelf": "40_raster/mockups",
     "url": "https://goodmockups.com/category/tag-mockup/",
     "license": "free personal + commercial (stated per mockup)"},
    {"name": "The Free Mockup tag shelf", "shelf": "40_raster/mockups",
     "url": "https://www.free-mockup.com/mockups/category/tag-mockups/",
     "license": "site licence: mostly personal + commercial, confirm per mockup with the author (their own creations are free commercial)"},
    # effects, textures and streetwear shops, picked by user Dec 1 2026 (9 screenshots)
    {"name": "Pixel Buddha distortion paper print effect", "shelf": "40_raster/effects",
     "url": "https://pixelbuddha.net/text-effect/distortion-paper-print-effect",
     "license": "licence on each product page, not seen yet"},
    {"name": "Design Syndrome (textures, doodles, graphics, gradients)", "shelf": "40_raster/textures",
     "url": "https://designsyndrome.gumroad.com/",
     "license": "Gumroad page states no licence; confirm with creator before commercial use. Freebies also on designsyndrome.com/collections/freebies"},
    {"name": "zuli (halftone, dither, analog, CRT, paper, ink-bleed, mockup kits)", "shelf": "40_raster/textures",
     "url": "https://zuli.gumroad.com/",
     "license": "Gumroad page states no licence; confirm with creator before commercial use. $0 sample packs verified (halftone sample = 10 textures)"},
    {"name": "Alexandre Lallemand (free 4K mockups + heatmap/wood/plaster textures)", "shelf": "40_raster/mockups",
     "url": "https://alexandrelallemand.gumroad.com/",
     "license": "Gumroad page states no licence; confirm with creator before commercial use"},
    {"name": "Ziehefzie Studio (mockup bundles, street posters, laptop stickers)", "shelf": "40_raster/mockups",
     "url": "https://ziehefzie.gumroad.com/",
     "license": "Gumroad page states no licence; confirm with creator before commercial use"},
    {"name": "3uddes (streetwear mockups: tank, mesh shorts, oversized tee, hoodie)", "shelf": "40_raster/mockups",
     "url": "https://3uddes.gumroad.com/",
     "license": "Gumroad page states no licence; confirm with creator before commercial use"},
]

CHUNK = 1 << 20  # 1 MiB
USER_AGENT = "asset-vault-fetch/2"
WORKERS = 3

PRINT_LOCK = threading.Lock()


def say(text):
    with PRINT_LOCK:
        print(text)
        sys.stdout.flush()


def human(n):
    return "%.1f MB" % (n / 1048576.0)


def top_folder(url):
    """Name of the folder the zip unpacks to, read from its first 4 KB."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request) as response:
            head = response.read(4096)
    except Exception:
        return None  # unreachable right now: let the download report the error
    if head[:4] != b"PK\x03\x04":
        return None  # not a readable zip: no prediction, so no skipping
    name_len = int.from_bytes(head[26:28], "little")
    first = head[30:30 + name_len].decode("utf-8", "replace")
    return first.split("/")[0] if "/" in first else None


def download(url, dest, quiet, retries=1):
    last = None
    for attempt in range(retries + 1):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            got = 0
            with urllib.request.urlopen(request) as response:
                total = int(response.headers.get("Content-Length") or 0)
                with open(dest, "wb") as out:
                    while True:
                        chunk = response.read(CHUNK)
                        if not chunk:
                            break
                        out.write(chunk)
                        got += len(chunk)
                        if not quiet:
                            if total:
                                line = "%5.1f%%  %s of %s" % (100.0 * got / total, human(got), human(total))
                            else:
                                line = human(got)
                            sys.stdout.write("\r  " + line)
                            sys.stdout.flush()
            if not quiet:
                sys.stdout.write("\r  downloaded %s\n" % human(got))
            return got
        except Exception as err:
            last = err
            if attempt < retries:
                time.sleep(5)
    raise last


def extract(zip_path, shelf, into=None):
    """Unpack into the shelf, or into one folder of it, keeping the archive's own top folder.

    Returns (files unpacked, name of the folder that holds them). Directories,
    __MACOSX droppings and anything trying to escape the shelf are not files.
    """
    with zipfile.ZipFile(zip_path) as archive:
        base = shelf / into if into else shelf
        base.mkdir(parents=True, exist_ok=True)
        shelf_root = shelf.resolve()
        files = 0
        top = None
        for member in archive.infolist():
            if member.is_dir() or "__MACOSX" in member.filename:
                continue
            if not str((base / member.filename).resolve()).startswith(str(shelf_root)):
                continue  # refuses anything trying to escape the shelf
            archive.extract(member, base)
            files += 1
            if top is None:
                top = member.filename.split("/")[0] if "/" in member.filename else None
    return files, (into or top)


def ledger_line(item, folder, files):
    """One line, the schema at the top of LICENSES.md, dated today."""
    return "- %s/ (%d files) — %s/ — %s — %s — %s — %s" % (
        folder, files, item["shelf"], item["url"],
        item["license"], item["version"], datetime.date.today().isoformat())


def append_ledger(root, logged, queue):
    """Append ledger lines whose source URL the target file does not carry yet."""
    target = root / "00_admin" / ("LAPTOP-QUEUE.md" if queue else "LICENSES.md")
    text = target.read_text(encoding="utf-8")
    fresh = [line for (item, line) in logged if item["url"] not in text]
    if not fresh:
        return 0
    if queue:
        marker = "<!-- Add lines under this line. The desktop copies them into LICENSES.md and deletes them here. -->"
        empty = "- _nothing waiting_"
        block = "\n".join(fresh)
        if empty in text:
            text = text.replace(empty, block, 1)
        elif marker in text:
            text = text.replace(marker, marker + "\n\n" + block, 1)
        else:
            text = text.rstrip("\n") + "\n" + block + "\n"
    else:
        text = text.rstrip("\n") + "\n" + "\n".join(fresh) + "\n"
    target.write_text(text, encoding="utf-8")
    return len(fresh)


def install(item, root, inbox, serial=True, dry=False):
    shelf = root / item["shelf"]
    into = item.get("into")
    label = item["shelf"] + ("/" + into if into else "")
    if into:
        if (shelf / into).is_dir():
            say("- %s: already at %s" % (item["name"], (shelf / into).relative_to(root)))
            return {"status": "skipped", "item": item}
        folder = into
    else:
        top = top_folder(item["url"])
        if top and (shelf / top).is_dir():
            say("- %s: already at %s" % (item["name"], (shelf / top).relative_to(root)))
            return {"status": "skipped", "item": item}
        folder = top

    if dry:
        tail = " -> " + folder if folder else ", top folder read at download time"
        say("- %s%s   [licence: %s]" % (item["name"], tail, item["license"]))
        return {"status": "dry", "item": item}

    say("- %s -> %s" % (item["name"], label))
    shelf.mkdir(parents=True, exist_ok=True)
    temp = inbox / (".fetch-" + item["shelf"].replace("/", "-") + ".zip")
    try:
        download(item["url"], temp, quiet=not serial)
        files, folder = extract(temp, shelf, into)
        dest = shelf / into if into else (shelf / folder if folder else shelf)
        say("  unpacked %d files into %s" % (files, dest.relative_to(root)))
        return {"status": "kept", "item": item, "folder": folder, "files": files}
    except Exception as err:
        say("  FAILED: %s" % err)
        return {"status": "failed", "item": item}
    finally:
        if temp.exists():
            temp.unlink()


def main():
    parser = argparse.ArgumentParser(
        description="Fetch the vault's downloads into their shelves, and log them.")
    parser.add_argument("--dry-run", action="store_true",
                        help="say what would happen, download nothing")
    parser.add_argument("--only", default="",
                        help="comma-separated names; fetch only those items")
    parser.add_argument("--queue", action="store_true",
                        help="append ledger lines to LAPTOP-QUEUE.md instead of LICENSES.md (for the laptop)")
    parser.add_argument("--serial", action="store_true",
                        help="download one at a time, with progress bars")
    parser.add_argument("shelves", nargs="*",
                        help="one or more shelves to fetch: fonts, vector, ui, raster, blender, cad, poster")
    parser.add_argument("--list", action="store_true",
                        help="show what each shelf holds, then exit")
    args = parser.parse_args()

    root = Path.cwd()
    inbox = root / "01_inbox"
    if not inbox.is_dir() or not (root / "10_fonts").is_dir():
        print("Run me from the vault folder - the one holding 01_inbox/ and 10_fonts/.")
        return 2

    ALIASES = {"fonts": "10_fonts", "vector": "20_vector", "ui": "30_ui",
               "raster": "40_raster", "blender": "50_blender", "cad": "60_cad",
               "poster": "70_poster"}
    SHELVES = list(ALIASES.values())
    shelves = [ALIASES.get(w.lower(), w.lower()) for w in args.shelves]
    bad = [w for w in args.shelves if ALIASES.get(w.lower(), w.lower()) not in SHELVES]
    if bad:
        print("No shelf called: %s (shelves: %s)" % (", ".join(bad), ", ".join(ALIASES)))
        return 2

    manual_items = [i for i in MANUAL if any(i["shelf"].startswith(sh) for sh in shelves)] if shelves else MANUAL
    if args.list:
        for num in SHELVES:
            f = [i["name"] for i in ITEMS if i["shelf"].startswith(num)]
            m = [i["name"] for i in MANUAL if i["shelf"].startswith(num)]
            print("%-10s %d fetchable %s| %d by hand %s" % (
                num, len(f), ("(" + ", ".join(f) + ") ").ljust(46)[:46] + "| " if f else "".ljust(48) + "| ",
                len(m), ("(" + ", ".join(m) + ")") if m else ""))
        return 0

    items = ITEMS
    if shelves:
        items = [i for i in ITEMS if any(i["shelf"].startswith(sh) for sh in shelves)]
        if not items:
            missing = ", ".join(shelves)
            if manual_items:
                print("Nothing fetchable in %s - these are picked by hand:\n" % missing)
            else:
                print("Nothing fetchable in %s - poster templates start from your own work, not a download." % missing)
    if args.only:
        wanted = [w.strip().lower() for w in args.only.split(",")]
        items = [i for i in ITEMS if any(w in i["name"].lower() for w in wanted)]
        missing = [w for w in wanted if not any(w in it["name"].lower() for it in ITEMS)]
        if missing:
            print("No item matches: %s" % ", ".join(missing))
        if not items:
            return 2

    if items:
        print("Fetching %d assets into the vault.\n" % len(items))
    if args.dry_run:
        for item in items:
            install(item, root, inbox, dry=True)
        print("\nDry run: nothing was downloaded or logged.")
    else:
        if args.serial:
            results = [install(item, root, inbox, serial=True) for item in items]
        else:
            with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as pool:
                results = list(pool.map(lambda it: install(it, root, inbox, serial=False), items))
        kept = [r for r in results if r["status"] == "kept"]
        failed = [r["item"]["name"] for r in results if r["status"] == "failed"]
        print("\n%d downloaded, %d already there, %d failed."
              % (len(kept), sum(1 for r in results if r["status"] == "skipped"), len(failed)))
        if failed:
            print("Failed: %s - run the same command again to retry those." % ", ".join(failed))
        if kept:
            written = append_ledger(
                root,
                [(r["item"], ledger_line(r["item"], r["folder"], r["files"])) for r in kept],
                args.queue)
            if written:
                where = "LAPTOP-QUEUE.md" if args.queue else "LICENSES.md"
                print("Logged %d new line(s) in 00_admin/%s." % (written, where))
            else:
                print("Ledger already carries these sets; nothing new logged.")

    print("\nBy hand - picker pages, no direct file URL:")
    today = datetime.date.today().isoformat()
    for item in manual_items:
        lic = item.get("license", "<read the licence first>")
        print("  %s -> %s\n    %s" % (item["name"], item["shelf"], item["url"]))
        print("    ready ledger line: - <name as filed>/ (N files) — %s/ — <download url> — %s — <version> — %s"
              % (item["shelf"], lic, today))
    if not args.dry_run and failed:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
