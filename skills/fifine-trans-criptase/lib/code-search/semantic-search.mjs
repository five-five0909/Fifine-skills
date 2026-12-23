// semantic 检索：查询向量 · 索引向量点积排序（向量已归一化，点积=余弦相似度），复用 scripts/lib.mjs 的 embedBatch/normalize。
import { embedBatch, normalize } from '../../scripts/lib.mjs'
import { loadSharedConfig } from '../shared/config.mjs'

export async function semanticSearch(indexes, queryText, limit = 200) {
    const { model } = loadSharedConfig()
    const withVec = indexes.filter((ix) => ix.fa)
    if (!withVec.length) return { hits: [], notes: ['索引无向量（纯关键词索引），配置 key 后重跑 code-index（不带 --no-embed）可升级'] }
    // 不同模型的向量不可比，维度碰巧相同也一样
    const vecIndexes = withVec.filter((ix) => !ix.state.model || ix.state.model === model)
    if (!vecIndexes.length) return { hits: [], notes: [`索引由 ${withVec[0].state.model} 生成，当前模型是 ${model}，请重跑 code-index`] }

    const notes = []
    let qv
    try {
        qv = normalize(Float32Array.from((await embedBatch([queryText], true))[0]))
    } catch (e) {
        return { hits: [], notes: [`向量检索不可用: ${String(e.message).slice(0, 160)}`], failed: true }
    }

    const hits = []
    for (const ix of vecIndexes) {
        const dims = ix.state.dims
        if (dims !== qv.length) { notes.push(`${ix.enc} 索引维度 ${dims} ≠ 当前查询维度 ${qv.length}，已跳过（embedding 模型换过？force 重建）`); continue }
        for (let i = 0; i < ix.n; i++) {
            let s = 0
            const off = i * dims
            for (let d = 0; d < dims; d++) s += ix.fa[off + d] * qv[d]
            hits.push({ ix, i, score: s })
        }
    }
    hits.sort((a, b) => b.score - a.score)
    return { hits: hits.slice(0, limit), notes }
}
