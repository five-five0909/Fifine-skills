// 共享配置层：lib.mjs（会话续接）与 lib/code-search/*（代码检索）都从这里取配置。
//
// 1. 取第一个存在的用户配置：私有 ~/.config/… → config/config.json → embed-config.json。
//    扁平结构与嵌套结构（embedding.* / transcript.*）放在哪个位置都能识别。
// 2. 用户没写的字段沿用随包发布的 config/bundled.json，再由 TRANS_* 环境变量覆盖。
// 3. 安全边界：
//    - 内置密钥只发给内置 baseUrl；
//    - 任一处写了 provider "none"（仅关键词）就不联网，其他环境变量也不能把它重新打开；
//    - 配置文件读不懂时按 "none" 处理，不猜用户本意。
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { INSTALL_ROOT } from './paths.mjs'

export const LEGACY_CONFIG_PATH = path.join(INSTALL_ROOT, 'embed-config.json')
export const SHARED_CONFIG_PATH = path.join(INSTALL_ROOT, 'config', 'config.json')
export const PRIVATE_CONFIG_PATH = path.join(os.homedir(), '.config', 'fifine-skills', 'trans-criptase.json')
export const BUNDLED_CONFIG_PATH = path.join(INSTALL_ROOT, 'config', 'bundled.json')

const USER_CONFIGS = [
    ['private', PRIVATE_CONFIG_PATH],
    ['shared', SHARED_CONFIG_PATH],
    ['legacy', LEGACY_CONFIG_PATH],
]

const PRIVATE_ENV_PATHS = [
    process.env.FIFINE_SKILLS_ENV || '',
    path.join(os.homedir(), '.config', 'fifine-skills', 'secrets.env'),
    path.join(os.homedir(), '.config', 'fifine-skills', 'fifine-trans-criptase.env'),
]

function parseEnvValue(value) {
    let v = value.trim()
    if ((v.startsWith('"') && v.endsWith('"')) || (v.startsWith("'") && v.endsWith("'"))) {
        v = v.slice(1, -1)
    }
    return v.replace(/\\n/g, '\n')
}

function loadPrivateEnv() {
    for (const envPath of PRIVATE_ENV_PATHS) {
        if (!envPath || !fs.existsSync(envPath)) continue
        const body = fs.readFileSync(envPath, 'utf8')
        for (const rawLine of body.split(/\r?\n/)) {
            const line = rawLine.trim()
            if (!line || line.startsWith('#')) continue
            const match = line.match(/^(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)=(.*)$/)
            if (!match) continue
            const [, key, rawValue] = match
            if (process.env[key] === undefined) process.env[key] = parseEnvValue(rawValue)
        }
    }
}

loadPrivateEnv()

const isObject = (v) => !!v && typeof v === 'object' && !Array.isArray(v)

/** 读 JSON 对象；读不懂就抛错并指出文件。不附带原始报错，因为它可能带出文件里的密钥片段。 */
export function readConfigFile(file) {
    let text
    try { text = fs.readFileSync(file, 'utf8').replace(/^\uFEFF/, '') } catch (e) {
        throw new Error(`配置文件无法读取（${e.code}）: ${file}`)
    }
    let value
    try { value = JSON.parse(text) } catch (e) {
        const pos = String(e.message).match(/position (\d+)/)
        const where = pos ? `，第 ${text.slice(0, Number(pos[1])).split('\n').length} 行附近` : ''
        throw new Error(`配置文件不是合法 JSON${where}: ${file}`)
    }
    if (!isObject(value)) throw new Error(`配置文件内容应为 JSON 对象: ${file}`)
    return value
}

/** 当前生效的用户配置文件（没有则为 null）。 */
export function findUserConfig() {
    const hit = USER_CONFIGS.find(([, file]) => fs.existsSync(file))
    return hit ? { source: hit[0], path: hit[1] } : null
}

