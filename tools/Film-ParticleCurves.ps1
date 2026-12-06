<#
.SYNOPSIS
  Films the four particle effects whose short curves were padded to 4 keys (hub GVK-Settings#854), before and after.

.DESCRIPTION
  `setk effect film` runs the real game and takes over the screen. Without -Go this script only prints the plan.

  It never touches Mods\GVK_Weapons. Each round deploys a particle-only mod (Data\Particles, nothing else) to
  Mods\GVK_Weapons_Film, which setk removes again when the game stops (keep = no). "before" comes from -Base
  (default: the commit before the change), "after" from this working tree.

  Output: out\particle-film\before\ and out\particle-film\after\ (overview.png, per-effect sheets and stills).
  Estimate: two game boots plus four effects per round, about 10 to 15 minutes in all (not yet measured).

.EXAMPLE
  pwsh tools\Film-ParticleCurves.ps1          # plan only
  pwsh tools\Film-ParticleCurves.ps1 -Go      # film both rounds
#>
param(
    [string]$Base = 'de51dd3',
    [switch]$Go
)
$ErrorActionPreference = 'Stop'

$repo = Split-Path -Parent $PSScriptRoot
$effects = 'MD_CannonMuzzleFlash', 'MD_HeavyMissileSmoke', 'PDTFlash', 'MD_TorpedoSlowBlast'
$outDir = Join-Path $repo 'out\particle-film'
$work = Join-Path $env:TEMP 'gvk-particle-film'
$filmFolder = 'GVK_Weapons_Film'
$deployed = Join-Path $env:APPDATA 'SpaceEngineers\Mods\GVK_Weapons'

$ini = @"
[mod]
name = $filmFolder
folder = $filmFolder
keep = no

[world]
name = GVKParticleFilm
"@

function New-FilmRoot([string]$name, [scriptblock]$fillParticles) {
    $root = Join-Path $work $name
    if (Test-Path -LiteralPath $root) { Remove-Item -LiteralPath $root -Recurse -Force }
    $particles = Join-Path $root 'Data\Particles'
    New-Item -ItemType Directory -Force $particles | Out-Null
    & $fillParticles $particles
    [IO.File]::WriteAllText((Join-Path $root 'setk.ini'), $ini, (New-Object Text.UTF8Encoding($false)))
    return $root
}

function Invoke-Round([string]$round, [string]$root) {
    Push-Location $root
    try {
        for ($i = 0; $i -lt $effects.Count; $i++) {
            $last = ($i -eq $effects.Count - 1)
            $filmArgs = @('effect', 'film', $effects[$i], '--round', $round, '--out', $outDir, '--still')
            if (-not $last) { $filmArgs += '--keep' }
            Write-Host "setk $($filmArgs -join ' ')"
            if ($Go) { & setk @filmArgs; if ($LASTEXITCODE) { throw "setk effect film failed on $($effects[$i])" } }
        }
    }
    finally { Pop-Location }
}

$beforeRoot = Join-Path $work 'before'
$afterRoot = Join-Path $work 'after'
Write-Host "Plan: film $($effects -join ', ') from '$Base' (before) and the working tree (after) into $outDir"
Write-Host "Mods\GVK_Weapons stays untouched; the film mod deploys to Mods\$filmFolder."
if (-not $Go) { Write-Host 'Dry run: commands below are not executed. Add -Go to film (takes over the screen).' }

$stamp = if (Test-Path -LiteralPath $deployed) { (Get-Item -LiteralPath $deployed).LastWriteTimeUtc } else { $null }

$beforeRoot = New-FilmRoot 'before' {
    param($dest)
    $tar = Join-Path $work 'before.tar'
    New-Item -ItemType Directory -Force $work | Out-Null
    & git -C $repo archive --format=tar -o $tar $Base -- Content/Data/Particles
    if ($LASTEXITCODE) { throw "git archive $Base failed" }
    $x = Join-Path $work 'before-x'
    if (Test-Path -LiteralPath $x) { Remove-Item -LiteralPath $x -Recurse -Force }
    New-Item -ItemType Directory $x | Out-Null
    & tar -xf $tar -C $x
    Copy-Item (Join-Path $x 'Content\Data\Particles\*.sbc') $dest
}
$afterRoot = New-FilmRoot 'after' {
    param($dest)
    Copy-Item (Join-Path $repo 'Content\Data\Particles\*.sbc') $dest
}

Invoke-Round 'before' $beforeRoot
Invoke-Round 'after' $afterRoot

if ($Go) {
    $now = if (Test-Path -LiteralPath $deployed) { (Get-Item -LiteralPath $deployed).LastWriteTimeUtc } else { $null }
    if ($now -ne $stamp) { Write-Warning "Mods\GVK_Weapons changed during filming: check it." }
    Write-Host "Done. Compare $outDir\before\overview.png with $outDir\after\overview.png"
}
