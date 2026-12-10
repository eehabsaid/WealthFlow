# Starts the local model server inside WSL (Windows PowerShell). Leave this window open while you use the model.
#   .\ai\local_server\start.ps1 -Config D:\AI-Models\server.json
#   .\ai\local_server\start.ps1 -Config D:\AI-Models\server.json -Python /home/me/train-env/bin/python -Distro Ubuntu
param(
    [Parameter(Mandatory = $true)][string]$Config,
    [string]$Python = "python3",   # the Python of the environment that has torch, transformers, peft and bitsandbytes (the training one)
    [string]$Distro = ""           # empty = the default WSL system
)
$ErrorActionPreference = "Stop"
$repo = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$cfg = (Resolve-Path $Config).Path
$wsl = @()
if ($Distro) { $wsl += @("-d", $Distro) }
# `--cd` takes the Windows folder; the config path is converted by wslpath. No shell sees the command, so nothing gets expanded.
$cfgWsl = (& wsl.exe @wsl -- wslpath -a $cfg).Trim()
Write-Host "Starting the local model server (Ctrl+C to stop)..."
& wsl.exe @wsl --cd $repo -- $Python -m ai.local_server --config $cfgWsl
exit $LASTEXITCODE
