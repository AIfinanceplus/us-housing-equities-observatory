# US Housing vs. Equities Observatory · 美国房地产与股市跨资产研究平台

**Live Observatory Site:** https://aifinanceplus.github.io/us-housing-equities-observatory/  
**Chinese 30-Slide Interactive Keynote (HTML):** https://aifinanceplus.github.io/us-housing-equities-observatory/keynote-zh.html  
**PowerPoint Deck (.pptx):** [`downloads/US_Housing_vs_Equities_Keynote_ZH.pptx`](./downloads/US_Housing_vs_Equities_Keynote_ZH.pptx)  
**Institutional Research Monograph:** [`downloads/US_Housing_vs_Equities_Research_Report.md`](./downloads/US_Housing_vs_Equities_Research_Report.md)  
**Sister Macro Platform:** https://aifinanceplus.github.io/us-macro-observatory/

---

## 核心功能 (Key Capabilities)

1. **24 项跨资产指标库（5 大核心支柱）**
   - **估值剪刀差与权益基准 (5):** S&P 500, Case-Shiller National HPI (`CSUSHPINSA`), S&P/Case-Shiller Ratio (`22.04×`), Nominal HPI YoY (`+2.1%`), CPI-Adjusted Real HPI YoY (`-1.6%`).
   - **实体房市量价与库存 (5):** Existing Home Sales (`3.75M` SAAR), Median Price (`$416.7k`), Months' Supply (`5.1 mos`), Single-Family Permits (`PERMIT1`), NAR Affordability Index (`105.2`).
   - **利率贴现与房贷锁定 (5):** 10Y Treasury Yield (`5.06%`), 30Y Fixed Mortgage (`7.21%`), MBS Spread (`215bp`), `<5%` Mortgage Stock Share (`65.6%`), Lock-In Wedge (`+321bp`).
   - **居民资产负债表与财富效应 (4):** Z.1 Household Equities (`$74.0T`), Owner-Occupied Real Estate (`$49.8T`), Equities/Real Estate Ratio (`1.49×`), Home Equity Cushion (`71.9%` / `28.1% LTV`).
   - **地产链与区域/CRE 分化 (5):** Public REITs (`VNQ` Proxy), Homebuilders (`XHB` 12M), Chicago Metro YoY (`+6.9%`), Seattle Metro YoY (`-1.9%`), Legacy B/C Office CRE Drawdown (`-42.0%`).

2. **交互式定量实验室 (Interactive Quant Lab)**
   - **按揭“解冻临界点”模拟器：** 调节 10Y 美债、MBS 利差、工资增速与标普远期市盈率，实时测算 30Y 房贷何时跌破 `6.25%` 并释放观望库存。
   - **2027–2029 四大轮动情景树 + 压力测试热力图：** 动态测算“温和收敛 (45%) / AI 高 r* 续牛 (22%) / 2000式 AI 交棒 (18%) / 能源滞胀 (15%)”四条路径及三步配置顺序。

3. **月度自动刷新与快照审计**
   - 纯 Python 标准库脚本 [`pipeline/update_housing_equities.py`](./pipeline/update_housing_equities.py) 直连 **St. Louis Fed (FRED)**，离线时无缝回退至 [`pipeline/curated_overrides.json`](./pipeline/curated_overrides.json)。
   - [`.github/workflows/monthly-update.yml`](./.github/workflows/monthly-update.yml) 每月 15 日 15:00 UTC 自动抓取更新（亦支持 `workflow_dispatch` 一键手动触发）。

## 本地手动刷新 (Manual Local Refresh)

```bash
python3 pipeline/update_housing_equities.py
```

## 仓库目录结构 (Repository Layout)

```text
us-housing-equities-observatory/
├── index.html & styles.css & app.js       # 5 大板块交互式跨资产观测站网页端
├── keynote-zh.html                        # 30 页单文件离线交互式 Keynote (含双模拟器与中英提词)
├── downloads/
│   ├── US_Housing_vs_Equities_Keynote_ZH.pptx   # 30 页原生 PowerPoint 演示文稿
│   └── US_Housing_vs_Equities_Research_Report.md # 完整机构跨资产研究专论
├── source_deck/
│   ├── index.html & deck.css & deck.js    # 30 页 Keynote 模块化源码
│   └── pptx_builder/
│       ├── charts_zh.py                   # 300-DPI 高清中文 Matplotlib 图表生成器
│       ├── build_deck_zh.py               # python-pptx 原生文稿构建器
│       └── assets_zh/                     # 31 张高分辨率暗黑主题图表与背景资产
├── pipeline/                              # 24 项指标配置、基准校准与零依赖 FRED 抓取管线
├── data/                                  # latest.json, history.json 与月度 vintages 快照
└── .github/workflows/monthly-update.yml   # GitHub Actions 每月自动更新工作流
```
