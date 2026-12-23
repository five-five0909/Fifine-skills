// 代码/文档索引构建：与转录索引同款三件套（state.json + meta.jsonl + vec.bin），独立命名空间 data/code-index/。
// 复用 scripts/lib.mjs 的 embedBatch/normalize（同一 embedding provider 配置，两条主线共用一份 key）。
// 与转录索引不同：按真实行号切块（不拉平换行），保证 start_line/end_line 对源代码有意义。
//
// 写入流程：新向量逐文件追加到 stage.*，全部成功后与未变文件合并成 *.next，再逐个改名替换正式文件。
// 中途失败时正式索引不动，stage.* 留给下次续跑，已付费的向量不重算。
import crypto from 'node:crypto'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { INSTALL_ROOT } from '../shared/paths.mjs'
import { loadSharedConfig } from '../shared/config.mjs'
import { acquireLock, atomicWriteSync, readLockInfo } from '../shared/locking.mjs'
import { embedBatch, normalize } from '../../scripts/lib.mjs'
import { walkFiles } from './walker.mjs'

// 单条输入上限 8192 token、单次请求合计 16384 token（Mistral）。token 数不会超过 UTF-8 字节数，按字节留余量即可保证不超限。
const MAX_CHUNK_CHARS = 2700
const MAX_BATCH_BYTES = 16000

export const DISABLED_NOTE = '代码检索已在配置中关闭（codeSearch.enabled=false）'

function resolveIndexRoot() {
    if (process.env.TRANS_CODE_INDEX_ROOT) return path.resolve(process.env.TRANS_CODE_INDEX_ROOT)
    const configured = loadSharedConfig().codeSearch.indexPath || './data/code-index'
    return path.resolve(INSTALL_ROOT, configured.replace(/^~(?=[\\/]|$)/, () => os.homedir()))
}

export const CODE_INDEX_ROOT = resolveIndexRoot()

export const encodeRoot = (p) => path.resolve(p).replace(/[^A-Za-z0-9]/g, '-')

// 编码会把非字母数字都变成 -，/x/论文 与 /x/代码 会撞名，所以目录名带路径哈希；
// 旧版没有哈希的索引，只有确实属于这个项目时才继续使用。
function indexDirName(root) {
    const legacy = encodeRoot(root)
    try {
        if (JSON.parse(fs.readFileSync(path.join(CODE_INDEX_ROOT, legacy, 'state.json'), 'utf8')).root === root) return legacy
    } catch { }
    return `${legacy.slice(-120)}-${crypto.createHash('sha256').update(root).digest('hex').slice(0, 10)}`
}

export function codeIndexPaths(rootPath) {
    const enc = indexDirName(path.resolve(rootPath))
    const iDir = path.join(CODE_INDEX_ROOT, enc)
    return {
        enc, iDir,
        state: path.join(iDir, 'state.json'),
        meta: path.join(iDir, 'meta.jsonl'),
        vec: path.join(iDir, 'vec.bin'),
        lock: path.join(iDir, 'state.json.lock'),
        stage: path.join(iDir, 'stage.jsonl'),
        stageVec: path.join(iDir, 'stage.vec.bin'),
    }
}

/**
 * 按行切块，保留真实行号（不同于转录索引的 chunkText，那个会拉平换行——源码需要保留行结构）。
 * 每块不超过 maxChars；超长的单行拆成多块，行号都指向该行。空白块没有检索价值，直接丢弃。
 */
export function chunkFileByLines(text, maxChars) {
    const max = Math.max(2, Math.min(maxChars, MAX_CHUNK_CHARS))
    const lines = text.split('\n')
    const chunks = []
    let buf = []
    let bufLen = 0
    const push = (start, end, body) => { if (body.trim()) chunks.push({ start_line: start, end_line: end, text: body }) }
    const flush = (end) => {
        if (buf.length) push(end - buf.length + 1, end, buf.join('\n'))
        buf = []; bufLen = 0
    }
    lines.forEach((line, i) => {
        if (buf.length && bufLen + line.length > max) flush(i)
        if (line.length <= max) {
            buf.push(line)
            bufLen += line.length + 1
            return
        }
        for (let at = 0; at < line.length;) {
            let end = Math.min(at + max, line.length)
            if (end < line.length && /[\uD800-\uDBFF]/.test(line[end - 1])) end-- // 不从 emoji 等代理对中间切开
            push(i + 1, i + 1, line.slice(at, end))
            at = end
        }
    })
    flush(lines.length)
    return chunks
}

