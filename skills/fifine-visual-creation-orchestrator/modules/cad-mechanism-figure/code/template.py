"""新机理图的起点：先填 docs/brief-template.md，再复制本文件改坐标。
出图并检查：python check_fig.py template.py --out .
本文件按 thesis 规范排版。投 Nature 时设 CADFIG_PROFILE=nature，并把画布改成 WIDTH 宽后重排坐标。"""
import numpy as np
from parts import *


def draw():
    f = Fig('template', 180, 66)
    # a 输入：给出问题，让读者先看到"哪里变了"
    head(f, 0, 63, 'a', '输入：把问题画出来')
    f.rect(1, 15, 30, 41, fill=(254, 246, 236), edge=None)
    f.rect(31, 15, 20, 41, fill=(238, 244, 252), edge=None)
    series(f, 2, 22, 28.5, 8, np.sin(np.arange(30) / 3), OLD_LINE)
    series(f, 31.5, 38, 18.5, 9, np.sin(np.arange(20) / 2.5), NEW_LINE)
    f.dash([(31, 15), (31, 56)], ALERT, .4)
    f.text(30, 53, '变化点', BODY, 'r', ALERT)
    # b 核心：全图最大、唯一用紫色的面板，内部画出机制，不写空盒子
    head(f, 60, 63, 'b', '核心：画出内部机制')
    panel(f, 60, 11, 62, 46, CORE, CORE_BG)
    left, right = [(70, 47 - 9 * i) for i in range(4)], [(94, 42 - 12 * i) for i in range(2)]
    network(f, left, right, [[.1, .1, .2, .6], [.5, .3, .1, .1]])
    for i, p in enumerate(left):
        node(f, p, str(i + 1), fill=OLD if i < 2 else NEW)
    for p, t in zip(right, ('A', 'B')):
        node(f, p, t, fill=CTRL_BG, edge=CTRL)
        f.arrow([(p[0] + 3.2, p[1]), (109, 36)], CTRL, .5)
    node(f, (112.6, 36), 'Σ', 3.6, edge=FLOW, pt=11, color=FLOW, bold=True)
    f.text(91, 14.5, '线越粗，权重越大（示意）', SMALL, color=INK)
    # c 输出：回到 a 的问题，展示变化之后怎样
    head(f, 131, 63, 'c', '输出：回答 a 的问题')
    panel(f, 131, 11, 48, 46, FLOW, WHITE)
    x = np.linspace(135, 175, 24)
    y = np.r_[24 + 1.5 * np.sin(np.arange(12) / 2), 41 + 1.5 * np.sin(np.arange(12) / 2)]
    c, w = y.copy(), np.r_[np.full(13, 3.), 3 + 5 * np.exp(-np.arange(11) / 3)]
    c[12] = c[11]                          # 变化那一步，区间还停在旧位置；下一步才放宽
    miss = band(f, x, c - w, c + w, y)
    assert miss == 1                       # 图例写了"漏掉"，图里就必须真有红点
    f.circle(136, 53, 1.05, fill=ALERT, edge=None)
    f.text(138, 53, '漏掉', SMALL, 'l', ALERT)
    flow(f, (52.5, 35), (59, 35), '新旧\n样本')
    flow(f, (123, 35), (130, 35), '合并\n结果')
    feedback(f, [(155, 10.4), (155, 4), (91, 4), (91, 10.4)], '看到结果后，更新各条线的权重', at=(123, 6.2, 'c'))
    f.save()


if __name__ == '__main__':
    draw()
