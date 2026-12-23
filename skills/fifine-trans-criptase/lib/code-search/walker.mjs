// 目录遍历：跳过忽略规则命中项、二进制文件、超大文件、符号链接。
import fs from 'node:fs'
import path from 'node:path'
import { assertPathAllowed } from './security.mjs'
import { loadIgnoreRules } from './ignore.mjs'

const BINARY_SNIFF_BYTES = 8192

function looksBinary(filePath) {
    let fd
    try {
        fd = fs.openSync(filePath, 'r')
        const buf = Buffer.alloc(BINARY_SNIFF_BYTES)
        const bytesRead = fs.readSync(fd, buf, 0, BINARY_SNIFF_BYTES, 0)
        for (let i = 0; i < bytesRead; i++) if (buf[i] === 0) return true
        return false
    } catch {
        return true
    } finally {
        if (fd !== undefined) { try { fs.closeSync(fd) } catch { } }
    }
}

/**
 * 递归遍历 rootPath，返回可索引文件列表 + 跳过统计。root 本身先经 allowedRoots 校验；excludeDir 用来跳过索引自身的存放目录。
 * 符号链接一律不跟随：指向根目录外的属于越界；指向根目录内的，真实文件会在自己的路径上被遍历到（或被忽略规则挡下），
 * 跟随只会造成重复收录、死循环或绕过忽略规则。
 */
export function walkFiles(rootPath, { allowedRoots = [], maxFileSizeBytes = 2 * 1024 * 1024, ignoreExtra = [], useGitignore = true, excludeDir = '' } = {}) {
    const resolvedRoot = assertPathAllowed(rootPath, allowedRoots)
    if (!fs.existsSync(resolvedRoot) || !fs.statSync(resolvedRoot).isDirectory()) {
        throw new Error(`root_path 不是有效目录: ${resolvedRoot}`)
    }
    const realRoot = fs.realpathSync(resolvedRoot)
    const ignore = loadIgnoreRules(resolvedRoot, ignoreExtra, useGitignore)
    const out = []
    const skipped = { binary: 0, tooLarge: 0, ignored: 0, sensitive: 0, symlinkEscape: 0, symlinkDuplicate: 0 }

    function walk(dir) {
        let entries
        try { entries = fs.readdirSync(dir, { withFileTypes: true }) } catch (e) {
            if (dir === resolvedRoot) throw e // 根目录读不了不能当成空目录，否则会清空已有索引
            return
        }
        for (const ent of entries) {
            const full = path.join(dir, ent.name)
            const rel = path.relative(resolvedRoot, full).split(path.sep).join('/')
            if (full === excludeDir) continue
            const verdict = ignore.verdict(rel, ent.isDirectory())
            if (verdict) { skipped[verdict]++; continue }
            if (ent.isSymbolicLink()) {
                let real
                try { real = fs.realpathSync(full) } catch { continue }
                const inside = real === realRoot || real.startsWith(realRoot + path.sep)
                skipped[inside ? 'symlinkDuplicate' : 'symlinkEscape']++
                continue
            }
            if (ent.isDirectory()) { walk(full); continue }
            if (!ent.isFile()) continue
            let stat
            try { stat = fs.statSync(full) } catch { continue }
            if (stat.size > maxFileSizeBytes) { skipped.tooLarge++; continue }
            if (looksBinary(full)) { skipped.binary++; continue }
            out.push({ path: full, relPath: rel, size: stat.size, mtimeMs: stat.mtimeMs })
        }
    }
    walk(resolvedRoot)
    return { root: resolvedRoot, files: out, skipped }
}
