"""生成 4.1.2 节误差分解示例图（中文标注，三面板）。
(a) 参照序列与四个模拟的时间序列
(b) 泰勒图，模拟 C 与参照点重合，B 与 D 互相重合
(c) 误差三项分解堆叠柱状图，C 的偏差项在 (b) 中完全不可见
"""
from pathlib import Path

import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.projections import PolarAxes
import mpl_toolkits.axisartist.floating_axes as fa
import mpl_toolkits.axisartist.grid_finder as gf

# ── 出版物风格字体 ──
CJK = 'Microsoft YaHei'
for cand in ['SimSun', 'Noto Serif CJK SC', 'Source Han Serif SC',
             'Noto Serif CJK JP', 'Microsoft YaHei']:
    try:
        mpl.font_manager.findfont(cand, fallback_to_default=False)
        CJK = cand
        break
    except ValueError:
        continue
FONT_SIZE = 15
LEGEND_TEXT_GAP = 0.35
REFERENCE_COLOR = '#222222'
SERIES_COLORS = {
    'A': '#4477AA',  # blue
    'B': '#EE7733',  # orange
    'C': '#228833',  # green
    'D': '#AA3377',  # purple
}
COMPONENT_COLORS = ['#17366D', '#79AED2', '#3E73B8']
GUIDE_COLOR = '#4D4D4D'
CONTOUR_COLOR = '#44AA99'
mpl.rcParams.update({
    'font.family': ['Times New Roman', CJK, 'DejaVu Serif'],
    'mathtext.fontset': 'stix',
    'axes.unicode_minus': False,
    'font.size': FONT_SIZE,
    'axes.labelsize': FONT_SIZE,
    'axes.linewidth': 1.0,
    'xtick.labelsize': FONT_SIZE,
    'ytick.labelsize': FONT_SIZE,
    'xtick.direction': 'in',
    'ytick.direction': 'in',
    'xtick.major.width': 0.9,
    'ytick.major.width': 0.9,
    'legend.fontsize': FONT_SIZE,
})
print('字体:', CJK)

# ── 构造序列 ──
n = 365
t = np.arange(n)
O = np.sin(2 * np.pi * t / n)
sO, mO = O.std(), O.mean()

A = 0.6 * O                                   # 振幅偏小
C = O + 0.5                                   # 整体偏高
D = np.sin(2 * np.pi * (t - 30) / n)          # 相位滞后
rD = np.corrcoef(O, D)[0, 1]
rng = np.random.default_rng(7)
e = rng.normal(0, 1, n)
e = (e - e.mean()) / e.std() * sO * np.sqrt(1 - rD ** 2)
B = rD * O + e                                # 叠加噪声

order = ['A', 'B', 'C', 'D']
sim = {'A': A, 'B': B, 'C': C, 'D': D}
ls = {'A': '-', 'B': '-', 'C': '-.', 'D': '--'}
mk = {'A': 'o', 'B': '*', 'C': 's', 'D': 'x'}
tag = {'A': '振幅偏小', 'B': '叠加噪声', 'C': '整体偏高', 'D': '相位滞后'}

stat, dec = {}, {}
for k in order:
    S = sim[k]
    mS, sS = S.mean(), S.std()
    r = np.corrcoef(O, S)[0, 1]
    stat[k] = (r, sS / sO,
               np.sqrt((((S - mS) - (O - mO)) ** 2).mean()) / sO)
    dec[k] = ((mS - mO) ** 2, (sS - sO) ** 2, 2 * sS * sO * (1 - r))
    print(f'{k}: r={r:.3f} sd={sS/sO:.3f} cRMSD={stat[k][2]:.3f} '
          f'| 偏差{dec[k][0]:.3f} 振幅{dec[k][1]:.3f} 形态{dec[k][2]:.3f}')

fig = plt.figure(figsize=(15.5, 5.3), facecolor='white')
gs = fig.add_gridspec(1, 3, width_ratios=[1.45, 1.45, 1.45], wspace=0.35)

