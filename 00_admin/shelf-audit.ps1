#Requires -Version 5.1
<#
shelf-audit.ps1 - read-only. Lists what is actually in each shelf.

    powershell -ExecutionPolicy Bypass -File 00_admin\shelf-audit.ps1

Only Get-ChildItem / Measure-Object are used: nothing is created, moved,
renamed or deleted. Every folder that holds files gets one line - its path
inside the shelf, its file count and its size - which is the same shape as a
line in 00_admin/LICENSES.md, so the two can be read side by side. At the end
it also reads that ledger and names the folders on disk with no line, the lines
with nothing on disk, and the lines whose stated file count no longer matches.
A line that names a shelf folder instead of a set inside it is ignored and named
- it would otherwise cover every folder under that shelf and hide new ones.

Lines still waiting in 00_admin/LAPTOP-QUEUE.md count as logged, so a run on the
laptop does not report the assets it queued itself - only the ones nobody has
written down anywhere. Run it after the weekly cleanup, before the shelf
spot-check.

The vault root is the folder this script's parent (00_admin) sits in, so it
works on either machine. -Root points it somewhere else, -Shelf limits it to
one shelf (10_fonts, 20_vector, ... 70_poster).
#>
[CmdletBinding()]
param(
    [string]$Root = (Split-Path -Parent $PSScriptRoot),
    [string]$Shelf = ''
)

$shelves = @('10_fonts','20_vector','30_ui','40_raster','50_blender','60_cad','70_poster')
if ($Shelf) { $shelves = @($shelves | Where-Object { $_ -eq $Shelf }) }

$script:Root = $Root

function Test-SameOrUnder {
    param([string]$Child, [string]$Parent)
    if ([string]::Equals($Child, $Parent, [StringComparison]::OrdinalIgnoreCase)) { return $true }
    return $Child.StartsWith($Parent + '/', [StringComparison]::OrdinalIgnoreCase)
}

if (-not (Test-Path (Join-Path $Root '10_fonts'))) {
    Write-Host "Not a vault folder: $Root" -ForegroundColor Red
    Write-Host "Keep this script in 00_admin\, or pass -Root 'C:\path\to\asset-ghost'."
    exit 2
}

$script:grandFiles = 0
$script:grandBytes = 0
$script:diskFolders = @()   # root-relative paths, forward slashes, for the ledger check
$script:diskCounts  = @{}   # same paths, lowercased, -> file count

function Show-Folder {
    param([string]$Path, [string]$ShelfPath)

    $files = @(Get-ChildItem $Path -File -Force -ErrorAction SilentlyContinue |
               Where-Object { $_.FullName -notmatch '[/\\]\.stversions[/\\]' })
    if ($files.Count -gt 0) {
        $rel = if ($Path -eq $ShelfPath) { '.' } else { $Path.Substring($ShelfPath.Length + 1) }
        $sum = ($files | Measure-Object Length -Sum).Sum
        '  {0,-58} {1,7} files {2,10:N1} MB' -f $rel, $files.Count, ($sum / 1MB)
        $script:grandFiles += $files.Count
        $script:grandBytes += $sum
        $relPath = $Path.Substring($script:Root.Length + 1) -replace '\\', '/'
        $script:diskFolders += $relPath
        $script:diskCounts[$relPath.ToLower()] = $files.Count
    }
    foreach ($d in Get-ChildItem $Path -Directory -Force -ErrorAction SilentlyContinue |
             Where-Object { $_.Name -ne '.stversions' } | Sort-Object Name) {
        Show-Folder -Path $d.FullName -ShelfPath $ShelfPath
    }
}

foreach ($name in $shelves) {
    $path = Join-Path $Root $name
    Write-Host "== $name =="
    if (-not (Test-Path $path)) { Write-Host "  (shelf missing)"; Write-Host ''; continue }
    $before = $script:grandFiles
    Show-Folder -Path $path -ShelfPath $path
    if ($script:grandFiles -eq $before) { '  (empty)' }
    Write-Host ''
}

# ---- reading the ledger and the laptop queue ---------------------------------

