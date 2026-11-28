#!/usr/bin/env node
// sync-check.mjs — verify the split between git and Syncthing in the vault.
//
// git carries docs and structure. Syncthing carries the asset files. A file
// carried by both can fight (a stale copy overwrites a fresh one, git then
// shows a phantom edit). A file carried by neither silently never reaches the
// other machine. This script finds both cases.
//
// Node only, no dependencies. Rules live in .stignore at the vault root.
//
//   node 00_admin/sync-check.mjs            report payload per shelf
//   node 00_admin/sync-check.mjs --check    exit 1 if the split is broken
//   node 00_admin/sync-check.mjs --root DIR check a different folder
//
// Exit: 0 ok, 1 split broken (--check only), 2 usage or missing input.

import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const JUNK = new Set([".DS_Store", "Thumbs.db", "desktop.ini"]);
const NEVER_WALK = new Set([".git", ".stversions", ".stfolder", "node_modules"]);

function die(msg) {
  console.error(`sync-check: ${msg}`);
  process.exit(2);
}

function parseArgs(argv) {
  const opts = { check: false, root: path.resolve(HERE, "..") };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--check") opts.check = true;
    else if (a === "--root") opts.root = path.resolve(argv[++i] || die("--root needs a path"));
    else if (a === "-h" || a === "--help") {
      console.log("usage: node 00_admin/sync-check.mjs [--check] [--root DIR]");
      process.exit(0);
    } else die(`unknown argument ${a} (try --help)`);
  }
  return opts;
}

function parseStignore(text) {
  const rules = [];
  for (const raw of text.split(/\r?\n/)) {
    const line = raw.trim();
    if (!line || line.startsWith("//")) continue;
    if (line.startsWith("#include")) {
      console.warn(`sync-check: ignoring unsupported #include line: ${line}`);
      continue;
    }
    if (line.startsWith("#")) continue;
    const negated = line.startsWith("!");
    rules.push({ pattern: negated ? line.slice(1) : line, negated });
  }
  return rules;
}

// Syncthing semantics: `*` stops at a separator, `**` crosses it, a leading
// `/` anchors to the folder root, a bare name matches at any depth, and a
// pattern that hits a directory covers everything inside it.
function globToRegex(pattern) {
  let pat = pattern.replace(/^\(\?[a-z]+\)/i, "");
  pat = pat.replace(/\/+$/, "");
  const anchored = pat.startsWith("/");
  if (anchored) pat = pat.slice(1);

  let body = "";
  for (let i = 0; i < pat.length; i++) {
    const c = pat[i];
    if (c === "*" && pat[i + 1] === "*") {
      body += ".*";
      i++;
    } else if (c === "*") body += "[^/]*";
    else if (c === "?") body += "[^/]";
    else body += c.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  }

  return new RegExp(`${anchored ? "^" : "(?:^|.*/)"}${body}(?:/.*)?$`);
}

function makeIsIgnored(rules) {
  const compiled = rules.map((r) => ({ ...r, re: globToRegex(r.pattern) }));
  return (rel) => {
    const p = rel.split(path.sep).join("/");
    for (const r of compiled) if (r.re.test(p)) return !r.negated;
    return false;
  };
}

function gitList(cwd, args) {
  try {
    return execFileSync("git", args, { cwd, encoding: "utf8" })
      .split("\0")
      .filter(Boolean);
  } catch (err) {
    if (err.code === "ENOENT") die("git not found on PATH");
    die(`git ${args.join(" ")} failed (is this a git clone?)`);
  }
}

function walk(root, rel = "", out = []) {
  let entries;
  try {
    entries = fs.readdirSync(path.join(root, rel), { withFileTypes: true });
  } catch {
    return out;
  }
  for (const entry of entries) {
    const childRel = rel ? path.join(rel, entry.name) : entry.name;
    if (entry.isDirectory()) {
      if (NEVER_WALK.has(entry.name)) continue;
      walk(root, childRel, out);
    } else if (entry.isFile()) {
      let size = 0;
      try {
        size = fs.statSync(path.join(root, childRel)).size;
      } catch {
        /* vanished mid-walk */
      }
      out.push({ rel: childRel, size });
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
  const opts = parseArgs(process.argv.slice(2));
  const root = opts.root;
  const ignorePath = path.join(root, ".stignore");

  if (!fs.existsSync(ignorePath)) die(`no .stignore in ${root}`);
  const rules = parseStignore(fs.readFileSync(ignorePath, "utf8"));
  if (rules.length === 0) die(".stignore has no patterns");
  const isIgnored = makeIsIgnored(rules);

  const tracked = gitList(root, ["ls-files", "-z"]);
  const trackedSet = new Set(tracked);
  const gitignored = new Set(
    gitList(root, ["ls-files", "-z", "--others", "--ignored", "--exclude-standard"]),
  );

  const problems = { both: [], neither: [], unstored: [] };
  const payload = new Map();
  let payloadFiles = 0;
  let payloadBytes = 0;

  for (const file of walk(root)) {
    const inGit = trackedSet.has(file.rel);
    const inSync = !isIgnored(file.rel);
    const parts = file.rel.split(path.sep);
    const name = parts[parts.length - 1];
    const junk = JUNK.has(name) || /\.sync-conflict-/.test(name);

    if (inGit && inSync) {
      problems.both.push(file.rel);
      continue;
    }
    if (inGit) continue; // git only, as designed

    if (!inSync) {
      if (junk) continue;
      if (gitignored.has(file.rel)) problems.neither.push(file.rel);
      else problems.unstored.push(file.rel);
      continue;
    }

    payloadFiles++;
    payloadBytes += file.size;
    const shelf = parts.length > 1 ? parts[0] : "(root)";
    const bucket = payload.get(shelf) || { files: 0, bytes: 0 };
    bucket.files++;
    bucket.bytes += file.size;
    payload.set(shelf, bucket);
  }

  console.log(`vault:       ${root}`);
  console.log(`.stignore:   ${rules.length} patterns`);
  console.log(`git-tracked: ${tracked.length} files`);
  console.log(`synced:      ${payloadFiles} files, ${human(payloadBytes)}`);
  for (const [shelf, b] of [...payload.entries()].sort()) {
    console.log(
      `  ${shelf.padEnd(20)} ${String(b.files).padStart(4)} files  ${human(b.bytes).padStart(9)}`,
    );
  }

  const report = (label, list) => {
    if (!list.length) return;
    console.log(`\n${label} (${list.length}):`);
    for (const rel of list.slice(0, 20)) console.log(`  ${rel}`);
    if (list.length > 20) console.log(`  … ${list.length - 20} more`);
  };

  report("FAIL both git and Syncthing", problems.both);
  report("WARN in neither (gitignored and stignored)", problems.neither);
  report("WARN not in git and not synced", problems.unstored);

  const broken = problems.both.length > 0;
  if (!broken && !problems.neither.length && !problems.unstored.length) {
    console.log("\nok: git and Syncthing carry disjoint sets");
  }
  if (opts.check && broken) process.exit(1);
}

main();
