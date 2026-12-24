"""准备绘图用的字体：在缓存目录里建立链接。
查找顺序：命令行给的目录 → 本模块自带的 fonts/ → Windows → 用户字体目录 → 系统字体目录。先找原字体，找不到再用开源替代。
字体放在 ~/.cache/cad-mechanism-figure/fonts，可用环境变量 CADFIG_FONTS 改。
用法：python setup_fonts.py [字体目录…]"""
import os, shutil, sys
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


def pick():
    """角色 → 已准备好的字体文件名；缺的角色不出现在结果里。"""
    return {r: n for r, names in ROLES.items() for n in reversed(names) if (DIR / n).exists()}


def main(extra):
    where = [*map(Path, extra), Path(__file__).resolve().parents[1] / 'fonts', Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts', Path('/mnt/c/Windows/Fonts'), Path.home() / '.fonts', Path.home() / '.local/share/fonts',
             Path('/usr/share/fonts'), Path('/usr/local/share/fonts'), Path('/Library/Fonts'), Path.home() / 'Library/Fonts', Path('/System/Library/Fonts')]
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
                try:
                    t.symlink_to(have[n.lower()].resolve())
                except OSError:
                    shutil.copy(have[n.lower()], t)              # Windows 无权限建链接时改为复制
                break
            ttc, face = COLLECTION.get(n, ('', ''))
            if ttc.lower() in have:
                from fontTools.ttLib import TTCollection
                next(f for f in TTCollection(have[ttc.lower()]).fonts if f['name'].getDebugName(4) == face).save(t)
                break
    got = pick()
    for r, names in ROLES.items():
        n = got.get(r)
        print(f'{r:3}', f'缺少，需要 {" 或 ".join(names)} 之一' if n is None else n + ('' if n == names[0] else f'（{names[0]} 的开源替代）'))
    miss = [r for r in ('S', 'K', 'T', 'B', 'I') if r not in got]
    if miss:
        sys.exit(f'还缺 {miss}。Debian/Ubuntu 可装 fonts-noto-cjk 和 fonts-liberation；或把字体目录作为参数再运行一次')
    print('字体目录', DIR)


if __name__ == '__main__':
    main(sys.argv[1:])