const NEXT = '.next'

/** 提交中断后（*.next 已写全、还没改名完）仍以新文件为准，保证三个文件始终来自同一版。 */
function committed(P, file) {
    return fs.existsSync(P.state + NEXT) && fs.existsSync(file + NEXT) ? file + NEXT : file
}

function finishCommit(P) {
    if (!fs.existsSync(P.state + NEXT)) return
    const { mode } = JSON.parse(fs.readFileSync(P.state + NEXT, 'utf8'))
    if (fs.existsSync(P.vec + NEXT)) fs.renameSync(P.vec + NEXT, P.vec)
    else if (mode === 'kw') fs.rmSync(P.vec, { force: true })
    if (fs.existsSync(P.meta + NEXT)) fs.renameSync(P.meta + NEXT, P.meta)
    fs.renameSync(P.state + NEXT, P.state)
}

/** entries: [{ metas, vecs }]，vecs 为 Float32Array（纯关键词模式为 null），与 metas 逐条对应。 */
function commit(P, state, entries) {
    fs.rmSync(P.vec + NEXT, { force: true })
    if (state.mode === 'vec') {
        const fd = fs.openSync(P.vec + NEXT, 'w')
        try { for (const e of entries) writeAll(fd, floatBytes(e.vecs)) } finally { fs.closeSync(fd) }
    }
    const fd = fs.openSync(P.meta + NEXT, 'w')
    try { for (const e of entries) writeAll(fd, e.metas.map((m) => JSON.stringify(m) + '\n').join('')) } finally { fs.closeSync(fd) }
    atomicWriteSync(P.state + NEXT, (tmp) => fs.writeFileSync(tmp, JSON.stringify(state)))
    finishCommit(P)
}

const floatBytes = (fa) => Buffer.from(fa.buffer, fa.byteOffset, fa.byteLength)

function writeAll(fd, data) {
    const buf = Buffer.from(data)
    for (let at = 0; at < buf.length;) at += fs.writeSync(fd, buf, at)
}

function readFloats(file) {
    const raw = fs.readFileSync(file)
    const bytes = new Uint8Array(raw.length - (raw.length % 4))
    bytes.set(raw.subarray(0, bytes.length))
    return new Float32Array(bytes.buffer)
}

const stateStamp = (P) => {
    try {
        const s = fs.statSync(P.state)
        return `${s.ino}:${s.mtimeMs}:${fs.existsSync(P.state + NEXT)}`
    } catch { return '' }
}

export function loadCodeIndex(rootPath) {
    const P = codeIndexPaths(rootPath)
    for (let attempt = 1; ; attempt++) {
        const before = stateStamp(P)
        let idx
        let err
        try { idx = readIndex(P, rootPath) } catch (e) { err = e }
        // 读取期间恰好有新版本提交：重读一次，避免拿到新旧混合的三件套
        if (before !== stateStamp(P) && attempt < 5) continue
        if (err) throw err
        return idx
    }
}

function readIndex(P, rootPath) {
    const [stateFile, metaFile, vecFile] = [P.state, P.meta, P.vec].map((f) => committed(P, f))
    if (!fs.existsSync(stateFile) || !fs.existsSync(metaFile)) return null
    const state = JSON.parse(fs.readFileSync(stateFile, 'utf8'))
    const metas = fs.readFileSync(metaFile, 'utf8').split('\n').filter(Boolean).map((l) => JSON.parse(l))
    let fa = null
    let n = metas.length
    if (state.dims && state.mode !== 'kw' && fs.existsSync(vecFile)) {
        fa = readFloats(vecFile)
        n = Math.min(Math.floor(fa.length / state.dims), metas.length)
    }
    return { enc: P.enc, root: state.root || rootPath, state, fa, metas, n }
}

