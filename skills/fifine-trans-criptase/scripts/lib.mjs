// 转录解析、索引与检索的共享逻辑。
import fs from 'node:fs'
import path from 'node:path'
import os from 'node:os'
import { spawn } from 'node:child_process'
import { StringDecoder } from 'node:string_decoder'
import { pathToFileURL } from 'node:url'
import { INSTALL_ROOT } from '../lib/shared/paths.mjs'
import { loadSharedConfig, describeIssue, LEGACY_CONFIG_PATH } from '../lib/shared/config.mjs'
import { acquireLock, atomicWriteSync, readLockInfo } from '../lib/shared/locking.mjs'

// SKILL_DIR：兼容旧命名，实际由 lib/shared/paths.mjs 按文件位置反推，不写死 ~/.claude/skills/trans，
// 这样插件装到别处（marketplace / --plugin-dir / 共享安装目录）也能定位 config 与 index。
export const SKILL_DIR = INSTALL_ROOT
export const CONFIG_PATH = LEGACY_CONFIG_PATH
// INDEX_ROOT / PROJECTS_ROOT 允许被环境变量覆盖：默认走真实位置，
// 但 smoke test 可指向临时目录，从而完全不碰用户的真实转录与索引（可复现、零污染）。
export const INDEX_ROOT = process.env.TRANS_INDEX_ROOT || path.join(SKILL_DIR, 'index')
export const PROJECTS_ROOT = process.env.TRANS_PROJECTS_ROOT || path.join(os.homedir(), '.claude', 'projects')
export const CODEX_SESSIONS_ROOT = process.env.TRANS_CODEX_SESSIONS_ROOT || path.join(os.homedir(), '.codex', 'sessions')
// 旧版把所有 Codex 会话放进这一个全局索引；现在按 cwd 归入各项目，它只保留、不再查询。
export const CODEX_INDEX_ENC = '-codex-sessions'

// 配置加载委派给共享层（新 config/config.json 优先，否则回退 embed-config.json），
// 字段形状与旧版 CFG 完全一致，行为零变化。
export const loadConfig = loadSharedConfig
export let CFG = loadConfig()
export function refreshConfig() { CFG = loadConfig(); return CFG }

const IS_WIN = process.platform === 'win32'
const fold = (s) => IS_WIN ? s.toLowerCase() : s
// WSL 下可能遇到 Windows 会话记录的 C:\ 路径，path.resolve 会把它当成相对路径
const absPath = (p) => !IS_WIN && /^[A-Za-z]:[\\/]/.test(p) ? p : path.resolve(p)
const samePath = (a, b) => fold(absPath(a)) === fold(absPath(b))

export const encodeProject = (p) => absPath(p).replace(/[^A-Za-z0-9]/g, '-')
export const projectTranscriptDir = (project) => path.join(PROJECTS_ROOT, encodeProject(project || process.cwd()))

const SEMANTIC_CLI = path.join(SKILL_DIR, 'scripts', 'semantic.mjs')
const cli = (args) => `node "${SEMANTIC_CLI}" ${args}`

