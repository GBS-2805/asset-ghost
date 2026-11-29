#Requires -Version 5.1
<#
shelf-audit.ps1 - read-only. Lists what is actually in each shelf.

    powershell -ExecutionPolicy Bypass -File 00_admin\shelf-audit.ps1

Only Get-ChildItem / Measure-Object are used: nothing is created, moved,
renamed or deleted. Every folder that holds files gets one line - its path
inside the shelf, its file count and its size - which is the same shape as a
line in 00_admin/LICENSES.md, so the two can be read side by side. At the end
it also reads that ledger and names the folders on disk with no line, and the
lines with nothing on disk. Run it after the weekly cleanup, before the shelf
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
        $script:diskFolders += ($Path.Substring($script:Root.Length + 1) -replace '\\', '/')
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

# ---- ledger check: 00_admin/LICENSES.md against what is on disk -------------

$ledgerPath = Join-Path (Join-Path $Root '00_admin') 'LICENSES.md'
if (-not (Test-Path $ledgerPath)) {
    Write-Host 'No 00_admin\LICENSES.md here, so nothing to compare against.' -ForegroundColor Yellow
    Write-Host ''
} else {
    $lines = @()
    $skipped = 0
    $struck = 0
    foreach ($raw in Get-Content $ledgerPath -Encoding UTF8) {
        if ($raw -notmatch '^\s*-\s') { continue }
        if ($raw -match '^\s*-\s_') { $skipped++; continue }              # the italic example
        if ($raw -match '^\s*-\s~~') { $struck++; continue }              # retired on purpose
        $fields = (($raw -replace '^\s*-\s', '') -split '\s+\u2014\s+')
        if ($fields.Count -lt 2) { continue }
        $name = $fields[0].Trim()
        $path = $fields[1].Trim().TrimEnd('/')
        if ($path -notmatch '^\d\d_') { continue }                        # not an asset line
        if ($shelves -notcontains ($path -split '/')[0]) { continue }     # -Shelf narrowed the run
        $lines += [pscustomobject]@{ Name = $name; Path = $path }
    }

    function Resolve-Target {
        param([string]$Name, [string]$Path)
        $n = ($Name -split ' \(')[0]
        $n = ($n -split ' from ')[0].Trim().TrimEnd('/')
        if ($n -match '^\d\d_[^/]+/') { return $n }                        # the name already carries its path
        if ($n) { return "$Path/$n" }
        return $Path
    }

    $rows = @($lines | ForEach-Object {
        $t = Resolve-Target $_.Name $_.Path
        $hit = @($script:diskFolders | Where-Object { Test-SameOrUnder $_ $t }).Count -gt 0
        [pscustomobject]@{ Name = $_.Name; Path = $_.Path; Target = $t; OnDisk = $hit }
    })

    # A zip that unpacks flat (Inter) leaves files directly in the shelf folder:
    # trust that only when no other line in that same folder still has its set.
    foreach ($r in @($rows | Where-Object { -not $_.OnDisk })) {
        $siblingHasSet = @($rows | Where-Object { (Test-SameOrUnder $_.Path $r.Path) -and $_.OnDisk }).Count -gt 0
        $pathHasFiles  = @($script:diskFolders | Where-Object { Test-SameOrUnder $_ $r.Path }).Count -gt 0
        if (-not $siblingHasSet -and $pathHasFiles) { $r.Target = $r.Path; $r.OnDisk = $true }
    }

    $unlogged  = @($script:diskFolders | Where-Object {
        $d = $_
        @($rows | Where-Object { $_.OnDisk -and ((Test-SameOrUnder $d $_.Target) -or (Test-SameOrUnder $_.Target $d)) }).Count -eq 0
    })
    $unmatched = @($rows | Where-Object { -not $_.OnDisk })

    Write-Host '== ledger check (00_admin/LICENSES.md) =='
    $head = '{0} asset line(s)' -f $rows.Count
    if ($skipped) { $head += ", $skipped example" }
    if ($struck)  { $head += ", $struck struck out" }
    Write-Host $head
    if (-not $unlogged.Count -and -not $unmatched.Count) {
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
