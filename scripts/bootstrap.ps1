param(
  [ValidateSet("check", "apply")] [string]$Mode = "check",
  [string]$Workspace = "",
  [switch]$Verify,
  [switch]$WithManim,
  [switch]$Json,
  [switch]$SkipSkills,
  [switch]$SkipTools,
  [switch]$SkipMcp
)
$ErrorActionPreference = "Stop"
$script = Join-Path $PSScriptRoot "bootstrap_workspace.py"
$pyArgs = @($script, "--mode", $Mode)
if ($Workspace) { $pyArgs += @("--workspace", $Workspace) }
if ($Verify) { $pyArgs += "--verify" }
if ($WithManim) { $pyArgs += "--with-manim" }
if ($Json) { $pyArgs += "--json" }
if ($SkipSkills) { $pyArgs += "--skip-skills" }
if ($SkipTools) { $pyArgs += "--skip-tools" }
if ($SkipMcp) { $pyArgs += "--skip-mcp" }
& python @pyArgs
exit $LASTEXITCODE
