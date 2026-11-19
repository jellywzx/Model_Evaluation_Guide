"""生成均方误差分解示例图（中文标注，四面板）。
(a) 参照序列与四个模拟的时间序列
(b) 泰勒图，模拟 C 与参照点重合，B 与 D 的位置接近
(c) 目标图，点到原点的距离为未归一化的 RMSE
(d) 误差三项分解堆叠柱状图
"""
from pathlib import Path

import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.projections import PolarAxes
import mpl_toolkits.axisartist.floating_axes as fa
import mpl_toolkits.axisartist.grid_finder as gf

# ── 出版物风格字体 ──
local_cjk = Path.home() / 'Library' / 'Fonts' / 'NotoSerifCJKsc-Regular.otf'
if local_cjk.is_file():
    mpl.font_manager.fontManager.addfont(local_cjk)
CJK = 'Microsoft YaHei'
for cand in ['SimSun', 'Noto Serif CJK SC', 'Source Han Serif SC',
             'Noto Serif CJK JP', 'Songti SC', 'Microsoft YaHei']:
    try:
        mpl.font_manager.findfont(cand, fallback_to_default=False)
        CJK = cand
        break
    except ValueError:
        continue
else:
    raise RuntimeError('未找到可用的中文字体。')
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

stat, dec, target = {}, {}, {}
for k in order:
    S = sim[k]
    mS, sS = S.mean(), S.std()
    r = np.corrcoef(O, S)[0, 1]
    crmsd = np.sqrt((((S - mS) - (O - mO)) ** 2).mean())
    stat[k] = (r, sS / sO, crmsd / sO)
    dec[k] = ((mS - mO) ** 2, (sS - sO) ** 2, 2 * sS * sO * (1 - r))
    # 标准差相等时采用正号，保留 D 的非零中心化误差。
    equal_std = np.isclose(sS, sO, rtol=1e-12, atol=1e-14)
    sign = 1 if sS > sO or equal_std else -1
    target[k] = (sign * crmsd, mS - mO)
    mse = np.mean((S - O) ** 2)
    np.testing.assert_allclose(sum(dec[k]), mse, rtol=1e-12, atol=1e-14)
    np.testing.assert_allclose(np.hypot(*target[k]), np.sqrt(mse),
                               rtol=1e-12, atol=1e-14)
    print(f'{k}: r={r:.3f} sd={sS/sO:.3f} cRMSD={stat[k][2]:.3f} '
          f'| 偏差{dec[k][0]:.3f} 振幅{dec[k][1]:.3f} 形态{dec[k][2]:.3f} '
          f'| 目标图({target[k][0]:.3f}, {target[k][1]:.3f})')

fig = plt.figure(figsize=(10.8, 9.6), facecolor='white')
gs = fig.add_gridspec(2, 2, left=0.09, right=0.97, bottom=0.08,
                      top=0.93, wspace=0.35, hspace=0.50)

# ══ (a) 时间序列 ══
ax0 = fig.add_subplot(gs[0, 0])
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
ax1 = fa.FloatingSubplot(fig, gs[0, 1], grid_helper=gh)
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

pax.annotate('O / C', (0, 1), xytext=(-8, 12), ha='right',
             textcoords='offset points', fontsize=FONT_SIZE - 1)
for k, offset, alignment in [('A', (0, 12), 'center'),
                              ('B', (-11, 12), 'right'),
                              ('D', (11, 3), 'left')]:
    r, sd, _ = stat[k]
    pax.annotate(k, (np.arccos(r), sd), xytext=offset,
                 textcoords='offset points', ha=alignment,
                 color=SERIES_COLORS[k], fontsize=FONT_SIZE)

# ══ (c) 目标图 ══
ax_target = fig.add_subplot(gs[1, 0])
ax_target.set_aspect('equal', adjustable='box')
ax_target.set_xlim(-0.65, 0.65)
ax_target.set_ylim(-0.65, 0.65)
ax_target.set_xlabel('带符号的中心化均方根误差')
ax_target.set_ylabel('平均偏差')
ax_target.axhline(0, color=GUIDE_COLOR, lw=0.7, alpha=0.6)
ax_target.axvline(0, color=GUIDE_COLOR, lw=0.7, alpha=0.6)
coord = np.linspace(-0.65, 0.65, 300)
xx, yy = np.meshgrid(coord, coord)
rmse_levels = np.array([0.2, 0.4, 0.6])
target_contours = ax_target.contour(
    xx, yy, np.hypot(xx, yy), levels=rmse_levels,
    colors=CONTOUR_COLOR, linestyles=':', linewidths=1.1)
ax_target.clabel(
    target_contours, inline=True, fontsize=FONT_SIZE - 1, fmt='%.1f',
    manual=[(radius / 2, -np.sqrt(3) * radius / 2)
            for radius in rmse_levels])
ax_target.plot(0, 0, 'o', color=REFERENCE_COLOR, ms=8.5, zorder=5)
ax_target.annotate('参照 O', (0, 0), xytext=(-8, -19),
                   textcoords='offset points', ha='right', fontsize=FONT_SIZE - 1)
target_offsets = {'A': (7, 11), 'B': (-13, -22),
                  'C': (9, 8), 'D': (7, 11)}
for k in order:
    ax_target.plot(*target[k], marker=mk[k], ls='none', mfc='none',
                   mec=SERIES_COLORS[k], color=SERIES_COLORS[k],
                   ms=12 if k in ('B', 'D') else 10.5, mew=1.8, zorder=6)
    label = 'D\n' + r'$\sigma_S=\sigma_O$' if k == 'D' else k
    ax_target.annotate(label, target[k], xytext=target_offsets[k],
                       textcoords='offset points', color=SERIES_COLORS[k],
                       fontsize=FONT_SIZE - 1,
                       ha='right' if k == 'B' else 'left')
ax_target.tick_params(top=False, right=False, length=4)

# ══ (d) 三项分解堆叠柱 ══
ax2 = fig.add_subplot(gs[1, 1])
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

# 同一行的子图标题保持对齐。
fig.canvas.draw()
for row in [((ax0, '(a) 时间序列'), (ax1, '(b) 泰勒图')),
            ((ax_target, '(c) 目标图'), (ax2, '(d) 误差三项分解'))]:
    title_y = max(ax.get_position().y1 for ax, _ in row) + 0.035
    for ax, title in row:
        fig.text(ax.get_position().x0, title_y, title, fontsize=FONT_SIZE,
                 ha='left', va='bottom', alpha=1.0)

for text_artist in fig.findobj(match=mpl.text.Text):
    text_artist.set_alpha(1.0)

output_dir = Path(__file__).resolve().parent / 'metrics'
output_dir.mkdir(parents=True, exist_ok=True)
fig.savefig(output_dir / 'error_decomposition_idealized.png', dpi=350,
            bbox_inches='tight', pad_inches=0.08, facecolor='white')
plt.close(fig)
print('saved')
