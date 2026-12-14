$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    $uvBin = Join-Path $env:USERPROFILE '.local\bin'
    $env:Path = "$uvBin;$env:Path"
}

uv sync
uv run bot.py
