#!/usr/bin/env python3
"""fetch - pull the FIRST-TEN downloads straight into their shelves.

    python 00_admin/fetch.py        (run from the vault folder)

Needs nothing but Python 3. One row per asset in ITEMS: name, url, shelf.
To add an asset later, add a row; to drop one, delete the row. A row may also
name the folder to unpack into ("into"), for an archive that has no single top
folder of its own; without it the archive's own top folder is kept. Anything
whose download needs a browser instead of a URL goes in MANUAL and is printed,
never fetched.

Re-running is cheap: the folder an item unpacks to - its own "into" name, or
else the archive's top folder read from the web before anything is downloaded -
is checked against the shelf, and if it is already there the item is skipped
(delete the folder to fetch it again). Each set keeps a folder of its own, so a
shelf never fills with loose files that a later addition could hide among.
"""

import sys
import urllib.request
import zipfile
from pathlib import Path

ITEMS = [
    {
        "name": "Inter 4.1",
        "url": "https://github.com/rsms/inter/releases/download/v4.1/Inter-4.1.zip",
        "shelf": "10_fonts/sans",
        # this release unpacks flat - web/, extras/ and five files at its root -
        # so it gets a folder of its own, or a new font dropped in sans/ could
        # hide among its files
        "into": "Inter-4.1",
    },
    {
        "name": "JetBrains Mono 2.304",
        "url": "https://github.com/JetBrains/JetBrainsMono/releases/download/v2.304/JetBrainsMono-2.304.zip",
        "shelf": "10_fonts/mono",
    },
    {
        "name": "Overused Grotesk",
        "url": "https://github.com/RandomMaerks/Overused-Grotesk/archive/refs/heads/main.zip",
        "shelf": "10_fonts/display",
    },
    {
        "name": "Lucide icons 1.75.0",
        "url": "https://github.com/lucide-icons/lucide/releases/download/1.75.0/lucide-icons-1.75.0.zip",
        "shelf": "20_vector/icons",
    },
    {
        "name": "Fluent Emoji",
        "url": "https://github.com/microsoft/fluentui-emoji/archive/refs/heads/main.zip",
        "shelf": "20_vector/illustrations",
    },
    {
        "name": "Carbon Design Kit",
        "url": "https://github.com/carbon-design-system/carbon-design-kit/archive/refs/heads/master.zip",
        "shelf": "30_ui/exports",
    },
    {
        "name": "Kenney assets",
        "url": "https://github.com/shorepine/kenney/archive/refs/heads/main.zip",
        "shelf": "50_blender/libraries/models",
    },
    # the rest of GRAB-LIST that is one click and has a licence file
    {
        "name": "SuperTinyIcons",
        "url": "https://github.com/edent/SuperTinyIcons/archive/refs/heads/master.zip",
        "shelf": "20_vector/logos",
    },
    {
        "name": "Simple Icons",
        "url": "https://github.com/simple-icons/simple-icons/archive/refs/heads/develop.zip",
        "shelf": "20_vector/logos",
    },
    {
        "name": "PSD sticker mockup",
        "url": "https://github.com/dennisreimers/sticker-mockup-freebie/archive/refs/heads/master.zip",
        "shelf": "40_raster/mockups",
    },
    {
        "name": "Gridfinity extended",
        "url": "https://github.com/ostat/gridfinity_extended_openscad/archive/refs/heads/main.zip",
        "shelf": "60_cad/step-library",
    },
]

# Marked NO LICENCE in GRAB-LIST, so rule 2 bars them: NatGrayYes/TVA-Tempad
# (also a licensed-IP prop), nidorx/matcaps (its README names no licence), and
# Rakurri/rakurri-brush-set-for-blender. LuwuDynamics/xgoduck_hardware is not
# here because its LICENSING.md grants CC BY-NC-SA 4.0 for non-commercial use
# only; add a row if you want its 98 STLs in the vault.

# picker pages, not files - no stable URL to fetch
MANUAL = [
    {"name": "Fraunces (Google Fonts)", "shelf": "10_fonts/serif",
     "url": "https://fonts.google.com/specimen/Fraunces"},
    {"name": "ambientCG material, 2K", "shelf": "40_raster/textures",
     "url": "https://ambientcg.com/"},
    {"name": "Poly Haven HDRI, 1K-2K studio", "shelf": "50_blender/hdri",
     "url": "https://polyhaven.com/hdris"},
    {"name": "PAROL6 robot arm, STL folder", "shelf": "60_cad/step-library",
     "url": "https://github.com/Source-Robotics/PAROL6-Desktop-robot-arm/tree/main/STL"},
]

CHUNK = 1 << 20  # 1 MiB
USER_AGENT = "asset-vault-fetch/1"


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


def download(url, dest):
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
                if total:
                    line = "%5.1f%%  %s of %s" % (100.0 * got / total, human(got), human(total))
                else:
                    line = human(got)
                sys.stdout.write("\r  " + line)
                sys.stdout.flush()
    sys.stdout.write("\r  downloaded %s\n" % human(got))


def extract(zip_path, shelf, into=None):
    """Unpack into the shelf, or into one folder of it, keeping the archive's own top folder."""
    with zipfile.ZipFile(zip_path) as archive:
        base = shelf / into if into else shelf
        base.mkdir(parents=True, exist_ok=True)
        shelf_root = shelf.resolve()
        kept = 0
        for member in archive.infolist():
            if "__MACOSX" in member.filename:
                continue
            if not str((base / member.filename).resolve()).startswith(str(shelf_root)):
                continue  # refuses anything trying to escape the shelf
            archive.extract(member, base)
            kept += 1
    return kept


def install(item, root, inbox):
    shelf = root / item["shelf"]
    into = item.get("into")
    if into:
        where = shelf / into
        if where.is_dir():
            print("- %s: already at %s" % (item["name"], where.relative_to(root)))
            return "skipped"
    else:
        top = top_folder(item["url"])
        if top and (shelf / top).is_dir():
            print("- %s: already at %s" % (item["name"], (shelf / top).relative_to(root)))
            return "skipped"

    label = item["shelf"] + ("/" + into if into else "")
    print("- %s -> %s" % (item["name"], label))
    shelf.mkdir(parents=True, exist_ok=True)
    temp = inbox / (".fetch-" + item["shelf"].replace("/", "-") + ".zip")
    try:
        download(item["url"], temp)
        print("  unpacked %d entries into %s" % (extract(temp, shelf, into), label))
        return "kept"
    except Exception as err:
        print("  FAILED: %s" % err)
        return "failed"
    finally:
        if temp.exists():
            temp.unlink()


def main():
    root = Path.cwd()
    inbox = root / "01_inbox"
    if not inbox.is_dir() or not (root / "10_fonts").is_dir():
        print("Run me from the vault folder - the one holding 01_inbox/ and 10_fonts/.")
        return 2

    print("Fetching %d assets into the vault.\n" % len(ITEMS))
    results = [install(item, root, inbox) for item in ITEMS]
    failed = [item["name"] for item, result in zip(ITEMS, results) if result == "failed"]

    print("\n%d downloaded, %d already there, %d failed."
          % (results.count("kept"), results.count("skipped"), len(failed)))
    if failed:
        print("Failed: %s - run the same command again to retry those." % ", ".join(failed))

    print("\nBy hand - picker pages, no direct file URL:")
    for item in MANUAL:
        print("  %s -> %s\n    %s" % (item["name"], item["shelf"], item["url"]))

    print("\nThen: rename to source-name_variant_license.ext, and add one line per asset"
          " to 00_admin/LICENSES.md.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
