"""出图并检查：几何问题读毫米坐标里的图元，导出问题读写出来要交付的 PDF。
用法：python check_fig.py 脚本.py [脚本参数…] [--out 目录] [--profile thesis|elsevier|nature] [--width 印刷宽度mm]
加 --out 时把 PDF、DXF、PNG 写到该目录，再检查这份文件；不加时只检查，并核对 ./out 里已有的 PDF 是否过期。
脚本里直接 from parts import * 即可，不用设 PYTHONPATH。
退出码 0 = 没有 FAIL。WARN 要人判断。它不看图是否"讲对了"，也查不出箭头方向、图例和含义的错误，这些仍要打开图看。"""
import argparse, math, os, re, runpy, shutil, sys, tempfile
import pymupdf as fitz

A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
A.add_argument('script'); A.add_argument('--out'); A.add_argument('--width', type=float); A.add_argument('--profile', choices=('thesis', 'elsevier', 'nature'))
if __name__ == '__main__':
    args, rest = A.parse_known_args()
    args.profile = args.profile or os.environ.get('CADFIG_PROFILE', 'thesis')
    delivered = os.path.abspath(args.out or os.environ.get('CADFIG_OUT', 'out'))
    os.environ.update(CADFIG_PROFILE=args.profile, CADFIG_OUT=delivered if args.out else tempfile.mkdtemp(prefix='cadfig_'))      # 没给 --out 就写到临时目录，不覆盖用户的文件
import cadfig
from cadfig import Fig, PT

# 印刷尺寸下的限值（pt、mm）。nature、elsevier 取自官方指南，见 docs/style.md；thesis 为本模块自定
PROFILE = {
    'nature': dict(text=5, sub=5, line=.25, lmax=1, tmax=7, label=8, widths=((88, 90), (119, 137), (182, 184)), height=170),
    'elsevier': dict(text=7, sub=6, line=.10, lmax=1.5, widths=((89, 91), (139, 141), (189, 191)), height=240),
    'thesis': dict(text=6, sub=4.2, line=.10, height=240)}
_text = Fig.text


def text(s, x, y, t, pt=9, align='c', color=(0, 0, 0), bold=False, hei=False, rot=0, ls=1.38):
    """代替 Fig.text：照常写字，同时记下每行的外框（含上下标伸出的部分）和缺字形的字符。"""
    a = len(s.ops)
    _text(s, x, y, t, pt, align, color, bold, hei, rot, ls)
    L, em = t.split('\n'), pt * PT
    drawn = next((o[7] for o in s.ops[a:] if o[0] == 'text'), color)                      # nature 规范会把彩字改黑
    for i, ln in enumerate(L):
        W = s.width(ln, pt, bold, hei)
        if not ln.strip() or W < .1:
            continue
        miss = {c for g, k, *_ in s.runs(ln, bold, hei) for c in g.replace(cadfig.HAT, '') if ord(c) not in cadfig.glyphs(k)}
        dx = {'c': -W / 2, 'l': 0, 'r': -W}[align]
        dy = ((len(L) - 1) / 2 - i) * em * ls
        lo, hi = -.58 if '_{' in ln else -.36, .55 if '^{' in ln else .36
        c, z = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        q = [(x + u * c - v * z, y + u * z + v * c) for u, v in ((dx, dy + lo * em), (dx + W, dy + lo * em), (dx + W, dy + hi * em), (dx, dy + hi * em))]
        s.__dict__.setdefault('T', []).append(dict(t=ln, i=a, pt=pt, col=drawn, sub='_{' in ln or '^{' in ln, miss=miss, title=hei or bold, b=bbox(q)))


def bbox(P):
    return min(p[0] for p in P), min(p[1] for p in P), max(p[0] for p in P), max(p[1] for p in P)


def cut(a, b, r):
    """线段穿过矩形 r 的长度（Liang–Barsky）"""
    d, lo, hi = (b[0] - a[0], b[1] - a[1]), 0., 1.
    for p, q in ((-d[0], a[0] - r[0]), (d[0], r[2] - a[0]), (-d[1], a[1] - r[1]), (d[1], r[3] - a[1])):
        if abs(p) < 1e-12:
            if q < 0:
                return 0
        elif p < 0:
            lo = max(lo, q / p)
        else:
            hi = min(hi, q / p)
    return max(0, hi - lo) * math.hypot(*d)


