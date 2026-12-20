<#
.SYNOPSIS
Runs GVK_Weapons scenarios in the real game (setk live test) from an LT copy, with setk-live.ini.

.DESCRIPTION
Takes over the screen while it runs: the game starts in a small window and comes forward for each shot.
Mods\GVK_Weapons is never used or changed: it may hold a build the owner deployed from another branch. Instead this:
1. refuses to start while Space Engineers or Pulsar is running;
2. notes the size and SHA-256 of every file in Mods\GVK_Weapons;
3. packs this checkout with MDK2 into %TEMP%\GVK_Weapons-live-pack (MdkArguments -output, so nothing is deployed to Mods);
4. runs setk live test, which copies the pack into Mods\LTGVK_Weapons with tests\live\commands compiled in;
5. stops the game (setk live down), removes Mods\LTGVK_Weapons by its exact path, and fails if any file in
   Mods\GVK_Weapons changed.
The default scenarios are runbook G10's: the 13 pd-* salvos and the small Flak Cannon, about 15 minutes in all.
Runbook G1 (g1-griffin-handheld-lock) is run by name: it clicks the real mouse buttons, so keep hands off the mouse.

.EXAMPLE
pwsh tests\live\Test-Live.ps1
pwsh tests\live\Test-Live.ps1 smallflak-cannon-fire
#>
param([string[]] $Scenarios)

$ErrorActionPreference = 'Stop'
$here = $PSScriptRoot
$root = Split-Path (Split-Path $here)
$mods = Join-Path $env:APPDATA 'SpaceEngineers\Mods'
$owner = Join-Path $mods 'GVK_Weapons'
$copy = Join-Path $mods 'LTGVK_Weapons'
$pack = Join-Path $env:TEMP 'GVK_Weapons-live-pack'

if (-not $Scenarios) {
    $Scenarios = @(Get-ChildItem -LiteralPath (Join-Path $here 'scenarios') -Filter 'pd-*.txt' | ForEach-Object BaseName) + 'smallflak-cannon-fire'
}

$running = Get-Process Legacy, SpaceEngineers*, Pulsar* -ErrorAction SilentlyContinue
if ($running) { throw "Space Engineers or Pulsar is running ($($running.Name -join ', ')): close it first" }

function Get-ModHashes([string] $folder) {
    if (-not (Test-Path -LiteralPath $folder -PathType Container)) { return @{} }
    $hashes = @{}
    Get-ChildItem -LiteralPath $folder -Recurse -File | ForEach-Object {
        $hashes[$_.FullName.Substring($folder.Length)] = "$($_.Length) $((Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash)"
    }
    return $hashes
}

function Compare-ModHashes([hashtable] $before, [hashtable] $after) {
    return @(@($before.Keys) + @($after.Keys) | Sort-Object -Unique | Where-Object { $before[$_] -ne $after[$_] })
}

$before = Get-ModHashes $owner
Write-Host "Mods\GVK_Weapons: $($before.Count) files noted"

# Pack this checkout outside Mods. MDK2 deploys to <output>\<ProjectName>.
if (Test-Path -LiteralPath $pack) { Remove-Item -LiteralPath $pack -Recurse -Force }
$oldMdk = $env:MdkArguments
$env:MdkArguments = "-output `"$pack`""
try {
    dotnet build (Join-Path $root 'GVK_Weapons.csproj') -c Release -p:MdkInteractive=no -nologo -v q
    if ($LASTEXITCODE -ne 0) { throw "MDK2 pack failed" }
}
finally { $env:MdkArguments = $oldMdk }
if (-not (Test-Path -LiteralPath (Join-Path $pack 'GVK_Weapons\Data') -PathType Container)) { throw "no pack in $pack\GVK_Weapons" }
$changed = Compare-ModHashes $before (Get-ModHashes $owner)
if ($changed) { throw "the pack changed Mods\GVK_Weapons ($($changed.Count) files, first $($changed[0])): stopping before the live run" }

$env:SETK_CONFIG = Join-Path $here 'setk-live.ini'
Push-Location $here
try {
    setk live test @Scenarios
    $failed = $LASTEXITCODE
}
finally {
    # Stops the game, so the screen is free again, and takes the test code out of the copy
    setk live down
    # setk removes the copy only while it matches what it deployed, so remove it here: this exact folder only
    if ((Split-Path -Leaf $copy) -eq 'LTGVK_Weapons' -and (Test-Path -LiteralPath $copy -PathType Container)) {
        Remove-Item -LiteralPath $copy -Recurse -Force -Confirm:$false
    }
    Pop-Location
    Remove-Item Env:SETK_CONFIG
}

$changed = Compare-ModHashes $before (Get-ModHashes $owner)
if ($changed) { Write-Error "Mods\GVK_Weapons changed during the run ($($changed.Count) files, first $($changed[0]))"; exit 1 }
Write-Host "Mods\GVK_Weapons unchanged ($($before.Count) files)"
exit $failed
