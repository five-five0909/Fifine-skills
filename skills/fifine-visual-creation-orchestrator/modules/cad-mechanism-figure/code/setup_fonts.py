"""准备绘图用的字体：在缓存目录里建立链接。
仓库不附带字体。查找顺序：命令行给的目录 → 本模块的 fonts/（可自己放，不上传）→ Windows → 用户字体目录 → 系统字体目录。
先找原字体，再找开源替代，都没有就用本机已有的、风格最接近的字体。
字体放在 ~/.cache/cad-mechanism-figure/fonts，可用环境变量 CADFIG_FONTS 改。
用法：python setup_fonts.py [字体目录…]"""
import json, os, shutil, sys
from pathlib import Path

DIR = Path(os.environ.get('CADFIG_FONTS') or Path(os.environ.get('XDG_CACHE_HOME') or Path.home() / '.cache') / 'cad-mechanism-figure' / 'fonts').expanduser()
SERIF_CN = ['simsun.ttc', 'NotoSerifCJKsc-Regular.otf', 'NotoSerifSC-Regular.otf', 'SourceHanSerifSC-Regular.otf']
SANS_CN = ['simhei.ttf', 'NotoSansCJKsc-Regular.otf', 'NotoSansSC-Regular.otf', 'SourceHanSansSC-Regular.otf']
# 角色 → 候选文件，排在前面的优先。S 宋体、K 黑体、T/B/I 西文正体、粗体、斜体；A/AB/AI 为无衬线版
ROLES = {
    'S': SERIF_CN, 'K': SANS_CN,
    'T': ['times.ttf', 'LiberationSerif-Regular.ttf'], 'B': ['timesbd.ttf', 'LiberationSerif-Bold.ttf'], 'I': ['timesi.ttf', 'LiberationSerif-Italic.ttf'],
    'A': ['arial.ttf', 'LiberationSans-Regular.ttf'], 'AB': ['arialbd.ttf', 'LiberationSans-Bold.ttf'], 'AI': ['ariali.ttf', 'LiberationSans-Italic.ttf'],
}
# Linux 发行版把思源字体打包成 .ttc，第 0 个字形集是日文，要取出简体中文那一个
COLLECTION = {'NotoSerifCJKsc-Regular.otf': ('NotoSerifCJK-Regular.ttc', 'Noto Serif CJK SC'), 'NotoSansCJKsc-Regular.otf': ('NotoSansCJK-Regular.ttc', 'Noto Sans CJK SC')}


DIRS = [Path(__file__).resolve().parents[1] / 'fonts', Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts', Path('/mnt/c/Windows/Fonts'), Path.home() / '.fonts', Path.home() / '.local/share/fonts',
        Path('/usr/share/fonts'), Path('/usr/local/share/fonts'), Path('/Library/Fonts'), Path.home() / 'Library/Fonts', Path('/System/Library/Fonts')]
# 本机默认字体：角色 → (要能显示的字, 风格关键词, 是否粗体, 是否斜体)
_HAN, _LATIN = '中文图示方法框架模型训练，。', 'ABCxyz0123'
_SONG, _HEI = ('song', 'simsun', 'serif', 'ming', 'fangsong', 'stsong'), ('hei', 'pingfang', 'yahei', 'gothic', 'sans')
_TIMES, _ARIAL = ('times', 'tinos', 'serif', 'roman', 'georgia'), ('arial', 'helvetica', 'arimo', 'sans')
STYLE = {'S': (_HAN, _SONG, 0, 0), 'K': (_HAN, _HEI, 0, 0), 'T': (_LATIN, _TIMES, 0, 0), 'B': (_LATIN, _TIMES, 1, 0), 'I': (_LATIN, _TIMES, 0, 1),
         'A': (_LATIN, _ARIAL, 0, 0), 'AB': (_LATIN, _ARIAL, 1, 0), 'AI': (_LATIN, _ARIAL, 0, 1)}


