"""方法机理图（Nature 分面板风格，CAD 图元绘制）。arch('zh') / arch('en')。各面板均为示意。"""
import sys, math, numpy as np; from cadfig import *
PUR, LP, MP = (98, 70, 150), (240, 234, 248), (214, 200, 234); TEAL, LT = (28, 122, 120), (224, 241, 240); OLD, NEW = (246, 208, 164), (170, 198, 232); INK = (45, 50, 60); GLD = (190, 120, 20)
def bez(p0, p1, p2, p3, n=40): t = np.linspace(0, 1, n)[:, None]; P = [np.array(p, float) for p in (p0, p1, p2, p3)]; return [tuple(v) for v in (1 - t) ** 3 * P[0] + 3 * t * (1 - t) ** 2 * P[1] + 3 * t ** 2 * (1 - t) * P[2] + t ** 3 * P[3]]
def curve(f, *p, color=INK, lw=.35, head=2.0, dash=False):
    q = bez(*p); L = 0; k = len(q) - 1                       # 箭头方向取末端切线，并截去箭头长度
    while L < head and k > 0: L += math.dist(q[k], q[k - 1]); k -= 1
    f.dash(q[:k + 1], color, lw) if dash else f.poly(q[:k + 1], edge=color, lw=lw, close=False, layer='ARROW'); f.arrow([q[k], q[-1]], color, .1, head=min(head, math.dist(q[k], q[-1]) * .999))
def dens(f, x, y, w, h, mu, sg, col, fill, a=.05):
    """小密度曲线，阴影为 [l,u]"""
    X = np.linspace(0, 1, 61); d = np.exp(-.5 * ((X - mu) / sg) ** 2); P = [(x + u * w, y + v * h) for u, v in zip(X, d)]; lo, hi = mu - 1.645 * sg, mu + 1.645 * sg; m = [(px, py) for (px, py), u in zip(P, X) if lo <= u <= hi]
    f.poly([(m[0][0], y)] + m + [(m[-1][0], y)], fill=fill, edge=None); f.poly(P, close=False, edge=col, lw=.45); f.poly([(x, y), (x + w, y)], close=False, edge=INK, lw=.25)
    for u in (lo, hi): f.poly([(x + u * w, y), (x + u * w, y + h * .42)], close=False, edge=col, lw=.4)
    return x + lo * w, x + hi * w