def inside(p, P):
    if len(P) == 2:                                                                         # cadfig 用两点加 bulge 表示圆
        return math.dist(p, ((P[0][0] + P[1][0]) / 2, (P[0][1] + P[1][1]) / 2)) <= math.dist(P[0][:2], P[1][:2]) / 2
    r = False
    for a, b in zip(P, P[1:] + P[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]:
            r = not r
    return r


def lum(c):
    v = [(x / 255 / 12.92 if x / 255 <= .04045 else ((x / 255 + .055) / 1.055) ** 2.4) for x in c]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def near(link, T):
    """连线中段 3 mm 内有没有说明文字。面板标题不算；只看中段，免得把面板里的文字当成说明。"""
    P = link['pts']
    if link['kind'] == '反馈线' and len(P) > 3:
        P = P[-3:]                                                                          # 分叉时只看通向这个终点的一段
    n = 40
    seg = [math.dist(a, b) for a, b in zip(P, P[1:])]
    total, pts = sum(seg), []
    for j in range(n + 1):
        d = total * (.2 + .6 * j / n)
        for (a, b), L in zip(zip(P, P[1:]), seg):
            if d <= L or (a, b) == (P[-2], P[-1]):
                k = min(d / L, 1) if L else 0
                pts.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k))
                break
            d -= L
    return any(math.hypot(max(t['b'][0] - x, 0, x - t['b'][2]), max(t['b'][1] - y, 0, y - t['b'][3])) < 3 for t in T if not t['title'] for x, y in pts)


def geometry(s, width, prof):
    k, p, T, F, W = (width or s.w) / s.w, PROFILE[prof], s.__dict__.get('T', []), [], []
    for t in T:
        b = t['b']
        c = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
        n = f"「{t['t']}」({c[0]:.0f},{c[1]:.0f})"
        if t['miss']:
            F.append(f"字体里没有这些字符，会显示成空白或方框：{' '.join(sorted(t['miss']))} {n}；改用图形画或换写法")
        if b[0] < -.05 or b[1] < -.05 or b[2] > s.w + .05 or b[3] > s.h + .05:
            F.append(f'文字越出画布 {n}')
        fills = [(j, o) for j, o in enumerate(s.ops[:t['i']]) if o[0] == 'fill' and all(inside(q, o[1]) for q in (c, (b[0], c[1]), (b[2], c[1])))]
        cover, bg = (fills[-1][0], fills[-1][1][2]) if fills else (-1, (255, 255, 255))     # 被后画的底色盖住的线不算
        hit = 0
        for j, o in enumerate(s.ops):
            if o[0] != 'line' or j < cover or o[3] < .01:
                continue
            Q = o[1]
            if len(Q) == 2 and len(Q[0]) > 2:                                               # 圆轮廓：圆内文字是正常用法
                continue
            g = .1 - o[3] / 2                                                               # 计入线条自身的宽度
            r = (b[0] + g, b[1] + g, b[2] - g, b[3] - g)
            hit = max(hit, sum(cut(a, e, r) for a, e in zip(Q, Q[1:] + (Q[:1] if o[2] else []))))
        if hit > .4:
            F.append(f'线条穿过文字 {n}，重叠 {hit:.1f} mm')
        x, y = sorted((lum(t['col']), lum(bg)))
        cr = (y + .05) / (x + .05)
        if cr < 3:
            F.append(f'文字对比度 {cr:.1f}:1 低于 3:1 {n}')
        elif cr < 4.5:
            W.append(f'文字对比度 {cr:.1f}:1，低于正文常用的 4.5:1 {n}')
    for i, a in enumerate(T):
        for b in T[i + 1:]:
            u, v = a['b'], b['b']
            if min(u[2], v[2]) - max(u[0], v[0]) > .2 and min(u[3], v[3]) - max(u[1], v[1]) > .2:
                F.append(f"文字重叠 「{a['t']}」×「{b['t']}」")
    if T:
        m = min(T, key=lambda t: t['pt'])
        if m['pt'] * k < p['text'] - .05:
            F.append(f"最小字号 {m['pt'] * k:.1f} pt < {p['text']} pt「{m['t']}」")
        u = [t for t in T if t['sub']]
        m = min(u, key=lambda t: t['pt']) if u else None
        if m and m['pt'] * cadfig.SUB * k < p['sub'] - .05:
            W.append(f"上下标最小 {m['pt'] * cadfig.SUB * k:.1f} pt < {p['sub']} pt「{m['t']}」")
        if 'tmax' in p:
            big = [t for t in T if t['pt'] * k > (p['label'] if len(t['t']) == 1 else p['tmax']) + .05]
            if big:
                F.append(f"{len(big)} 处文字超过上限（正文 {p['tmax']} pt、面板字母 {p['label']} pt），最大 {max(t['pt'] for t in big) * k:.1f} pt")
    ln = [o[3] / PT * k for o in s.ops if o[0] == 'line']
    if ln and min(ln) < p['line'] - .01:
        F.append(f"最细线 {min(ln):.2f} pt < {p['line']} pt")
    if ln and max(ln) > p.get('lmax', 99) + .01:
        F.append(f"最粗线 {max(ln):.2f} pt > {p['lmax']} pt；用 parts.LW 里的线宽，不要写死")
    if 'widths' in p and not any(a <= (width or s.w) <= b for a, b in p['widths']):
        F.append(f"印刷宽度 {width or s.w:g} mm 不是该规范的栏宽 {'、'.join(f'{a + 1:g}' if b - a <= 2 else f'{a + 1:g}–{b - 1:g}' for a, b in p['widths'])} mm")
    if s.h * k > p['height'] + .5:
        F.append(f"高度 {s.h * k:.0f} mm 超过 {p['height']} mm")
    if abs(k - 1) > .02:
        W.append(f'画布 {s.w:g} mm 缩放到 {width:g} mm 印刷；最好直接按印刷宽度重排')
    for L in s.links:
        if not L['label'] and not near(L, T):
            W.append(f"{L['kind']} ({L['pts'][0][0]:.0f},{L['pts'][0][1]:.0f})→({L['pts'][-1][0]:.0f},{L['pts'][-1][1]:.0f}) 旁边没有说明传了或更新了什么")
    return F, W, len(T)


