"""
高盛 GIR 风格全中文 300-DPI 跨资产图表生成器
《周期与共振：美国房地产与股市的跨资产动力学与 2027–2029 轮动剧本》
"""
from __future__ import annotations

from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from PIL import Image, ImageDraw

ASSETS_ZH = Path(__file__).resolve().parent / "assets_zh"
ASSETS_ZH.mkdir(parents=True, exist_ok=True)

BG = "#060913"
CARD = "#0D1426"
GRID = "#1B2642"
TXT = "#EEF3FF"
MUTE = "#94A0BE"
DIM = "#606D8F"

CYAN = "#4FD1FF"
GOLD = "#F5C451"
RED = "#FF5C6C"
GREEN = "#3DDC97"
VIOLET = "#9B8CFF"
ORANGE = "#FF9F43"
PINK = "#FF6BCB"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["PingFang SC", "Hiragino Sans GB", "Arial Unicode MS", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "axes.edgecolor": GRID,
    "axes.linewidth": 0.8,
    "xtick.color": MUTE,
    "ytick.color": MUTE,
    "text.color": TXT,
    "figure.facecolor": CARD,
    "axes.facecolor": CARD,
    "savefig.dpi": 300,
})


def style_ax(ax, bg=CARD):
    ax.set_facecolor(bg)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(GRID)
    ax.spines["bottom"].set_color(GRID)
    ax.grid(axis="y", color=GRID, linewidth=0.7, alpha=0.85)
    ax.set_axisbelow(True)


def glow_plot(ax, x, y, color, lw=2.6, label=None, ls="-", zorder=4):
    ax.plot(x, y, color=color, lw=lw * 3.0, alpha=0.14, linestyle=ls, solid_capstyle="round", zorder=zorder - 1)
    ax.plot(x, y, color=color, lw=lw, linestyle=ls, label=label, solid_capstyle="round", zorder=zorder)


def pill_note(ax, x, y, xy_target, text, color=TXT, ha="center", va="center", fs=8.0, border=None):
    ax.annotate(
        text,
        xy=xy_target,
        xytext=(x, y),
        ha=ha, va=va,
        fontsize=fs, fontweight="bold", color=color,
        bbox=dict(boxstyle="round,pad=0.32", facecolor="#080D1C", edgecolor=border or color, lw=0.9, alpha=0.92),
        arrowprops=dict(arrowstyle="-", color=MUTE, lw=0.9, shrinkA=2, shrinkB=4),
        zorder=8,
    )


def save_fig(fig, name, bg=CARD, transparent=False):
    out = ASSETS_ZH / name
    fig.savefig(out, dpi=300, facecolor="none" if transparent else bg, transparent=transparent, bbox_inches="tight", pad_inches=0.14)
    plt.close(fig)
    return out


def build_backgrounds():
    W, H = 1920, 1080
    def make_bg(fname, orbs):
        img = Image.new("RGB", (W, H), (6, 9, 19))
        px = np.zeros((H, W, 3), dtype=np.float32)
        px[:, :, 0] = 6.0
        px[:, :, 1] = 9.0
        px[:, :, 2] = 19.0
        yy, xx = np.mgrid[0:H, 0:W]
        for cx, cy, r, col, strength in orbs:
            d2 = ((xx - cx * W) / (r * W)) ** 2 + ((yy - cy * H) / (r * H)) ** 2
            w = np.exp(-d2 * 1.8) * strength
            px[:, :, 0] += col[0] * w
            px[:, :, 1] += col[1] * w
            px[:, :, 2] += col[2] * w
        px = np.clip(px, 0, 255).astype(np.uint8)
        img = Image.fromarray(px)
        draw = ImageDraw.Draw(img, "RGBA")
        for x in range(0, W, 80):
            draw.line([(x, 0), (x, H)], fill=(255, 255, 255, 7), width=1)
        for y in range(0, H, 80):
            draw.line([(0, y), (W, y)], fill=(255, 255, 255, 7), width=1)
        img.save(ASSETS_ZH / fname)

    make_bg("bg_main.png", [(0.16, 0.22, 0.45, (45, 130, 210), 0.14), (0.84, 0.78, 0.45, (140, 110, 40), 0.10)])
    make_bg("bg_title.png", [(0.18, 0.28, 0.50, (60, 185, 245), 0.20), (0.78, 0.65, 0.48, (240, 180, 60), 0.16)])
    make_bg("bg_div_1.png", [(0.22, 0.35, 0.50, (55, 180, 240), 0.20), (0.80, 0.70, 0.40, (60, 200, 150), 0.12)])
    make_bg("bg_div_2.png", [(0.24, 0.35, 0.50, (140, 115, 250), 0.20), (0.78, 0.72, 0.42, (70, 190, 250), 0.14)])
    make_bg("bg_div_3.png", [(0.22, 0.35, 0.50, (245, 185, 70), 0.20), (0.80, 0.72, 0.42, (250, 95, 110), 0.12)])
    make_bg("bg_div_4.png", [(0.22, 0.35, 0.50, (60, 215, 150), 0.20), (0.80, 0.72, 0.42, (245, 190, 75), 0.14)])