/** 读旧索引并按文件分组。旧版遗留的错位、重复块无法信任：把对应文件标成已过期（mtimeMs=0），本次或下次重建。 */
function loadBase(rootPath) {
    let idx
    try { idx = loadCodeIndex(rootPath) } catch (e) {
        if (e instanceof SyntaxError) return null
        throw e
    }
    if (!idx) return null
    const { state, fa, metas, n } = idx
    const mode = state.mode || (state.dims ? 'vec' : 'kw')
    const dims = mode === 'vec' ? state.dims : 0
    const aligned = mode === 'kw' || (fa ? fa.length === metas.length * dims : metas.length === 0)
    const usable = mode === 'vec' ? (fa ? n : 0) : metas.length
    const entries = new Map(Object.entries(state.files || {}).map(([p, f]) => [p, { ...f, metas: [], at: [] }]))
    for (let i = 0; i < usable; i++) {
        const p = metas[i].path
        // 旧版中途失败会留下 state 里没登记的块，也登记成已过期，才能被重建或清除
        if (!entries.has(p)) entries.set(p, { mtimeMs: 0, size: 0, metas: [], at: [] })
        const e = entries.get(p)
        e.metas.push(metas[i]); e.at.push(i)
    }
    for (const e of entries.values()) {
        if (!aligned || e.metas.some((m, k) => m.part !== k)) e.mtimeMs = 0
        e.vecs = null
        if (mode === 'vec') {
            e.vecs = new Float32Array(e.at.length * dims)
            e.at.forEach((i, k) => e.vecs.set(fa.subarray(i * dims, (i + 1) * dims), k * dims))
        }
    }
    return { state: { ...state, mode, dims }, entries }
}

const sameFile = (a, f) => a && a.mtimeMs === f.mtimeMs && a.size === f.size

function clearStage(P) {
    fs.rmSync(P.stage, { force: true })
    fs.rmSync(P.stageVec, { force: true })
}

function appendStage(P, model, f, metas, vecs, dims) {
    const at = fs.existsSync(P.stageVec) ? fs.statSync(P.stageVec).size : 0
    fs.appendFileSync(P.stageVec, floatBytes(vecs))
    // 换行放在行首：上次写到一半的残行不会连累这一行
    fs.appendFileSync(P.stage, '\n' + JSON.stringify({ model, path: f.relPath, mtimeMs: f.mtimeMs, size: f.size, dims, at, metas }))
}

/** 取回上次中断前已完成、且文件与模型都没变的结果；其余条目（含现在被忽略的文件）从暂存里清掉。 */
function loadStage(P, model, files, { dry }) {
    const done = new Map()
    if (!fs.existsSync(P.stage)) {
        if (!dry) clearStage(P)
        return done
    }
    const current = new Map(files.map((f) => [f.relPath, f]))
    const raw = fs.existsSync(P.stageVec) ? fs.readFileSync(P.stageVec) : Buffer.alloc(0)
    let stale = 0
    for (const line of fs.readFileSync(P.stage, 'utf8').split('\n').filter(Boolean)) {
        let r
        try { r = JSON.parse(line) } catch { stale++; continue }
        const f = current.get(r.path)
        const bytes = r.metas.length * r.dims * 4
        if (!f || r.model !== model || !sameFile(r, f) || r.at + bytes > raw.length) { stale++; continue }
        const vecs = new Float32Array(r.metas.length * r.dims)
        floatBytes(vecs).set(raw.subarray(r.at, r.at + bytes))
        done.set(r.path, { mtimeMs: r.mtimeMs, size: r.size, metas: r.metas, vecs, dims: r.dims })
    }
    if (stale && !dry) {
        clearStage(P)
        for (const [p, e] of done) appendStage(P, model, { relPath: p, mtimeMs: e.mtimeMs, size: e.size }, e.metas, e.vecs, e.dims)
    }
    return done
}

function* batches(metas, batchSize) {
    let batch = []
    let bytes = 0
    for (const m of metas) {
        const size = Buffer.byteLength(m.text)
        if (batch.length && (batch.length >= batchSize || bytes + size > MAX_BATCH_BYTES)) { yield batch; batch = []; bytes = 0 }
        batch.push(m)
        bytes += size
    }
    if (batch.length) yield batch
}

function embeddingTarget(cfg) {
    if (cfg.provider === 'local') return ''
    try { return new URL(cfg.baseUrl).host } catch { return '（baseUrl 未配置或无效）' }
}

