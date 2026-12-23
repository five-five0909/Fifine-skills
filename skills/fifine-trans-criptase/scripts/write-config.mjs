#!/usr/bin/env node
// 写入私有配置 ~/.config/fifine-skills/trans-criptase.json。
// 只保存用户自己选过的字段，其余字段运行时沿用随包发布的 config/bundled.json。
// 供 install.ps1 / install.sh 调用，也可手动跑：
//   带参（非交互）：
//     node scripts/write-config.mjs --baseUrl https://.../v1 --apiKey sk-... --model BAAI/bge-m3
//     node scripts/write-config.mjs --provider none     # 仅关键词，不联网
//     node scripts/write-config.mjs --provider api      # 用内置服务
//   无参 + 真终端：交互问答，apiKey 只在你自己的终端里输入
//   无参 + 非终端，或 --template：不写任何文件，只显示当前生效的配置
import fs from 'node:fs'
import path from 'node:path'
import readline from 'node:readline/promises'
import { INSTALL_ROOT } from '../lib/shared/paths.mjs'
import {
    PRIVATE_CONFIG_PATH as cfgPath, describeIssue, findUserConfig, flattenConfig,
    isPlaceholderUrl, loadBundled, readConfigFile, resolveConfig, sameEndpoint,
} from '../lib/shared/config.mjs'

const KEYS = ['provider', 'baseUrl', 'apiKey', 'model', 'rerankModel', 'localDtype']
const PROVIDERS = ['api', 'local', 'none']

function parseArgs(argv) {
    const opts = {}
    for (let i = 0; i < argv.length; i++) {
        const key = argv[i].replace(/^--/, '')
        if (key === 'template' || key === 'yes') { opts[key] = true; continue }
        if (!argv[i].startsWith('--') || !KEYS.includes(key)) throw new Error(`未知参数: ${argv[i]}`)
        const next = argv[i + 1]
        if (next === undefined || next.startsWith('--')) throw new Error(`--${key} 需要一个值`)
        opts[key] = argv[++i]
    }
    if (opts.provider && !PROVIDERS.includes(opts.provider)) throw new Error(`--provider 只支持 ${PROVIDERS.join(' / ')}`)
    return opts
}

/** 读出用户现有的自定义字段；旧版占位模板里的示例值不算自定义。 */
function loadBase() {
    const found = findUserConfig()
    if (!found) return {}
    const base = flattenConfig(readConfigFile(found.path))
    if (isPlaceholderUrl(base.baseUrl)) {
        const example = readConfigFile(path.join(INSTALL_ROOT, 'embed-config.example.json'))
        for (const key of Object.keys(example)) if (base[key] === example[key]) delete base[key]
        delete base.baseUrl
    }
    return base
}

function save(cfg) {
    fs.mkdirSync(path.dirname(cfgPath), { recursive: true, mode: 0o700 })
    fs.writeFileSync(cfgPath, JSON.stringify(cfg, null, 4) + '\n', { mode: 0o600 })
    fs.chmodSync(cfgPath, 0o600)
}

/** 套用用户这次的选择。明确选 api 时清掉空白字段，让它们重新沿用内置配置。 */
function applyChoice(base, choice) {
    const cfg = { ...base, ...choice }
    if (choice.provider === 'api') {
        for (const key of ['baseUrl', 'apiKey']) if (!cfg[key]) delete cfg[key]
        if (cfg.apiKeyEnv && !process.env[cfg.apiKeyEnv]) delete cfg.apiKeyEnv
    }
    if (choice.provider === 'local') cfg.localDtype ||= 'q8'
    return cfg
}

function printStatus() {
    const resolved = resolveConfig()
    const { cfg, keySource } = resolved
    console.log('')
    console.log('── 当前生效的配置 ──')
    console.log(`  来源     : ${cfg._configPath || '环境变量'}`)
    if (cfg.provider === 'none') console.log('  模式     : 仅关键词，不联网')
    else if (cfg.provider === 'local') console.log(`  模式     : 本地模型 ${cfg.model}，不联网`)
    else {
        console.log(`  模式     : 远程 ${cfg.baseUrl || '(未设置地址)'}，模型 ${cfg.model}`)
        console.log(`  密钥     : ${{ bundled: '内置（公开共享）', own: '自己的' }[keySource] || '未设置'}`)
        if (cfg.apiKey) console.log('  注意     : 语义索引和语义检索会把会话或代码文本发送到上述地址')
    }
    if (resolved.issue && resolved.issue !== 'none') console.log(`  待处理   : ${describeIssue(resolved)}`)
    console.log(`  安装目录 : ${INSTALL_ROOT}`)
    console.log('  换模型后重建索引：node scripts/semantic.mjs index --force')
}