def build_sparks():
    SPARKS = {
        "spx":   ([3756, 4766, 3840, 4770, 5882, 6846, 7401], GREEN),
        "hpi":   ([234.3, 278.5, 294.2, 310.9, 323.3, 327.0, 335.8], GOLD),
        "ratio": ([16.03, 17.11, 13.05, 15.34, 18.19, 20.94, 22.04], GOLD),
        "sales": ([6.12, 5.03, 4.09, 4.06, 4.10, 3.97, 3.75], CYAN),
        "mtg":   ([2.67, 3.11, 6.42, 6.61, 6.85, 6.22, 7.21], RED),
        "ten":   ([0.93, 1.52, 3.88, 3.88, 4.57, 4.18, 5.06], ORANGE),
        "aff":   ([168, 148, 102, 98, 101, 104, 105.2], VIOLET),
        "heq":   ([21.5, 26.8, 29.4, 32.1, 34.4, 34.9, 35.8], GREEN),
        "eqw":   ([38.2, 46.5, 39.8, 50.4, 60.8, 67.2, 74.0], CYAN),
        "reit":  ([100, 138, 102, 114, 119, 121, 136], GOLD),
    }
    for k, (vals, col) in SPARKS.items():
        fig, ax = plt.subplots(figsize=(2.4, 0.55))
        ax.set_facecolor("none")
        fig.patch.set_alpha(0.0)
        x = np.arange(len(vals))
        ax.plot(x, vals, color=col, lw=2.2)
        ax.fill_between(x, min(vals) * 0.96, vals, color=col, alpha=0.18)
        ax.scatter([x[-1]], [vals[-1]], color=col, s=24, zorder=5)
        ax.axis("off")
        save_fig(fig, f"spark_{k}.png", transparent=True)


def build_hero():
    fig, ax = plt.subplots(figsize=(6.8, 4.0))
    ax.set_facecolor("none")
    fig.patch.set_alpha(0.0)
    yrs = ['1995','2000','2003','2006','2009','2012','2015','2019','2021','2022','2024','2026']
    r = [7.2, 15.0, 8.2, 7.0, 5.1, 10.4, 12.1, 15.2, 17.1, 13.1, 18.2, 22.04]
    x = np.arange(len(yrs))
    glow_plot(ax, x, r, GOLD, lw=3.0)
    ax.fill_between(x, 0, r, color=GOLD, alpha=0.16)
    ax.axis("off")
    save_fig(fig, "hero_chart.png", transparent=True)