const CONTROL = /^(\[Request interrupted|Continue from where you left off|\[Image)|^#\S+$/
const CODEX_WALK_LIMIT = Number(process.env.TRANS_CODEX_WALK_LIMIT || 20000)

function cut(s, n, flat = true) {
    if (!s) return ''
    s = flat ? String(s).replace(/\s+/g, ' ').trim() : String(s).trim()
    return s.length <= n ? s : s.slice(0, n) + '…'
}
function stampOf(j) {
    const ts = j?.timestamp || j?.payload?.timestamp
    return ts ? String(ts).slice(0, 16).replace('T', ' ') : ''
}
const mtimeStamp = (st) => stampOf({ timestamp: st.mtime.toISOString() })
const sidOf = (file) => path.basename(file, '.jsonl')

function shortSid(sid) {
    const m = String(sid || '').match(/([0-9a-f]{8})(-[0-9a-f]{4}-([0-9a-f])[0-9a-f]{3})-[0-9a-f-]+$/i)
    if (!m) return String(sid || '').slice(0, 8)
    // UUIDv7（Codex）前 12 位是时间戳，并行启动的会话会相同，要带上第三段才能区分
    return m[3] === '7' ? m[1] + m[2] : m[1]
}

// ---------- 记录解析 ----------

function msgText(c) {
    if (typeof c === 'string') return c
    if (Array.isArray(c)) {
        return c
            .filter(b => ['text', 'input_text', 'output_text'].includes(b?.type))
            .map(b => b.text)
            .filter(Boolean)
            .join(' ')
    }
    return ''
}

function plain(v) {
    if (v == null) return ''
    if (typeof v === 'string' || Array.isArray(v)) return msgText(v)
    try { return JSON.stringify(v) } catch { return '(序列化失败)' }
}

function parseRecord(line) {
    try {
        const j = JSON.parse(line)
        return j && typeof j === 'object' ? j : null
    } catch { return null }
}

/** 压缩摘要的正文；不是摘要记录返回 null。Codex 远程压缩的正文可能为空。 */
function summaryOf(j) {
    if (j.type === 'summary') return String(j.summary || '').trim()
    if (j.type === 'compacted') return String(j.payload?.message || j.payload?.summary || '').trim()
    if (j.type === 'user' && j.isCompactSummary) return msgText(j.message?.content).trim()
    return null
}

/** 把 Claude / Codex 的一条记录统一成若干片段：summary / text / call / result。 */
function partsOf(j) {
    if (j.isSidechain) return []
    const summary = summaryOf(j)
    if (summary !== null) return [{ kind: 'summary', text: summary || '（没有可读的摘要正文）' }]
    if (j.type === 'response_item') {
        const p = j.payload || {}
        const type = String(p.type || '')
        if (type === 'message') {
            const who = { user: 'USER', assistant: 'AI' }[p.role] || String(p.role || '').toUpperCase()
            const text = msgText(p.content).trim()
            return who && text ? [{ kind: 'text', who, text }] : []
        }
        // Codex 的工具类型一直在增加（function_call / custom_tool_call / local_shell_call / web_search_call…），按后缀识别
        if (type.endsWith('_output')) return [{ kind: 'result', text: plain(p.output) }]
        if (type.endsWith('_call')) {
            const args = plain(p.arguments ?? p.input ?? p.action ?? p.query ?? p.revised_prompt)
            return [{ kind: 'call', who: 'TOOL_CALL', name: p.name || type.slice(0, -5), text: args }]
        }
        return []
    }
    if (j.type !== 'user' && j.type !== 'assistant') return []
    const who = j.type === 'user' ? 'USER' : 'AI'
    const c = j.message?.content
    if (typeof c === 'string') return c.trim() ? [{ kind: 'text', who, text: c.trim() }] : []
    const out = []
    for (const b of Array.isArray(c) ? c : []) {
        if (b?.type === 'text' && b.text?.trim()) out.push({ kind: 'text', who, text: b.text.trim() })
        else if (b?.type === 'tool_use') out.push({ kind: 'call', who, name: b.name, text: plain(b.input) })
        else if (b?.type === 'tool_result') out.push({ kind: 'result', text: plain(b.content) })
    }
    return out
}

function isRealUserText(t) {
    // Codex 把 AGENTS.md 内容作为首条 user 消息注入，不是用户说的话
    return !/^\s*<|^# AGENTS\.md instructions/.test(t) && !CONTROL.test(t)
}

export function extractRecord(j) {
    if (j.isSidechain) return null
    const summary = summaryOf(j)
    if (summary !== null) return summary ? { role: 'summary', text: summary } : null
    const texts = partsOf(j).filter(p => p.kind === 'text')
    const who = texts[0]?.who
    const text = texts.map(p => p.text).join(' ')
    if ((who !== 'USER' && who !== 'AI') || text.length <= 5) return null
    if (who === 'USER' && !isRealUserText(text)) return null
    return { role: who === 'USER' ? 'user' : 'ai', text }
}

// ---------- 转录读取 / 会话发现 ----------

/** 已写完的行。会话可能正在写入：末尾没有换行且解析不了的半行不算，留给下次。 */
function readLines(file) {
    const lines = fs.readFileSync(file, 'utf8').split('\n')
    const last = lines.pop()
    if (parseRecord(last)) lines.push(last)
    return lines
}

function readRecords(file) {
    const lines = readLines(file)
    const records = []
    lines.forEach((l, i) => {
        const j = parseRecord(l)
        if (j) records.push({ line: i + 1, j })
    })
    return { records, totalLines: lines.length }
}

/** 逐条产出文件开头的记录，按需分块读，不把大转录整个读进来。 */
function* headRecords(file, maxLines = 400) {
    const fd = fs.openSync(file, 'r')
    try {
        const dec = new StringDecoder('utf8')
        let rest = ''
        let count = 0
        for (let size = 65536; ; size = Math.min(size * 2, 1 << 24)) {
            const buf = Buffer.alloc(size)
            const n = fs.readSync(fd, buf, 0, size, null)
            const lines = (rest + dec.write(buf.subarray(0, n))).split('\n')
            rest = n ? lines.pop() : ''
            for (const l of lines) {
                if (count++ >= maxLines) return
                const j = parseRecord(l)
                if (j) yield j
            }
            if (!n) return
        }
    } finally {
        fs.closeSync(fd)
    }
}

function safeStat(p) {
    try { return fs.statSync(p) } catch { return null }
}

function listDir(dir) {
    try { return fs.readdirSync(dir) } catch { return [] }
}

function codexSessionFiles() {
    const out = []
    const stack = [CODEX_SESSIONS_ROOT]
    let seen = 0
    while (stack.length) {
        const dir = stack.pop()
        let entries
        try { entries = fs.readdirSync(dir, { withFileTypes: true }) } catch { continue }
        entries.sort((a, b) => a.name.localeCompare(b.name)) // 后进先出：先走最近的日期目录，触到上限时舍弃的是最旧的
        for (const e of entries) {
            if (++seen > CODEX_WALK_LIMIT) return out
            const p = path.join(dir, e.name)
            if (e.isDirectory()) stack.push(p)
            else if (e.isFile() && e.name.endsWith('.jsonl')) out.push(p)
        }
    }
    return out
}

function firstUserMsg(file) {
    for (const j of headRecords(file)) {
        const r = extractRecord(j)
        if (r?.role === 'user') return cut(r.text, 120)
    }
    return '(前 400 行内无真实用户消息)'
}

// 从转录读回真实 cwd：编码目录名（非字母数字全替成 -）有损，无法反推原始路径。
// Codex 的 cwd 在首行 session_meta；Claude 会话中途可能换目录，传 enc 时只认与目录名对得上的那个。
function transcriptCwd(file, enc = null) {
    for (const j of headRecords(file)) {
        const cwd = j.cwd || j.payload?.cwd
        if (typeof cwd === 'string' && cwd && (!enc || fold(encodeProject(cwd)) === fold(enc))) return cwd
    }
    return null
}

/**
 * 收集 Claude 与 Codex 会话，按 mtime 降序。enc 为项目编码名，不传则收集全部。
 * 编码名有损，不同路径可能同名；Codex 会话带 cwd，需要精确到项目时由调用方再比对。
 */
function collectSessions(enc = null) {
    const out = []
    for (const d of enc ? [enc] : listDir(PROJECTS_ROOT)) {
        for (const name of listDir(path.join(PROJECTS_ROOT, d))) {
            if (!name.endsWith('.jsonl')) continue
            const f = path.join(PROJECTS_ROOT, d, name)
            const st = safeStat(f)
            if (st?.isFile()) out.push({ f, st, source: 'Claude', enc: d, cwd: null })
        }
    }
    for (const f of codexSessionFiles()) {
        const st = safeStat(f)
        if (!st) continue
        const cwd = transcriptCwd(f)
        const e = cwd && encodeProject(cwd)
        if (!enc || (e && fold(e) === fold(enc))) out.push({ f, st, source: 'Codex', enc: e, cwd })
    }
    return out.sort((a, b) => b.st.mtimeMs - a.st.mtimeMs)
}

function projectSessions(project) {
    const root = absPath(project || process.cwd())
    return collectSessions(encodeProject(root)).filter(e => !e.cwd || samePath(e.cwd, root))
}

function requireSessions(project) {
    const files = projectSessions(project)
    if (!files.length) throw new Error(`没有找到该项目的会话：${absPath(project || process.cwd())}（已检查 ${projectTranscriptDir(project)} 与 ${CODEX_SESSIONS_ROOT} 中 cwd 相同的会话）；用 projects 命令查看所有项目`)
    return files
}

// 发现所有已知项目：真实 cwd + 最近活跃时间 + 会话数 + 是否已建索引 + 最新会话首条消息。
// 跨项目检索先定位目标路径，再限定项目搜索。
export function projectsLines({ limit = 40, query = '' } = {}) {
    const sessions = collectSessions()
    if (!sessions.length) return ['尚无任何 Claude/Codex 转录']
    const claudeCwd = new Map()
    for (const e of sessions) {
        if (e.source === 'Claude' && !claudeCwd.get(e.enc)) claudeCwd.set(e.enc, transcriptCwd(e.f, e.enc))
    }
    const rows = new Map()
    for (const e of sessions) { // 已按时间降序，每个项目遇到的第一条就是最新会话
        const cwd = e.source === 'Claude' ? claudeCwd.get(e.enc) : e.cwd
        const key = cwd ? fold(absPath(cwd)) : `?${e.enc}`
        if (!rows.has(key)) {
            rows.set(key, {
                cwd: cwd || (e.enc ? `(未知路径，编码名: ${e.enc})` : '(没有记录 cwd 的 Codex 会话)'),
                count: { Claude: 0, Codex: 0 },
                st: e.st,
                preview: firstUserMsg(e.f),
                indexed: !!e.enc && fs.existsSync(indexPaths(e.enc).state),
            })
        }
        rows.get(key).count[e.source]++
    }
    let filtered = [...rows.values()]
    const q = query.trim().toLowerCase()
    if (q) {
        const hit = filtered.filter(r => r.cwd.toLowerCase().includes(q) || r.preview.toLowerCase().includes(q))
        if (hit.length) filtered = hit  // 有命中才收窄；无命中退回全量，避免 AI 关键词猜错就啥都看不到
    }
    const out = [
        '=== 已知项目（按最近活跃降序）===',
        '跨项目检索：将下面的【路径】传给 search 或 scan 的 --project 参数。',
        '不要对所有项目盲目搜索。',
        '',
    ]
    for (const r of filtered.slice(0, limit)) {
        const { Claude, Codex } = r.count
        out.push(`• ${r.cwd}`)
        out.push(`    ${Claude + Codex} 会话（Claude ${Claude} / Codex ${Codex}） / 最近 ${mtimeStamp(r.st)} / 索引${r.indexed ? '已建' : '未建'}`)
        out.push(`    最新首条: ${r.preview}`)
    }
    if (filtered.length > limit) out.push('', `（共 ${filtered.length} 个，只列前 ${limit}；用 query 收窄或调大 limit）`)
    return out
}

export function listLines({ project, limit = 12 } = {}) {
    const files = requireSessions(project)
    const codex = files.filter(e => e.source === 'Codex').length
    const out = [`=== 候选会话（Claude ${files.length - codex} / Codex ${codex}，mtime 降序；最新的通常是当前会话本身）===`]
    files.slice(0, limit).forEach((e, i) => {
        const tag = i === 0 ? ' ←可能是当前会话' : ''
        out.push(`${i + 1}. ${sidOf(e.f)}  [${e.source}]  ${mtimeStamp(e.st)}  ${(e.st.size / 1024).toFixed(0)}KB${tag}`)
        out.push('   首条: ' + firstUserMsg(e.f))
    })
    return out
}

export function resolveTranscript({ id, path: p, project } = {}) {
    if (p) {
        if (!fs.existsSync(p)) throw new Error(`转录不存在：${p}`)
        return { file: p, note: '' }
    }
    if (id) {
        const hit = (e) => path.basename(e.f).includes(id)
        let found = projectSessions(project).filter(hit)
        if (!found.length) found = collectSessions().filter(hit)
        if (!found.length) throw new Error(`未找到匹配 '${id}' 的 Claude/Codex 转录；已检查 ${PROJECTS_ROOT} 与 ${CODEX_SESSIONS_ROOT}，未做全盘搜索`)
        if (found.length > 1) throw new Error(`匹配到 ${found.length} 个转录，请用更长前缀：\n` + found.map(e => e.f).join('\n'))
        return { file: found[0].f, note: '' }
    }
    const files = requireSessions(project)
    if (files.length === 1) return { file: files[0].f, note: '（未给 ID：该项目只有这一个会话）' }
    const pick = files[1]
    return { file: pick.f, note: `（未给 ID：跳过最新的 ${sidOf(files[0].f)}（${files[0].source}，疑似当前会话），取次新的 ${pick.source} 会话）` }
}

function tailLine(r, maxLen) {
    const parts = partsOf(r.j)
    if (!parts.length) return null
    const [first] = parts
    if (first.kind === 'summary') return `[${r.line}] SUMMARY: ${cut(first.text, maxLen)}`
    if (first.who === 'TOOL_CALL') return `[${r.line}] TOOL_CALL ${first.name}: ${cut(first.text, 120)}`
    const texts = parts.filter(p => p.kind === 'text')
    const calls = parts.filter(p => p.kind === 'call').map(p => p.name).join(',')
    if (texts.length) return `[${r.line}] ${texts[0].who}: ${cut(texts.map(p => p.text).join(' '), maxLen)}${calls ? ` [${calls}]` : ''}`
    if (calls) return `[${r.line}] AI [${calls}]`
    return `[${r.line}] TOOL_RESULT${first.text ? ': ' + cut(first.text, 220) : ''}`
}

export function scanLines({ id, path: p, project, tail = 60, maxMsgs = 60, detailLine = 0, maxLen = 300 } = {}) {
    const { file, note } = resolveTranscript({ id, path: p, project })
    const st = fs.statSync(file)
    const { records, totalLines } = readRecords(file)
    const out = []
    if (note) out.push(note)
    out.push('=== 会话文件 ===', file,
        `${totalLines} 行 / ${(st.size / 1024).toFixed(0)} KB / 最后写入 ${mtimeStamp(st)}`)

    const summaries = records.filter(r => partsOf(r.j)[0]?.kind === 'summary')
    if (summaries.length) {
        const last = summaries.at(-1)
        out.push('', `=== 压缩摘要（共 ${summaries.length} 条，示最后一条）===`, `[${last.line}] ${cut(partsOf(last.j)[0].text, 1500)}`)
    }

    const userMsgs = []
    for (const r of records) {
        const rec = extractRecord(r.j)
        if (rec?.role === 'user') userMsgs.push({ line: r.line, stamp: stampOf(r.j), text: rec.text })
    }
    const shown = maxMsgs > 0 ? userMsgs.slice(-maxMsgs) : userMsgs
    const omit = userMsgs.length - shown.length
    out.push('', `=== 用户消息脉络（共 ${userMsgs.length} 条真实消息${omit > 0 ? `，略去更早 ${omit} 条` : ''}）===`)
    for (const m of shown) out.push(`[${m.line}${m.stamp ? ' ' + m.stamp : ''}] ${cut(m.text, 400)}`)

    out.push('', `=== 尾部概览（最后 ${tail} 条记录）===`)
    for (const r of tail > 0 ? records.slice(-tail) : []) {
        const line = tailLine(r, maxLen)
        if (line) out.push(line)
    }

    const anchorMsg = userMsgs.at(-1)
    const anchor = detailLine > 0 ? detailLine : anchorMsg?.line ?? 1
    out.push('', `=== 断点明细（锚点 [${anchor}] ${detailLine > 0 ? '手动指定' : cut(anchorMsg?.text, 80)}）===`)
    const acts = []
    for (const r of records) {
        if (r.line < anchor) continue
        for (const part of partsOf(r.j)) {
            if (part.kind === 'call') acts.push(`[${r.line}] ${part.name}: ${cut(part.text, 1200)}`)
            else if (part.kind === 'text' && part.who === 'AI') acts.push(`[${r.line}] 文本: ${cut(part.text, 600)}`)
        }
    }
    if (acts.length > 100) out.push('（动作过多，示最后 100 条；--detail-line 可换锚点）', ...acts.slice(-100))
    else out.push(...acts)

    out.push('', '=== 下一步（对账，转录≠磁盘事实）===',
        '1. git status --short + git diff --stat 核对工作树是否与断点明细吻合',
        '2. 断点明细里每个 Edit/Write 用 Read 或 git diff 逐条核实是否落盘',
        '3. 有解释不了的改动 → 停下报告，按多会话冲突处理')
    return out
}

export function expandLines({ sessionId, line, before = 6, after = 14, project } = {}) {
    if (!sessionId || !line) throw new Error('需要会话 ID（--id）和行号（--line）')
    const { file } = resolveTranscript({ id: sessionId, project })
    const out = [`=== ${shortSid(sidOf(file))} 行 ${line} 前后上下文（-${before}/+${after}）===`]
    for (const r of readRecords(file).records) {
        if (r.line < line - before || r.line > line + after) continue
        const mark = r.line === line ? ' ◀◀' : ''
        const stamp = stampOf(r.j)
        for (const p of partsOf(r.j)) {
            if (p.kind === 'summary') out.push(`[${r.line}] SUMMARY: ${cut(p.text, 800)}${mark}`)
            else if (p.kind === 'text') out.push(`[${r.line}${stamp ? ' ' + stamp : ''}] ${p.who}: ${cut(p.text, 1200, false)}${mark}`)
            else if (p.kind === 'call') out.push(`[${r.line}] ${p.who} ${p.name}: ${cut(p.text, 800)}${mark}`)
            else out.push(`[${r.line}] TOOL_RESULT: ${cut(p.text, 300)}${mark}`)
        }
    }
    return out
}

// ---------- 索引 ----------
//
// 每个项目一个目录：state.json 是提交点，记录已提交的行数（rows）和 meta.jsonl 字节数（metaBytes）；
// 超出的部分是中断留下的，读取时忽略、下次写入前截掉，所以 meta 与 vec 始终一一对应。
// 全量重建写在 rebuild/ 子目录，完成后才替换；中断时原索引照常可用，重跑从已完成的会话继续。

const INDEX_VERSION = 2 // 旧版（没有 version 字段）的行数多算了一行，增量时漏记录

function indexPaths(enc) {
    const at = (dir) => ({ dir, state: path.join(dir, 'state.json'), meta: path.join(dir, 'meta.jsonl'), vec: path.join(dir, 'vec.bin') })
    const dir = path.join(INDEX_ROOT, enc)
    return { ...at(dir), lock: path.join(dir, 'state.json.lock'), rebuild: at(path.join(dir, 'rebuild')) }
}

function readState(p) {
    try { return JSON.parse(fs.readFileSync(p, 'utf8')) } catch { return null }
}

function writeStateSync(P, state) {
    atomicWriteSync(P.state, (tmp) => fs.writeFileSync(tmp, JSON.stringify(state)))
}

const modeOf = (state) => state.mode || 'vec'
const vecBytes = (state) => state.rows * state.dims * 4

/** 索引不能继续增量的原因；可以增量返回 null。 */
function rebuildReason(P, state) {
    if (state.version !== INDEX_VERSION) return '索引是旧版格式（行数记录有误，可能漏了部分记录）'
    if (modeOf(state) === 'vec' && state.model !== CFG.model) return `索引模型 ${state.model} 与当前配置 ${CFG.model} 不同`
    const size = (p) => safeStat(p)?.size ?? -1
    if (size(P.meta) < state.metaBytes || (modeOf(state) === 'vec' && size(P.vec) < vecBytes(state))) return '索引文件不完整'
    return null
}

/** 当前应读取的文件：重建已完成但替换到一半时，还没搬走的仍在 rebuild/ 里。 */
function livePaths(P) {
    if (!readState(P.rebuild.state)?.done) return P
    const pick = (k) => fs.existsSync(P.rebuild[k]) ? P.rebuild[k] : P[k]
    return { state: pick('state'), meta: pick('meta'), vec: pick('vec') }
}

/** 用已完成的重建替换原索引。state 最后搬，中途中断时下次可以接着搬完。 */
function finishRebuild(P) {
    const R = P.rebuild
    const state = readState(R.state)
    if (!state?.done) return
    if (modeOf(state) === 'kw') fs.rmSync(P.vec, { force: true })
    for (const k of ['vec', 'meta', 'state']) {
        if (fs.existsSync(R[k])) fs.renameSync(R[k], P[k])
    }
    fs.rmSync(R.dir, { recursive: true, force: true })
}

/** 截掉上次中断时写了一半、没有提交的内容。 */
function dropUncommitted(P, state) {
    fs.mkdirSync(P.dir, { recursive: true })
    for (const [file, size] of [[P.meta, state.metaBytes], [P.vec, vecBytes(state)]]) {
        if (file === P.vec && modeOf(state) === 'kw') continue
        fs.closeSync(fs.openSync(file, 'a'))
        if (fs.statSync(file).size !== size) fs.truncateSync(file, size)
    }
}

export function chunkText(text, maxChars, stride) {
    const t = text.replace(/\s+/g, ' ').trim()
    if (t.length <= maxChars) return [t]
    const out = []
    for (let s = 0; s < t.length && out.length < 8; s += stride) out.push(t.slice(s, s + maxChars))
    return out
}

export function normalize(v) {
    let s = 0
    for (const x of v) s += x * x
    s = Math.sqrt(s) || 1
    for (let i = 0; i < v.length; i++) v[i] /= s
    return v
}

let localEmbed = null

export async function embedBatch(texts, isQuery = false) {
    if (CFG.provider === 'local') {
        let emb = CFG.localEmbedder
        if (emb && !path.isAbsolute(emb)) emb = path.join(SKILL_DIR, emb)
        if (!emb || !fs.existsSync(emb)) {
            throw new Error(`provider=local 但 localEmbedder 无效：${CFG.localEmbedder || '(未填)'}`)
        }
        if (!localEmbed) {
            localEmbed = (await import(pathToFileURL(emb).href)).embed
        }
        return localEmbed(texts, { model: CFG.model, dtype: CFG.localDtype, isQuery })
    }
    if (!CFG.baseUrl || !CFG.apiKey) {
        throw new Error(describeIssue() || '缺少 embedding 地址或 API key')
    }
    const url = CFG.baseUrl.replace(/\/+$/, '') + '/embeddings'
    for (let attempt = 1; ; attempt++) {
        try {
            const res = await fetch(url, {
                method: 'POST',
                headers: { Authorization: `Bearer ${CFG.apiKey}`, 'Content-Type': 'application/json' },
                body: JSON.stringify({ model: CFG.model, input: texts }),
            })
            if (!res.ok) {
                const error = new Error(`HTTP ${res.status}: ${(await res.text()).slice(0, 300)}`)
                // 请求本身有问题（密钥、模型名、输入过长）时重试没有意义
                error.permanent = res.status >= 400 && res.status < 500 && ![408, 429].includes(res.status)
                throw error
            }
            const j = await res.json()
            if (!j.data?.length) throw new Error('响应无 data: ' + JSON.stringify(j).slice(0, 300))
            return j.data.sort((a, b) => a.index - b.index).map(d => d.embedding)
        } catch (e) {
            if (e.permanent || attempt >= 3) throw e
            await new Promise(r => setTimeout(r, attempt * 4000))
        }
    }
}

function extractFileChunks(file, fromLine) {
    const sid = sidOf(file)
    const lines = readLines(file)
    const chunks = []
    for (let li = fromLine; li < lines.length; li++) {
        const j = parseRecord(lines[li])
        const r = j && extractRecord(j)
        if (!r) continue
        chunkText(r.text, CFG.maxChars, CFG.stride).forEach((p, k) =>
            chunks.push({ sid, line: li + 1, role: r.role, ts: stampOf(j), part: k, text: p }))
    }
    return { chunks, totalLines: lines.length }
}

async function embedChunks(chunks, state) {
    const bufs = []
    let dims = state.dims
    for (let i = 0; i < chunks.length; i += CFG.batchSize) {
        const batch = chunks.slice(i, i + CFG.batchSize)
        const vecs = await embedBatch(batch.map(c => c.text))
        if (vecs.length !== batch.length) throw new Error(`embedding 返回 ${vecs.length} 条，应为 ${batch.length} 条`)
        for (const raw of vecs) {
            const v = normalize(Float32Array.from(raw))
            dims ||= v.length
            if (v.length !== dims) throw new Error(`embedding 维度从 ${dims} 变成 ${v.length}，请用 --force 重建`)
            bufs.push(Buffer.from(v.buffer))
        }
    }
    return { dims, data: Buffer.concat(bufs) }
}

/** 建立或增量更新一个项目的索引。sessions 来自 collectSessions（mtime 降序）。 */
async function buildIndex(enc, sessions, opts = {}) {
    const P = indexPaths(enc)
    if (opts.dry) return buildIndexLocked(P, enc, sessions, opts)
    // 并发建索引保护：同一索引目录同一时刻只允许一个写者。
    const release = acquireLock(P.lock)
    if (!release) {
        const info = readLockInfo(P.lock)
        const who = info ? `pid ${info.pid}@${info.host}（${new Date(info.acquiredAt).toISOString()} 起）` : '未知进程'
        return [`! ${enc}: ${who} 正在建索引，本次跳过。该进程退出后锁会自动失效；确认是误判时可手动删除 ${P.lock}`]
    }
    try {
        return await buildIndexLocked(P, enc, sessions, opts)
    } finally {
        release()
    }
}

async function buildIndexLocked(P, enc, sessions, opts) {
    const out = []
    const { dry, auto, force } = opts
    if (!dry) finishRebuild(P)
    const live = livePaths(P)
    const old = readState(live.state)
    // 自动刷新沿用已有索引的模式，绝不触发重建
    const mode = auto && old ? modeOf(old) : opts.noEmbed ? 'kw' : 'vec'
    if (old && modeOf(old) === 'vec' && mode === 'kw' && !force) {
        return [`! ${enc}: 已有语义索引，--no-embed 会丢掉其中的向量，所以没有做任何改动。`
            + '增量更新请去掉 --no-embed；确实要换成纯关键词索引，请用 index --no-embed --force']
    }

    const R = P.rebuild
    const staged = readState(R.state)
    const resumable = !auto && staged && !staged.done && modeOf(staged) === mode && !rebuildReason(R, staged)
        && sessions.every(e => e.st.size >= (staged.files[sidOf(e.f)]?.size ?? 0))
    let reason = null
    if (old) {
        reason = force ? '按 --force 要求' : rebuildReason(live, old)
            || (modeOf(old) !== mode ? `索引模式 ${modeOf(old)} → ${mode}` : null)
            || (resumable ? '上次重建没有完成' : null)
    }
    if (auto && reason) return [] // 查询时会提示原因
    if (reason) {
        out.push(`${enc}: ${reason}，${dry ? '将' : ''}全量重建${resumable ? `（接着上次中断处继续，已完成 ${Object.keys(staged.files).length} 个会话）` : ''}`)
        const sids = new Set(sessions.map(e => sidOf(e.f)))
        const gone = Object.keys(old.files || {}).filter(sid => !sids.has(sid)).length
        if (gone) out.push(`  原索引中有 ${gone} 个会话的转录文件已不存在，重建后不再包含`)
    }

    const T = reason ? R : P
    const state = (reason ? resumable && staged : old)
        || { version: INDEX_VERSION, id: `${process.pid}-${Date.now()}`, model: CFG.model, mode, dims: 0, rows: 0, metaBytes: 0, files: {} }
    if (!dry) {
        if (!auto && !(reason && resumable)) fs.rmSync(R.dir, { recursive: true, force: true })
        dropUncommitted(T, state)
    }

    if (opts.skipLatest && sessions.length > 1) sessions = sessions.slice(1) // 最新的多半是当前活跃会话，交给 SessionEnd hook 或显式 index
    let totalNew = 0
    let saved = 0
    try {
        for (const e of sessions) {
            if (opts.maxChunks && mode === 'vec' && totalNew >= opts.maxChunks) {
                out.push(`  预算已满(${opts.maxChunks}块)，剩余会话本次未索引（下次查询或 SessionEnd 后台会继续补）`)
                break
            }
            const sid = sidOf(e.f)
            const prev = state.files[sid]
            if (prev && prev.mtimeMs === e.st.mtimeMs && prev.size === e.st.size) continue
            const { chunks, totalLines } = extractFileChunks(e.f, prev?.lines ?? 0)
            if (prev && totalLines < prev.lines) {
                out.push(`! ${shortSid(sid)} 行数变少(${prev.lines}→${totalLines})，跳过；如需重建用 --force`)
                continue
            }
            totalNew += chunks.length
            if (chunks.length) out.push(`  ${dry ? '[dry] ' : ''}${shortSid(sid)}: +${chunks.length} 块`)
            if (dry) continue

            // 整个会话的向量都拿到后才落盘，最后写 state 提交
            const meta = Buffer.from(chunks.map(c => JSON.stringify(c) + '\n').join(''))
            if (mode === 'vec' && chunks.length) {
                const { dims, data } = await embedChunks(chunks, state)
                fs.appendFileSync(T.vec, data)
                state.dims = dims
            }
            fs.appendFileSync(T.meta, meta)
            state.rows += chunks.length
            state.metaBytes += meta.length
            state.files[sid] = { lines: totalLines, size: e.st.size, mtimeMs: e.st.mtimeMs, ...(e.cwd && { cwd: e.cwd }) }
            writeStateSync(T, state)
            saved++
        }
    } catch (e) {
        e.message = `${enc}: 建索引中断，本次已保存 ${saved} 个会话，重跑 index 只处理剩余部分${reason ? '；原索引未改动，仍可使用' : ''}。原因: ${e.message}`
        throw e
    }
    if (dry) return [...out, `[dry] ${enc}: 共将新增 ${totalNew} 块（未调 API，未改动任何文件）`]
    if (reason) {
        writeStateSync(R, { ...state, done: true })
        finishRebuild(P)
    }
    out.push(`${enc}: 新增 ${totalNew} 块，索引就绪${mode === 'kw' ? '（纯关键词索引，查询走 exact；配置好 embedding 后运行不带 --no-embed 的 index 升级为混合检索）' : ''}`)
    return out
}

export async function indexCommand(opts = {}) {
    const project = absPath(opts.project || process.cwd())
    const groups = new Map()
    let noCwd = 0
    for (const e of collectSessions(opts.all ? null : encodeProject(project))) {
        if (!e.enc) { noCwd++; continue }
        const key = fold(e.enc)
        if (!groups.has(key)) groups.set(key, [])
        groups.get(key).push(e)
    }
    const out = []
    if (!groups.size) out.push(`没有找到${opts.all ? '任何' : '该项目的'} Claude/Codex 会话：${opts.all ? `${PROJECTS_ROOT} 与 ${CODEX_SESSIONS_ROOT}` : project}`)
    for (const sessions of groups.values()) out.push(...await buildIndex(sessions[0].enc, sessions, opts))
    if (noCwd) out.push(`! ${noCwd} 个 Codex 会话没有记录 cwd，无法归入项目，未索引`)
    return out
}

/** 查询前的自动增量；没有值得告知的变化时返回空数组。 */
export async function autoRefreshIndex(project) {
    if (!CFG.autoRefresh) return []
    project = absPath(project || process.cwd())
    const enc = encodeProject(project)
    const sessions = collectSessions(enc)
    if (!sessions.length) return []
    // 首次（无索引）：只建关键词让 exact 立即可用，向量首建留给显式 index（避免查询路径全量 embed 卡死）
    // 已有索引：沿用其模式增量；跳过当前活跃会话；embed 有预算上限
    const first = !fs.existsSync(livePaths(indexPaths(enc)).state)
    const out = await buildIndex(enc, sessions, { auto: true, noEmbed: true, skipLatest: true, maxChunks: CFG.autoRefreshMaxChunks })
    if (first) out.push(`（首次仅建关键词索引：语义/混合检索请先运行 ${cli(`index --project "${project}"`)} 建立向量）`)
    return first || out.some(l => /^!|\+/.test(l.trim())) ? out : []
}

// 后台增量索引（detached，供 SessionEnd hook 用）：只维护已建过索引的项目，不给新项目主动建；
// --auto 保证不会在后台触发全量重建或模式升级（那会产生用户没有要求的费用）
export function spawnBackgroundIndex(project) {
    project = absPath(project || process.cwd())
    if (!fs.existsSync(indexPaths(encodeProject(project)).state)) return false
    const child = spawn(process.execPath, [SEMANTIC_CLI, 'index', '--auto', '--project', project], {
        detached: true, stdio: 'ignore', windowsHide: true,
    })
    child.unref()
    return true
}

const isLegacyCodexIndex = (enc, state) => enc === CODEX_INDEX_ENC && state.version !== INDEX_VERSION

function parseMeta(buf) {
    const metas = []
    for (const l of buf.toString('utf8').split('\n')) {
        if (!l) continue
        const m = parseRecord(l)
        if (!m) break // 旧版索引可能留有半行；行号要与向量对应，后面的不能再用
        metas.push(m)
    }
    return metas
}

function loadIndex(enc) {
    const P = indexPaths(enc)
    // 读取途中索引可能刚好被重建结果替换，id 变了或文件被搬走就重读
    for (let attempt = 0; attempt < 5; attempt++) {
        const L = livePaths(P)
        const state = readState(L.state)
        if (!state || isLegacyCodexIndex(enc, state)) return null
        let meta
        let raw = null
        try {
            meta = fs.readFileSync(L.meta)
            if (state.dims && fs.existsSync(L.vec)) raw = fs.readFileSync(L.vec)
        } catch { continue }
        if (readState(livePaths(P).state)?.id !== state.id) continue
        const metas = parseMeta(meta.subarray(0, state.metaBytes ?? meta.length))
        const fa = raw && new Float32Array(new Uint8Array(raw).buffer, 0, Math.floor(raw.length / 4))
        const n = fa ? Math.min(Math.floor(fa.length / state.dims), metas.length) : metas.length
        return { enc, state, fa, metas, n, stale: rebuildReason(L, state) }
    }
    return null
}

/** 编码名有损，同一索引里可能混有另一路径的 Codex 会话，按 cwd 剔除。 */
function onlyProject(ix, project) {
    const foreign = new Set(Object.entries(ix.state.files).filter(([, v]) => v.cwd && !samePath(v.cwd, project)).map(([sid]) => sid))
    if (!foreign.size) return ix
    const keep = []
    for (let i = 0; i < ix.n; i++) if (!foreign.has(ix.metas[i].sid)) keep.push(i)
    const { dims } = ix.state
    const fa = ix.fa && new Float32Array(keep.length * dims)
    if (fa) keep.forEach((from, to) => fa.set(ix.fa.subarray(from * dims, (from + 1) * dims), to * dims))
    return { ...ix, fa, metas: keep.map(i => ix.metas[i]), n: keep.length }
}

export function keywordScores(text, indexes) {
    const q = text.toLowerCase().trim()
    const terms = q.split(/\s+/).filter(t => t.length >= 2)
    const scored = []
    for (const ix of indexes) {
        for (let i = 0; i < ix.n; i++) {
            const t = ix.metas[i].text.toLowerCase()
            let s = 0
            if (q.length >= 2 && t.includes(q)) s += 3
            if (terms.length) {
                let hits = 0
                for (const term of terms) if (t.includes(term)) hits++
                s += 2 * hits / terms.length
            }
            if (s > 0) scored.push({ kw: s, ix, i })
        }
    }
    scored.sort((a, b) => b.kw - a.kw)
    return scored
}

export function rrfFuse(vecList, kwList, K = 60) {
    const keyOf = h => h.ix.enc + ':' + h.i
    const map = new Map()
    vecList.forEach((h, r) => map.set(keyOf(h), { h, s: 1 / (K + r + 1) }))
    kwList.forEach((h, r) => {
        const k = keyOf(h)
        const add = 1 / (K + r + 1)
        const e = map.get(k)
        if (e) e.s += add
        else map.set(k, { h, s: add })
    })
    return [...map.values()].sort((a, b) => b.s - a.s).map(e => ({ ix: e.h.ix, i: e.h.i, score: e.s }))
}

async function rerankHits(queryText, hits, topN) {
    const url = CFG.baseUrl.replace(/\/+$/, '') + '/rerank'
    const res = await fetch(url, {
        method: 'POST',
        headers: { Authorization: `Bearer ${CFG.apiKey}`, 'Content-Type': 'application/json' },
        body: JSON.stringify({ model: CFG.rerankModel, query: queryText, documents: hits.map(h => h.meta.text), top_n: topN }),
    })
    if (!res.ok) throw new Error(`HTTP ${res.status}: ${(await res.text()).slice(0, 200)}`)
    const j = await res.json()
    const results = j.results || j.data
    if (!results?.length) throw new Error('rerank 响应无 results')
    return results.map(r => ({ ...hits[r.index], score: r.relevance_score ?? r.score }))
}

export async function queryLines(text, opts = {}) {
    const out = []
    const top = opts.top || 8
    const project = absPath(opts.project || process.cwd())
    const encs = opts.all ? listDir(INDEX_ROOT) : [encodeProject(project)]
    let indexes = encs.map(loadIndex).filter(Boolean)
    if (!opts.all) indexes = indexes.map(ix => onlyProject(ix, project))
    if (!indexes.length) return [`没有可用索引，先运行 ${cli(opts.all ? 'index --all' : `index --project "${project}"`)}（没有 embedding 配置可加 --no-embed 建纯关键词索引）`]
    for (const ix of indexes) {
        if (ix.stale) out.push(`! ${ix.enc}: ${ix.stale}，本次沿用原索引；重建请运行 ${cli(opts.all ? 'index --all' : `index --project "${project}"`)}`)
    }
    const mode = opts.exact ? 'exact' : opts.semantic ? 'semantic' : 'hybrid'
    let vecList = []
    let kwList = []
    if (mode !== 'exact') {
        const vecIndexes = indexes.filter(ix => ix.fa && ix.state.model === CFG.model) // 不同模型的向量不可比
        if (!vecIndexes.length) {
            if (mode === 'semantic') return [...out, '索引没有当前模型的向量；配置好 embedding 后运行不带 --no-embed 的 index 建立']
            out.push('(索引没有当前模型的向量，本次纯关键词)')
        } else {
            try {
                const qv = normalize(Float32Array.from((await embedBatch([text], true))[0]))
                const hits = []
                for (const ix of vecIndexes) {
                    const dims = ix.state.dims
                    if (dims !== qv.length) continue
                    for (let i = 0; i < ix.n; i++) {
                        let s = 0
                        const off = i * dims
                        for (let d = 0; d < dims; d++) s += ix.fa[off + d] * qv[d]
                        hits.push({ score: s, ix, i })
                    }
                }
                hits.sort((a, b) => b.score - a.score)
                vecList = hits.slice(0, 200)
            } catch (e) {
                if (mode === 'semantic') throw e
                out.push(`(向量腿不可用，降级纯关键词: ${String(e.message).slice(0, 120)})`)
            }
        }
    }
    if (mode !== 'semantic') kwList = keywordScores(text, indexes).slice(0, 200)
    let ranked
    if (vecList.length && kwList.length) ranked = rrfFuse(vecList, kwList)
    else if (vecList.length) ranked = vecList
    else ranked = kwList.map(h => ({ ix: h.ix, i: h.i, score: h.kw }))
    if (!ranked.length) return [...out, '无命中']
    const pool = ranked.slice(0, opts.rerank && CFG.rerankModel ? Math.max(top * 4, 24) : top)
    let picked = pool.map(h => ({ ...h, meta: h.ix.metas[h.i] }))
    const legLabel = vecList.length && kwList.length ? '混合 RRF' : vecList.length ? '纯向量' : '纯关键词'
    if (opts.rerank && CFG.rerankModel) {
        try {
            picked = await rerankHits(text, picked, top)
            out.push(`(${legLabel} 召回 + ${CFG.rerankModel} 精排)`)
        } catch (e) {
            out.push(`(${legLabel}；rerank 不可用已降级: ${String(e.message).slice(0, 120)})`)
            picked = picked.slice(0, top)
        }
    } else {
        picked = picked.slice(0, top)
        out.push(`(${legLabel})`)
    }
    for (const h of picked) {
        const m = h.meta
        out.push(`${h.score.toFixed(4)}  ${shortSid(m.sid)}:${m.line}  [${m.role}${m.ts ? ' ' + m.ts : ''}]${m.part ? ` (段${m.part + 1})` : ''} ${cut(m.text, 180)}`)
    }
    out.push('', `→ 放大上下文: ${cli('expand --id <前缀> --line <行号>')}`)
    return out
}

export function statusLines() {
    const out = []
    for (const enc of listDir(INDEX_ROOT)) { // 每个索引固定两行，doctor 按此计数
        const L = livePaths(indexPaths(enc))
        const state = readState(L.state)
        if (!state) continue
        const rows = state.rows ?? (fs.existsSync(L.meta) ? parseMeta(fs.readFileSync(L.meta)).length : 0)
        const mb = ((safeStat(L.vec)?.size ?? 0) / 1048576).toFixed(1)
        const stale = isLegacyCodexIndex(enc, state) ? '旧的全局 Codex 索引，已不参与查询' : rebuildReason(L, state)
        out.push(enc, `  模式 ${modeOf(state)} / 模型 ${state.model} / ${state.dims} 维 / ${rows} 块 / 向量 ${mb}MB / 覆盖 ${Object.keys(state.files).length} 个会话${stale ? ` / ${stale}` : ''}`)
    }
    return out.length ? out : ['尚无任何索引']
}