function Get-AssetLines {
    param([string]$Path, [string]$Section = '')
    $found  = @()
    $skip   = 0
    $struck = 0
    $inSection = ($Section -eq '')
    foreach ($raw in Get-Content $Path -Encoding UTF8) {
        if ($Section -and $raw -match '^##\s+') {
            $inSection = $raw -match ('^##\s+' + [regex]::Escape($Section) + '\s*$')
            continue
        }
        if (-not $inSection) { continue }
        if ($raw -notmatch '^\s*-\s') { continue }
        if ($raw -match '^\s*-\s_') { $skip++; continue }                # the italic example / "nothing waiting"
        if ($raw -match '^\s*-\s~~') { $struck++; continue }              # retired on purpose
        $fields = (($raw -replace '^\s*-\s', '') -split '\s+\u2014\s+')
        if ($fields.Count -lt 2) { continue }
        $name = $fields[0].Trim()
        $assetPath = $fields[1].Trim().TrimEnd('/')
        if ($assetPath -notmatch '^\d\d_') { continue }                   # not an asset line
        if ($shelves -notcontains ($assetPath -split '/')[0]) { continue }  # -Shelf narrowed the run
        $expected = $null
        if ($name -match '\(([0-9][0-9,]*)\s+files?\b') { $expected = [int]($matches[1] -replace ',', '') }
        $found += [pscustomobject]@{ Name = $name; Path = $assetPath; Expected = $expected }
    }
    return [pscustomobject]@{ Lines = $found; Skipped = $skip; Struck = $struck }
}

# ---- ledger check: 00_admin/LICENSES.md against what is on disk -------------