def build_chapter_1():
    # 07: S&P / Case-Shiller Ratio 1975-2026
    yrs = [1975,1978,1982,1987,1990,1995,1999,2000,2002,2004,2006,2009,2011,2012,2015,2018,2019,2020,2021,2022,2023,2024,2025,2026]
    vals = [2.9,2.5,2.7,3.7,4.5,7.2,14.5,15.0,8.1,7.4,7.0,5.1,7.8,10.4,12.1,13.6,15.2,16.0,17.1,13.1,15.3,18.2,20.9,22.04]
    fig, ax = plt.subplots(figsize=(7.4, 4.55))
    style_ax(ax)
    x = np.arange(len(yrs))
    ax.axvspan(7, 10, color=GREEN, alpha=0.07)
    ax.axvspan(17, 23, color=GOLD, alpha=0.08)
    ax.axhline(10.5, color=MUTE, lw=1.0, ls="--", alpha=0.7)
    ax.text(0.4, 10.9, "长期均值 ~10.5×", color=MUTE, fontsize=7.8, fontweight="bold")
    ax.axhline(15.0, color=CYAN, lw=1.0, ls=":", alpha=0.75)
    ax.text(0.4, 15.4, "2000 科网峰值 15.0×", color=CYAN, fontsize=7.8, fontweight="bold")
    glow_plot(ax, x, vals, GOLD, lw=2.8, label="S&P 500 / Case-Shiller 比值")
    ax.fill_between(x, 0, vals, color=GOLD, alpha=0.14)
    pill_note(ax, 6.2, 19.2, (7, 15.0), "2000峰值 15.0×\n随后房市连涨5年", color=CYAN, fs=7.5)
    pill_note(ax, 10.8, 2.5, (10, 7.0), "2006地产峰值 7.0×", color=GREEN, fs=7.4)
    pill_note(ax, 14.5, 4.2, (11, 5.1), "2009次贷底 5.1×", color=RED, fs=7.4)
    pill_note(ax, 21.0, 23.6, (23, 22.04), "2026年12月 22.04×\n现代金融史极值", color=GOLD, fs=7.8)
    ax.set_xticks([0,3,7,10,13,16,19,23])
    ax.set_xticklabels([str(yrs[i]) for i in [0,3,7,10,13,16,19,23]], fontsize=8.2)
    ax.set_ylim(0, 26)
    ax.set_yticks([0,5,10,15,20,25])
    ax.set_yticklabels(["0×","5×","10×","15×","20×","25×"], fontsize=8.2)
    save_fig(fig, "ratio_hist.png")

    # 08: Lead-Lag Cross-Correlation
    lags = np.array([-6,-5,-4,-3,-2,-1,0,1,2,3,4,5,6])
    norm = [0.05,0.08,0.12,0.16,0.22,0.31,0.38,0.47,0.56,0.58,0.49,0.34,0.20]
    gfc  = [0.28,0.42,0.59,0.68,0.74,0.71,0.64,0.46,0.28,0.14,0.05,-0.04,-0.10]
    fig, ax = plt.subplots(figsize=(7.4, 4.55))
    style_ax(ax)
    x = np.arange(len(lags))
    w = 0.36
    ax.axvspan(6.5, 10.5, color=CYAN, alpha=0.07)
    ax.text(8.5, 0.76, "常规周期: 股市领先 +2 至 +4 季", ha="center", color=CYAN, fontsize=7.8, fontweight="bold")
    ax.axvspan(0.5, 4.5, color=RED, alpha=0.06)
    ax.text(2.5, 0.76, "2006–09: 房市反向引爆", ha="center", color=RED, fontsize=7.8, fontweight="bold")
    ax.bar(x - w/2, norm, width=w, color=CYAN, alpha=0.9, label="常规经济周期 (1988–2005 & 2010–2025)")
    ax.bar(x + w/2, gfc, width=w, color=RED, alpha=0.85, label="2006–2009 次贷信贷危机")
    ax.axhline(0, color=MUTE, lw=0.9)
    ax.set_xticks(x)
    ax.set_xticklabels([(f"+{k}Q" if k > 0 else f"{k}Q") for k in lags], fontsize=8)
    ax.set_ylim(-0.2, 0.85)
    ax.set_xlabel("滞后阶数 k (k > 0 表示标普500领先 Case-Shiller k 个季度)", fontsize=8.5, color=MUTE)
    ax.set_ylabel("交叉相关系数", fontsize=8.5, color=MUTE)
    ax.legend(loc="lower right", frameon=True, facecolor="#080D1C", edgecolor=GRID, fontsize=7.5)
    save_fig(fig, "lead_lag.png")

    # 11: Return & Leverage
    cats = ['全美无杠杆\n房价涨幅', '无杠杆住宅\n含净租金', '公募REITs\nNAREIT', '标普500\n全收益', '4×杠杆房主\n锁息模型']
    ret = [4.7, 7.9, 9.4, 10.6, 13.8]
    vol = [4.8, 5.2, 18.6, 15.8, 17.5]
    fig, ax = plt.subplots(figsize=(7.4, 4.5))
    style_ax(ax)
    x = np.arange(len(cats))
    w = 0.34
    cols1 = [CYAN, CYAN, GOLD, GREEN, GOLD]
    b1 = ax.bar(x - w/2, ret, width=w, color=cols1, alpha=0.92, label="年化复合回报率 (CAGR)")
    b2 = ax.bar(x + w/2, vol, width=w, color=VIOLET, alpha=0.78, label="年化波动率 (Std Dev)")
    for i in range(len(cats)):
        ax.text(x[i] - w/2, ret[i] + 0.35, f"{ret[i]:.1f}%", ha="center", fontsize=7.8, fontweight="bold", color=TXT)
        ax.text(x[i] + w/2, vol[i] + 0.35, f"{vol[i]:.1f}%", ha="center", fontsize=7.8, fontweight="bold", color=VIOLET)
    ax.set_xticks(x)
    ax.set_xticklabels(cats, fontsize=8.2)
    ax.set_ylim(0, 22)
    ax.set_yticks([0,5,10,15,20])
    ax.set_yticklabels(["0%","5%","10%","15%","20%"], fontsize=8.2)
    ax.legend(loc="upper left", frameon=True, facecolor="#080D1C", edgecolor=GRID, fontsize=7.8)
    save_fig(fig, "ret_lev.png")

    # 12: 3-Layer Cascade
    qs = ['21Q1','21Q3','22Q1','22Q3','23Q1','23Q3','24Q1','24Q3','25Q1','25Q3','26Q1','26Q3','26Q4']
    x = np.arange(len(qs))
    reit = [100,118,128,96,98,94,102,115,112,116,124,132,136]
    xhb  = [100,112,118,88,104,116,132,146,134,138,132,126,128]
    hpi  = [100,110,118,122,121,126,129,132,133,134,135,137,138]
    fig, ax = plt.subplots(figsize=(7.4, 4.5))
    style_ax(ax)
    glow_plot(ax, x, reit, GOLD, lw=2.8, label="公募 REITs (VNQ 含息指数)")
    glow_plot(ax, x, xhb, CYAN, lw=2.5, label="住宅建筑商 (XHB)")
    glow_plot(ax, x, hpi, GREEN, lw=2.5, ls="--", label="实体房价 (Case-Shiller 21Q1=100)")
    pill_note(ax, 4.0, 82, (3, 96), "REITs 提前9–18月出清", color=GOLD, fs=7.5)
    pill_note(ax, 7.2, 152, (7, 146), "XHB 靠新房替代冲顶", color=CYAN, fs=7.5)
    pill_note(ax, 10.0, 146, (12, 136), "2026 REITs 率先修复", color=GOLD, fs=7.5)
    ax.set_xticks([0,2,4,6,8,10,12])
    ax.set_xticklabels([qs[i] for i in [0,2,4,6,8,10,12]], fontsize=8.2)
    ax.set_ylim(75, 160)
    ax.legend(loc="lower right", frameon=True, facecolor="#080D1C", edgecolor=GRID, fontsize=7.6)
    save_fig(fig, "cascade.png")


