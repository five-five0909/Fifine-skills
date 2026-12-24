import sys, numpy as np; from cadfig import *
def roadmap():
    f = Fig('fig2_roadmap', 150, 120); LX, LW, X0, X1 = 1, 21, 26, 134; h, gap = 17.5, 5.6
    R = [('问题与基线', ['六篇基线论文复现\n官方代码或原文协议\n全部随机种子', '漂移数据流\n突变、渐变、重现\n官方生成器', '真实数据\n能源、交通、空气\n公开事件日期']),
         ('方法构建', ['多长度上下文专家\nTabPFN v2、TabICLv2\n只做前向计算', '分位数在线聚合\n折扣分位数损失\n分层指数加权', '区间校准\n滑动窗口分数\n自适应显著性水平']),
         ('理论分析', ['聚合损失上界\n任意数据序列成立', '固定窗口不可能\n在所有漂移上最好', '非交换条件下\n覆盖率下界']),
         ('机制增强', ['主线：变点对齐', '对照：检索相似历史', '对照：上下文内堆叠']),
         ('实验验证', ['预注册对比\nCOMA、PID、SPCI等\n统计检验', '归因与消融\n替换基础模型\n逐项去除组件', '稳健性\n覆盖目标、缺失、延迟\n计算时间']),
         ('成果', ['SCI论文', '开源代码与数据流程', '硕士学位论文'])]
    H = [17.5, 17.5, 14, 11, 17.5, 11]; y = 119; mid = []
    for (nm, bx), hh in zip(R, H):
        y -= hh; f.box(LX, y, LW, hh, nm, 9.5, r=0, fill=LB, edge=NAVY, lw=.4, color=NAVY, hei=True); w = (X1 - X0 - 12) / 3
        for i, t in enumerate(bx):
            x = X0 + i * (w + 6); f.box(x, y, w, hh, t, 8.5, r=1.5)
            if i: f.arrow([(x - 5.4, y + hh / 2), (x - .5, y + hh / 2)], lw=.35, head=1.8)
        mid.append((y, hh)); y -= gap
    for (a, _), (b, hb) in zip(mid, mid[1:]): f.arrow([((X0 + X1) / 2, a - .5), ((X0 + X1) / 2, b + hb + .5)], color=NAVY, lw=.8, head=2.4)
    e, m = mid[4], mid[3]; ye, ym = e[0] + e[1] / 2, m[0] + m[1] / 2
    f.arrow([(X1 + .6, ye), (X1 + 5, ye), (X1 + 5, ym), (X1 + .6, ym)], color=RED, lw=.4, dash=True, head=2); f.text(X1 + 9.5, (ye + ym) / 2, '未达判据：如实记录\n收窄结论或换机制', 7.5, color=RED, rot=90)
    t = mid[2]; yt = t[0] + t[1] / 2; f.arrow([(X1 + .6, yt), (X1 + 3, yt), (X1 + 3, mid[1][0] + mid[1][1] / 2), (X1 + .6, mid[1][0] + mid[1][1] / 2)], color=NAVY, lw=.4, dash=True, head=2); f.text(X1 + 7, (yt + mid[1][0] + mid[1][1] / 2) / 2, '约束设计', 7.5, color=NAVY, rot=90); f.save()
def frame():
    f = Fig('图3_方法框架', 150, 96); y0 = 80
    f.text(1, 93.5, '数据流', 9, 'l', NAVY, hei=True)
    n = 26; cw = 3.6; x0 = 16
    for i in range(n): f.rect(x0 + i * cw, 90.5, cw, 5, fill=LO if i < 15 else LB, edge=GRAY, lw=.18)
    f.rect(x0 + n * cw, 90.5, cw, 5, fill=(255, 255, 255), edge=RED, lw=.5); f.text(x0 + n * cw + cw / 2, 93, '?', 9, color=RED, bold=True)
    f.text(x0 + n * cw + 5.5, 93, '第*t*步：已知*x*_{t}，待估*y*_{t}', 8, 'l'); xc = x0 + 15 * cw; f.dash([(xc, 96), (xc, 67.5)], RED, .35); f.text(xc - 1, 88.6, '变点', 7.5, 'r', RED)
    xe = x0 + n * cw
    for j, (L, nm) in enumerate(((23, '长上下文*W*=500'), (15, '中上下文*W*=150'), (6, '短上下文*W*=20'))):
        y = 83 - j * 7; xs = xe - L * cw; o = max(0, L - 11) * cw
        if o: f.rect(xs, y - 2, o, 4, fill=LO, edge=None)
        f.rect(xs + o, y - 2, L * cw - o, 4, fill=LB, edge=None); f.rect(xs, y - 2, L * cw, 4, edge=NAVY, lw=.35); f.text(xe + 5.5, y, nm, 8, 'l')
    f.text(1, 76, '上下文\n专家', 9, 'l', NAVY, hei=True)
    f.arrow([(21.5, 71), (21.5, 60.6)], NAVY, .7, head=2.3); f.text(24, 65.5, '每个上下文作为一个专家（长度为示意，不按比例）', 7.5, 'l', GRAY)
    # 第二行
    def blk(x, y, w, h, t, s, fill): f.box(x, y, w, h, '', fill=fill, edge=NAVY, lw=.4); f.text(x + w / 2, y + h - 3.6, t, 9, color=NAVY, hei=True); f.text(x + w / 2, (y + h - 5.5 + y) / 2, s, 8)
    blk(1, 32, 41, 28, '表格基础模型（冻结）', 'TabPFN v2、TabICLv2\n每个上下文一次前向\n输出下、上分位数\n*l*_{t,k}，*u*_{t,k}', LG)
    blk(50, 32, 48, 28, '两层在线聚合', '内层：每个遗忘率*ρ*_{r}\n按折扣损失给专家加权\n外层：对各遗忘率再加权\n*l*_{t}=Σ_{k}*w*_{t,k}*l*_{t,k}，*u*_{t}同理', LB)
    blk(106, 32, 43, 28, '区间校准', '分数=max(*l*_{t}−*y*_{t}，*y*_{t}−*u*_{t})/*d*_{t}\n*d*_{t}为平滑后的区间宽度\n最近200步分数取分位数*q*_{t}\nDtACI调整水平*α*_{t}', LO)
    f.arrow([(42.5, 46), (49.5, 46)], lw=.5, head=2.2); f.arrow([(98.5, 46), (105.5, 46)], lw=.5, head=2.2)
    f.box(98, 13, 51, 11, '预测区间*C*_{t}=[*l*_{t}−*q*_{t}*d*_{t}，*u*_{t}+*q*_{t}*d*_{t}]', 8.5, fill=(255, 255, 255), edge=RED, lw=.5); f.arrow([(127.5, 31.5), (127.5, 24.5)], lw=.5, head=2.2)
    f.box(50, 13, 40, 11, '观测到真实值*y*_{t}', 9, fill=LY); f.arrow([(97.5, 18.5), (90.5, 18.5)], lw=.4, head=2)
    f.arrow([(74, 24.5), (74, 31.5)], RED, .4, True); f.text(75.5, 28, '更新损失与权重', 7.5, 'l', RED)
    f.arrow([(49.5, 18.5), (21.5, 18.5), (21.5, 31.5)], RED, .4, True); f.text(35, 20.8, '加入上下文', 7.5, color=RED)
    f.arrow([(70, 12.5), (70, 7), (146.5, 7), (146.5, 12)], RED, .4, True) if False else None
    f.text(75, 5.5, '实线：当步预测；虚线：得到真值后的更新。全程不训练、不微调基础模型。', 8, color=GRAY); f.save()