$ledgerPath = Join-Path (Join-Path $Root '00_admin') 'LICENSES.md'
if (-not (Test-Path $ledgerPath)) {
    Write-Host 'No 00_admin\LICENSES.md here, so nothing to compare against.' -ForegroundColor Yellow
    Write-Host ''
} else {
    $parsed   = Get-AssetLines $ledgerPath
    $lines    = @($parsed.Lines)
    $skipped  = $parsed.Skipped
    $struck   = $parsed.Struck

    # What a line points at, or $null when it points at the shelf folder itself -
    # a name like "10_fonts/sans/" covers every folder under the shelf, including
    # whatever is added next, so it says nothing about what it holds.
    function Resolve-Target {
        param([string]$Name, [string]$Path)
        $n = ($Name -split ' \(')[0]
        $n = ($n -split ' from ')[0].Trim().TrimEnd('/')
        if ($n -match '^\d\d_[^/]+/') { $t = $n }                         # the name already carries its path
        elseif ($n) { $t = "$Path/$n" }
        else { $t = $Path }
        if (Test-SameOrUnder $Path $t) { return $null }
        return $t
    }

    # lines that resolve to nothing are collected and reported, never matched
    $broad = @()
    $rows  = @()
    foreach ($l in $lines) {
        $t = Resolve-Target $l.Name $l.Path
        if (-not $t) {
            $broad += [pscustomobject]@{ Name = $l.Name; Target = $l.Path; From = 'LICENSES.md' }
            continue
        }
        $hit = @($script:diskFolders | Where-Object { Test-SameOrUnder $_ $t }).Count -gt 0
        $rows += [pscustomobject]@{ Name = $l.Name; Path = $l.Path; Target = $t; OnDisk = $hit; Expected = $l.Expected }
    }

    # lines the laptop queued but could not append: they are written down, just
    # not here yet, so they count as logged for this run
    $queuePath = Join-Path (Join-Path $Root '00_admin') 'LAPTOP-QUEUE.md'
    $queued = @()
    if (Test-Path $queuePath) {
        $queued = @((Get-AssetLines $queuePath -Section 'Waiting').Lines)
    }
    $queuedRows = @()
    foreach ($q in $queued) {
        $t = Resolve-Target $q.Name $q.Path
        if (-not $t) {
            $broad += [pscustomobject]@{ Name = $q.Name; Target = $q.Path; From = 'LAPTOP-QUEUE.md' }
            continue
        }
        $hit = @($script:diskFolders | Where-Object { Test-SameOrUnder $_ $t }).Count -gt 0
        $queuedRows += [pscustomobject]@{ Name = $q.Name; Target = $t; OnDisk = $hit }
    }
    $logged = @($rows | Where-Object { $_.OnDisk }) + @($queuedRows | Where-Object { $_.OnDisk })

    $unlogged  = @($script:diskFolders | Where-Object {
        $d = $_
        @($logged | Where-Object { (Test-SameOrUnder $d $_.Target) -or (Test-SameOrUnder $_.Target $d) }).Count -eq 0
    })
    $unmatched = @($rows | Where-Object { -not $_.OnDisk })

    $miscounts = @()
    foreach ($r in @($rows | Where-Object { $_.OnDisk })) {
        if ($null -eq $r.Expected) { continue }
        $actual = 0
        foreach ($d in $script:diskFolders) {
            if (Test-SameOrUnder $d $r.Target) { $actual += $script:diskCounts[$d.ToLower()] }
        }
        if ($actual -ne $r.Expected) {
            $miscounts += [pscustomobject]@{ Name = $r.Name; Target = $r.Target; Expected = $r.Expected; Actual = $actual }
        }
    }

    Write-Host '== ledger check (00_admin/LICENSES.md) =='
    $head = '{0} asset line(s)' -f $rows.Count
    if ($skipped) { $head += ", $skipped example" }
    if ($struck)  { $head += ", $struck struck out" }
    if ($counted = @($rows | Where-Object { $null -ne $_.Expected }).Count) { $head += ", $counted with a file count" }
    if ($queuedRows.Count) { $head += ", $($queuedRows.Count) still queued in LAPTOP-QUEUE.md" }
    Write-Host $head
    if (-not $unlogged.Count -and -not $unmatched.Count -and -not $miscounts.Count -and -not $broad.Count) {
        Write-Host '  every folder on disk has a line, and every line has files.' -ForegroundColor Green
    }
    if ($unlogged.Count) {
        Write-Host '  ON DISK, NO LEDGER LINE - log it (with its licence) or delete it:' -ForegroundColor Yellow
        foreach ($d in $unlogged) { Write-Host "    $d" }
    }
    if ($unmatched.Count) {
        Write-Host '  LEDGER LINE, NOTHING ON DISK - strike the line out or fetch it again:' -ForegroundColor Yellow
        foreach ($t in $unmatched) { Write-Host ('    {0}  ->  {1}' -f $t.Name, $t.Target) }
    }
    if ($miscounts.Count) {
        Write-Host '  COUNT DIFFERS from the line - a branch archive moves on, or the set was pruned:' -ForegroundColor Yellow
        foreach ($m in $miscounts) {
            Write-Host ('    {0}  ->  {1}: line says {2}, disk has {3}' -f $m.Name, $m.Target, $m.Expected, $m.Actual)
        }
    }
    if ($broad.Count) {
        Write-Host '  LINE IGNORED, IT NAMES A WHOLE SHELF - put the set in the name, e.g. Inter-4.1/:' -ForegroundColor Yellow
        foreach ($b in ($broad | Sort-Object From, Target)) {
            $label = if ($b.Name) { $b.Name } else { '(no name)' }
            Write-Host ('    {0}  ({1})  ->  {2}' -f $label, $b.From, $b.Target)
        }
    }
    Write-Host ''
}

$inbox     = @(Get-ChildItem (Join-Path $Root '01_inbox') -File -Force -ErrorAction SilentlyContinue)
$conflicts = @(Get-ChildItem $Root -Recurse -File -Force -Filter '*.sync-conflict*' -ErrorAction SilentlyContinue)
$private   = @(Get-ChildItem (Join-Path $Root '80_private') -Recurse -File -Force -ErrorAction SilentlyContinue)

"01_inbox:      $($inbox.Count) file(s) waiting to be sorted or deleted"
"sync-conflict: $($conflicts.Count) file(s) - keep one copy of each, delete the rest"
"80_private:    $($private.Count) file(s), never logged here and never published"
''
'VAULT TOTAL:   {0} files, {1:N1} MB across the shelves above' -f $script:grandFiles, ($script:grandBytes / 1MB)
'The folder list above is the evidence; the ledger check says what to fix.'
exit 0