def build_chapter_2():
    # 14: Duration Asymmetry (Mortgage Payment Shock)
    labs = ['2.67%\n(2021低点)', '4.00%\n(存量均息)', '5.50%\n(解冻目标)', '6.50%\n(温和紧缩)', '7.21%\n(当下实值)']
    vals = [1346, 1591, 1893, 2107, 2267]
    cols = [GREEN, CYAN, GOLD, ORANGE, RED]
    fig, ax = plt.subplots(figsize=(7.3, 4.45))
    style_ax(ax)
    x = np.arange(len(labs))
    ax.bar(x, vals, width=0.52, color=cols, alpha=0.92, zorder=3)
    ax.axhline(1591, color=CYAN, lw=1.1, ls="--", alpha=0.8)
    ax.text(0.1, 1640, "存量房主平均月供 $1,591", color=CYAN, fontsize=7.8, fontweight="bold")
    for i, v in enumerate(vals):
        ax.text(i, v + 45, f"${v:,}", ha="center", fontsize=8.2, fontweight="bold", color=TXT)
    pill_note(ax, 2.7, 2460, (4, 2267), "较3%按揭暴增 +85% (+$861/月)", color=RED, fs=7.8)
    ax.set_xticks(x)
    ax.set_xticklabels(labs, fontsize=8.0)
    ax.set_ylim(0, 2650)
    ax.set_ylabel("中位住宅月本息 (USD · 按$416.7k房价)", fontsize=8.5, color=MUTE)
    save_fig(fig, "dur_asym.png")

    # 15: FHFA Lock-In Distribution
    labs = ['< 3.0%', '3.0%–3.99%', '4.0%–4.99%', '5.0%–5.99%', '≥ 6.0%']
    vals = [19.2, 29.9, 16.5, 11.8, 22.6]
    cols = [GREEN, CYAN, GOLD, ORANGE, RED]
    fig, ax = plt.subplots(figsize=(7.3, 4.45))
    style_ax(ax)
    x = np.arange(len(labs))
    ax.bar(x, vals, width=0.55, color=cols, alpha=0.92, zorder=3)
    for i, v in enumerate(vals):
        ax.text(i, v + 0.6, f"{v:.1f}%", ha="center", fontsize=8.6, fontweight="bold", color=TXT)
    pill_note(ax, 1.3, 33.8, (1, 29.9), "49.1% 存量低于 4%", color=CYAN, fs=7.8)
    pill_note(ax, 2.5, 23.5, (2, 16.5), "累计 65.6% 低于 5%", color=GOLD, fs=7.8)
    ax.set_xticks(x)
    ax.set_xticklabels(labs, fontsize=8.4)
    ax.set_ylim(0, 37)
    ax.set_ylabel("全美存量按揭占比 (%)", fontsize=8.5, color=MUTE)
    save_fig(fig, "lock_in.png")

    # 16: Fed Z.1 Wealth ($T)
    yrs = ['2000','2003','2006','2009','2012','2015','2018','2020','2021','2022','2023','2024','2025','26Q2']
    eq  = [14.2,13.1,18.9,14.8,20.6,27.8,31.2,40.5,48.6,39.8,50.4,60.8,67.2,74.0]
    re  = [12.8,16.9,24.8,18.4,18.2,23.5,28.9,34.1,39.8,43.2,45.6,47.8,48.7,49.8]
    fig, ax = plt.subplots(figsize=(7.3, 4.45))
    style_ax(ax)
    x = np.arange(len(yrs))
    glow_plot(ax, x, eq, CYAN, lw=2.8, label="居民持有股票市值 ($T)")
    glow_plot(ax, x, re, GOLD, lw=2.6, label="居民自住房产市值 ($T)")
    ax.fill_between(x, 0, eq, color=CYAN, alpha=0.14)
    ax.fill_between(x, 0, re, color=GOLD, alpha=0.10)
    pill_note(ax, 2.2, 34, (2, 24.8), "2006 地产反超股票", color=GOLD, fs=7.5)
    pill_note(ax, 10.6, 77, (13, 74.0), "26Q2 股票 $74.0T (1.49×房产)", color=CYAN, fs=7.6)
    ax.set_xticks([0,2,4,6,8,10,13])
    ax.set_xticklabels([yrs[i] for i in [0,2,4,6,8,10,13]], fontsize=8.2)
    ax.set_ylim(0, 86)
    ax.set_ylabel("美国家庭持有资产市值 ($ 万亿)", fontsize=8.5, color=MUTE)
    ax.legend(loc="upper left", frameon=True, facecolor="#080D1C", edgecolor=GRID, fontsize=7.6)
    save_fig(fig, "z1_wealth.png")

    # 17: Credit Cushion + MBS Spread
    labs = ['2006', '2009', '2015', '2019', '2022', '2024', '2026-12']
    eq_sh = [57.5, 45.8, 56.2, 63.4, 70.8, 72.1, 71.9]
    spr = [152, 185, 168, 171, 248, 255, 215]
    fig, ax = plt.subplots(figsize=(7.3, 4.45))
    style_ax(ax)
    x = np.arange(len(labs))
    cols = [RED, RED, CYAN, CYAN, GREEN, GREEN, GREEN]
    ax.bar(x, eq_sh, width=0.5, color=cols, alpha=0.88, label="房屋净值占比 (% 左轴)")
    for i, v in enumerate(eq_sh):
        ax.text(i, v + 1.5, f"{v:.1f}%", ha="center", fontsize=7.8, fontweight="bold", color=TXT)
    ax.set_ylim(0, 92)
    ax.set_xticks(x)
    ax.set_xticklabels(labs, fontsize=8.2)
    ax.set_ylabel("房屋净值安全垫 (% 房产总值)", fontsize=8.3, color=MUTE)
    ax2 = ax.twinx()
    ax2.spines["top"].set_visible(False); ax2.spines["left"].set_visible(False); ax2.spines["right"].set_color(GRID)
    ax2.plot(x, spr, color=ORANGE, lw=2.4, marker="o", markersize=5, label="30Y房贷–10Y美债利差 (bp 右轴)")
    for i, v in enumerate(spr):
        ax2.text(i, v + 9, f"{v}bp", ha="center", fontsize=7.5, fontweight="bold", color=ORANGE)
    ax2.set_ylim(100, 305)
    ax2.set_ylabel("按揭利差 (bp)", fontsize=8.3, color=ORANGE)
    save_fig(fig, "credit_mbs.png")

    # 19: Metro & CRE Diverging Bar
    items = [
        ("传统 B/C 级写字楼 CRE", -42.0, RED),
        ("住宅建筑商 ETF (XHB 12M)", -2.4, ORANGE),
        ("西雅图住宅 (9月 YoY)", -1.9, ORANGE),
        ("全美实际房价 (CPI平减)", -1.6, RED),
        ("全美住宅均值 (CSUSHPINSA)", 2.1, GOLD),
        ("纽约都市圈住宅 (9月 YoY)", 5.8, CYAN),
        ("芝加哥住宅 (9月 YoY)", 6.9, CYAN),
        ("医疗 / 工业物流 REITs", 13.8, GREEN),
        ("AI 数据中心 REITs", 24.5, GREEN),
    ]
    fig, ax = plt.subplots(figsize=(7.3, 4.55))
    style_ax(ax)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color=GRID, linewidth=0.7, alpha=0.85)
    y = np.arange(len(items))
    vals = [it[1] for it in items]
    cols = [it[2] for it in items]
    ax.barh(y, vals, height=0.62, color=cols, alpha=0.9, zorder=3)
    ax.axvline(0, color=MUTE, lw=1.0)
    for i, (n, v, c) in enumerate(items):
        ax.text(v + (1.2 if v >= 0 else -1.2), i, f"{v:+.1f}%", va="center", ha="left" if v >= 0 else "right", fontsize=8.0, fontweight="bold", color=c)
    ax.set_yticks(y)
    ax.set_yticklabels([it[0] for it in items], fontsize=8.2)
    ax.set_xlim(-52, 34)
    ax.set_xlabel("2026年分城市同比 / 分业态回报 (%)", fontsize=8.5, color=MUTE)
    save_fig(fig, "metro_cre.png")