# ══ (a) 时间序列 ══
ax0 = fig.add_subplot(gs[0])
ax0.set_box_aspect(1)
LINE_WIDTH = 1.65
LINE_ALPHA = 0.95
ax0.plot(t, O, color=REFERENCE_COLOR, lw=LINE_WIDTH, alpha=LINE_ALPHA,
         label='参照 O', zorder=5)
for k in order:
    ax0.plot(t, sim[k], color=SERIES_COLORS[k], ls=ls[k], lw=LINE_WIDTH,
             alpha=0.7 if k == 'B' else LINE_ALPHA,
             label=f'模拟 {k}',
             zorder=2 if k == 'B' else 3)
ax0.set_xlim(0, n)
ax0.set_ylim(-2.05, 3.15)
ax0.set_xlabel('年内日序')
ax0.set_ylabel('数值')
ax0.legend(frameon=False, ncol=1, fontsize=FONT_SIZE, loc='upper right',
           handlelength=1.25, borderpad=0.2,
           labelspacing=0.25, handletextpad=LEGEND_TEXT_GAP)
ax0.grid(axis='y', color='0.86', lw=0.55)
ax0.tick_params(top=False, right=False, length=4)

# ══ (b) 泰勒图 ══
smax = 1.62
tr = PolarAxes.PolarTransform(apply_theta_transforms=False)
rl = np.array([0, .2, .4, .6, .7, .8, .9, .95, .99, 1])
gh = fa.GridHelperCurveLinear(
    tr, extremes=(0, np.pi / 2, 0, smax),
    grid_locator1=gf.FixedLocator(np.arccos(rl)),
    tick_formatter1=gf.DictFormatter({np.arccos(x): f'{x:g}' for x in rl}),
    grid_locator2=gf.MaxNLocator(5))
ax1 = fa.FloatingSubplot(fig, gs[1], grid_helper=gh)
fig.add_subplot(ax1)
ax1.axis['top'].set_axis_direction('bottom')
ax1.axis['top'].toggle(ticklabels=True, label=True)
ax1.axis['top'].major_ticklabels.set_axis_direction('top')
ax1.axis['top'].label.set_axis_direction('top')
ax1.axis['top'].label.set_text('相关系数')
ax1.axis['top'].label.set_pad(10)
ax1.axis['top'].major_ticklabels.set_pad(3)
ax1.axis['left'].set_axis_direction('bottom')
ax1.axis['left'].label.set_text('标准差比')
ax1.axis['right'].set_axis_direction('top')
ax1.axis['right'].toggle(ticklabels=True)
ax1.axis['right'].major_ticklabels.set_axis_direction('left')
ax1.axis['bottom'].set_visible(False)
ax1.grid(False)

pax = ax1.get_aux_axes(tr)
theta_grid = np.linspace(0, np.pi / 2, 200)
for radius in [0.4, 0.8, 1.2, 1.6]:
    pax.plot(theta_grid, np.full_like(theta_grid, radius),
             color=GUIDE_COLOR, lw=0.65, zorder=0, alpha=0.5)
for r_tick in rl[1:-1]:
    theta_tick = np.arccos(r_tick)
    pax.plot([theta_tick, theta_tick], [0, smax],
             color=GUIDE_COLOR, lw=0.65, ls='--', alpha=0.5, zorder=0)
rr, tt = np.meshgrid(np.linspace(0, smax, 200), np.linspace(0, np.pi / 2, 200))
contour_levels = np.array([.25, .5, .75, 1.0, 1.25])
ct = pax.contour(tt, rr, np.sqrt(1 + rr ** 2 - 2 * rr * np.cos(tt)),
                 levels=contour_levels,
                 colors=CONTOUR_COLOR, linestyles=':', linewidths=1.25,
                 alpha=0.75)
label_radius = 1.2
label_theta = np.arccos(
    (1 + label_radius ** 2 - contour_levels ** 2) / (2 * label_radius))
contour_labels = pax.clabel(
    ct, inline=True, fontsize=FONT_SIZE, fmt='%.2f', colors=CONTOUR_COLOR,
    manual=list(zip(label_theta, np.full_like(label_theta, label_radius))))
