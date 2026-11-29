#Requires -Version 5.1
<#
shelf-audit.ps1 - read-only. Lists what is actually in each shelf.

    powershell -ExecutionPolicy Bypass -File 00_admin\shelf-audit.ps1

Only Get-ChildItem / Measure-Object are used: nothing is created, moved,
renamed or deleted. Every folder that holds files gets one line - its path
inside the shelf, its file count and its size - which is the same shape as a
line in 00_admin/LICENSES.md, so the two can be read side by side. Run it
after the weekly cleanup, before the shelf spot-check.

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

if (-not (Test-Path (Join-Path $Root '10_fonts'))) {
    Write-Host "Not a vault folder: $Root" -ForegroundColor Red
    Write-Host "Keep this script in 00_admin\, or pass -Root 'C:\path\to\asset-ghost'."
    exit 2
}

$script:grandFiles = 0
$script:grandBytes = 0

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

$inbox     = @(Get-ChildItem (Join-Path $Root '01_inbox') -File -Force -ErrorAction SilentlyContinue)
$conflicts = @(Get-ChildItem $Root -Recurse -File -Force -Filter '*.sync-conflict*' -ErrorAction SilentlyContinue)
$private   = @(Get-ChildItem (Join-Path $Root '80_private') -Recurse -File -Force -ErrorAction SilentlyContinue)

"01_inbox:      $($inbox.Count) file(s) waiting to be sorted or deleted"
"sync-conflict: $($conflicts.Count) file(s) - keep one copy of each, delete the rest"
"80_private:    $($private.Count) file(s), never logged here and never published"
''
'VAULT TOTAL:   {0} files, {1:N1} MB across the shelves above' -f $script:grandFiles, ($script:grandBytes / 1MB)
'Compare each line above with its line in 00_admin\LICENSES.md.'
exit 0