def build_chapter_3_and_4():
    # 21: Stealth Real Correction
    qs = ['21Q1','21Q3','22Q1','22Q3','23Q1','23Q3','24Q1','24Q3','25Q1','25Q2','25Q3','25Q4','26Q1','26Q2','26Q3']
    nom = [13.2,19.8,20.6,10.7,0.8,3.9,6.5,4.2,3.4,2.3,1.8,1.5,1.8,2.0,2.1]
    real = [11.3,14.4,12.1,2.5,-4.2,0.2,3.0,1.8,0.6,-0.4,-1.2,-1.2,-1.5,-1.5,-1.6]
    fig, ax = plt.subplots(figsize=(7.4, 4.5))
    style_ax(ax)
    x = np.arange(len(qs))
    ax.axvspan(9, 14, color=RED, alpha=0.10, label="连续16个月实际负增长区")
    ax.axhline(0, color="#FFFFFF", lw=1.0, ls="--", alpha=0.55)
    glow_plot(ax, x, nom, CYAN, lw=2.8, label="Case-Shiller 名义同比 (%)")
    glow_plot(ax, x, real, RED, lw=2.8, label="CPI 平减实际房价同比 (%)")
    ax.fill_between(x, 0, real, where=np.array(real) < 0, color=RED, alpha=0.20)
    pill_note(ax, 2.5, 22.0, (2, 20.6), "22Q1名义 +20.6%", color=CYAN, fs=7.5)
    pill_note(ax, 11.2, -4.6, (14, -1.6), "25.6–26.9 连续16月实际阴跌 (-1.6%)", color=RED, fs=7.5)
    ax.set_xticks([0,2,4,6,8,12,14])
    ax.set_xticklabels([qs[i] for i in [0,2,4,6,8,12,14]], fontsize=8.2)
    ax.set_ylim(-6.5, 24.5)
    ax.legend(loc="upper right", frameon=True, facecolor="#080D1C", edgecolor=GRID, fontsize=7.5)
    save_fig(fig, "real_hpi.png")

    # 23: Unfreeze Simulator Static Sensitivity Chart
    fig, ax = plt.subplots(figsize=(6.8, 3.85))
    style_ax(ax)
    scns = ['2026-12现状\n(房贷7.21%)', '高r*滞胀\n(房贷7.60%)', '2027温和收敛\n(房贷6.20%)', '2000式AI交棒\n(房贷5.50%)']
    spx_r = [1.5, -5.0, 6.5, -10.5]
    reit_r = [4.5, -1.5, 11.5, 15.0]
    hpi_r = [-1.6, -2.5, 2.2, 5.2]
    x = np.arange(len(scns))
    w = 0.25
    ax.bar(x - w, spx_r, width=w, color=GREEN, alpha=0.88, label="12M 标普500预期")
    ax.bar(x, reit_r, width=w, color=GOLD, alpha=0.90, label="12M 公募REITs预期")
    ax.bar(x + w, hpi_r, width=w, color=CYAN, alpha=0.90, label="12M 实体实际房价")
    ax.axhline(0, color=MUTE, lw=0.9)
    ax.set_xticks(x)
    ax.set_xticklabels(scns, fontsize=8.0)
    ax.set_ylim(-14, 19)
    ax.set_ylabel("预期12个月回报 (%)", fontsize=8.3, color=MUTE)
    ax.legend(loc="upper left", frameon=True, facecolor="#080D1C", edgecolor=GRID, fontsize=7.4)
    save_fig(fig, "unfreeze_sim.png")

    # 26: 4-Scenario Ratio Paths (2026-2029)
    fig, ax = plt.subplots(figsize=(6.4, 3.75))
    style_ax(ax)
    yrs = ['2026-12', '2027E', '2028E', '2029E']
    x = np.arange(len(yrs))
    paths = [
        ("温和收敛 · 基准 (45%)", [22.04, 21.4, 20.6, 19.8], CYAN, "-", 3.0),
        ("AI 高r* 续牛 (22%)",   [22.04, 22.9, 23.4, 23.8], GREEN, "--", 2.5),
        ("2000式 AI交棒 (18%)",  [22.04, 18.2, 16.4, 15.5], VIOLET, "-", 2.8),
        ("能源滞胀重压 (15%)",   [22.04, 20.5, 19.6, 19.2], RED, ":", 2.5),
    ]
    for nm, p, col, ls, lw in paths:
        glow_plot(ax, x, p, col, lw=lw, ls=ls, label=nm)
        ax.scatter([x[-1]], [p[-1]], color=col, s=40, zorder=6)
        ax.text(x[-1] + 0.08, p[-1], f"{p[-1]:.1f}×", color=col, fontsize=8.2, fontweight="bold", va="center")
    ax.axhline(15.0, color=MUTE, lw=0.9, ls="--", alpha=0.6)
    ax.set_xlim(-0.15, 3.45)
    ax.set_ylim(14, 25)
    ax.set_xticks(x)
    ax.set_xticklabels(yrs, fontsize=8.8, fontweight="bold")
    ax.set_ylabel("S&P 500 / Case-Shiller 比值 (×)", fontsize=8.3, color=MUTE)
    ax.legend(loc="lower left", frameon=True, facecolor="#080D1C", edgecolor=GRID, fontsize=7.4)
    save_fig(fig, "scenario_rot_paths.png")

    # 27: BoE Fan Charts
    def draw_boe(fname, qtrs, hist, mode, lo50, hi50, lo70, hi70, lo90, hi90, col, ymin, ymax, ystep, ref, fmt_fn):
        fig, ax = plt.subplots(figsize=(5.65, 3.65))
        style_ax(ax)
        fs = len(hist) - 1
        x_h = np.arange(len(hist))
        x_f = np.arange(fs, len(qtrs))
        ax.fill_between(x_f, lo90, hi90, color=col, alpha=0.14, label="90% 置信区间")
        ax.fill_between(x_f, lo70, hi70, color=col, alpha=0.22, label="70% 置信区间")
        ax.fill_between(x_f, lo50, hi50, color=col, alpha=0.34, label="50% 置信区间")
        ax.axvline(fs, color="#FFFFFF", lw=1.0, ls=":", alpha=0.45)
        ax.axhline(ref, color=GOLD, lw=1.0, ls="--", alpha=0.75)
        glow_plot(ax, x_h, hist, "#FFFFFF", lw=2.5, label="已实现值")
        glow_plot(ax, x_f, mode, col, lw=2.5, ls="--", label="基准众数路径")
        ax.text(len(qtrs) - 0.85, mode[-1], fmt_fn(mode[-1]), color=col, fontsize=8.8, fontweight="bold", va="center")
        ax.set_xticks(np.arange(0, len(qtrs), 2))
        ax.set_xticklabels([qtrs[i] for i in range(0, len(qtrs), 2)], rotation=25, ha="right", fontsize=7.8)
        ax.set_xlim(0, len(qtrs) - 0.3)
        ax.set_ylim(ymin, ymax)
        yt = np.arange(ymin, ymax + 1e-6, ystep)
        ax.set_yticks(yt)
        ax.set_yticklabels([fmt_fn(v) for v in yt], fontsize=8)
        ax.legend(loc="lower left", ncol=2, frameon=False, fontsize=7.0)
        save_fig(fig, fname)

    draw_boe(
        "boe_ratio.png",
        ['2019','2020','2021','2022','2023','2024','2025','2026','2027E','2028E','2029E'],
        [15.2, 16.0, 17.1, 13.1, 15.3, 18.2, 20.9, 22.04],
        [22.04, 21.4, 20.6, 19.8], [22.04, 20.4, 19.0, 18.2], [22.04, 22.2, 22.0, 21.6],
        [22.04, 19.3, 17.6, 16.6], [22.04, 22.8, 23.0, 23.0], [22.04, 17.8, 15.8, 14.8], [22.04, 23.5, 24.0, 24.5],
        GOLD, 12.0, 26.0, 2.0, 15.0, lambda v: f"{v:.1f}×"
    )
    draw_boe(
        "boe_real_hpi.png",
        ['21Q4','22Q4','23Q4','24Q4','25Q4','26Q3','27Q2E','27Q4E','28Q4E','29Q4E'],
        [11.8, -0.5, 2.2, 1.5, -1.2, -1.6],
        [-1.6, -0.6, 0.8, 2.1, 2.4], [-1.6, -1.5, -0.4, 0.8, 1.1], [-1.6, 0.2, 1.9, 3.2, 3.6],
        [-1.6, -2.3, -1.4, -0.3, 0.0], [-1.6, 0.9, 2.8, 4.3, 4.8], [-1.6, -3.4, -2.6, -1.6, -1.2], [-1.6, 1.8, 4.0, 5.8, 6.2],
        CYAN, -6.0, 14.0, 2.0, 0.0, lambda v: f"{v:+.1f}%"
    )


def build_all():
    build_backgrounds()
    build_sparks()
    build_hero()
    build_chapter_1()
    build_chapter_2()
    build_chapter_3_and_4()
    pngs = sorted(ASSETS_ZH.glob("*.png"))
    print(f"Generated {len(pngs)} PNG assets in {ASSETS_ZH}")


if __name__ == "__main__":
    build_all()