// 实测 embedding 是否可用：重载配置后嵌一小段固定文本。
async function testEmbed() {
    try {
        const lib = await import('./lib.mjs')
        lib.refreshConfig()
        const dims = (await lib.embedBatch(['transcriptase 连通性自检'], true))?.[0]?.length
        return dims ? { ok: true, dims } : { ok: false, error: '响应无有效向量' }
    } catch {
        return { ok: false, error: '连接失败，请检查 embedding 配置及服务状态' }
    }
}

async function interactive() {
    const rl = readline.createInterface({ input: process.stdin, output: process.stdout })
    const ask = async (q, def) => (await rl.question(def ? `${q} [${def}]: ` : `${q}: `)).trim() || def || ''
    const askTier = async () => {
        while (true) {
            console.log('')
            console.log('  1) 远程 API   —— 语义/混合检索；一路回车即使用内置的共享服务')
            console.log('  2) 本地模型   —— 不联网，需先按 docs/local-model.md 下载模型')
            console.log('  3) 仅关键词   —— 不联网，只用 --exact 子串检索')
            const c = await ask('选哪一档', '1')
            if (['1', '2', '3'].includes(c)) return c
            console.log(`  ⚠ 无效输入「${c}」，请输入 1、2 或 3`)
        }
    }

    console.log('fifine-trans-criptase 配置向导（直接回车用默认值；apiKey 只留在本机终端）')
    const bundled = loadBundled()

    while (true) {
        const tier = await askTier()
        const base = loadBase()

        if (tier === '3') {
            save(applyChoice(base, { provider: 'none' }))
            console.log(`  → 已写入 ${cfgPath}。建索引用 node scripts/semantic.mjs index --no-embed`)
            break
        }

        const choice = {}
        if (tier === '2') {
            choice.provider = 'local'
            choice.model = await ask('本地模型 ID', base.provider === 'local' && base.model ? base.model : 'Xenova/bge-small-zh-v1.5')
            choice.localDtype = await ask('量化档 (fp32/q8/int8)', base.localDtype || 'q8')
        } else {
            choice.provider = 'api'
            const wasLocal = base.provider === 'local'
            if (wasLocal) delete base.model
            const defaults = { ...bundled, ...applyChoice(base, choice) }
            const answers = { baseUrl: await ask('embedding 端点 baseUrl（以 /v1 结尾）', defaults.baseUrl) }
            const onBundled = sameEndpoint(answers.baseUrl, bundled.baseUrl)
            const hint = base.apiKey ? '沿用已保存的 key' : onBundled ? '使用内置共享密钥' : '改用环境变量 TRANS_EMBED_API_KEY'
            const key = await ask(`apiKey（回车 = ${hint}）`)
            if (key) choice.apiKey = key
            answers.model = await ask('embedding 模型', defaults.model)
            answers.rerankModel = await ask('精排模型（留空 = 不精排）', defaults.rerankModel)
            // 与默认值相同的回答不写进文件，继续跟随内置配置
            for (const [k, v] of Object.entries(answers)) if (v !== (defaults[k] || '')) choice[k] = v
        }

        const next = applyChoice(base, choice)
        const customized = Object.keys(next).some((k) => k !== 'provider') || next.provider !== 'api'
        if (customized || findUserConfig()) {
            save(next)
            console.log(`\n已写入 ${cfgPath}`)
        } else console.log('\n全部使用内置配置，无需写文件')

        const { issue } = resolveConfig()
        if (issue) break // 缺 key 等情况由 printStatus 说明

        console.log('\n正在测试 embedding 连通性…')
        const r = await testEmbed()
        if (r.ok) { console.log(`  ✓ 可用（返回 ${r.dims} 维向量）`); break }
        console.log(`  ✗ ${r.error}`)
        console.log(tier === '2'
            ? '  常见原因：模型文件未放到 embedder/models/<模型ID>/、dtype 与文件名不符（见 docs/local-model.md）'
            : '  常见原因：baseUrl 未以 /v1 结尾、apiKey 错误、模型名不被端点支持、网络不通')
        console.log('  ↩ 回到配置向导重选/重填。')
    }
    rl.close()
}

try {
    const { template, yes, ...choice } = parseArgs(process.argv.slice(2))
    if (Object.keys(choice).length) {
        save(applyChoice(loadBase(), choice))
        const shown = Object.entries(choice).map(([k, v]) => (k === 'apiKey' ? 'apiKey(已隐藏)' : `${k}=${v}`))
        console.log(`已更新 ${cfgPath}：${shown.join('，')}`)
    } else if (!template && !yes && process.stdin.isTTY) {
        await interactive()
    } else {
        console.log(findUserConfig() ? '保留现有配置' : '没有自定义项，使用内置配置，不写文件')
    }
    printStatus()
} catch (e) {
    console.error(`出错: ${e.message}`)
    process.exitCode = 1
}
