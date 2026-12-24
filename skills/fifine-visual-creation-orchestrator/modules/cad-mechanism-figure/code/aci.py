"""机理图：自适应共形推断（ACI）。Gibbs & Candès 2021，arXiv 2106.00170v3，式 (2)。
出图并检查：python check_fig.py aci.py --out .
全部为示意：a、d 用同一份人造数据，d 的 α_t 与区间由式 (2) 逐步算出，不是论文的实验结果。
任务书：
  主线  分布变化后，固定 α 的区间会持续漏盖；所以每步看是否漏盖并微调 α_t，再用新的分位数定区间，最后覆盖恢复。
  颜色  橙=校准分数；蓝=预测区间；青=α_t 与它决定的阈值；紫=核心更新；红=分布变化、漏盖、反馈；深蓝粗线=主流程。"""
import math
import numpy as np
from parts import *

ALPHA, GAMMA = .1, .02              # 目标漏盖率；步长（为了看得清，比论文实验用的 0.005 大）
N, CUT, SHIFT = 60, 15, 1.8          # 步数；变化点；变化后误差放大倍数
MM = 1.5                            # 误差 1 个单位画多少毫米（a、d 相同，便于比较）
TAIL = (126, 190, 187)
quant = lambda p: -math.log(1 - p)   # 校准分数取指数分布，Q(p) 连续且单调不减


def simulate(seed):
    """返回 误差、固定 α 的半宽、ACI 的 α_t、ACI 的半宽；α_t 越出 (0,1) 时返回 None（论文规定此时区间为全集或空集，本图不画）。"""
    g = np.random.default_rng(seed)
    strat = lambda n: g.permutation((np.arange(n) + .5) / n)      # 分层取样：短序列也接近标称比例
    s = np.r_[[quant(p) for p in strat(CUT)], [SHIFT * quant(p) for p in strat(N - CUT)]]
    r = s * g.choice([-1, 1], N)
    a, A, W = ALPHA, [], []
    for v in s:
        if not 1e-9 < a < 1:
            return None
        q = quant(1 - a)
        A.append(a); W.append(q)
        a += GAMMA * (ALPHA - (v > q))                           # 式 (2)
    return r, np.full(N, quant(1 - ALPHA)), np.array(A), np.array(W)


def typical():
    """不挑最好看的种子：在 0–299 号里取变化后 ACI 漏盖数等于中位数的第一个。"""
    runs = [(k, v) for k in range(300) if (v := simulate(k))]
    m = [int((np.abs(v[0]) > v[3])[CUT:].sum()) for _, v in runs]
    k = m.index(int(np.median(m)))
    print('种子', runs[k][0], '，可画种子', len(runs), '个，ACI 漏盖中位数', m[k])
    return runs[k][1]


def interval(f, x, y, h, half, fill=(205, 219, 238), edge=NEW_LINE, mid=True):
    f.rect(x - half, y - h / 2, 2 * half, h, fill=fill, edge=edge, lw=.4)
    if mid:
        f.poly([(x, y - h / 2), (x, y + h / 2)], close=False, edge=edge, lw=.3)