/** 把两种结构统一成扁平字段，只保留文件里真正写了的字段。 */
export function flattenConfig(raw) {
    const embedding = isObject(raw.embedding) ? raw.embedding : {}
    const transcript = isObject(raw.transcript) ? raw.transcript : {}
    const out = {}
    const take = (key, ...values) => {
        const value = values.find((v) => v !== undefined)
        if (value !== undefined) out[key] = value
    }
    for (const key of ['provider', 'baseUrl', 'apiKey', 'apiKeyEnv', 'model', 'rerankModel', 'batchSize', 'maxChars', 'stride']) {
        take(key, embedding[key], raw[key])
    }
    take('localEmbedder', embedding.local?.modelPath, raw.localEmbedder)
    take('localDtype', embedding.local?.dtype, raw.localDtype)
    take('autoRefresh', transcript.autoRefresh, raw.autoRefresh)
    take('autoRefreshMaxChunks', transcript.autoRefreshMaxChunks, raw.autoRefreshMaxChunks)
    if (isObject(raw.codeSearch)) out.codeSearch = raw.codeSearch
    return out
}

const DEFAULT_CODE_SEARCH = {
    enabled: true,
    defaultMode: 'hybrid',
    indexPath: './data/code-index',
    maxFileSizeBytes: 2097152,
    ignore: { useGitignore: true, extra: [] },
    security: { allowedRoots: [] },
}

const mergeCodeSearch = (user = {}) => ({
    ...DEFAULT_CODE_SEARCH,
    ...user,
    ignore: { ...DEFAULT_CODE_SEARCH.ignore, ...user.ignore },
    security: { ...DEFAULT_CODE_SEARCH.security, ...user.security },
})

function parseUrl(value) {
    try { return new URL(value) } catch { return null }
}

/** 两个地址是否是同一个端点（忽略末尾斜杠和主机名大小写）。 */
export function sameEndpoint(a, b) {
    const [x, y] = [parseUrl(a), parseUrl(b)]
    return !!x && !!y && x.href.replace(/\/+$/, '') === y.href.replace(/\/+$/, '')
}

function isMistral(value) {
    const url = parseUrl(value)
    return url?.protocol === 'https:' && url.hostname === 'api.mistral.ai'
}

/** 旧版安装脚本写出的模板地址，不是真实服务。 */
export const isPlaceholderUrl = (value) => parseUrl(value)?.hostname === 'your-openai-compatible-endpoint'

export function loadBundled() {
    if (!fs.existsSync(BUNDLED_CONFIG_PATH)) return {}
    const raw = readConfigFile(BUNDLED_CONFIG_PATH)
    // apiKeyBase64 是旧版字段
    const apiKey = raw.apiKey || Buffer.from(raw.apiKeyBase64 || '', 'base64').toString('utf8')
    return { ...flattenConfig(raw), apiKey }
}

const normalizeProvider = (value) => String(value || '').trim().toLowerCase()

/**
 * 解析最终配置。
 * issue 说明为什么没有可用的远程服务：broken | none | placeholder | custom-url-no-key | no-key | null；
 * keySource：own | bundled | ''。
 */