def axes(f, x, y, w, h, xt, yt, xl, yl, fx, fy):
    f.poly([(x, y + h), (x, y), (x + w, y)], close=False, lw=.35)
    for v, s in xt: f.poly([(x + fx(v), y), (x + fx(v), y - 1)], close=False, lw=.25); f.text(x + fx(v), y - 3, s, 7.5)
    for v, s in yt: f.poly([(x, y + fy(v)), (x - 1, y + fy(v))], close=False, lw=.25); f.text(x - 1.6, y + fy(v), s, 7.5, 'r')
    f.text(x + w / 2, y - 7, xl, 8); f.text(x - 9, y + h / 2, yl, 8, rot=90)
def mech():
    f = Fig('fig1_shift', 150, 112); D = np.load(H / 'weights_shift.npz')
    # (a) 旧数据占比示意
    f.text(2, 109, '（a）变点后第40步，各长度上下文中旧规律数据的比例', 8.5, 'l', NAVY, hei=True); X0, S = 28, .19; xe = X0 + 500 * S; c = xe - 40 * S
    for j, W in enumerate((500, 250, 100, 45, 20)):
        y = 101 - j * 6.6; o = max(0, W - 40); f.text(X0 - 2 - 0, y, f'*W*={W}', 8, 'r')
        if o: f.rect(xe - W * S, y - 1.9, o * S, 3.8, fill=(247, 214, 178), edge=None)
        f.rect(max(c, xe - W * S), y - 1.9, min(W, 40) * S, 3.8, fill=(176, 200, 232), edge=None); f.rect(xe - W * S, y - 1.9, W * S, 3.8, edge=BLACK, lw=.25); f.text(xe + 3, y, f'旧数据{100 * o / W:.0f}%', 8, 'l', RED if o / W > .5 else BLACK)
    f.dash([(c, 104.6), (c, 71)], RED, .35); f.text(c - 1, 69.6, '变点', 7.5, 'r', RED); f.text(xe, 69.6, '当前', 7.5, 'c')
    f.rect(38, 70, 5, 3, fill=(247, 214, 178), edge=None); f.text(44, 71.5, '变点前（旧规律）', 7.5, 'l'); f.rect(68, 70, 5, 3, fill=(176, 200, 232), edge=None); f.text(74, 71.5, '变点后（新规律）', 7.5, 'l')
    C = (RED, ORANGE, BLUE); NM = ('短窗≤60', '中窗80—150', '长窗≥250')
    for i, (k, t) in enumerate((('S1', '（b）线性突变流：权重实测'), ('recurrent', '（c）规律重现流：权重实测'))):
        x, y, w, h = 13 + i * 75, 15, 60, 38; G = D[k]; f.text(x - 11, y + h + 8, t, 8.5, 'l', NAVY, hei=True); fx = lambda v: (v + 50) / 250 * w; fy = lambda v: v * h
        axes(f, x, y, w, h, [(v, str(v).replace('-', '−')) for v in (-50, 0, 50, 100, 150, 200)], [(v, f'{v:g}') for v in (0, .25, .5, .75, 1)], '距变点步数', '权重合计', fx, fy); f.dash([(x + fx(0), y), (x + fx(0), y + h)], GRAY, .25)
        for j in range(3): f.poly([(x + fx(v), y + fy(float(G[60 + v, j]))) for v in range(-50, 201, 2)], close=False, edge=C[j], lw=.5)
    for j in range(3): f.poly([(34 + j * 32, 3), (40 + j * 32, 3)], close=False, edge=C[j], lw=.6); f.text(41.5 + j * 32, 3, NM[j], 8, 'l')
    f.save()
if __name__ == '__main__': [globals()[n]() for n in (sys.argv[1:] or ('roadmap', 'mech'))]
