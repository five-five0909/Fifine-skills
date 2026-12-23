// 共享文件锁 + 原子写：转录索引与代码索引共用，防止两个客户端的 MCP 进程并发建索引时互相踩写。
import fs from 'node:fs'
import path from 'node:path'
import os from 'node:os'

const DEFAULT_STALE_MS = 10 * 60 * 1000 // 只用于无法判断持有者死活的锁（来自其他主机，或内容损坏）
const RECLAIM_GUARD_MS = 30 * 1000

/** 进程启动时刻（开机后的时钟滴答数），用来识别 PID 被复用；仅 Linux 可得，其他系统返回 null。 */
function processStart(pid) {
    try {
        const stat = fs.readFileSync(`/proc/${pid}/stat`, 'utf8')
        const fields = stat.slice(stat.lastIndexOf(')') + 2).split(' ')
        return fields[0] === 'Z' ? 'zombie' : fields[19] || null // 僵尸进程已退出，只是还没被父进程回收
    } catch { return null }
}

function holderAlive({ pid, start }) {
    try { process.kill(pid, 0) } catch (e) { if (e.code !== 'EPERM') return false }
    const now = start && processStart(pid)
    return !now || now === start
}

function readRaw(p) {
    try { return fs.readFileSync(p, 'utf8') } catch { return null }
}

function ageMs(p) {
    try { return Date.now() - fs.statSync(p).mtimeMs } catch { return 0 }
}

function isStale(lockPath, raw, staleMs) {
    let info = null
    try { info = JSON.parse(raw) } catch { }
    if (info?.host === os.hostname() && Number.isInteger(info.pid) && info.pid > 0) return !holderAlive(info)
    return (info?.acquiredAt ? Date.now() - info.acquiredAt : ageMs(lockPath)) >= staleMs
}

/** 删除陈旧锁。用另一把短锁串行化并复核内容，避免两个进程同时回收时误删对方刚建的新锁。 */
function reclaim(lockPath, staleRaw) {
    const guard = `${lockPath}.reclaim`
    try {
        fs.writeFileSync(guard, '', { flag: 'wx' })
    } catch {
        if (ageMs(guard) > RECLAIM_GUARD_MS) fs.rmSync(guard, { force: true })
        return
    }
    try {
        if (readRaw(lockPath) === staleRaw) fs.rmSync(lockPath, { force: true })
    } finally {
        fs.rmSync(guard, { force: true })
    }
}

/**
 * 尝试获取文件锁。成功返回 release() 函数；锁被占用返回 null。
 * 锁文件记录 {pid, host, acquiredAt, start}：同一主机上持有进程还在就不可抢，已退出则立即回收；
 * 其他主机的锁无法判断死活，超过 staleMs 才回收。
 */
export function acquireLock(lockPath, { staleMs = DEFAULT_STALE_MS } = {}) {
    fs.mkdirSync(path.dirname(lockPath), { recursive: true })
    const payload = JSON.stringify({ pid: process.pid, host: os.hostname(), acquiredAt: Date.now(), start: processStart(process.pid) })
    const tryCreate = () => {
        try {
            fs.writeFileSync(lockPath, payload, { flag: 'wx' }) // 独占创建，已存在则抛错
            return true
        } catch (e) {
            if (e.code !== 'EEXIST') throw e
            return false
        }
    }
    if (!tryCreate()) {
        const raw = readRaw(lockPath)
        if (raw !== null) {
            if (!isStale(lockPath, raw, staleMs)) return null
            reclaim(lockPath, raw)
        }
        if (!tryCreate()) return null
    }
    return () => { try { if (readRaw(lockPath) === payload) fs.rmSync(lockPath, { force: true }) } catch { } }
}

/** 锁占用信息（供"清晰提示占用者"使用），无锁则返回 null。 */
export function readLockInfo(lockPath) {
    if (!fs.existsSync(lockPath)) return null
    try { return JSON.parse(fs.readFileSync(lockPath, 'utf8')) } catch { return null }
}

/**
 * 原子写：写临时文件后 rename 替换目标文件，避免并发读取到半写入内容。
 * writerFn(tmpPath) 负责把内容写进 tmpPath（可多次 write/append）。
 */
export function atomicWriteSync(targetPath, writerFn) {
    fs.mkdirSync(path.dirname(targetPath), { recursive: true })
    const tmpPath = `${targetPath}.tmp-${process.pid}-${Date.now()}`
    try {
        writerFn(tmpPath)
        fs.renameSync(tmpPath, targetPath)
    } catch (e) {
        try { fs.rmSync(tmpPath, { force: true }) } catch { }
        throw e
    }
}

/** 原子追加：先复制现有内容到临时文件、追加新内容，再 rename——用于 meta.jsonl/vec.bin 这类持续追加的索引文件。 */
export function atomicAppendSync(targetPath, chunkBuffers) {
    atomicWriteSync(targetPath, (tmpPath) => {
        if (fs.existsSync(targetPath)) fs.copyFileSync(targetPath, tmpPath)
        const fd = fs.openSync(tmpPath, 'a')
        try { for (const buf of chunkBuffers) fs.writeSync(fd, buf) } finally { fs.closeSync(fd) }
    })
}
