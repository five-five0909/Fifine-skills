#!/usr/bin/env node
// 旧配置迁移：embed-config.json（扁平结构）→ config/config.json（嵌套结构）。
// 两种结构都能直接读取，迁移不是必须的；需确认才写入，不覆盖已有文件。
// 用法：node scripts/migrate-config.mjs [--dry-run] [--yes]
import fs from 'node:fs'
import path from 'node:path'
import readline from 'node:readline/promises'
import { INSTALL_ROOT } from '../lib/shared/paths.mjs'
import { LEGACY_CONFIG_PATH, SHARED_CONFIG_PATH, flattenConfig, readConfigFile } from '../lib/shared/config.mjs'

const argv = process.argv.slice(2)
const dryRun = argv.includes('--dry-run')
const yes = argv.includes('--yes')

// 只搬旧文件里真正写了的字段（undefined 不会写入 JSON），其余继续沿用内置配置。
function toSharedSchema(legacy) {
    const { provider, baseUrl, apiKey, model, rerankModel, batchSize, maxChars, stride } = legacy
    return {
        version: 1,
        embedding: {
            provider, baseUrl, model, rerankModel, batchSize, maxChars, stride,
            apiKeyEnv: legacy.apiKeyEnv ?? (apiKey === undefined ? undefined : 'TRANS_EMBED_API_KEY'),
            local: { dtype: legacy.localDtype, modelPath: legacy.localEmbedder },
        },
        transcript: { autoRefresh: legacy.autoRefresh, autoRefreshMaxChunks: legacy.autoRefreshMaxChunks },
        codeSearch: legacy.codeSearch,
    }
}

async function main() {
    console.log(`安装根目录: ${INSTALL_ROOT}`)
    if (fs.existsSync(SHARED_CONFIG_PATH)) {
        console.log(`已存在新版配置 ${SHARED_CONFIG_PATH}，无需迁移。`)
        return
    }
    if (!fs.existsSync(LEGACY_CONFIG_PATH)) {
        console.log(`未找到旧配置 ${LEGACY_CONFIG_PATH}，也无新配置——首次使用请跑 node scripts/write-config.mjs`)
        return
    }

    const legacy = flattenConfig(readConfigFile(LEGACY_CONFIG_PATH))
    const next = toSharedSchema(legacy)
    if (legacy.apiKey) {
        console.log('⚠ 旧配置里有 apiKey：新文件不写入密钥，迁移后请把它设为环境变量 TRANS_EMBED_API_KEY，否则语义检索不可用。')
    }

    console.log('\n将写入:')
    console.log(`  ${SHARED_CONFIG_PATH}`)
    console.log(JSON.stringify(next, null, 2))

    if (dryRun) { console.log('\n--dry-run：未实际写入'); return }

    if (!yes) {
        const rl = readline.createInterface({ input: process.stdin, output: process.stdout })
        const ans = (await rl.question('\n确认写入？输入 yes 继续: ')).trim()
        rl.close()
        if (ans !== 'yes') { console.log('已取消，未修改任何文件'); return }
    }

    fs.mkdirSync(path.dirname(SHARED_CONFIG_PATH), { recursive: true })
    fs.writeFileSync(SHARED_CONFIG_PATH, JSON.stringify(next, null, 4) + '\n')
    console.log(`✓ 已写入 ${SHARED_CONFIG_PATH}`)
    console.log(`  旧文件 ${LEGACY_CONFIG_PATH} 保留未删除（新文件存在时不再读取它，可自行清理）`)
}

main().catch((e) => { console.error('迁移失败:', e.message); process.exit(1) })