def exported(pdf, s, prof):
    """查一个 PDF：物理尺寸、文字可选、字体嵌入、字体种类。"""
    F, d = [], fitz.open(pdf)
    r, fonts_ = d[0].rect, d[0].get_fonts()
    if abs(r.width * PT - s.w) > 1 or abs(r.height * PT - s.h) > 1:
        F.append(f'PDF 尺寸 {r.width * PT:.1f}×{r.height * PT:.1f} mm，应为 {s.w}×{s.h} mm')
    if s.__dict__.get('T') and not d[0].get_text().strip():
        F.append('PDF 里提取不到文字：文字被转成了轮廓或位图')
    for xref, ext, kind, name, *_ in fonts_:
        if ext == 'n/a' or kind == 'Type3':
            F.append(f'PDF 字体 {name} 没有嵌入或是 Type 3')
        elif prof == 'nature' and re.search('times|serif|simsun|song', name, re.I):
            F.append(f'Nature 要求无衬线字体，PDF 里有 {name}')
    return F


def main():
    bad, save = [], Fig.save

    def check(s, *a, **k):
        save(s, *a, **(k if args.out else {**k, 'step': False, 'dpi': 72}))
        F, W, n = geometry(s, args.width, args.profile)
        fresh, mine = cadfig.OUT / f'{s.name}.pdf', os.path.join(delivered, f'{s.name}.pdf')
        F += exported(mine if os.path.exists(mine) else fresh, s, args.profile)
        if not os.path.exists(mine):
            W.append(f'{mine} 还不存在；加 --out 目录 一次完成出图和检查')
        elif not any(x.startswith('PDF 里提取不到') for x in F) and fitz.open(mine)[0].get_text().split() != fitz.open(fresh)[0].get_text().split():
            F.append(f'{mine} 与脚本现在的内容不一致，是旧文件；重新导出')
        print(f'\n== {s.name}：{s.w}×{s.h} mm，按 {args.width or s.w:g} mm 宽印刷，规范 {args.profile}；文字 {n} 行')
        for x in F:
            print('FAIL', x)
        for x in W:
            print('WARN', x)
        print(f'结果：FAIL {len(F)}，WARN {len(W)}')
        bad.append(len(F))

    Fig.text, Fig.save = text, check
    sys.argv = [args.script, *rest]
    sys.path.insert(0, os.path.dirname(os.path.abspath(args.script)))
    try:
        runpy.run_path(args.script, run_name='__main__')
    finally:
        if not args.out:
            shutil.rmtree(cadfig.OUT, ignore_errors=True)
    if not bad:
        print('脚本没有调用 save()，没有图可查')
    return 1 if sum(bad) or not bad else 0


if __name__ == '__main__':
    sys.exit(main())