def draw():
    f = Fig('aci', 180, 119)
    r, w0, A, W = typical()
    wave = 1.6 * np.sin(np.arange(N) / 4.5)
    e0, e1 = np.abs(r) > w0, np.abs(r) > W

    def stream(x, y, w, half, err):
        xs = np.linspace(x, x + w, N)
        c = y + wave
        miss = band(f, xs, c - half * MM, c + half * MM, c + r * MM)
        assert miss == err.sum()
        xm = (xs[CUT - 1] + xs[CUT]) / 2
        return xs, xm

    # a 难点 ------------------------------------------------------------
    head(f, 0, 116, 'a', '难点：*α *固定，变化后频繁漏盖')
    panel(f, .3, 65, 69.4, 47, INK, WHITE)
    xs, xm = stream(4, 87, 62, w0, e0)
    f.dash([(xm, 70.5), (xm, 105.9)], ALERT, .4)
    f.text(xm, 108.6, '分布变化', BODY, 'c', ALERT)
    f.circle(58.5, 108.6, 1.05, fill=ALERT, edge=None)
    f.text(60.5, 108.6, '漏盖', SMALL, 'l', ALERT)
    f.text(35, 67.6, '*α*_{t }始终等于* α*，区间宽度不变', SMALL, color=INK)
    # b 由 α_t 得到区间 ---------------------------------------------------
    head(f, 78, 116, 'b', '第* t *步：由* α*_{t }定出预测区间')
    panel(f, 78.3, 65, 101.4, 47, OLD_LINE, BG_WARM)
    bx, by, bw = 84, 77, 2.8
    du = quant(1 - ALPHA) / 8
    H = [27 * math.exp(-du * i) for i in range(14)]
    th = histogram(f, bx, by, bw, H, 8, tail=TAIL)
    f.dash([(th, by), (th, by + 17)], CTRL, .45)
    f.text(th, by + 19.6, '*Q̂*_{t}(1−*α*_{t})', BODY, color=CTRL)
    f.text(th + 9, by + 7.6, '右尾占* α*_{t}', SMALL, color=CTRL)
    f.text(bx + 19.6, by - 3.4, '校准分数* S* = |*μ̂*(*X*) − *Y*|', SMALL, color=INK)
    f.arrow([(126.5, 92), (132, 92)], INK, .35, head=1.8)
    cx, cy, hw = 154.5, 90, 12
    f.poly([(134, cy), (176, cy)], close=False, edge=INK, lw=.3)
    f.text(177.8, cy, '*y*', SMALL, color=INK)
    interval(f, cx, cy, 6, hw)
    f.text(cx, cy + 13.4, '*Ĉ*_{t}(*α*_{t})', 9, color=NEW_LINE)
    f.arrow([(cx, cy + 5.2), (cx + hw, cy + 5.2)], CTRL, .35, head=1.5)
    f.arrow([(cx + hw, cy + 5.2), (cx, cy + 5.2)], CTRL, .35, head=1.5)
    f.text(cx + hw / 2, cy + 8.6, '*Q̂*_{t}(1−*α*_{t})', SMALL, color=CTRL)
    f.text(cx, cy - 5.6, '点预测* μ̂*(*X*_{t})', SMALL, color=INK)
    f.circle(cx - 6, cy, 1.05, fill=INK, edge=None)
    f.circle(cx + hw + 5.5, cy, 1.05, fill=ALERT, edge=None)
    f.text(144.5, 75.5, '*Y*_{t }在内：盖住\nerr_{t} = 0', SMALL, color=INK)
    f.text(168, 75.5, '*Y*_{t }在外：漏盖\nerr_{t} = 1', SMALL, color=ALERT)
    # c 核心更新 -----------------------------------------------------------
    head(f, 0, 55, 'c', '核心：看到* Y*_{t }后更新* α*_{t}')
    panel(f, .3, 2, 103.4, 49, CORE, CORE_BG)
    f.text(52, 46, '*α*_{t+1} = *α*_{t} + *γ*(*α* − err_{t})', 11, color=CORE)
    for y, miss in ((31.6, True), (12.2, False)):
        col = ALERT if miss else INK
        f.rect(2.5, y - 8.7, 99, 17.4, 2, fill=WHITE, edge=CORE, lw=.25)
        # 1 是否漏盖
        f.text(14, y + 5, '漏盖：err_{t} = 1' if miss else '盖住：err_{t} = 0', SMALL, color=col)
        interval(f, 13, y - 2, 4.4, 6.5)
        f.circle(23 if miss else 9.5, y - 2, 1.05, fill=col, edge=None)
        f.arrow([(27, y - 2), (31, y - 2)], CORE, .5, head=1.8)
        # 2 移动 α_t：步长之比 (1−α):α = 9:1
        a0, step = 60.5, -25.2 if miss else 2.8
        f.poly([(33, y - 2), (65.5, y - 2)], close=False, edge=INK, lw=.3)
        f.arrow([(a0, y - 2), (a0 + step, y - 2)], CTRL, .7, head=1.5)
        f.circle(a0, y - 2, .65, fill=WHITE, edge=CTRL, lw=.4)
        f.text(a0 - (0 if miss else 1.6), y - 5.6, '*α*_{t}', SMALL, color=CTRL)
        f.text(a0 + step + (0 if miss else 2.6), y - 5.6, '*α*_{t+1}', SMALL, color=CTRL)
        f.text(49, y + 5, '大步减小* γ*(1−*α*)' if miss else '小步增大* γα*', SMALL, color=CTRL)
        f.arrow([(67, y - 2), (71, y - 2)], CORE, .5, head=1.8)
        # 3 下一步区间：虚线为原宽度
        n, c3 = 11.5 if miss else 6.5, 86.5
        interval(f, c3, y - 2, 4.4, n)
        for s in (-1, 1):
            f.dash([(c3 + s * 7.5, y - 5.6), (c3 + s * 7.5, y + 1.6)], INK, .3)
        f.text(c3, y + 5, '分位数变大，区间变宽' if miss else '分位数略小，区间略窄', SMALL, color=NEW_LINE)
    f.text(101.5, 42.7, '虚线：第* t *步的宽度', SMALL, 'r', INK)
    # d 结果 --------------------------------------------------------------
    head(f, 112, 55, 'd', '结果：同一数据，漏盖后自动放宽')
    panel(f, 112.3, 2, 67.4, 49, FLOW, WHITE)
    xs, xm = stream(117, 34, 60, W, e1)
    y0, ky = 4.5, 100.
    f.dash([(117, y0 + ALPHA * ky), (175.8, y0 + ALPHA * ky)], GRAY, .25)
    p = []
    for i in range(N):                                            # 阶梯线：第 t 步漏盖，第 t+1 步才下降
        p += [(xs[i], y0 + A[i] * ky)] + ([(xs[i + 1], y0 + A[i] * ky)] if i < N - 1 else [])
    f.poly(p, close=False, edge=CTRL, lw=.5)
    f.dash([(xm, 4), (xm, 44.6)], ALERT, .4)
    f.circle(118, 48, 1.05, fill=ALERT, edge=None)
    f.text(120, 48, '漏盖', SMALL, 'l', ALERT)
    f.text(177, 48, '长期看，漏盖比例趋于* α*', SMALL, 'r', INK)
    f.text(xm + 1.2, 19.5, '分布变化', SMALL, 'l', ALERT)
    f.text(115, 11, '*α*_{t}', BODY, color=CTRL)
    f.text(176, y0 + ALPHA * ky + 2, '目标* α*', SMALL, 'r', INK)
    # 连线 ----------------------------------------------------------------
    flow(f, (70.6, 88.5), (77.8, 88.5), '改用\n*α*_{t}')
    flow(f, (84, 64.1), (84, 51.5), '观测到* Y*_{t}', (82.5, 61, 'r'))
    flow(f, (104.6, 26.5), (111.8, 26.5), '逐步\n执行')
    feedback(f, [(98, 51.8), (98, 64.5)], '用* α*_{t+1 }进入第* t*+1 步', (99.5, 61, 'l'))
    print('漏盖数 固定/ACI，变化前', e0[:CUT].sum(), e1[:CUT].sum(), '变化后', e0[CUT:].sum(), e1[CUT:].sum(), 'α 范围', A.min().round(4), A.max().round(4))
    f.save()


if __name__ == '__main__':
    draw()
