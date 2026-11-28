#!/usr/bin/env node
/**
 * export-licences.mjs — turn the hand-written ledger into machine-readable JSON.
 *
 * The vault owns the record (LICENSES.md). Consumers — the shelf, scripts, CI —
 * read licences.json instead of parsing prose. The export is deterministic
 * (same ledger in, same bytes out), so `--check` can gate on it.
 *
 *   node 00_admin/export-licences.mjs                 # write 00_admin/licences.json
 *   node 00_admin/export-licences.mjs --check         # exit 1 if the JSON is stale
 *   node 00_admin/export-licences.mjs --stdout        # print, write nothing
 *   node 00_admin/export-licences.mjs --verify-files  # also warn about paths not on disk
 *   node 00_admin/export-licences.mjs --ledger <f> --out <f>
 *
 * Ledger lines (see the top of LICENSES.md):
 *   - name — path — source — license — date
 * Entries are read from below the first `---` rule. A licence may itself contain
 * the separator (`own work — personal, all rights reserved`), so only the first
 * two fields and the date are positional. A struck-through line (`~~...~~`) is a
 * retired asset: still exported, flagged `retired: true`.
 */
import { existsSync, readFileSync, writeFileSync } from 'node:fs'
import { basename, dirname, relative, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const SEP = ' — ' // em dash, as LICENSES.md writes it
const RULE = /^-{3,}$/
const DATE = /^\d{4}-\d{2}-\d{2}$/
const EXAMPLE = /^_?example\b/i

const argv = process.argv.slice(2)
const has = (name) => argv.includes(name)
const value = (name, fallback) => {
	const i = argv.indexOf(name)
	if (i === -1) return fallback
	const next = argv[i + 1]
	if (!next || next.startsWith('--')) fail(`${name} needs a value`)
	return next
}
function fail(message) {
	console.error(`export-licences: ${message}`)
	process.exit(2)
}

const ledgerPath = resolve(ROOT, value('--ledger', '00_admin/LICENSES.md'))
const outPath = resolve(ROOT, value('--out', '00_admin/licences.json'))
const check = has('--check')
const stdoutOnly = has('--stdout')
const verifyFiles = has('--verify-files')

if (!existsSync(ledgerPath)) fail(`no ledger at ${relative(ROOT, ledgerPath)}`)

/** Strip the markdown the ledger is allowed to carry, nothing else. */
const clean = (field) => field.replace(/\*\*/g, '').replace(/`/g, '').trim()

function splitFields(entry) {
	let parts = entry.split(SEP).map(clean)
	// tolerate `a—b—c` written without spaces
	if (parts.length < 5 && entry.includes('—')) parts = entry.split('—').map(clean)
	return parts.filter((part, i, all) => part !== '' || i === all.length - 1)
}

function parse(text, file) {
	const errors = []
	const warnings = []
	const assets = []
	const byPath = new Map()
	let inBody = false

	const lines = text.split(/\r?\n/)
	for (let i = 0; i < lines.length; i++) {
		const raw = lines[i]
		const at = `${file}:${i + 1}`

		if (!inBody) {
			if (RULE.test(raw.trim())) inBody = true
			continue
		}
		const trimmed = raw.trim()
		if (!trimmed || trimmed.startsWith('#') || RULE.test(trimmed)) continue

		const bullet = trimmed.match(/^[-*]\s+(.*)$/)
		if (!bullet) {
			if (trimmed.startsWith('|') || trimmed.startsWith('>') || trimmed.startsWith('```')) continue
			warnings.push(`${at}: not a bullet, ignored — ${trimmed.slice(0, 60)}`)
			continue
		}

		let entry = bullet[1].replace(/~~/g, '').trim()
		const retired = bullet[1].includes('~~')
		if (EXAMPLE.test(entry)) continue

		const parts = splitFields(entry)
		if (parts.length < 5) {
			errors.push(`${at}: needs 5 fields (name — path — source — license — date), got ${parts.length}`)
			continue
		}

		const name = parts[0]
		const path = parts[1].replace(/^\.\//, '')
		const source = parts[2]
		const license = parts.slice(3, -1).join(SEP)
		const date = parts[parts.length - 1]

		if (!name) errors.push(`${at}: empty name`)
		if (!path) errors.push(`${at}: empty path`)
		if (!source) errors.push(`${at}: empty source — a licence without a source was not found`)
		if (!license) errors.push(`${at}: empty licence — no licence means the file does not belong in the vault`)
		if (!DATE.test(date)) errors.push(`${at}: date must be YYYY-MM-DD, got "${date}"`)
		if (!name || !path || !source || !license || !DATE.test(date)) continue

		if (byPath.has(path)) {
			errors.push(`${at}: duplicate path "${path}" (first logged at line ${byPath.get(path)})`)
			continue
		}
		byPath.set(path, i + 1)

		if (basename(path) !== name) {
			warnings.push(`${at}: name "${name}" differs from the file name "${basename(path)}"`)
		}
		if (verifyFiles && !existsSync(resolve(ROOT, path))) {
			warnings.push(`${at}: not on disk — ${path}`)
		}

		assets.push({
			name,
			path,
			file: basename(path),
			dir: dirname(path) === '.' ? '' : dirname(path),
			source,
			license,
			date,
			retired,
		})
	}

	assets.sort((a, b) => a.path.localeCompare(b.path) || a.name.localeCompare(b.name))
	return { assets, errors, warnings }
}

const parsed = parse(readFileSync(ledgerPath, 'utf8'), relative(ROOT, ledgerPath) || ledgerPath)
const retired = parsed.assets.filter((asset) => asset.retired).length

const doc = {
	schema: 1,
	generatedFrom: relative(ROOT, ledgerPath).split('\\').join('/'),
	note: 'Generated by 00_admin/export-licences.mjs — edit LICENSES.md, not this file.',
	count: parsed.assets.length - retired,
	retired,
	assets: parsed.assets,
}
const output = `${JSON.stringify(doc, null, 2)}\n`

for (const warning of parsed.warnings) console.error(`warn  ${warning}`)
for (const error of parsed.errors) console.error(`error ${error}`)

const target = relative(ROOT, outPath) || outPath
if (stdoutOnly) process.stdout.write(output)

if (check) {
	if (!existsSync(outPath)) fail(`${target} is missing — run this without --check to write it`)
	const current = readFileSync(outPath, 'utf8')
	if (current !== output) fail(`${target} is stale — run this without --check to refresh it`)
	if (parsed.errors.length) fail(`${parsed.errors.length} ledger error(s) — the ledger is the record`)
	console.log(`${doc.count} asset(s), ${retired} retired — ${target} is up to date`)
	process.exit(0)
}

if (!stdoutOnly) {
	writeFileSync(outPath, output)
	console.log(`${doc.count} asset(s), ${retired} retired → ${target}`)
}
if (parsed.errors.length) {
	console.error(`export-licences: ${parsed.errors.length} ledger error(s); fix the ledger and run again`)
	process.exit(1)
}