def arch(lang='zh'):
    Z = lang == 'zh'; T = lambda a, b: a if Z else b; f = Fig(('fig3_method_zh' if Z else 'fig3_method_en'), 180, 128); S = 8.5
    def head(x, y, l, t): f.text(x, y, l, 11, 'l', BLACK, bold=True); f.text(x + 4.5, y, t, 9.5, 'l', INK, hei=Z, bold=not Z)
    # ---------------- a 数据流与多长度上下文
    head(0, 125, 'a', T('漂移数据流与多长度上下文', 'Drift and multi-length contexts')); g = np.random.default_rng(3); n = 60; x0, x1, yb = 2, 50, 101; xs = np.linspace(x0, x1, n); c = 40
    ya = np.r_[4 + 2.2 * np.sin(np.arange(c) / 3.2), 13 + 3.6 * np.sin(np.arange(n - c) / 1.9)] + g.normal(0, .55, n); xc = (xs[c - 1] + xs[c]) / 2
    f.rect(x0 - 1, yb - 1, xc - x0 + 1, 20.5, fill=(254, 246, 236), edge=None); f.rect(xc, yb - 1, x1 + 1 - xc, 20.5, fill=(238, 244, 252), edge=None)
    f.poly([(a, yb + b) for a, b in zip(xs[:c], ya[:c])], close=False, edge=GLD, lw=.5); f.poly([(a, yb + b) for a, b in zip(xs[c:], ya[c:])], close=False, edge=BLUE, lw=.5); f.dash([(xc, yb - 1), (xc, yb + 19.5)], RED, .4)
    f.text(xc - 1, yb + 17.3, T('突变', 'shift'), S, 'r', RED); f.text(x0 + 1, yb + 11.5, T('旧规律', 'old regime'), 8, 'l', GLD); f.circle(x1 + 3.6, yb + 12, 1.9, fill=(255, 255, 255), edge=RED, lw=.45); f.text(x1 + 3.6, yb + 12, '?', S, color=RED, bold=True)
    for j, (L, nm) in enumerate(((1., '*W*_{1}'), (.62, '*W*_{2}'), (.36, '*W*_{3}'), (.15, '*W*_{K}'))):
        y = 95 - j * 6.2 - (2.6 if j == 3 else 0); a = x1 - (x1 - x0) * L
        if a < xc: f.rect(a, y - 1.7, xc - a, 3.4, fill=OLD, edge=None)
        f.rect(max(a, xc), y - 1.7, x1 - max(a, xc), 3.4, fill=NEW, edge=None); f.rect(a, y - 1.7, x1 - a, 3.4, edge=INK, lw=.3); f.text(x1 + 3.6, y, nm, S)
        f.arrow([(x1 + 6.6, y), (65.2, 88 + (1.5 - j) * 1.6)], INK, .3, head=1.7)
    f.text((x1 + x0) / 2 + 14, 78.9, '…', 9, color=GRAY); f.text(x0, 68.6, T('每个长度是一个专家：短的新、长的稳', 'Short contexts adapt fast; long ones are stable'), 8, 'l', GRAY)
    # ---------------- b 表格基础模型
    head(64, 125, 'b', T('冻结的表格基础模型：上下文学习', 'Frozen tabular foundation model')); f.rect(65.5, 70, 71, 50.5, 3, fill=LP, edge=PUR, lw=.45)
    gx, gy, cw, ch = 70, 80, 4.4, 4.2; shade = [(255, 255, 255), (229, 222, 243), (206, 193, 231), (183, 166, 217)]; q = np.random.default_rng(5).integers(0, 4, (6, 3))
    for r in range(7):
        for k in range(4):
            y = gy + (6 - r) * ch + (1.4 if r < 6 else 0); col = (NEW if r > 2 else OLD) if k == 3 else shade[q[r, k]] if r < 6 else (255, 255, 255)
            if r == 6 and k == 3: col = (255, 255, 255)
            f.rect(gx + k * cw, y, cw, ch, fill=col, edge=PUR if not (r == 6 and k == 3) else RED, lw=.25 if not (r == 6 and k == 3) else .5)
    f.text(gx + 3.5 * cw, gy + ch / 2, '?', S, color=RED, bold=True); f.text(gx + 1.5 * cw, gy + 7 * ch + 3.6, '*x*', S); f.text(gx + 3.5 * cw, gy + 7 * ch + 3.6, '*y*', S); f.text(gx + 2 * cw, 74.8, T('上下文＋待测样本', 'context + query'), 8)
    f.arrow([(88.4, 96), (92.4, 96)], PUR, .5, head=1.8)
    f.rect(93, 78, 22.5, 36, 2, fill=(255, 255, 255), edge=PUR, lw=.4); f.text(104.2, 74.8, T('Transformer，×*N*层', 'Transformer × *N*'), 8)
    for i, (yy, nm) in enumerate(((101.5, T('特征间注意力', 'across features')), (83.5, T('样本间注意力', 'across samples')))):
        f.text(104.2, yy + 9.3, nm, 8, color=PUR)
        if i == 0:
            P = [(96.6 + 5.1 * k, yy + .4) for k in range(4)]; [f.poly(bez(P[a], (P[a][0], yy + 3 + 1.6 * (b - a)), (P[b][0], yy + 3 + 1.6 * (b - a)), P[b]), close=False, edge=PUR, lw=.2 + .12 * (3 - b + a)) for a in range(4) for b in range(a + 1, 4)]; [f.circle(*p, 1.25, fill=MP, edge=PUR, lw=.3) for p in P]
        else:
            A = [(96.2, yy + 6 - 3.0 * k) for k in range(4)]; B = (112, yy + 1.5); [f.poly([(a[0] + 1.2, a[1]), (B[0] - 1.6, B[1])], close=False, edge=BLUE if k > 1 else GLD, lw=(.2, .25, .6, .75)[k]) for k, a in enumerate(A)]; [f.circle(*a, 1.15, fill=OLD if k < 2 else NEW, edge=INK, lw=.25) for k, a in enumerate(A)]; f.circle(*B, 1.6, fill=(255, 255, 255), edge=RED, lw=.45); f.text(*B, '?', 7.5, color=RED, bold=True)
    f.arrow([(116, 96), (119.6, 96)], PUR, .5, head=1.8); l, u = dens(f, 120, 88, 14.5, 16, .5, .17, PUR, MP); f.text(127.2, 109.3, T('预测分布', 'predictive\ndistribution'), 8, color=PUR); f.text(l, 85.4, '*l*', S); f.text(u, 85.4, '*u*', S); f.text(127.2, 78.4, T('一次前向\n不训练', 'one forward\nno training'), 8, color=GRAY)
    # ---------------- c 专家输出
    head(142, 125, 'c', T('专家预测分布', 'Expert outputs')); f.arrow([(137, 96), (141.3, 96)], PUR, .7, head=2.2)
    for j, (mu, sg, nm, col, fl) in enumerate(((.38, .19, '*W*_{1}', GLD, OLD), (.5, .15, '*W*_{2}', TEAL, (190, 224, 222)), (.62, .085, '*W*_{K}', BLUE, NEW))):
        y = 107 - j * 15.5 - (0 if j < 2 else 2.5); dens(f, 149, y, 28, 9.5, mu, sg, col, fl); f.text(145, y + 3, nm, S)
        f.text(149 + mu * 28, y - 2.3, f'*l*_{{{("1", "2", "K")[j]}}}      *u*_{{{("1", "2", "K")[j]}}}' if False else '', 7)
    f.dash([(149 + .62 * 28, 71), (149 + .62 * 28, 119.5)], RED, .35); f.text(149 + .62 * 28 + 1, 118, T('真值', 'truth'), 8, 'l', RED); f.text(163, 85.2, '…', 9, color=GRAY)
    # ---------------- d 两层聚合
    head(0, 60, 'd', T('两层在线聚合', 'Two-level online aggregation')); f.rect(.3, 11, 83, 45.5, 3, fill=(240, 245, 252), edge=BLUE, lw=.45); ex = [(9, 49.5 - 8.6 * k) for k in range(5)]; nm = ['1', '2', '3', '…', 'K']; cE = [OLD, (250, 226, 196), (214, 226, 240), (255, 255, 255), NEW]
    rh = [(38, 48 - 7.3 * k) for k in range(5)]; rn = ['.8', '.9', '.95', '.98', '.995']; Wt = np.array([[.02, .02, .08, .1, .78], [.03, .05, .15, .12, .65], [.08, .12, .3, .1, .4], [.3, .25, .25, .1, .1], [.55, .25, .1, .06, .04]]); v = [.42, .3, .16, .08, .04]
    for a, A_ in enumerate(ex):
        for b, B_ in enumerate(rh):
            if a != 3: f.poly([(A_[0] + 3, A_[1]), (B_[0] - 3.1, B_[1])], close=False, edge=BLUE if Wt[b][a] > .3 else (170, 186, 208), lw=.12 + 1.1 * Wt[b][a])
    for b, B_ in enumerate(rh): f.poly([(B_[0] + 3.1, B_[1]), (59.5, 33.4)], close=False, edge=TEAL if v[b] > .2 else (165, 200, 198), lw=.15 + 2.2 * v[b])
    for a, A_ in enumerate(ex):
        if a == 3: f.text(*A_, '⋮' if False else '…', 9, color=GRAY, rot=90)
        else: f.circle(*A_, 3, fill=cE[a], edge=INK, lw=.35); f.text(*A_, nm[a] if a < 4 else '*K*', S)
    for b, B_ in enumerate(rh): f.circle(*B_, 3.05, fill=LT, edge=TEAL, lw=.4); f.text(*B_, rn[b], 7.5)
    f.circle(63, 33.4, 3.6, fill=(255, 255, 255), edge=NAVY, lw=.6); f.text(63, 33.4, 'Σ', 11, color=NAVY, bold=True); f.arrow([(66.8, 33.4), (71, 33.4)], NAVY, .6, head=1.9); f.box(71.4, 28.2, 10.4, 10.4, '*l*_{t}\n*u*_{t}', 9, r=1.2, edge=NAVY, lw=.45)
    f.text(23.5, 53.6, T('权重*w*_{t,k}', 'weights *w*_{t,k}'), 8, color=BLUE); f.text(38, 53.6, T('遗忘率*ρ*', 'decay *ρ*'), 8, color=TEAL) if Z else f.text(40, 53.6, 'decay *ρ*', 8, color=TEAL); f.text(55, 47.5, T('上层权重*v*_{t,r}', 'upper *v*_{t,r}'), 8, color=TEAL); f.text(62, 17, T('短记忆：突变后\n权重立即转向新数据', 'short memory moves\nweight to new data'), 8, color=GRAY)
    # ---------------- e 校准
    head(89, 60, 'e', T('自适应校准', 'Adaptive calibration')); f.rect(89.3, 11, 38, 45.5, 3, fill=(254, 248, 238), edge=GLD, lw=.45); f.arrow([(83.8, 33.4), (88.8, 33.4)], NAVY, .7, head=2.2); H_ = [3, 6.5, 10, 12, 10.5, 8, 5.5, 3.6, 2.2, 1.2, .7]; bx, by, bw = 93.5, 31, 2.7
    for i, h in enumerate(H_): f.rect(bx + i * bw, by, bw, h, fill=(246, 208, 164) if i < 8 else (222, 120, 90), edge=(255, 255, 255), lw=.2)
    f.poly([(bx - 1, by), (bx + 11 * bw + 1, by)], close=False, lw=.3); f.dash([(bx + 8 * bw, by), (bx + 8 * bw, by + 15.5)], RED, .45); f.text(bx + 8 * bw + 1, by + 13.8, '*q*_{t}', 9, 'l', RED); f.text(bx + 14, by - 3, T('最近200步的分数', 'scores, last 200 steps'), 8); f.text(108.3, 53.2, T('误差÷平滑宽度', 'error ÷ smoothed width'), 8, color=GLD)
    f.poly([(93.5, 15), (93.5, 23.5)], close=False, lw=.25); f.poly([(93.5, 15), (123.5, 15)], close=False, lw=.25); aa = [4.5] * 8 + [4.5 - 3.4 * (1 - math.exp(-i / 2)) for i in range(1, 7)] + [1.2 + 3.3 * (1 - math.exp(-i / 5)) for i in range(1, 17)]; f.poly([(94 + i, 15 + a) for i, a in enumerate(aa)], close=False, edge=RED, lw=.5); f.text(119.5, 22.3, '*α*_{t}', 9, color=RED)
    # ---------------- f 输出
    head(133, 60, 'f', T('预测区间', 'Prediction interval')); f.rect(133.3, 11, 46.4, 45.5, 3, fill=(255, 255, 255), edge=NAVY, lw=.45); f.arrow([(127.8, 33.4), (132.8, 33.4)], NAVY, .7, head=2.2); m = 44; X_ = np.linspace(137, 176.5, m); c2 = 17; mu = np.r_[24 + 2.2 * np.sin(np.arange(c2) / 2.4), 38 + 3.2 * np.sin(np.arange(m - c2) / 2.0)]; c3 = c2 + 2; hw = np.r_[np.full(c3, 3.4), 7.5 * np.exp(-np.arange(m - c3) / 5) + 3.6]; ctr = mu.copy(); ctr[c2:c3] = ctr[c2 - 1] + .4; ctr[c3:c3 + 6] -= 3.5 * np.exp(-np.arange(6) / 2); g = np.random.default_rng(11); yy = mu + np.clip(g.normal(0, 1.5, m), -2.7, 2.7)
    f.poly([(a, b) for a, b in zip(X_, ctr + hw)] + [(a, b) for a, b in zip(X_[::-1], (ctr - hw)[::-1])], fill=(205, 219, 238), edge=None); [f.poly([(a, b) for a, b in zip(X_, ctr + s * hw)], close=False, edge=BLUE, lw=.35) for s in (1, -1)]; xm = (X_[c2 - 1] + X_[c2]) / 2; f.dash([(xm, 14), (xm, 55)], RED, .35)
    for a, b, o, w_ in zip(X_, yy, ctr, hw): miss = abs(b - o) > w_; f.circle(a, b, .75 if not miss else 1.05, fill=RED if miss else INK, edge=None)
    f.text(158, 15.4, T('先放宽，再收窄', 'widens, then narrows'), 8, 'l' if not Z else 'l', GRAY) if Z else f.text(155.5, 15.4, 'widens, then narrows', 7.5, 'l', GRAY); f.circle(139, 52, 1.05, fill=RED, edge=None); f.text(141, 52, T('漏盖', 'miss'), 8, 'l', RED)
    # ---------------- 连线：c→d，反馈
    curve(f, (163, 69), (163, 62.5), (70, 70) if Z else (84, 68), (33 if Z else 56, 57.2), color=NAVY, lw=.7, head=2.4); f.text(121, 63.2, T('各专家的*l*_{k}、*u*_{k}', 'expert quantiles *l*_{k}, *u*_{k}'), 8, color=NAVY)
    f.arrow([(156, 10.6), (156, 4), (41, 4), (41, 10.4)], RED, .45, True, head=2.2); f.arrow([(108, 4), (108, 10.4)], RED, .45, True, head=2.2); f.box(127, 1.6, 22, 5, T('观测真值*y*_{t}', 'observe *y*_{t}'), 8, r=1, edge=RED, lw=.4, color=RED); f.text(74, 6.2, T('更新损失与两层权重', 'update losses and weights'), 8, color=RED)
    f.save()
if __name__ == '__main__': [arch(l) for l in (sys.argv[1:] or ['zh', 'en'])]
