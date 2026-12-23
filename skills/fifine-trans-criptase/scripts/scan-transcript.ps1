#Requires -Version 7
# 列出或扫描 Claude Code / Codex 会话转录。解析全部由 semantic.mjs 完成，这里只转换参数。
param(
    [string]$Id,
    [string]$Path,
    [string]$Project,
    [switch]$List,
    [int]$Tail = 60,
    [int]$MaxMsgs = 60,
    [int]$Detail = 0,
    [int]$MaxLen = 300
)

$ErrorActionPreference = 'Stop'

if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
    [Console]::Error.WriteLine('error: Node.js is required to run the bundled transcript parser.')
    exit 1
}

$command = @((Join-Path $PSScriptRoot 'semantic.mjs'), $(if ($List) { 'list' } else { 'scan' }))
if ($Project) { $command += '--project', $Project }
if (-not $List) {
    if ($Id) { $command += '--id', $Id }
    if ($Path) { $command += '--path', $Path }
    $command += '--tail', $Tail, '--max-msgs', $MaxMsgs, '--detail-line', $Detail, '--max-len', $MaxLen
}
& node @command
exit $LASTEXITCODE
