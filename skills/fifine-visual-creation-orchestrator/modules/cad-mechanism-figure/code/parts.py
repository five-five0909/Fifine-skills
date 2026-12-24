"""机理图零件库：机理图里反复出现的画法。坐标与尺寸单位一律为毫米，原点在左下角。
配色只有一套语义，换题目时改"代表什么"，不要新增颜色。
字号和线宽随 CADFIG_PROFILE 变：脚本里用 LETTER、TITLE、BODY、SMALL 和 LW[…]，不要写死数字，换规范时才不会超限。
换规范后文字变小、画布变宽，坐标要跟着重排，不能只改开关。"""
import math
import numpy as np
from cadfig import *

Fig.MIN_DASH = .35
INK = (45, 50, 60)                                        # 正文线条、数据点
OLD, OLD_LINE = (246, 208, 164), (190, 120, 20)           # 旧 / 原状态 / 校准
NEW, NEW_LINE = (170, 198, 232), BLUE                     # 新 / 变化后
CORE, CORE_MID, CORE_BG = (98, 70, 150), (214, 200, 234), (240, 234, 248)   # 核心模块
CTRL, CTRL_BG = (28, 122, 120), (224, 241, 240)           # 控制量、第二层结构
FLOW, ALERT = NAVY, RED                                   # 主流程箭头；突变、真值、错误、反馈
WHITE, BG_BLUE, BG_WARM = (255, 255, 255), (240, 245, 252), (254, 248, 238)
# 字号（pt）：面板字母、面板标题、正文、注释；画布宽度（mm）；线宽（mm）
LETTER, TITLE, BODY, SMALL, WIDTH = {'thesis': (11, 9.5, 8.5, 8, 180), 'elsevier': (11, 9.5, 8.8, 8.8, 190), 'nature': (8, 7, 7, 6.7, 183)}[PROFILE]
LW = {'thesis': dict(flow=.7, panel=.45, curve=.5, back=.45, line=.35, thin=.25, net=(.12, 1.1)),
      'elsevier': dict(flow=.52, panel=.45, curve=.5, back=.45, line=.35, thin=.25, net=(.12, .4)),       # 官方 0.1–1.5 pt
      'nature': dict(flow=.35, panel=.25, curve=.35, back=.25, line=.2, thin=.12, net=(.09, .26))}[PROFILE]   # 官方 0.25–1 pt


def head(f, x, y, letter, title, cjk=True):
    """面板字母加标题。标题写成"这一步做什么"，不写"模块一"。"""
    f.text(x, y, letter, LETTER, 'l', BLACK, bold=True)
    f.text(x + 4.5, y, title, TITLE, 'l', INK, hei=cjk, bold=not cjk)


def panel(f, x, y, w, h, edge=NEW_LINE, fill=BG_BLUE):
    f.rect(x, y, w, h, 3, fill=fill, edge=edge, lw=LW['panel'])


def _label(f, kind, pts, label, at, color):
    """记下这条连线，供检查器核对有没有说明；给了 label 就写在线旁。at=(x, y, 对齐) 可指定位置。"""
    f.links.append(dict(kind=kind, pts=[tuple(p[:2]) for p in pts], label=label))
    if not label:
        return
    if at is None:
        a, b = max(zip(pts, pts[1:]), key=lambda q: math.dist(q[0][:2], q[1][:2]))       # 最长的一段
        x, y, n = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, label.count('\n') + 1
        at = (x, y + (n * 1.38 / 2 * SMALL + 1.5) * PT + .5, 'c') if abs(b[0] - a[0]) >= abs(b[1] - a[1]) else (x + 1.5, y, 'l')
    f.text(at[0], at[1], label, SMALL, at[2], color)


def flow(f, a, b, label=None, at=None, color=FLOW, lw=None):
    """面板之间的主流程：粗实线。label 写清"传了什么"，例如 *q*_{t}，不要只画箭头。"""
    f.arrow([a, b], color, lw or LW['flow'], head=2.2)
    _label(f, '主流程箭头', [a, b], label, at, color)


def feedback(f, pts, label=None, at=None, color=ALERT):
    """看到结果后才发生的更新：红色虚线，走面板外侧，用直角折线。
    有几个终点就调用几次，每次都写 label，说明这个终点更新了什么。"""
    f.arrow(pts, color, LW['back'], True, head=2.2)
    _label(f, '反馈线', pts, label, at, color)


def bezier(p0, p1, p2, p3, n=80):
    t = np.linspace(0, 1, n)[:, None]
    p = [np.array(q, float) for q in (p0, p1, p2, p3)]
    return [tuple(map(float, v)) for v in (1 - t) ** 3 * p[0] + 3 * t * (1 - t) ** 2 * p[1] + 3 * t ** 2 * (1 - t) * p[2] + t ** 3 * p[3]]


