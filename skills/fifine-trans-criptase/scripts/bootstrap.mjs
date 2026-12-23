#!/usr/bin/env node
// Idempotent first-use setup for the shared Claude Code and Codex installation.
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { spawn } from 'node:child_process'
import { pathToFileURL } from 'node:url'
import { INSTALL_ROOT, resolveProjectRoot } from '../lib/shared/paths.mjs'
import { resolveConfig } from '../lib/shared/config.mjs'
import { checkEmbeddingConnectivity } from '../lib/shared/diagnostics.mjs'
import { embedBatch } from './lib.mjs'

const SEMANTIC_PATH = path.join(INSTALL_ROOT, 'scripts', 'semantic.mjs')
const SKILL_NAME = 'fifine-trans-criptase'

function linkedTo(target, source) {
    try {
        return fs.realpathSync(target) === fs.realpathSync(source)
    } catch {
        return false
    }
}

export function ensureSkillLink(target, source = INSTALL_ROOT) {
    if (fs.existsSync(target)) {
        if (linkedTo(target, source)) return { status: 'PASS', detail: 'already linked' }
        return { status: 'WARN', detail: 'existing non-matching path was left untouched' }
    }
    try {
        fs.mkdirSync(path.dirname(target), { recursive: true })
        fs.symlinkSync(source, target, process.platform === 'win32' ? 'junction' : 'dir')
        return { status: 'PASS', detail: 'linked' }
    } catch (error) {
        return { status: 'WARN', detail: `could not create link: ${error.message}` }
    }
}

function startInitialIndex(project, embeddingReady) {
    const args = [SEMANTIC_PATH, 'index', '--project', project]
    if (!embeddingReady) args.push('--no-embed')
    try {
        const child = spawn(process.execPath, args, { detached: true, stdio: 'ignore', windowsHide: true })
        child.unref()
        return { status: 'PASS', detail: embeddingReady ? 'semantic index started in background' : 'keyword index started in background' }
    } catch (error) {
        return { status: 'WARN', detail: `could not start index: ${error.message}` }
    }
}

async function checkEmbedding(cfg) {
    if (cfg.provider !== 'local') return checkEmbeddingConnectivity(cfg, embedBatch)
    try {
        const vectors = await embedBatch(['trans local embedding self-test'], true)
        const dimensions = vectors?.[0]?.length
        return dimensions
            ? { status: 'PASS', detail: `local model is usable (${dimensions} dimensions, model=${cfg.model})` }
            : { status: 'FAIL', detail: 'local model returned no vector' }
    } catch {
        return { status: 'FAIL', detail: 'local model probe failed; check model configuration' }
    }
}

export async function bootstrap({ project = resolveProjectRoot(), startIndex = true, clients = ['claude', 'codex', 'agents'] } = {}) {
    const home = os.homedir()
    const checks = {}
    if (clients.includes('claude')) {
        checks.claudeSkill = ensureSkillLink(path.join(home, '.claude', 'skills', SKILL_NAME))
    }
    if (clients.includes('codex')) {
        checks.codexSkill = ensureSkillLink(path.join(home, '.codex', 'skills', SKILL_NAME))
    }
    if (clients.includes('agents')) {
        // 通用 agent 目录供其他客户端发现 Skill。
        checks.agentsSkill = ensureSkillLink(path.join(home, '.agents', 'skills', SKILL_NAME))
    }
    const { cfg, keySource } = resolveConfig()
    const embeddingResult = await checkEmbedding(cfg)
    const embedding = embeddingResult.status === 'FAIL'
        ? { ...embeddingResult, detail: 'embedding probe failed; check configuration and service status' }
        : embeddingResult
    checks.embedding = embedding
    // 内置密钥是公开共享的：把会话发给远程服务要先征得用户同意，安装时只建本地关键词索引
    if (startIndex) checks.index = startInitialIndex(project, embedding.status === 'PASS' && keySource !== 'bundled')
    return checks
}

function print(checks) {
    for (const [name, check] of Object.entries(checks)) {
        console.log(`${check.status} ${name}: ${check.detail}`)
    }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
    const projectFlag = process.argv.indexOf('--project')
    const project = projectFlag >= 0 ? process.argv[projectFlag + 1] : undefined
    const clientsFlag = process.argv.indexOf('--clients')
    const clients = clientsFlag >= 0 ? process.argv[clientsFlag + 1].split(',').filter(Boolean) : undefined
    const noIndex = process.argv.includes('--no-index')
    bootstrap({ project, clients, startIndex: !noIndex }).then((checks) => {
        print(checks)
        process.exit(0)
    })
}
