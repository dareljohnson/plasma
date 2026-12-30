#Requires -Version 5.1
<#
.SYNOPSIS
    Per-user installer for Plasma on Windows 11 x64.

.DESCRIPTION
    Downloads plasma-<ver>-windows-x64.zip and SHA256SUMS.txt from GitHub Releases, verifies the
    SHA-256 fail-closed, installs under <Root>\<ver> with a <Root>\bin\plasma.exe shim, and sets
    the User environment idempotently: PLASMA_HOME=<Root> and <Root>\bin prepended to PATH (no
    duplicates), then broadcasts WM_SETTINGCHANGE. Re-running is safe.

.EXAMPLE
    pwsh -NoProfile -File install.ps1
    pwsh -NoProfile -File install.ps1 -Version 0.2.0
    pwsh -NoProfile -File install.ps1 -Archive .\plasma-0.1.0-windows-x64.zip -Checksums .\SHA256SUMS.txt -Root .\out -NoPath
#>
[CmdletBinding()]
param(
    [string]$Version = "",
    [string]$Repo = "dareljohnson/plasma",
    [string]$Root = "",
    [string]$Archive = "",
    [string]$Checksums = "",
    [switch]$NoPath,
    [switch]$Force
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

function Fail([string]$Message) {
    [Console]::Error.WriteLine("plasma-install: $Message")
    exit 1
}

if (-not $Root) {
    $Root = if ($env:PLASMA_HOME) { $env:PLASMA_HOME } else { Join-Path $env:LOCALAPPDATA "Programs\Plasma" }
}
if (-not $Version) {
    $Version = if ($env:PLASMA_VERSION) { $env:PLASMA_VERSION } else { "latest" }
}

$tmp = Join-Path $env:TEMP ("plasma-install-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Force $tmp | Out-Null
try {
    if (-not $Archive) {
        $api = if ($env:PLASMA_GITHUB_API) { $env:PLASMA_GITHUB_API.TrimEnd('/') } else { "https://api.github.com" }
        if ($Version -eq "latest") {
            try {
                $rel = Invoke-RestMethod -Uri "$api/repos/$Repo/releases/latest" -UseBasicParsing `
                    -Headers @{ Accept = "application/vnd.github+json"; "User-Agent" = "plasma-install" }
                $Version = ([string]$rel.tag_name).TrimStart('v', 'V')
            } catch {
                Fail "could not resolve the latest release from $api/repos/$Repo/releases/latest: $($_.Exception.Message)"
            }
        }
        $ver0 = $Version.TrimStart('v', 'V')
        $asset0 = "plasma-$ver0-windows-x64.zip"
        $downloadBase = "https://github.com/$Repo/releases/download/v$ver0"
        $Archive = Join-Path $tmp $asset0
        $dlChecksums = Join-Path $tmp "SHA256SUMS.txt"
        foreach ($item in @(@($asset0, $Archive), @("SHA256SUMS.txt", $dlChecksums))) {
            $url = "$downloadBase/$($item[0])"
            try {
                Invoke-WebRequest -Uri $url -OutFile $item[1] -UseBasicParsing -Headers @{ "User-Agent" = "plasma-install" }
            } catch {
                Fail "download failed: $url ($($_.Exception.Message))"
            }
        }
        if (-not $Checksums) { $Checksums = $dlChecksums }
    } else {
        if (-not (Test-Path -LiteralPath $Archive)) { Fail "archive not found: $Archive" }
        if ($Version -eq "latest" -or -not $Version) {
            if ((Split-Path $Archive -Leaf) -match '^plasma-(.+)-windows-x64\.zip$') { $Version = $Matches[1] }
            else { Fail "-Version is required with -Archive (could not read it from the file name)" }
        }
        if (-not $Checksums) { $Checksums = Join-Path (Split-Path $Archive -Parent) "SHA256SUMS.txt" }
        if (-not (Test-Path -LiteralPath $Checksums)) { Fail "checksums file not found: $Checksums" }
    }

    $ver = $Version.TrimStart('v', 'V')
    $asset = "plasma-$ver-windows-x64.zip"

    # --- SHA-256 verification, fail-closed.
    $expected = $null
    foreach ($line in Get-Content -LiteralPath $Checksums) {
        if ($line -match '^\s*([0-9a-fA-F]{64})\s+\*?(.+?)\s*$' -and $Matches[2] -eq $asset) {
            $expected = $Matches[1].ToLowerInvariant()
        }
    }
    if (-not $expected) { Fail "SHA256SUMS.txt has no entry for $asset" }
    $actual = (Get-FileHash -LiteralPath $Archive -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($actual -ne $expected) {
        Fail "checksum mismatch for $asset (expected $expected, got $actual); nothing was installed"
    }

    # --- extract and install under <Root>\<ver> with a bin shim.
    $stage = Join-Path $tmp "x"
    Expand-Archive -LiteralPath $Archive -DestinationPath $stage -Force
    $found = Get-ChildItem -Path $stage -Recurse -Filter "plasma.exe" -File | Select-Object -First 1
    if (-not $found) { Fail "the archive does not contain plasma.exe" }
    $verDir = Join-Path $Root $ver
    $binDir = Join-Path $Root "bin"
    New-Item -ItemType Directory -Force -Path $verDir, $binDir | Out-Null
    $target = Join-Path $verDir "plasma.exe"
    $shim = Join-Path $binDir "plasma.exe"
    Copy-Item -LiteralPath $found.FullName -Destination $target -Force
    Copy-Item -LiteralPath $found.FullName -Destination $shim -Force
    foreach ($doc in @("README.md", "LICENSE")) {
        $d = Get-ChildItem -Path $stage -Recurse -Filter $doc -File | Select-Object -First 1
        if ($d) { Copy-Item -LiteralPath $d.FullName -Destination (Join-Path $verDir $doc) -Force }
    }
    & $shim --version | Out-Null
    if ($LASTEXITCODE -ne 0) { Fail "the installed binary did not start ($shim --version exit $LASTEXITCODE)" }

    # --- OS environment variables (User scope), idempotent.
    if (-not $NoPath) {
        [Environment]::SetEnvironmentVariable("PLASMA_HOME", $Root, "User")
        $userPath = [Environment]::GetEnvironmentVariable("Path", "User")
        if ($null -eq $userPath) { $userPath = "" }
        $wanted = $binDir.TrimEnd('\').ToLowerInvariant()
        $parts = @($userPath -split ';' | Where-Object { $_ -and ($_.TrimEnd('\').ToLowerInvariant() -ne $wanted) })
        $newPath = (@($binDir) + $parts) -join ';'
        [Environment]::SetEnvironmentVariable("Path", $newPath, "User")
        if (-not ("Plasma.Native" -as [type])) {
            Add-Type -Namespace Plasma -Name Native -MemberDefinition @'
[DllImport("user32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
public static extern IntPtr SendMessageTimeout(IntPtr hWnd, uint Msg, UIntPtr wParam, string lParam, uint fuFlags, uint uTimeout, out UIntPtr lpdwResult);
'@
        }
        $result = [UIntPtr]::Zero
        [void][Plasma.Native]::SendMessageTimeout([IntPtr]0xffff, 0x001A, [UIntPtr]::Zero, "Environment", 2, 2000, [ref]$result)
    }

    Write-Host "plasma $ver installed: $target (command: $shim)"
    if (-not $NoPath) {
        Write-Host "PLASMA_HOME=$Root set for the user; $binDir added to the user PATH (open a new terminal to use it)"
    } else {
        Write-Host "environment not changed (-NoPath); run $shim directly or add $binDir to PATH"
    }
} finally {
    Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction SilentlyContinue
}