def curve(f, p0, p1, p2, p3, label=None, at=None, color=FLOW, lw=None, headlen=2.4):
    """跨行的回流曲线。箭头朝向取末端方向，箭杆正好接到箭头底边。"""
    lw = lw or LW['flow']
    q = bezier(p0, p1, p2, p3)
    tip, k = q[-1], len(q) - 1
    while k > 0 and math.dist(q[k], tip) < headlen:
        k -= 1
    d = math.dist(q[k], tip)
    base = (tip[0] - (tip[0] - q[k][0]) / d * headlen, tip[1] - (tip[1] - q[k][1]) / d * headlen)
    f.poly(q[:k + 1] + [base], edge=color, lw=lw, close=False, layer='ARROW')
    u, v, w = (tip[0] - base[0]) / headlen, (tip[1] - base[1]) / headlen, headlen * .36
    f.poly([tip, (base[0] - v * w, base[1] + u * w), (base[0] + v * w, base[1] - u * w)], fill=color, edge=None)
    _label(f, '回流曲线', q, label, at, color)


def series(f, x, y, w, h, values, color=INK, lw=None, lo=None, hi=None):
    """折线。values 按 lo–hi 缩放进 w×h 的框，返回每点坐标。"""
    v = np.asarray(values, float)
    lo, hi = v.min() if lo is None else lo, v.max() if hi is None else hi
    p = [(x + w * i / (len(v) - 1), y + h * (a - lo) / (hi - lo)) for i, a in enumerate(v)]
    f.poly(p, close=False, edge=color, lw=lw or LW['curve'])
    return p


def axes(f, x, y, w, h):
    f.poly([(x, y + h), (x, y), (x + w, y)], close=False, lw=min(.3, LW['line']))


def density(f, x, y, w, h, mu, sd, line=CORE, fill=CORE_MID, z=1.645):
    """正态小密度曲线，阴影为 mu±z·sd（默认中间 90%）。mu、sd 是 0–1 的相对位置。返回左右端点横坐标。"""
    u = np.linspace(0, 1, 81)
    lo, hi = mu - z * sd, mu + z * sd
    g = lambda a: math.exp(-.5 * ((a - mu) / sd) ** 2)
    P = [(x + a * w, y + g(a) * h) for a in u]
    s = [lo] + [a for a in u if lo < a < hi] + [hi]
    f.poly([(x + lo * w, y)] + [(x + a * w, y + g(a) * h) for a in s] + [(x + hi * w, y)], fill=fill, edge=None)
    f.poly(P, close=False, edge=line, lw=min(.45, LW['curve']))
    f.poly([(x, y), (x + w, y)], close=False, edge=INK, lw=LW['thin'])
    for a in (lo, hi):
        f.poly([(x + a * w, y), (x + a * w, y + h * .42)], close=False, edge=line, lw=min(.4, LW['curve']))
    return x + lo * w, x + hi * w


def grid(f, x, y, cell_w, cell_h, colors, edge=CORE):
    """矩阵 / 表格。colors 是二维列表，第一行画在最上面。"""
    for r, row in enumerate(reversed(colors)):
        for c, col in enumerate(row):
            f.rect(x + c * cell_w, y + r * cell_h, cell_w, cell_h, fill=col, edge=edge, lw=LW['thin'])


def network(f, left, right, weights, r=3, strong=NEW_LINE, weak=(170, 186, 208), cut=.3, scale=None):
    """两列节点间的连线，线宽 = 最细线 + scale×权重。weights[j][i] 是左 i → 右 j。
    细线先画、粗线后画，免得粗线被切断；调用后再画节点。权重是示意还是实测，必须在图注里写明。"""
    for k, i, j in sorted((float(weights[j][i]), i, j) for j in range(len(right)) for i in range(len(left))):
        a, b = left[i], right[j]
        f.poly([(a[0] + r, a[1]), (b[0] - r, b[1])], close=False, edge=strong if k > cut else weak, lw=LW['net'][0] + (scale or LW['net'][1]) * k)


def node(f, p, label, r=3, fill=WHITE, edge=INK, pt=BODY, **k):
    f.circle(*p, r, fill=fill, edge=edge, lw=LW['line'])
    f.text(*p, label, pt, **k)


def histogram(f, x, y, bar_w, heights, split=None, fill=OLD, tail=(222, 120, 90)):
    """直方图；第 split 根柱子起用红色，表示超出阈值。返回阈值的横坐标。"""
    for i, h in enumerate(heights):
        f.rect(x + i * bar_w, y, bar_w, h, fill=fill if split is None or i < split else tail, edge=WHITE, lw=min(.2, LW['line']))
    f.poly([(x - 1, y), (x + len(heights) * bar_w + 1, y)], close=False, lw=min(.3, LW['line']))
    return None if split is None else x + split * bar_w


def band(f, xs, lower, upper, ys=None, fill=(205, 219, 238), edge=NEW_LINE):
    """区间带加数据点。落在带外的点自动标红放大，返回漏掉的点数。图例要与它一致。"""
    lo, up = list(zip(xs, lower)), list(zip(xs, upper))
    f.poly(up + lo[::-1], fill=fill, edge=None)
    f.poly(up, close=False, edge=edge, lw=LW['line'])
    f.poly(lo, close=False, edge=edge, lw=LW['line'])
    miss = 0
    for x, y, a, b in zip(xs, ys if ys is not None else [], lower, upper):
        out = not a <= y <= b
        miss += out
        f.circle(x, y, 1.05 if out else .75, fill=ALERT if out else INK, edge=None)
    return miss