for label in contour_labels:
    label.set_rotation(45)
    label.set_rotation_mode('anchor')
    label.set_clip_on(False)
pax.plot(np.arccos(np.linspace(0, 1, 120)), np.ones(120),
         color=REFERENCE_COLOR, lw=1.0, ls='-')

pax.plot(0, 1.0, 'o', color=REFERENCE_COLOR, ms=8.5,
         zorder=9, clip_on=False)

for k in order:
    r, sd, _ = stat[k]
    pax.plot(np.arccos(r), sd, marker=mk[k], ls='none', mfc='none',
             mec=SERIES_COLORS[k], color=SERIES_COLORS[k],
             ms=12 if k in ('B', 'D') else 10.5,
             mew=1.8, zorder=11, clip_on=False)

legend_handles = [
    Line2D([], [], marker='o', ls='none', mfc=REFERENCE_COLOR,
           mec=REFERENCE_COLOR,
           ms=8.5, label='参照 O'),
]
legend_handles.extend(
    Line2D([], [], marker=mk[k], ls='none', mfc='none',
           mec=SERIES_COLORS[k], color=SERIES_COLORS[k],
           ms=10.5, mew=1.8, label=f'模拟 {k}')
    for k in order
)

# ══ (c) 三项分解堆叠柱 ══
ax2 = fig.add_subplot(gs[2])
ax2.set_box_aspect(1)
lab = ['偏差项', '振幅项', '形态项']
bot = np.zeros(len(order))
x = np.arange(len(order))
for j in range(3):
    v = np.array([dec[k][j] for k in order])
    ax2.bar(x, v, 0.58, bottom=bot, label=lab[j],
            color=COMPONENT_COLORS[j],
            edgecolor='white', linewidth=0.9, alpha=0.92)
    bot += v
for i, total in enumerate(bot):
    ax2.text(i, total + 0.008, f'{total:.2f}', ha='center',
             fontsize=FONT_SIZE, color='0.2')
ax2.set_xticks(x)
ax2.set_xticklabels([f'模拟 {k}' for k in order], fontsize=FONT_SIZE)
plt.setp(ax2.get_xticklabels(), rotation=18, ha='right', rotation_mode='anchor')
ax2.set_ylabel('均方误差及其三项分量')
ax2.set_ylim(0, 0.32)
ax2.legend(frameon=False, fontsize=FONT_SIZE, loc='upper left',
           handlelength=1.2, handletextpad=LEGEND_TEXT_GAP)
ax2.grid(axis='y', color='0.86', lw=0.55)
ax2.set_axisbelow(True)
ax2.tick_params(top=False, right=False, length=4)
for spine in ax2.spines.values():
    spine.set_visible(True)

# 使用统一的图坐标对齐三幅子图标题。
fig.canvas.draw()
title_y = max(ax.get_position().y1 for ax in (ax0, ax1, ax2)) + 0.08

for ax, title in zip(
        [ax0, ax1, ax2],
        ['(a) 时间序列', '(b) 泰勒图', '(c) 误差三项分解']):
    pos = ax.get_position()
    fig.text(pos.x0, title_y, title, fontsize=FONT_SIZE,
             ha='left', va='bottom', alpha=1.0)

ax1.legend(handles=legend_handles, ncol=1, frameon=False,
           loc='upper right', bbox_to_anchor=(1.15, 1.2),
           bbox_transform=ax1.transAxes,
           handlelength=1.2,
           handletextpad=LEGEND_TEXT_GAP,
           labelspacing=0.25, borderaxespad=0)

for text_artist in fig.findobj(match=mpl.text.Text):
    text_artist.set_alpha(1.0)

output_dir = Path(__file__).resolve().parent / 'metrics'
output_dir.mkdir(parents=True, exist_ok=True)
fig.savefig(output_dir / 'error_decomposition_idealized.png', dpi=350,
            bbox_inches='tight', pad_inches=0.08, facecolor='white')
plt.close(fig)
print('saved')
