#!/usr/bin/env node
// sync-check.mjs — one invariant: Syncthing must never carry a file git tracks.
//
// This does NOT emulate Syncthing's pattern matching. A home-made matcher that
// is slightly wrong reports "ok" while a doc is really being synced, which is
// worse than no check. Instead it trusts a closed vocabulary: every tracked
// file must be a kind git is meant to ship here, and the exact .stignore line
// that shields that kind must be present. An unknown kind fails, so a newly
// tracked binary cannot slip through unnoticed.
//
//   node 00_admin/sync-check.mjs            report
//   node 00_admin/sync-check.mjs --check    exit 1 if the invariant is broken
//
// Exit: 0 ok, 1 broken (--check only), 2 usage or missing input.
// Keep KINDS and .stignore in step — the strings are compared literally.

import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const JUNK = new Set([".DS_Store", "Thumbs.db", "desktop.ini"]);
const NEVER_WALK = new Set([".git", ".stversions", ".stfolder", "node_modules"]);

// [name, test, the exact .stignore line that keeps it out of Syncthing, or null
// when Syncthing never syncs that path in the first place]
const KINDS = [
  // Syncthing exempts its own ignore file, so it needs no line here.
  ["stignore", (p) => p === ".stignore", null],
  ["markdown", (p) => p.endsWith(".md"), "*.md"],
  ["gitkeep", (p) => path.posix.basename(p) === ".gitkeep", ".gitkeep"],
  ["gitignore", (p) => p === ".gitignore", "/.gitignore"],
  ["store page", (p) => p === "index.html", "/index.html"],
  ["admin", (p) => p.startsWith("00_admin/"), "/00_admin"],
  ["tools", (p) => p.startsWith("tools/"), "/tools"],
];

function die(msg) {
  console.error(`sync-check: ${msg}`);
  process.exit(2);
}

function walk(dir, rel = "", out = []) {
  let entries;
  try {
    entries = fs.readdirSync(path.join(dir, rel), { withFileTypes: true });
  } catch {
    return out;
  }
  for (const entry of entries) {
    const childRel = rel ? path.join(rel, entry.name) : entry.name;
    if (entry.isDirectory()) {
      if (!NEVER_WALK.has(entry.name)) walk(dir, childRel, out);
    } else if (entry.isFile()) {
      out.push(childRel);
    }
  }
  return out;
}

function human(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
}

function main() {
  const check = process.argv.slice(2).includes("--check");
  for (const arg of process.argv.slice(2)) {
    if (arg !== "--check") die(`unknown argument ${arg} (try --check)`);
  }

  const ignorePath = path.join(ROOT, ".stignore");
  if (!fs.existsSync(ignorePath)) die(`no .stignore in ${ROOT}`);
  const patterns = new Set(
    fs
      .readFileSync(ignorePath, "utf8")
      .split(/\r?\n/)
      .map((line) => line.trim())
      .filter((line) => line && !line.startsWith("//")),
  );

  let tracked;
  try {
    tracked = execFileSync("git", ["ls-files", "-z"], { cwd: ROOT, encoding: "utf8" })
      .split("\0")
      .filter(Boolean);
  } catch {
    die(`${ROOT} is not a git clone`);
  }

  const problems = [];
  const counts = new Map(); // kind name -> files
  const needed = new Map(); // pattern -> kind name

  for (const file of tracked) {
    const kind = KINDS.find(([, test]) => test(file));
    if (!kind) {
      problems.push(`git tracks ${file}, and no .stignore rule covers that kind`);
      continue;
    }
    const [name, , pattern] = kind;
    counts.set(name, (counts.get(name) || 0) + 1);
    if (pattern) needed.set(pattern, name);
  }

  for (const [pattern, name] of needed) {
    if (!patterns.has(pattern)) {
      problems.push(`.stignore has no "${pattern}" line, so ${counts.get(name)} ${name} file(s) would sync`);
    }
  }

  const trackedSet = new Set(tracked);
  const assets = walk(ROOT).filter(
    (rel) => !trackedSet.has(rel) && !JUNK.has(path.basename(rel)),
  );
  const bytes = assets.reduce((sum, rel) => {
    try {
      return sum + fs.statSync(path.join(ROOT, rel)).size;
    } catch {
      return sum;
    }
  }, 0);

  console.log(`vault:     ${ROOT}`);
  console.log(`git:       ${tracked.length} tracked files, ${counts.size} kinds`);
  console.log(`syncthing: ${assets.length} asset files, ${human(bytes)}`);
  for (const [name, n] of [...counts.entries()].sort()) console.log(`  ${name}: ${n}`);

  if (problems.length) {
    console.log("");
    for (const problem of problems.slice(0, 20)) console.log(`FAIL ${problem}`);
    if (problems.length > 20) console.log(`FAIL … ${problems.length - 20} more`);
    if (check) process.exit(1);
  } else {
    console.log(`\nok: Syncthing ignores every kind git tracks`);
  }
}

main();