/**
 * 建/增量更新代码索引：只处理新增和修改过的文件，删除或现在被忽略的文件从索引清除，其余原样保留。
 * force=全量重建；noEmbed=仅关键词；dry=只统计，不写不删。返回 {ok, lines, filesIndexed, chunksAdded}。
 */
export async function buildCodeIndex(rootPath, opts = {}) {
    const cfg = loadSharedConfig()
    if (cfg.codeSearch.enabled === false) return { ok: false, lines: [DISABLED_NOTE], filesIndexed: 0, chunksAdded: 0 }
    const P = codeIndexPaths(rootPath)
    if (opts.dry) return build(rootPath, P, cfg, opts)

    const release = acquireLock(P.lock)
    if (!release) {
        const info = readLockInfo(P.lock)
        const who = info ? `pid ${info.pid}@${info.host}（${new Date(info.acquiredAt).toISOString()} 起）` : '未知进程'
        return { ok: false, lines: [`代码索引正被 ${who} 建索引占用，本次跳过（占用进程退出后会自动回收）`] }
    }
    try {
        finishCommit(P)
        return await build(rootPath, P, cfg, opts)
    } finally {
        release()
    }
}

async function build(rootPath, P, cfg, { force, noEmbed, dry }) {
    const out = []
    const mode = noEmbed ? 'kw' : 'vec'
    const { files, skipped } = walkFiles(rootPath, {
        allowedRoots: cfg.codeSearch.security.allowedRoots,
        maxFileSizeBytes: cfg.codeSearch.maxFileSizeBytes,
        ignoreExtra: cfg.codeSearch.ignore.extra,
        useGitignore: cfg.codeSearch.ignore.useGitignore,
        excludeDir: CODE_INDEX_ROOT,
    })
    const present = new Set(files.map((f) => f.relPath))
    const base = loadBase(rootPath)
    const old = base ? base.entries : new Map()
    const gone = [...old.keys()].filter((p) => !present.has(p))
    const stage = loadStage(P, cfg.model, files, { dry })

    // 清除已删除/被忽略的条目不需要 embedding，先单独落盘：后面即使失败，旧索引里的密钥文件也已清掉
    const purge = () => {
        for (const p of gone) old.delete(p)
        if (gone.length && !dry) commit(P, stateOf(base.state, old), [...old.values()])
    }
    if (gone.length) out.push(`${dry ? '[dry] 将清除' : '已清除'} ${gone.length} 个已删除或现在被忽略的文件`)

    if (base && base.state.mode === 'vec' && noEmbed && !force) {
        purge()
        out.push('已有语义索引，--no-embed 会丢弃全部向量，因此没有更新索引。要更新请去掉 --no-embed；确实要改成纯关键词索引请加 --force')
        return { ok: false, lines: out, filesIndexed: old.size, chunksAdded: 0 }
    }

    let rebuild = !base || !!force
    if (base && !force) {
        if (base.state.mode !== mode) { rebuild = true; out.push('关键词索引升级为语义索引，全量重建') }
        else if (mode === 'vec' && base.state.model !== cfg.model) { rebuild = true; out.push(`模型从 ${base.state.model} 换成 ${cfg.model}，全量重建`) }
    }
    const isKept = (f) => !rebuild && sameFile(old.get(f.relPath), f)
    const todo = files.filter((f) => !isKept(f))
    if (todo.length || !base) purge()

    const result = new Map()
    let dims = rebuild || todo.length === files.length ? 0 : base.state.dims
    let chunksAdded = 0
    let sentChunks = 0
    let sentFiles = 0
    let resumed = 0
    try {
        for (const f of todo) {
            let entry = mode === 'vec' ? stage.get(f.relPath) : null
            if (entry) resumed++
            else {
                let text
                try { text = fs.readFileSync(f.path, 'utf8') } catch { continue }
                const metas = chunkFileByLines(text, cfg.maxChars)
                    .map((c, part) => ({ path: f.relPath, start_line: c.start_line, end_line: c.end_line, part, text: c.text }))
                entry = { mtimeMs: f.mtimeMs, size: f.size, metas, vecs: null, dims: 0 }
                if (metas.length) { sentFiles++; sentChunks += metas.length }
                if (mode === 'vec' && !dry) await embedEntry(f, entry)
            }
            if (entry.metas.length && entry.dims) {
                if (dims && entry.dims !== dims) {
                    clearStage(P)
                    throw new Error(`向量维度从 ${dims} 变成 ${entry.dims}，请加 --force 全量重建`)
                }
                dims = entry.dims
            }
            chunksAdded += entry.metas.length
            result.set(f.relPath, entry)
        }
    } catch (e) {
        const saved = fs.existsSync(P.stage) ? '；已完成的向量已暂存，重跑同一命令会接着做，不重复付费' : ''
        throw new Error(`代码索引未完成，${base ? '原有索引保持可用' : '尚未生成索引'}${saved}。原因: ${e.message}`, { cause: e })
    }

    async function embedEntry(f, entry) {
        const parts = []
        for (const batch of batches(entry.metas, cfg.batchSize)) {
            const vecs = await embedBatch(batch.map((m) => m.text))
            entry.dims ||= vecs[0]?.length || 0
            if (vecs.length !== batch.length || !entry.dims || vecs.some((v) => v.length !== entry.dims)) {
                throw new Error(`embedding 返回的向量数量或维度不一致（请求 ${batch.length} 条，返回 ${vecs.length} 条）`)
            }
            for (const v of vecs) parts.push(normalize(Float32Array.from(v)))
        }
        entry.vecs = new Float32Array(parts.length * entry.dims)
        parts.forEach((v, k) => entry.vecs.set(v, k * entry.dims))
        if (parts.length) appendStage(P, cfg.model, f, entry.metas, entry.vecs, entry.dims)
    }

    if (!dry) {
        if (todo.length || gone.length || !base) {
            const merged = new Map()
            for (const f of files) {
                const e = isKept(f) ? old.get(f.relPath) : result.get(f.relPath)
                if (e) merged.set(f.relPath, e)
            }
            commit(P, stateOf({ model: cfg.model, dims, mode, root: path.resolve(rootPath) }, merged), [...merged.values()])
        }
        clearStage(P)
    }

    if (resumed) out.push(`${dry ? '[dry] 将沿用' : '沿用'}上次中断前已完成的 ${resumed} 个文件，不重复生成向量`)
    if (mode === 'vec') {
        const host = embeddingTarget(cfg)
        const where = !sentChunks ? '没有内容需要发送'
            : host ? `${dry ? '将把' : '已把'} ${sentFiles} 个文件的 ${sentChunks} 块内容发送到 embedding 主机 ${host}`
                : `${sentFiles} 个文件的 ${sentChunks} 块内容由本地模型处理，未外发`
        out.push(`${dry ? '[dry] ' : ''}${where}；按内置规则排除敏感文件/目录 ${skipped.sensitive} 个`)
    }
    const tailNote = noEmbed ? '（纯关键词索引，查询走 exact；配置 key 后不带 --no-embed 重跑可升级为语义索引）' : ''
    out.push(dry
        ? `[dry] 共将新增 ${chunksAdded} 块（扫描 ${files.length} 文件，未调 API）`
        : `新增 ${chunksAdded} 块（${todo.length} 个新增或修改的文件），扫描 ${files.length} 文件，索引就绪${tailNote}（忽略 ${skipped.ignored}，敏感 ${skipped.sensitive}，二进制 ${skipped.binary}，超限 ${skipped.tooLarge}，符号链接越界 ${skipped.symlinkEscape}、重复 ${skipped.symlinkDuplicate}）`)
    return { ok: true, lines: out, filesIndexed: files.length, chunksAdded }
}

function stateOf(head, entries) {
    const files = Object.fromEntries([...entries].map(([p, e]) => [p, { mtimeMs: e.mtimeMs, size: e.size }]))
    return { ...head, files }
}

export function codeStatus(rootPath) {
    const disabled = loadSharedConfig().codeSearch.enabled === false ? { disabled: true, note: DISABLED_NOTE } : {}
    const idx = loadCodeIndex(rootPath)
    if (!idx) return { indexed: false, ...disabled }
    return {
        ...disabled,
        indexed: true,
        model: idx.state.model,
        mode: idx.state.mode,
        dims: idx.state.dims,
        chunks: idx.metas.length,
        fileCount: Object.keys(idx.state.files || {}).length,
        vecSizeMB: (() => { try { return +(fs.statSync(codeIndexPaths(rootPath).vec).size / 1048576).toFixed(1) } catch { return 0 } })(),
    }
}