def defaults():
    """上次选中的本机默认字体：角色 → 文件名。"""
    try:
        return json.loads((DIR / 'defaults.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def pick():
    """角色 → 已准备好的字体文件名；缺的角色不出现在结果里。"""
    got = {r: n for r, n in defaults().items() if r in ROLES and (DIR / n).exists()}
    return got | {r: n for r, names in ROLES.items() for n in reversed(names) if (DIR / n).exists()}


def link(src, dst):
    if dst.is_symlink() or dst.exists():
        dst.unlink()
    try:
        dst.symlink_to(src.resolve())
    except OSError:
        shutil.copy(src, dst)                                    # Windows 无权限建链接时改为复制


def installed(files):
    """读出每个字体的 (路径, 名称, 能显示的字, 字重, 是否斜体)；读不了的跳过。"""
    from fontTools.ttLib import TTFont
    out = []
    for p in files:
        if p.suffix.lower() not in ('.ttf', '.otf', '.ttc'):
            continue
        try:
            f = TTFont(p, fontNumber=0, lazy=True)
            if 'fvar' in f or not ('glyf' in f or 'CFF ' in f):  # 可变字体和纯位图字体不能可靠嵌入
                continue
            name = f"{p.stem} {f['name'].getDebugName(1)} {f['name'].getDebugName(4)}".lower()
            out.append((p, name, f.getBestCmap() or {}, f['OS/2'].usWeightClass, bool(f['post'].italicAngle) or 'italic' in name or 'oblique' in name))
        except Exception:
            continue
    return out


def nearest(role, fonts):
    """本机字体里最适合这个角色的一个；没有能显示所需文字的就返回 None。"""
    text, words, bold, italic = STYLE[role]
    ok = [f for f in fonts if all(ord(c) in f[2] for c in text) and not any(w in f[1] for w in ('mono', 'symbol', 'emoji', 'condensed', 'narrow'))]

    def cost(f):
        style = next((i for i, w in enumerate(words) if w in f[1]), len(words))
        if 'sans' in f[1] and 'sans' not in words:
            style = len(words)                                   # “sans serif” 不算衬线
        return f[4] != bool(italic), abs(f[3] - (700 if bold else 400)) > 150, style, abs(f[3] - (700 if bold else 400)), f[1]
    return min(ok, key=cost)[0] if ok else None


def main(extra):
    where = [*map(Path, extra), *DIRS]
    have = {}
    for d in where:
        if d.is_dir():
            for p in d.rglob('*'):
                have.setdefault(p.name.lower(), p)
    DIR.mkdir(parents=True, exist_ok=True)
    for r, names in ROLES.items():
        if any((DIR / n).exists() for n in names[:1]):
            continue
        for n in names:
            t = DIR / n
            if t.exists():
                break
            if t.is_symlink():
                t.unlink()
            if n.lower() in have:
                link(have[n.lower()], t)
                break
            ttc, face = COLLECTION.get(n, ('', ''))
            if ttc.lower() in have:
                from fontTools.ttLib import TTCollection
                next(f for f in TTCollection(have[ttc.lower()]).fonts if f['name'].getDebugName(4) == face).save(t)
                break
    lack = [r for r, names in ROLES.items() if not any((DIR / n).exists() for n in names)]
    chosen = {}
    if lack:
        fonts = installed(have.values())
        for r in lack:
            p = nearest(r, fonts)
            if p:
                link(p, DIR / p.name)
                chosen[r] = p.name
    (DIR / 'defaults.json').write_text(json.dumps(chosen, ensure_ascii=False), encoding='utf-8')
    got = pick()
    for r, names in ROLES.items():
        n = got.get(r)
        print(f'{r:3}', f'缺少，需要 {" 或 ".join(names)} 之一' if n is None else n + ('' if n == names[0] else f'（{names[0]} 的开源替代）' if n in names else f'（没有 {names[0]}，用本机默认字体）'))
    if chosen:
        print('注意：本机默认字体的字宽和原字体不同，出图后以检查结果为准，有压线或溢出就调整文字位置')
    miss = [r for r in ('S', 'K', 'T', 'B', 'I') if r not in got]
    if miss:
        sys.exit(f'还缺 {miss}。Debian/Ubuntu 可装 fonts-noto-cjk 和 fonts-liberation；或把字体目录作为参数再运行一次')
    print('字体目录', DIR)


if __name__ == '__main__':
    main(sys.argv[1:])
