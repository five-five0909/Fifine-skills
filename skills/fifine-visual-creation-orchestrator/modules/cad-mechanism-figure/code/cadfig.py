"""用 CAD 画论文插图：同一份图元同时写 DXF（可编辑实体与文字）、PDF、PNG，可选 STEP。单位毫米，1:1。
环境变量：
  CADFIG_PROFILE  thesis（默认，宋体加 Times，彩色文字）| elsevier（同字体，线宽不超过 1.5 pt）| nature（Arial 加黑体，文字一律黑色）
  CADFIG_FAMILY=sans  学位论文或 Elsevier 也用 Arial 加黑体；nature 规范下总是如此
  CADFIG_OUT      输出目录，默认 ./out
  CADFIG_STEP=1   另外导出 STEP 三维实体；慢、文件大，默认不导出
  CADFIG_FONTS    字体目录，默认 ~/.cache/cad-mechanism-figure/fonts
文字标记：*Q̂* 加帽子（字母后跟组合符 U+0302），_{下标} ^{上标} *斜体* ；中文用宋体（hei=True 用黑体），西文用 Times New Roman。"""
import re, math, os
from functools import lru_cache
from pathlib import Path
import ezdxf, pymupdf as fitz
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
from ezdxf import colors, const
from ezdxf.fonts import fonts
from ezdxf.addons.drawing import Frontend, RenderContext, layout, config, pymupdf as mu
from ezdxf.enums import TextEntityAlignment as TA
import setup_fonts
H = Path(__file__).resolve().parent; OUT = Path(os.environ.get('CADFIG_OUT', 'out')).resolve()
PROFILE = os.environ.get('CADFIG_PROFILE', 'thesis')
if PROFILE not in ('thesis', 'elsevier', 'nature'): raise SystemExit(f'CADFIG_PROFILE 只能是 thesis、elsevier、nature，现在是 {PROFILE}')
SANS = PROFILE == 'nature' or os.environ.get('CADFIG_FAMILY') == 'sans'
FONTS = setup_fonts.DIR; _got = setup_fonts.pick(); _need = dict(S='K', K='K', T='A', B='AB', I='AI') if SANS else dict(S='S', K='K', T='T', B='B', I='I')
if set(_need.values()) - set(_got): raise SystemExit(f'字体没准备好（缺 {sorted(set(_need.values()) - set(_got))}）：先运行 python setup_fonts.py')
F = {k: _got[r] for k, r in _need.items()}
fonts.font_manager.build([str(FONTS)], support_dirs=False)
NAVY, BLUE, RED, GREEN, GRAY, BLACK, ORANGE = (31, 56, 100), (46, 105, 176), (168, 62, 30), (46, 125, 80), (120, 125, 135), (0, 0, 0), (205, 120, 20)
LB, LR, LG, LO, LY = (232, 238, 247), (250, 234, 227), (230, 243, 235), (253, 241, 222), (242, 243, 246)
CJK = re.compile(r'[⺀-鿿　-〿＀-￯①-⓿“”‘’—…]')
PT = 25.4 / 72; SUB = .75 if PROFILE == 'nature' else .7      # 上下标与正文字号之比；nature 用 .75，6.7 pt 的下标才不低于官方的 5 pt
HAT = '\u0302'
@lru_cache(None)
def glyphs(k):
    """字体 k 里有字形的字符"""
    return frozenset(TTFont(FONTS / F[k], fontNumber=0).getBestCmap())
def cap(name):
    """大写字母高与字号之比。原字体用固定值，保证与旧图逐像素一致；替代字体从字体文件量。"""
    known = {'simsun.ttc': .683, 'simhei.ttf': .683, 'times.ttf': .662, 'timesbd.ttf': .662, 'timesi.ttf': .653, 'arial.ttf': .716, 'arialbd.ttf': .716, 'ariali.ttf': .716}
    if name in known: return known[name]
    t = TTFont(FONTS / name, fontNumber=0); p = BoundsPen(t.getGlyphSet()); t.getGlyphSet()[t.getBestCmap()[ord('H')]].draw(p); return p.bounds[3] / t['head'].unitsPerEm
