#Requires -Version 7
<#
fifine-trans-criptase 卸载器（与 uninstall.sh 行为一致）。
默认只移除 skill 链接（包括旧名称 trans），保留配置与索引；-Purge 会列出配置和索引路径，确认后删除。

用法：
  .\uninstall.ps1 [-Clients claude,codex] [-Purge]
#>
[CmdletBinding()] # 让拼错的参数直接报错，而不是被忽略
param(
    [string[]]$Clients = @('claude', 'codex'),
    [switch]$Purge
)
$ErrorActionPreference = 'Stop'
$skillDir = $PSScriptRoot
$name = 'fifine-trans-criptase'
$Clients = $Clients -split ','

# 链接是否属于本 skill：指向本目录、目标的 SKILL.md 同名，或目标目录名是本 skill 的新旧目录名（目标可能已被删除）
function Test-OurLink {
    param($Item)
    $dest = @($Item.Target)[0]
    if ($dest -eq $skillDir) { return $true }
    $skillMd = Join-Path $Item.FullName 'SKILL.md'
    if ((Test-Path $skillMd) -and (Select-String -Path $skillMd -Pattern "^name: *$name *$" -Quiet)) { return $true }
    return (Split-Path $dest -Leaf) -in $name, 'trans-criptase'
}

function Remove-SkillLink {
    param([string]$SkillsDir)
    foreach ($leaf in $name, 'trans') {
        $target = Join-Path $SkillsDir $leaf
        # 用 Get-Item 而不是 Test-Path，才能看到目标已删除的链接
        $item = Get-Item $target -Force -ErrorAction SilentlyContinue
        if ($item -and $item.LinkType -in 'Junction', 'SymbolicLink') {
            if (Test-OurLink $item) {
                $item.Delete() # 只删链接本身，不碰目标目录
                Write-Host "  ✓ 已移除链接: $target" -ForegroundColor Green
            } else {
                Write-Host "  ⚠ $target 指向其他内容，跳过" -ForegroundColor Yellow
            }
        } elseif ($leaf -eq 'trans') {
            # 没有旧名称链接，无需提示
        } elseif ($item) {
            Write-Host "  ⚠ $target 是普通目录，不是链接，跳过，不删除" -ForegroundColor Yellow
        } else {
            Write-Host "  = 不存在，跳过: $target" -ForegroundColor DarkGray
        }
    }
}

foreach ($c in $Clients) {
    switch ($c) {
        'claude' {
            Write-Host "`n[Claude Code]"
            Remove-SkillLink (Join-Path $HOME '.claude' 'skills')
        }
        'codex' {
            Write-Host "`n[Codex CLI]"
            Remove-SkillLink (Join-Path $HOME '.codex' 'skills')
            Remove-SkillLink (Join-Path $HOME '.agents' 'skills')
        }
        default { Write-Host "未知客户端: $c（支持 claude / codex）" -ForegroundColor Yellow }
    }
}

Write-Host ''
if (-not $Purge) {
    Write-Host '配置与索引数据已保留。如需一起删除，加 -Purge。'
    exit 0
}

$targets = @(
    (Join-Path $HOME '.config' 'fifine-skills' 'trans-criptase.json'),
    (Join-Path $skillDir 'embed-config.json'),
    (Join-Path $skillDir 'config' 'config.json'),
    (Join-Path $skillDir 'index'),
    (Join-Path $skillDir 'data')
) | Where-Object { Test-Path $_ }
if (-not $targets) {
    Write-Host '-Purge：没有发现配置或索引数据，无需清理'
    exit 0
}
Write-Host '-Purge：将删除以下路径（配置和索引数据）：' -ForegroundColor Yellow
$targets | ForEach-Object { Write-Host "  - $_" }
if ((Read-Host '确认删除？输入 yes 继续') -eq 'yes') {
    $targets | ForEach-Object { Remove-Item $_ -Recurse -Force }
    Write-Host '  ✓ 已清理' -ForegroundColor Green
} else {
    Write-Host '  已取消，未删除任何数据'
}