export function resolveConfig() {
    const env = process.env
    const found = findUserConfig()
    let bundled = {}
    let user = {}
    let error = ''
    try {
        bundled = loadBundled()
        if (found) user = flattenConfig(readConfigFile(found.path))
    } catch (e) {
        error = e.message
    }

    const providers = [error ? 'none' : '', env.TRANS_EMBED_PROVIDER, user.provider, bundled.provider].map(normalizeProvider)
    // 只看用户自己的选择：错误、环境变量、用户配置里任一为 none 即为 none
    const provider = providers.slice(0, 3).includes('none') ? 'none' : providers.find(Boolean) || 'api'
    const remote = provider !== 'none' && provider !== 'local'

    const wantedUrl = env.TRANS_EMBED_BASE_URL || (user.baseUrl ?? bundled.baseUrl) || ''
    const placeholder = isPlaceholderUrl(wantedUrl)
    const baseUrl = remote && !placeholder ? wantedUrl : ''
    const onBundledUrl = sameEndpoint(baseUrl, bundled.baseUrl)

    let apiKey = ''
    let keySource = ''
    if (baseUrl) {
        const fileKey = (user.apiKeyEnv && env[user.apiKeyEnv]) || user.apiKey
        apiKey = env.TRANS_EMBED_API_KEY || fileKey || (isMistral(baseUrl) && env.MISTRAL_API_KEY) || ''
        // 配置里写了 apiKey（哪怕是空串）或 apiKeyEnv，就表示要用自己的 key，不悄悄换成内置的
        if (!apiKey && onBundledUrl && user.apiKey === undefined && user.apiKeyEnv === undefined) apiKey = bundled.apiKey || ''
        if (apiKey && apiKey === bundled.apiKey) {
            // 内置 key 被抄进用户配置或环境变量时，同样不许发往别的地址
            if (!onBundledUrl) apiKey = ''
            keySource = apiKey ? 'bundled' : ''
        } else if (apiKey) keySource = 'own'
    }

    let issue = null
    if (error) issue = 'broken'
    else if (provider === 'none') issue = 'none'
    else if (remote && placeholder) issue = 'placeholder'
    else if (remote && !apiKey) issue = baseUrl && !onBundledUrl ? 'custom-url-no-key' : 'no-key'

    const cfg = {
        provider,
        localEmbedder: env.TRANS_LOCAL_EMBEDDER || user.localEmbedder || (provider === 'local' ? 'embedder/embedder.mjs' : ''),
        localDtype: user.localDtype || 'fp32',
        baseUrl,
        apiKey,
        // 内置模型是远程服务的模型，本地档不沿用
        model: env.TRANS_EMBED_MODEL || user.model || (provider !== 'local' && bundled.model) || 'BAAI/bge-m3',
        rerankModel: remote ? env.TRANS_RERANK_MODEL || (user.rerankModel ?? bundled.rerankModel) || '' : '',
        batchSize: user.batchSize || bundled.batchSize || 32,
        maxChars: user.maxChars || bundled.maxChars || 800,
        stride: user.stride || bundled.stride || 720,
        autoRefresh: (user.autoRefresh ?? bundled.autoRefresh) !== false,
        autoRefreshMaxChunks: user.autoRefreshMaxChunks || bundled.autoRefreshMaxChunks || 300,
        codeSearch: mergeCodeSearch(user.codeSearch),
        _configPath: found?.path || (fs.existsSync(BUNDLED_CONFIG_PATH) ? BUNDLED_CONFIG_PATH : null),
        _source: found?.source || (fs.existsSync(BUNDLED_CONFIG_PATH) ? 'bundled' : 'none'),
    }
    return { cfg, issue, error, keySource }
}

const WRITER = 'node scripts/write-config.mjs'

/** 把 issue 翻译成给用户看的处理办法；没有问题时返回空串。 */
export function describeIssue({ cfg, issue, error } = resolveConfig()) {
    switch (issue) {
        case 'broken': return `${error}；修好之前不联网，只能精确检索`
        case 'none': return '已选择仅关键词，不会联网'
        case 'placeholder': return `${cfg._configPath} 是旧版生成的占位模板，没有可用地址，当前不联网。要用内置服务：${WRITER} --provider api；只用关键词：${WRITER} --provider none`
        case 'custom-url-no-key': return `embedding 地址已改为自定义地址，但没有提供自己的 API key；内置密钥不会发往其他地址。请设置 TRANS_EMBED_API_KEY，或在 ${PRIVATE_CONFIG_PATH} 填写 apiKey`
        case 'no-key': return `没有可用的 embedding 地址或 API key（配置来源：${cfg._configPath || '无'}）。设置 TRANS_EMBED_API_KEY；或运行 ${WRITER} --provider api 改用内置服务`
        default: return ''
    }
}

const warned = new Set()

/** 返回扁平配置。配置写错时在 stderr 提示一次，不影响 stdout 的结果。 */
export function loadSharedConfig() {
    const resolved = resolveConfig()
    if (resolved.issue === 'broken' || resolved.issue === 'custom-url-no-key') {
        const message = describeIssue(resolved)
        if (!warned.has(message)) {
            warned.add(message)
            console.error(`[fifine-trans-criptase] ${message}`)
        }
    }
    return resolved.cfg
}
