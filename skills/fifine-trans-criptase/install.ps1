#Requires -Version 7
<#
fifine-trans-criptase 安装器：Claude Code + Codex CLI（与 install.sh 行为一致）。
不复制文件，只在各客户端的 skills 目录创建指向本目录的链接。

用法：
  .\install.ps1                                     # 两个客户端都装，默认用 Mistral，密钥需自己配置
  .\install.ps1 -Clients claude
  .\install.ps1 -BaseUrl https://api.mistral.ai/v1 -ApiKey sk-xxx -Model mistral-embed
  .\install.ps1 -Provider local -Model Xenova/bge-small-zh-v1.5 -LocalDtype q8
  .\install.ps1 -SkipIndex                          # 不在后台建初始索引
  .\install.ps1 -ExactOnly                          # 仅关键词，不联网
#>
[CmdletBinding()] # 让拼错的参数直接报错，而不是被忽略
param(
    [string[]]$Clients = @('claude', 'codex'),
    [ValidateSet('api', 'local', 'none')][string]$Provider,
    [string]$BaseUrl,
    [string]$ApiKey,
    [string]$Model,
    [string]$RerankModel,
    [string]$LocalDtype,
    [switch]$SkipIndex,
    [switch]$ExactOnly
)
$ErrorActionPreference = 'Stop'
$skillDir = $PSScriptRoot
$name = 'fifine-trans-criptase'
$Clients = $Clients -split ','

Write-Host "$name 安装器 —— 共享源目录: $skillDir" -ForegroundColor Cyan

# 目录链接返回链接项，普通目录或不存在返回 $null。用 Get-Item 而不是 Test-Path，才能看到目标已删除的链接。
function Get-SkillLink {
    param([string]$Path)
    $item = Get-Item $Path -Force -ErrorAction SilentlyContinue
    if ($item -and $item.LinkType -in 'Junction', 'SymbolicLink') { $item }
}

function New-SkillLink {
    param([string]$SkillsDir)
    New-Item -ItemType Directory -Force -Path $SkillsDir | Out-Null
    $target = Join-Path $SkillsDir $name
    # 旧版把链接命名为 trans；只清理指向本目录的那个
    $old = Get-SkillLink (Join-Path $SkillsDir 'trans')
    if ($old -and @($old.Target)[0] -eq $skillDir) {
        $old.Delete()
        Write-Host "  ✓ 已移除旧名称链接: $($old.FullName)" -ForegroundColor Green
    }
    $link = Get-SkillLink $target
    if ($target -eq $skillDir -or ($link -and @($link.Target)[0] -eq $skillDir)) {
        Write-Host "  = 已就位: $target" -ForegroundColor DarkGray
        return
    }
    if ($link) {
        Write-Host "  ⚠ $target 指向别处 ($(@($link.Target)[0]))，改为指向当前目录" -ForegroundColor Yellow
        $link.Delete()
    } elseif (Test-Path $target) {
        Write-Host "  ⚠ $target 已存在且是普通目录，跳过，不覆盖" -ForegroundColor Yellow
        return
    }
    $type = if ($IsWindows) { 'Junction' } else { 'SymbolicLink' }
    New-Item -ItemType $type -Path $target -Target $skillDir | Out-Null
    Write-Host "  ✓ 创建链接: $target -> $skillDir" -ForegroundColor Green
}

# 1. 配置：没有自定义参数时不写文件，直接用默认配置
$cfgArgs = @()
if ($ExactOnly) {
    $cfgArgs = @('--provider', 'none')
} else {
    foreach ($p in @(
            @('provider', $Provider), @('baseUrl', $BaseUrl), @('apiKey', $ApiKey),
            @('model', $Model), @('rerankModel', $RerankModel), @('localDtype', $LocalDtype))) {
        if ($p[1]) { $cfgArgs += "--$($p[0])"; $cfgArgs += $p[1] }
    }
}
node (Join-Path $skillDir 'scripts' 'write-config.mjs') @cfgArgs
if ($LASTEXITCODE) { exit $LASTEXITCODE }

# 2. 逐客户端创建链接
foreach ($c in $Clients) {
    switch ($c) {
        'claude' {
            Write-Host "`n[Claude Code]"
            New-SkillLink (Join-Path $HOME '.claude' 'skills')
        }
        'codex' {
            Write-Host "`n[Codex CLI]"
            New-SkillLink (Join-Path $HOME '.codex' 'skills')
            New-SkillLink (Join-Path $HOME '.agents' 'skills') # 通用 agent 目录，部分客户端从这里发现 skill
        }
        default { Write-Host "未知客户端: $c（支持 claude / codex）" -ForegroundColor Yellow }
    }
}

# 3. 自检并按需在后台建初始索引
$bootstrapArgs = @((Join-Path $skillDir 'scripts' 'bootstrap.mjs'), '--clients', ($Clients -join ','))
if ($SkipIndex) { $bootstrapArgs += '--no-index' }
Write-Host ''
node @bootstrapArgs
if ($LASTEXITCODE) { exit $LASTEXITCODE }

Write-Host "`n── 安装完成 ──" -ForegroundColor Cyan
Write-Host "  验证 : node `"$(Join-Path $skillDir 'scripts' 'doctor.mjs')`""
Write-Host "  卸载 : & `"$(Join-Path $skillDir 'uninstall.ps1')`"（加 -Purge 连索引和配置一起删）"
