#!/usr/bin/env node
// trans 统一诊断：Node/配置/embedding 连通性/转录索引/代码索引/Skill 链接/锁文件/目录权限。
// 用法：node scripts/doctor.mjs   （或 node scripts/semantic.mjs doctor）
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { pathToFileURL } from 'node:url'
import { INSTALL_ROOT } from '../lib/shared/paths.mjs'
import { loadSharedConfig } from '../lib/shared/config.mjs'
import {
    checkNodeVersion, checkConfigFile, checkApiKeyPresence, checkEmbeddingConnectivity,
    checkDirWritable, checkCliPresence, checkLockLeftovers, summarize,
} from '../lib/shared/diagnostics.mjs'
import { embedBatch, INDEX_ROOT, statusLines } from './lib.mjs'
import { CODE_INDEX_ROOT } from '../lib/code-search/indexer.mjs'

function checkSkillInstall(label, skillsDir) {
    const target = path.join(skillsDir, 'fifine-trans-criptase')
    if (fs.existsSync(path.join(target, 'SKILL.md'))) {
        const linked = fs.lstatSync(target).isSymbolicLink()
        return { name: label, status: 'PASS', detail: linked ? `${target} → ${fs.realpathSync(target)}` : `${target}（直接安装）` }
    }
    const old = path.join(skillsDir, 'trans')
    if (fs.existsSync(path.join(old, 'SKILL.md'))) return { name: label, status: 'WARN', detail: `仍在使用旧名称 ${old}，重跑安装脚本可更新` }
    return { name: label, status: 'WARN', detail: `未安装: ${target}` }
}

function checkTranscriptIndex() {
    const lines = statusLines()
    if (lines[0] === '尚无任何索引') return { name: '转录索引', status: 'WARN', detail: '尚无任何索引（运行 node scripts/semantic.mjs index --all 或等待 SessionEnd 后台建索引）' }
    return { name: '转录索引', status: 'PASS', detail: `${lines.length / 2} 个项目已建索引` }
}

export async function run() {
    const cfg = loadSharedConfig()
    const home = os.homedir()

    const checks = [
        checkNodeVersion(),
        checkConfigFile(),
        checkApiKeyPresence(cfg),
        await checkEmbeddingConnectivity(cfg, embedBatch).then((check) => check.status === 'FAIL'
            ? { ...check, detail: '连接失败，请检查 embedding 配置及服务状态' }
            : check),
        checkTranscriptIndex(),
        checkDirWritable('转录索引目录', INDEX_ROOT),
        checkDirWritable('代码索引目录', CODE_INDEX_ROOT),
        checkSkillInstall('Claude Skill', path.join(home, '.claude', 'skills')),
        checkSkillInstall('Codex Skill', path.join(home, '.codex', 'skills')),
        checkSkillInstall('通用 Agents Skill', path.join(home, '.agents', 'skills')),
        checkCliPresence('Claude CLI', 'claude'),
        checkCliPresence('Codex CLI', 'codex'),
        checkLockLeftovers('锁文件残留', collectLockFiles()),
    ]

    const result = summarize(checks)
    printReport(cfg, result)
    return result
}

function collectLockFiles() {
    const out = []
    for (const root of [INDEX_ROOT, CODE_INDEX_ROOT]) {
        if (!fs.existsSync(root)) continue
        for (const enc of fs.readdirSync(root)) {
            const lockPath = path.join(root, enc, 'state.json.lock')
            if (fs.existsSync(lockPath)) out.push(lockPath)
        }
    }
    return out
}

function printReport(cfg, result) {
    console.log(`\ntrans doctor — 安装根目录: ${INSTALL_ROOT}\n`)
    console.log('配置摘要:', JSON.stringify({ provider: cfg.provider, model: cfg.model, rerankModel: cfg.rerankModel, apiKey: cfg.apiKey ? '已设置' : '未设置' }))
    console.log('')
    for (const c of result.checks) {
        const icon = { PASS: '✓', WARN: '⚠', FAIL: '✗', SKIP: '○' }[c.status] || '?'
        console.log(`  ${icon} [${c.status}] ${c.name}${c.detail ? '  — ' + c.detail : ''}`)
    }
    console.log(`\n总体状态: ${result.overall}（FAIL ${result.failCount}，WARN ${result.warnCount}）`)
    if (result.overall !== 'PASS') {
        console.log('\n常见修复:')
        console.log('  embedding 未配好  → 按上面「配置文件」一行处理；不想联网：node scripts/write-config.mjs --provider none')
        console.log('  Skill 未安装     → 重跑 install.ps1 / install.sh')
    }
    console.log('')
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
    run().then((r) => process.exit(r.overall === 'FAIL' ? 1 : 0))
}
