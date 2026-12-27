# Launch an isolated Zoids REFERENCE runtime with the current localization.
param(
    [switch]$Headless,
    [switch]$HeadlessOpenGL,
    [switch]$Launcher,
    [switch]$Capture,
    [switch]$TextureDump,
    [switch]$NoTextures,
    [switch]$Wait,
    [ValidateSet("", "opengl", "software", "vulkan")][string]$Renderer = "",
    [string]$ProjectDir = (Join-Path $env:USERPROFILE "zoids-recomp\zoids-battle-card-game"),
    [string]$ToolchainBin = (Join-Path $env:USERPROFILE ".local\share\retcomm\toolchains\cmake-clang-v1\latest\bin"),
    [string]$BuildDir = "build-reference",
    [ValidateRange(1, 65535)][int]$Port = 4371,
    [ValidateSet("jp", "en")][string]$Lang = "en",
    [string]$Log = "",
    [string]$SaveDir = ""
)
$ErrorActionPreference = "Stop"
if ($Headless -and $HeadlessOpenGL) { throw "Choose one headless renderer." }
if ($Launcher -and ($Headless -or $HeadlessOpenGL)) { throw "-Launcher cannot be combined with -Headless or -HeadlessOpenGL." }

function Resolve-PythonCommand {
    $candidates = @(
        @{ Exe = "python"; Prefix = @() },
        @{ Exe = "py"; Prefix = @("-3") }
    )
    foreach ($cand in $candidates) {
        $cmd = Get-Command $cand.Exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if (!$cmd) { continue }
        # Skip the Microsoft Store app-execution alias stub when real Python isn't installed there.
        if ($cmd.Source -like "*\WindowsApps\python*.exe") {
            & $cmd.Source --version *> $null
            if ($LASTEXITCODE -ne 0) { continue }
        }
        return @{ Exe = $cmd.Source; Prefix = $cand.Prefix }
    }
    throw "Python 3.11+ was not found on PATH. Install Python 3 for Windows or add it to PATH."
}

$workspace = Split-Path -Parent $PSScriptRoot
if (!(Test-Path -LiteralPath $ProjectDir -PathType Container)) {
    throw "PSXRecomp project directory not found: $ProjectDir. Follow README.md ('Prepare the REFERENCE runtime') or pass -ProjectDir."
}
$project = (Resolve-Path -LiteralPath $ProjectDir).Path
$build = Join-Path $project $BuildDir
$exeName = "ZoidsBattleCardGame.exe"
if (!(Test-Path -LiteralPath (Join-Path $build $exeName) -PathType Leaf)) {
    throw "Build not found in $build. Build the REFERENCE psx-runtime target first (see README.md)."
}
$english = $Lang -eq "en"
$runtimeExe = Join-Path $build $exeName
if ($english) {
    $py = Resolve-PythonCommand
    $pyArgs = @($py.Prefix) + @("-B", "-X", "utf8", (Join-Path $PSScriptRoot "build_safe_runtime.py"),
        "--project-dir", $project, "--toolchain-bin", $ToolchainBin, "--build-dir", $BuildDir)
    $runtimeExe = & $py.Exe @pyArgs
    if ($LASTEXITCODE -ne 0 -or !$runtimeExe -or !(Test-Path -LiteralPath $runtimeExe -PathType Leaf)) {
        throw "Could not build the isolated English runtime."
    }
}
$cue = Join-Path $workspace "Zoids - Battle Card Game - Seihou Tairiku Senki (Japan).cue"
$retailExe = Join-Path $workspace "extracted\SLPS_032.55"
if (!(Test-Path -LiteralPath $cue -PathType Leaf) -or !(Test-Path -LiteralPath $retailExe -PathType Leaf)) {
    throw "Place the retail CUE/BIN in the project root and run python tools/extract.py first."
}
$stage = Join-Path $workspace "work\localization-runtime\$Port"
$config = Join-Path $stage "game.toml"
$activeTables = Join-Path $stage "translations"
$tableNames = @("zoids.phase2_hash.toml", "zoids.pointer_pending.toml", "zoids.card_short.toml")

New-Item -ItemType Directory -Force -Path $activeTables, (Join-Path $stage "disc") | Out-Null
$unexpected = Get-ChildItem -LiteralPath $activeTables -Filter "*.toml" -File |
    Where-Object { $_.Name -notin $tableNames }