class Fig:
    MIN_DASH = 0        # 虚线末段短于它就不画，避免留下碎点；parts.py 设为 .35，样例源码保持 0 以便逐像素复现
    def __init__(s, name, w, h):
        s.name, s.w, s.h = name, w, h; s.doc = ezdxf.new('R2010', setup=['linetypes']); s.doc.units = 4; s.m = s.doc.modelspace(); s.ops = []; s.links = []; s.cache = {}
        for k, f in F.items(): s.doc.styles.add('ST_' + k, font=f)
        for l, c in (('FILL', 9), ('LINE', 7), ('TEXT', 7), ('ARROW', 5)): s.doc.layers.add(l, color=c)
    def font(s, k):
        if k not in s.cache: s.cache[k] = fonts.make_font(F[k], 1.0)
        return s.cache[k]
    def runs(s, t, bold, hei):
        """→ [(文字, 字体键, 字号比例, 基线偏移比例)]"""
        o = []
        for tok in re.findall(r'_\{.*?\}|\^\{.*?\}|\*[^*]+\*|[^_^*]+|.', t):
            sc, dy, it = 1., 0., False
            if tok[:2] == '_{': tok, sc, dy = tok[2:-1], SUB, -.22
            elif tok[:2] == '^{': tok, sc, dy = tok[2:-1], SUB, .45
            elif tok[0] == '*' and len(tok) > 2: tok, it = tok[1:-1], True
            for g in re.findall(r'[⺀-鿿　-〿＀-￯①-⓿“”‘’—…]+|[^⺀-鿿　-〿＀-￯①-⓿“”‘’—…]+', tok):
                c = bool(CJK.match(g)); o.append((g, ('K' if hei or bold else 'S') if c else ('I' if it else 'B' if bold or hei else 'T'), sc, dy))
        return o
    # 字号换算：DXF 字高 = 大写字母高；各字体 cap/em 不同，统一按 em 设字号
    CAP = {k: cap(n) for k, n in F.items()}
    def adv(s, g, k, h):
        """一段文字的前进宽度。单独一段空格直接量会得到 0，所以借一个字母来量；帽子（U+0302）不占宽度。"""
        g = g.replace(HAT, ''); f = lambda q: s.font(k).text_width_ex(q, cap_height=h); return f(g) if g.strip() else f('x' + g + 'x') - f('xx')
    def width(s, t, pt, bold=False, hei=False): return sum(s.adv(g, k, pt * PT * sc * s.CAP[k]) for g, k, sc, _ in s.runs(t, bold, hei))
    def text(s, x, y, t, pt=9, align='c', color=BLACK, bold=False, hei=False, rot=0, ls=1.38):
        """(x,y) 为整块文字的中心（c）、左中（l）或右中（r）。nature 规范下，除白字外一律改成黑字。"""
        if PROFILE == 'nature' and min(color) < 250: color = BLACK
        L = t.split('\n'); em = pt * PT; ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        for i, ln in enumerate(L):
            W = s.width(ln, pt, bold, hei); dx = {'c': -W / 2, 'l': 0, 'r': -W}[align]; dy = ((len(L) - 1) / 2 - i) * em * ls - em * .36
            for g, k, sc, off in s.runs(ln, bold, hei):
                h = em * sc * s.CAP[k]; yy = dy + off * em; at = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca); px, py = at(dx, yy); c = g.replace(HAT, '')
                if c: s.m.add_text(c, height=h, rotation=rot, dxfattribs=dict(style='ST_' + k, layer='TEXT', true_color=colors.rgb2int(color))).set_placement((px, py), align=TA.LEFT); s.ops.append(('text', c, k, em * sc, px, py, rot, color))
                for j, ch in enumerate(g):                         # 写成 *Q̂*：各字体的组合符位置不可靠，帽子用小多边形画
                    if ch != HAT or not j: continue
                    q = g[:j].replace(HAT, ''); z = em * sc; m = dx + (s.adv(q, k, h) + (s.adv(q[:-1], k, h) if q[:-1] else 0)) / 2 + (.09 * z if k == 'I' else 0); v = yy + (.72 if q[-1].isupper() else .52) * z
                    s.poly([at(m + i * z, v + w * z) for i, w in ((-.17, 0), (0, .15), (.17, 0), (.17, .065), (0, .215), (-.17, .065))], fill=color, edge=None)
                dx += s.adv(g, k, h)
    def _path(s, pts, close): return [(p[0], p[1], 0, 0, p[2] if len(p) > 2 else 0) for p in pts]
    def poly(s, pts, fill=None, edge=BLACK, lw=.35, close=True, dash=False, layer='LINE'):
        if fill is not None: h = s.m.add_hatch(color=9, dxfattribs=dict(layer='FILL')); h.rgb = fill; h.paths.add_polyline_path([(p[0], p[1], p[2] if len(p) > 2 else 0) for p in pts], is_closed=True); s.ops.append(('fill', pts, fill))
        if edge is not None:
            if dash: s.dash(pts, edge, lw, close)
            else: s.m.add_lwpolyline(s._path(pts, close), close=close, dxfattribs=dict(layer=layer, lineweight=int(lw * 100), true_color=colors.rgb2int(edge))); s.ops.append(('line', pts, close, lw, edge))
    def dash(s, pts, c, lw, close=False, on=1.6, off=1.0):
        P = list(pts) + ([pts[0]] if close else []); on_, left = True, on
        for a, b in zip(P, P[1:]):
            d = math.hypot(b[0] - a[0], b[1] - a[1]); q = 0
            while q < d - 1e-9:
                z = min(left, d - q); f = lambda v: (a[0] + (b[0] - a[0]) * v / d, a[1] + (b[1] - a[1]) * v / d)
                if on_ and z >= s.MIN_DASH: s.poly([f(q), f(q + z)], edge=c, lw=lw, close=False)
                q += z; left -= z
                if left < 1e-9: on_ = not on_; left = on if on_ else off
    def rect(s, x, y, w, h, r=0, **k):
        b = math.tan(math.pi / 8)
        s.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)] if r == 0 else [(x + r, y), (x + w - r, y, b), (x + w, y + r), (x + w, y + h - r, b), (x + w - r, y + h), (x + r, y + h, b), (x, y + h - r), (x, y + r, b)], **k)
    def box(s, x, y, w, h, t='', pt=9, r=1.6, fill=(255, 255, 255), edge=BLACK, lw=.35, color=BLACK, dash=False, **k):
        s.rect(x, y, w, h, r if not dash else 0, fill=fill, edge=edge, lw=lw, dash=dash)
        if t:
            m = max(s.width(l, pt, k.get('bold', False), k.get('hei', False)) for l in t.split('\n')); assert m <= w - 1 and len(t.split('\n')) * pt * PT * 1.38 <= h, (s.name, t, round(m, 1), w, h)
            s.text(x + w / 2, y + h / 2, t, pt, color=color, **k)
    def circle(s, x, y, r, fill=(255, 255, 255), edge=BLACK, lw=.35): s.poly([(x - r, y, 1), (x + r, y, 1)], fill=fill, edge=edge, lw=lw)
    def arrow(s, pts, color=BLACK, lw=.35, dash=False, head=2.0):
        (a, b), (c, d) = pts[-2][:2], pts[-1][:2]; L = math.hypot(c - a, d - b); head = min(head, L * .999); u, v = (c - a) / L, (d - b) / L; e = (c - u * head, d - v * head); q = list(pts[:-1]) + [e]
        s.dash(q, color, lw) if dash else s.poly(q, edge=color, lw=lw, close=False, layer='ARROW'); w = head * .36; s.poly([(c, d), (e[0] - v * w, e[1] + u * w), (e[0] + v * w, e[1] - u * w)], fill=color, edge=None)
    def save(s, dpi=600, step=None):
        step = os.environ.get('CADFIG_STEP', '0') == '1' if step is None else step; OUT.mkdir(parents=True, exist_ok=True); p = OUT / s.name
        s.doc.header['$EXTMIN'], s.doc.header['$EXTMAX'] = (0, 0, 0), (s.w, s.h, 0); s.doc.set_modelspace_vport(s.h * 1.05, (s.w / 2, s.h / 2)); s._white(254); s.doc.saveas(str(p) + '.dxf'); s._white(255); cfg = config.Configuration(background_policy=config.BackgroundPolicy.WHITE, lineweight_policy=config.LineweightPolicy.ABSOLUTE, min_lineweight=.1, lineweight_scaling=1.); be = mu.PyMuPdfBackend(); Frontend(RenderContext(s.doc), be, config=cfg).draw_layout(s.m)
        from ezdxf.math import BoundingBox2d
        open(str(p) + '_outline.pdf', 'wb').write(be.get_pdf_bytes(layout.Page(s.w, s.h, layout.Units.mm, layout.Margins.all(0)), settings=layout.Settings(fit_page=False, scale=1), render_box=BoundingBox2d([(0, 0), (s.w, s.h)])))
        fitz.open(str(p) + '_outline.pdf')[0].get_pixmap(dpi=dpi).pil_save(str(p) + '.png', dpi=(dpi, dpi)); s.pdf_live(str(p) + '.pdf'); s.step(str(p) + '.step') if step else None; print(s.name, 'ok')
    def _white(s, v):
        """LibreCAD 等软件把纯白当成"前景色"，打印时变成黑色；写 DXF 时把纯白改成 254，写完改回，PDF 和 PNG 不受影响。"""
        old, new = (colors.rgb2int((254 + 255 - v,) * 3), colors.rgb2int((v,) * 3))
        for e in s.m:
            if e.dxf.get('true_color') == old: e.dxf.true_color = new
    def pdf_live(s, path):
        """交付用的 PDF：文字保留为可选、可改的真实文字，并嵌入字体子集。
        _outline.pdf 由 ezdxf 后端写出，文字是轮廓，只在对方打开显示异常时备用；投稿不接受轮廓文字。"""
        k = 72 / 25.4; d = fitz.open(); pg = d.new_page(width=s.w * k, height=s.h * k); P = lambda x, y: fitz.Point(x * k, (s.h - y) * k); used = {o[2] for o in s.ops if o[0] == 'text'}
        for f in used: pg.insert_font(fontname='F' + f, fontfile=str((FONTS / F[f]).resolve()))
        def outline(pts, close):
            q = []; n = len(pts)
            for i in range(n if close else n - 1):
                a, b = pts[i], pts[(i + 1) % n]; bu = a[2] if len(a) > 2 else 0; q.append(a[:2])
                if abs(bu) > 1e-6:                              # bulge 圆弧按 6° 一段离散
                    th = 4 * math.atan(bu); c = ((a[0] + b[0]) / 2 - (b[1] - a[1]) / 2 / math.tan(th / 2), (a[1] + b[1]) / 2 + (b[0] - a[0]) / 2 / math.tan(th / 2)); m = max(2, int(abs(th) / math.radians(6)))
                    for j in range(1, m): t = th * j / m; u, v = a[0] - c[0], a[1] - c[1]; q.append((c[0] + u * math.cos(t) - v * math.sin(t), c[1] + u * math.sin(t) + v * math.cos(t)))
            return q + ([] if close else [pts[-1][:2]])
        for o in s.ops:
            if o[0] == 'text':
                _, g, f, em, x, y, rot, c = o; pt = P(x, y); pg.insert_text(pt, g, fontname='F' + f, fontfile=str((FONTS / F[f]).resolve()), fontsize=em * k, color=[v / 255 for v in c], morph=(pt, fitz.Matrix(rot)) if rot else None); continue
            sh = pg.new_shape(); sh.draw_polyline([P(*q) for q in outline(o[1], o[0] == 'fill' or o[2])])
            if o[0] == 'fill': sh.finish(fill=[v / 255 for v in o[2]], color=None, width=0, closePath=True)
            else: sh.finish(color=[v / 255 for v in o[4]], width=max(o[3], .1) * k, closePath=o[2], lineCap=1, lineJoin=1)
            sh.commit()
        d.subset_fonts(); d.save(path, garbage=4, deflate=True)
    def step(s, path):
        """浅浮雕：底板 0.8 mm，填充 0.4，线条 0.3，文字 0.3"""
        import build123d as B
        P = []; z = [0.8]; add = lambda f, z0, h, c: P.append((B.extrude(B.Pos(0, 0, z0) * f, amount=h), c)); P.append((B.Pos(s.w / 2, s.h / 2, .4) * B.Box(s.w, s.h, .8), (255, 255, 255)))
        def face(pts):
            e = []; n = len(pts)
            for i in range(n):
                a, b = pts[i], pts[(i + 1) % n]; bu = a[2] if len(a) > 2 else 0
                if math.hypot(a[0] - b[0], a[1] - b[1]) < 1e-6: continue
                if abs(bu) > 1e-6: mx, my, dx, dy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, b[0] - a[0], b[1] - a[1]; e.append(B.ThreePointArc(a[:2], (mx + dy * bu / 2, my - dx * bu / 2), b[:2]))
                else: e.append(B.Line(a[:2], b[:2]))
            return B.make_face(B.Wire(e))
        k = 0
        for o in s.ops:
            if o[0] == 'fill': k += 1; add(face(o[1]), .8, .3 + .002 * k, o[2])
            elif o[0] == 'line':
                pts = [q[:2] for q in o[1]]
                if o[2] and any(len(q) > 2 and q[2] for q in o[1]):
                    f = face(o[1]); add(f - B.offset(f, amount=-o[3]), .8, .9, o[4]); continue
                for a, b in zip(pts, pts[1:] + (pts[:1] if o[2] else [])):
                    L = math.hypot(b[0] - a[0], b[1] - a[1])
                    if L > 1e-6: add(B.Pos((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) * B.Rot(0, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))) * B.Rectangle(L + o[3] * .5, o[3]), .8, .9, o[4])
            else:
                _, g, kf, em, x, y, rot, c = o
                if not g.strip(): continue
                t = B.Text(g, font_size=em, font_path=str((FONTS / F[kf]).resolve()), align=(B.Align.NONE, B.Align.NONE), text_align=(B.TextAlign.LEFT, B.TextAlign.BOTTOM)); P.append((B.Pos(x, y, 1.72) * B.Rot(0, 0, rot) * t, c))      # 文字为轮廓面，减小文件
        G = []
        for v, c in P: v.color = B.Color(*[q / 255 for q in c]); G.append(v)
        B.export_step(B.Compound(label=s.name, children=G), path)