if ($unexpected) { throw "Unexpected runtime translation tables in ${activeTables}: $($unexpected.Name -join ', ')" }
foreach ($name in $tableNames) {
    $source = Join-Path $workspace "translations\$name"
    if (Select-String -LiteralPath $source -Pattern '^\s*ram_addr\s*=' -Quiet) {
        throw "Unsafe in-place translation entry in $source"
    }
    Copy-Item -LiteralPath $source -Destination $activeTables -Force
}
try {
    Copy-Item -LiteralPath $runtimeExe -Destination (Join-Path $stage $exeName) -Force
} catch [System.IO.IOException] {
    throw "Could not update $(Join-Path $stage $exeName) because it is locked by a running process. Close the existing game window or pass a different -Port."
}
foreach ($name in @("ZoidsBattleCardGame.execution.json", "game.toml", "game_options.toml", "bios", "assets")) {
    $source = Join-Path $build $name
    if (Test-Path -LiteralPath $source) {
        Copy-Item -LiteralPath $source -Destination $stage -Recurse -Force
    }
}
# Seed default keyboard/controller bindings and overlay captures without overwriting user customizations.
foreach ($seed in @("input.ini", "keybinds.ini", "overlay_captures.json")) {
    $source = Join-Path $build $seed
    $dest = Join-Path $stage $seed
    if ((Test-Path -LiteralPath $source -PathType Leaf) -and !(Test-Path -LiteralPath $dest -PathType Leaf)) {
        Copy-Item -LiteralPath $source -Destination $dest
    }
}
Get-ChildItem -LiteralPath $build -Filter "*.dll" -File -ErrorAction SilentlyContinue | ForEach-Object {
    Copy-Item -LiteralPath $_.FullName -Destination $stage -Force
}
Copy-Item -LiteralPath $retailExe -Destination (Join-Path $stage "disc") -Force
if (!(Test-Path -LiteralPath $config -PathType Leaf)) { throw "Missing game.toml in $build" }
if (!$SaveDir) { $SaveDir = Join-Path $stage "saves" }
$SaveDir = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($SaveDir)
New-Item -ItemType Directory -Force -Path $SaveDir | Out-Null

$pack = Join-Path $workspace "work\localization-textures\SLPS-03255"
$replace = !$NoTextures -and ($Lang -eq "en") -and (Test-Path -LiteralPath (Join-Path $pack "replacements") -PathType Container) -and
    [bool](Get-ChildItem -LiteralPath (Join-Path $pack "replacements") -Filter "*.png" -File | Select-Object -First 1)
$enable = $replace -or $TextureDump
$mods = Join-Path $stage "mods"
New-Item -ItemType Directory -Force -Path $mods | Out-Null
$bundled = Join-Path $build "mods\bundled"
if (Test-Path -LiteralPath $bundled -PathType Container) {
    Copy-Item -LiteralPath $bundled -Destination $mods -Recurse -Force
}
$latinFirst = $english
$installed = Join-Path $mods "installed"
New-Item -ItemType Directory -Force -Path $installed | Out-Null
Copy-Item -LiteralPath (Join-Path $workspace "mods\zoids.localization.latin-keypad") -Destination $installed -Recurse -Force
Copy-Item -LiteralPath (Join-Path $workspace "mods\zoids.localization.battle-labels") -Destination $installed -Recurse -Force
$packPath = $pack.Replace('\', '/').Replace('"', '\"')
$modState = @"
format_version = 2

[[package]]
id = "psx.enhancement.hd-textures"

[[feature]]
package_id = "psx.enhancement.hd-textures"
id = "hd-textures"
enabled = $("$enable".ToLowerInvariant())
[feature.values]
dump = "$("$TextureDump".ToLowerInvariant())"
replacements = "$("$replace".ToLowerInvariant())"
[feature.resources]
pack = "$packPath"

[[package]]
id = "psx.enhancement.8mb-ram"
version = "1.0.0"

[[feature]]
package_id = "psx.enhancement.8mb-ram"
id = "8mb-ram"
enabled = $("$english".ToLowerInvariant())

[[package]]
id = "zoids.localization.latin-keypad"
version = "1.0.0"

[[feature]]
package_id = "zoids.localization.latin-keypad"
id = "latin-first"
enabled = $("$latinFirst".ToLowerInvariant())

[[package]]
id = "zoids.localization.battle-labels"
version = "1.0.0"

[[feature]]
package_id = "zoids.localization.battle-labels"
id = "battle-labels"
enabled = $("$english".ToLowerInvariant())
"@
[IO.File]::WriteAllText((Join-Path $mods "state.toml"), $modState, [Text.UTF8Encoding]::new($false))

$env:PSX_XLATE_CAPTURE = if ($Capture) { "1" } else { "0" }
$env:PSX_XLATE_TABLE_DIR = $activeTables
$env:PSX_LANG = $Lang
$env:PSX_STARVATION_TIMEOUT_US = "0"
$launcherFlag = if ($Launcher) { "--launcher" } else { "--no-launcher" }
$windowTitle = if ($english) { "Zoids Battle Card Game: Western Continental War" } else { "Zoids Battle Card Game (JP)" }
$argLine = "$launcherFlag --game `"$config`" --disc `"$cue`" --memcard-dir `"$SaveDir`" --debug-port $Port --window-title `"$windowTitle`""
if ($Renderer) { $argLine = "$argLine --renderer $Renderer" }
if ($Headless) { $argLine = "--headless $argLine" }
if ($HeadlessOpenGL) { $argLine = "--headless-opengl $argLine" }
$launch = @{
    FilePath = Join-Path $stage $exeName
    ArgumentList = $argLine
    WorkingDirectory = $stage
    PassThru = $true
}
if ($Headless -or $HeadlessOpenGL) { $launch.WindowStyle = "Hidden" }
if ($Log) {
    $Log = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Log)
    $logDir = Split-Path -Parent $Log
    if ($logDir) { New-Item -ItemType Directory -Force -Path $logDir | Out-Null }
    $launch.RedirectStandardOutput = "$Log.out"
    $launch.RedirectStandardError = "$Log.err"
}
$process = Start-Process @launch
Write-Output "Launched PID $($process.Id) on port $Port ($Lang). Config: $config"
if ($Wait) {
    Wait-Process -Id $process.Id
}
