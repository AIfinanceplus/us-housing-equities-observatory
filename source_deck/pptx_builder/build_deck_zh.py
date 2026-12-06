"""
高盛 GIR 风格全中文 30 页原生 PowerPoint (.pptx) 生成器
《周期与共振：美国房地产与股市的跨资产动力学与 2027–2029 轮动剧本》
"""
from __future__ import annotations

import html as html_lib
import re
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
ASSETS = Path(__file__).resolve().parent / "assets_zh"
OUT_PPTX = ROOT / "US_Housing_vs_Equities_Keynote_ZH.pptx"

FONT = "PingFang SC"
FONT_MONO = "Menlo"

C_INK    = RGBColor(0x06, 0x09, 0x13)
C_CARD   = RGBColor(0x0D, 0x14, 0x26)
C_CARD2  = RGBColor(0x11, 0x1A, 0x31)
C_BORDER = RGBColor(0x21, 0x30, 0x54)
C_TBL_HD = RGBColor(0x13, 0x1E, 0x3A)
C_TBL_R1 = RGBColor(0x0A, 0x10, 0x20)
C_TBL_R2 = RGBColor(0x0E, 0x16, 0x2B)
C_TBL_HL = RGBColor(0x1E, 0x1C, 0x16)

C_TXT    = RGBColor(0xED, 0xF2, 0xFF)
C_MUTE   = RGBColor(0x94, 0xA0, 0xBE)
C_DIM    = RGBColor(0x61, 0x6E, 0x90)
C_CYAN   = RGBColor(0x4F, 0xD1, 0xFF)
C_GOLD   = RGBColor(0xF5, 0xC4, 0x51)
C_RED    = RGBColor(0xFF, 0x5C, 0x6C)
C_GREEN  = RGBColor(0x3D, 0xDC, 0x97)
C_VIOLET = RGBColor(0x9B, 0x8C, 0xFF)
C_ORANGE = RGBColor(0xFF, 0x9F, 0x43)
C_WHITE  = RGBColor(0xFF, 0xFF, 0xFF)

TOTAL_SLIDES = 30


def load_notes() -> list[tuple[str, str]]:
    raw = (ROOT / "index.html").read_text(encoding="utf-8")
    sections = re.split(r'<section class="slide[^"]*"', raw)[1:]
    out = []
    def clean(s: str) -> str:
        s = re.sub(r"<[^>]+>", "", s)
        return html_lib.unescape(s).strip()
    for sec in sections:
        m_en = re.search(r'<aside class="notes">(.*?)</aside>', sec, re.S)
        m_zh = re.search(r'<aside class="notes-zh">(.*?)</aside>', sec, re.S)
        out.append((clean(m_en.group(1)) if m_en else "", clean(m_zh.group(1)) if m_zh else ""))
    return out


def add_transition(slide, kind="fade", spd="med"):
    inner = '<p:push dir="l"/>' if kind in ("push", "cover") else "<p:fade/>"
    trans = parse_xml(f'<p:transition {nsdecls("p")} spd="{spd}">{inner}</p:transition>')
    sld = slide._element
    anchor = sld.find("{http://schemas.openxmlformats.org/presentationml/2006/main}clrMapOvr")
    if anchor is None:
        anchor = sld.find("{http://schemas.openxmlformats.org/presentationml/2006/main}cSld")
    idx = list(sld).index(anchor) + 1
    sld.insert(idx, trans)


def set_notes(slide, en: str, zh: str):
    slide.notes_slide.notes_text_frame.text = f"[中文 · 演讲提词]\n{zh}\n\n[EN · Speaker Script]\n{en}".strip()


def add_bg(slide, filename="bg_main.png"):
    slide.shapes.add_picture(str(ASSETS / filename), Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))


def tb(slide, x, y, w, h, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.01)
    tf.margin_bottom = Inches(0.01)
    return tf


def run(p, text, size=14, color=C_TXT, bold=False, italic=False, font=FONT):
    r = p.add_run()
    r.text = text
    r.font.name = font
    r.font.size = Pt(size)
    r.font.color.rgb = color
    r.font.bold = bold
    r.font.italic = italic
    return r


def add_header(slide, kicker, title_parts, subtitle=None, tag_right=None):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.62), Inches(0.36), Inches(0.34), Inches(0.03))
    bar.fill.solid(); bar.fill.fore_color.rgb = C_CYAN; bar.line.fill.background()

    tf_k = tb(slide, 1.04, 0.25, 8.2, 0.26)
    run(tf_k.paragraphs[0], kicker, size=10.5, color=C_CYAN, bold=True)

    if tag_right:
        pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(9.10), Inches(0.24), Inches(3.61), Inches(0.28))
        pill.fill.solid(); pill.fill.fore_color.rgb = C_CARD2
        pill.line.color.rgb = C_BORDER; pill.line.width = Pt(0.8)
        tf_t = pill.text_frame; tf_t.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf_t.margin_left = tf_t.margin_right = Inches(0.08)
        pt = tf_t.paragraphs[0]; pt.alignment = PP_ALIGN.CENTER
        run(pt, tag_right, size=9, color=C_MUTE, bold=True)

    tf_h = tb(slide, 0.62, 0.52, 12.1, 0.54)
    ph = tf_h.paragraphs[0]
    for txt_seg, col in title_parts:
        run(ph, txt_seg, size=22.5, color=col, bold=True)

    if subtitle:
        tf_s = tb(slide, 0.62, 1.03, 12.1, 0.36)
        run(tf_s.paragraphs[0], subtitle, size=11.5, color=C_MUTE)


def add_footer(slide, source, num, total=TOTAL_SLIDES):
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.62), Inches(7.02), Inches(12.09), Inches(0.012))
    line.fill.solid(); line.fill.fore_color.rgb = C_BORDER; line.line.fill.background()

    tf = tb(slide, 0.62, 7.08, 10.9, 0.32)
    p = tf.paragraphs[0]
    run(p, "数据来源：", size=9.0, color=C_MUTE, bold=True)
    run(p, source, size=9.0, color=C_DIM)

    tf_n = tb(slide, 11.6, 7.08, 1.1, 0.32)
    pn = tf_n.paragraphs[0]; pn.alignment = PP_ALIGN.RIGHT
    run(pn, f"{num:02d} / {total}", size=9.8, color=C_MUTE, bold=True, font=FONT_MONO)


def add_card(slide, x, y, w, h, fill=C_CARD, border=C_BORDER, accent=None, radius=0.05):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.adjustments[0] = radius
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    sh.line.color.rgb = border; sh.line.width = Pt(1.0)
    if accent:
        st = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x + 0.02), Inches(y + 0.14), Inches(0.05), Inches(h - 0.28))
        st.fill.solid(); st.fill.fore_color.rgb = accent; st.line.fill.background()
    return sh


def add_stat_card(slide, x, y, w, h, big_val, label, val_color=C_TXT, accent=None, big_size=26):
    add_card(slide, x, y, w, h, accent=accent)
    tf = tb(slide, x + 0.20, y + 0.12, w - 0.36, h - 0.22, anchor=MSO_ANCHOR.MIDDLE)
    run(tf.paragraphs[0], big_val, size=big_size, color=val_color, bold=True, font=FONT_MONO)
    p2 = tf.add_paragraph(); p2.space_before = Pt(4)
    run(p2, label, size=10.6, color=C_MUTE)


def add_callout(slide, x, y, w, h, lead, body, accent=C_GOLD):
    add_card(slide, x, y, w, h, fill=RGBColor(0x13, 0x16, 0x24), border=C_BORDER, accent=accent, radius=0.04)
    tf = tb(slide, x + 0.20, y + 0.10, w - 0.32, h - 0.18, anchor=MSO_ANCHOR.MIDDLE)
    p = tf.paragraphs[0]
    run(p, lead + " ", size=10.8, color=accent, bold=True)
    run(p, body, size=10.8, color=C_TXT)


def add_bullet_card(slide, x, y, w, h, title, items, title_color=C_CYAN, accent=None, size=10.6):
    add_card(slide, x, y, w, h, accent=accent)
    tf = tb(slide, x + 0.22, y + 0.14, w - 0.40, h - 0.24)
    run(tf.paragraphs[0], title, size=13.0, color=title_color, bold=True)
    for lead, rest in items:
        p = tf.add_paragraph(); p.space_before = Pt(5)
        run(p, "◆  ", size=size - 1, color=title_color, bold=True)
        if lead:
            run(p, lead + " ", size=size, color=C_WHITE, bold=True)
        run(p, rest, size=size, color=C_MUTE if not lead else RGBColor(0xD2, 0xDA, 0xEE))


def add_table(slide, x, y, w, h, headers, rows, col_widths, highlight_rows=(), row_colors=None, font_sz=10.2):
    n_r, n_c = len(rows) + 1, len(headers)
    tbl = slide.shapes.add_table(n_r, n_c, Inches(x), Inches(y), Inches(w), Inches(h)).table
    for ci, cw in enumerate(col_widths):
        tbl.columns[ci].width = Inches(cw)

    def style_cell(cell, text, bg, color=C_TXT, bold=False, size=font_sz, font=FONT, align=PP_ALIGN.LEFT):
        cell.fill.solid(); cell.fill.fore_color.rgb = bg
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.10); cell.margin_right = Inches(0.08)
        cell.margin_top = Inches(0.04); cell.margin_bottom = Inches(0.04)
        tcPr = cell._tc.get_or_add_tcPr()
        for bname in ("lnL", "lnR", "lnT", "lnB"):
            old = tcPr.find(f"{{http://schemas.openxmlformats.org/drawingml/2006/main}}{bname}")
            if old is not None:
                tcPr.remove(old)
        for b in [
            f'<a:lnL {nsdecls("a")}><a:noFill/></a:lnL>',
            f'<a:lnR {nsdecls("a")}><a:noFill/></a:lnR>',
            f'<a:lnT {nsdecls("a")}><a:noFill/></a:lnT>',
            f'<a:lnB {nsdecls("a")} w="9525"><a:solidFill><a:srgbClr val="1F2B47"/></a:solidFill></a:lnB>',
        ]:
            tcPr.append(parse_xml(b))
        p = cell.text_frame.paragraphs[0]
        p.alignment = align
        run(p, text, size=size, color=color, bold=bold, font=font)

    for ci, hd in enumerate(headers):
        style_cell(tbl.cell(0, ci), hd, C_TBL_HD, color=C_MUTE, bold=True, size=font_sz - 0.8)
    for ri, row in enumerate(rows):
        bg = C_TBL_HL if ri in highlight_rows else (C_TBL_R1 if ri % 2 == 0 else C_TBL_R2)
        for ci, val in enumerate(row):
            col = C_MUTE if ci == 0 else C_TXT
            if row_colors and (ri, ci) in row_colors:
                col = row_colors[(ri, ci)]
            style_cell(tbl.cell(ri + 1, ci), val, bg, color=col, bold=(ci == 0 or (ri in highlight_rows and ci == n_c - 1)), size=font_sz)
    return tbl


def add_divider(prs, num_str, chap, title, subtitle, bg_file):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(s, bg_file)
    add_transition(s, "fade", "med")
    tf_b = tb(s, 7.8, 0.7, 5.1, 5.8, anchor=MSO_ANCHOR.MIDDLE)
    p = tf_b.paragraphs[0]; p.alignment = PP_ALIGN.RIGHT
    run(p, num_str, size=240, color=RGBColor(0x16, 0x20, 0x3A), bold=True)
    tf_c = tb(s, 1.05, 1.85, 9.8, 0.4)
    run(tf_c.paragraphs[0], chap, size=12.5, color=C_GOLD, bold=True)
    tf_t = tb(s, 1.05, 2.35, 9.8, 2.0)
    run(tf_t.paragraphs[0], title, size=48, color=C_WHITE, bold=True)
    tf_s = tb(s, 1.05, 4.30, 8.8, 1.1)
    run(tf_s.paragraphs[0], subtitle, size=15.5, color=RGBColor(0xB9, 0xC3, 0xDC))
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.05), Inches(5.45), Inches(5.6), Inches(0.05))
    bar.fill.solid(); bar.fill.fore_color.rgb = C_GOLD; bar.line.fill.background()
    return s


def build_deck():
    notes = load_notes()
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    def new_slide(title_parts, kicker, sub=None, tag=None, src="", idx=1):
        s = prs.slides.add_slide(blank)
        add_bg(s, "bg_main.png")
        add_transition(s, "fade", "med")
        add_header(s, kicker, title_parts, sub, tag)
        if src:
            add_footer(s, src, idx)
        return s

    # ---- 01 · TITLE ----
    s = prs.slides.add_slide(blank)
    add_bg(s, "bg_title.png")
    add_transition(s, "fade", "slow")
    s.shapes.add_picture(str(ASSETS / "hero_chart.png"), Inches(6.25), Inches(0.95), width=Inches(6.8))
    pill = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.92), Inches(1.18), Inches(5.2), Inches(0.42))
    pill.fill.solid(); pill.fill.fore_color.rgb = RGBColor(0x0D, 0x20, 0x35)
    pill.line.color.rgb = C_CYAN; pill.line.width = Pt(1.0)
    pt = pill.text_frame.paragraphs[0]; pt.alignment = PP_ALIGN.CENTER
    run(pt, "●  跨资产策略研究 · 机构深度路演 · 2026年12月5日", size=11, color=C_CYAN, bold=True)
    tf_t = tb(s, 0.90, 1.78, 7.8, 1.8)
    p = tf_t.paragraphs[0]
    run(p, "周期 ", size=68, color=C_CYAN, bold=True)
    run(p, "与 ", size=62, color=RGBColor(0x4F, 0x5B, 0x7A), bold=False)
    run(p, "共振", size=68, color=C_GOLD, bold=True)
    tf_l = tb(s, 0.92, 3.35, 7.6, 1.3)
    run(tf_l.paragraphs[0], "美国房地产价格与股市价格的涨跌关系、六大底层传导逻辑，以及 2027–2029 跨资产轮动与收敛剧本。", size=17.5, color=RGBColor(0xC7, 0xD0, 0xE6))
    for i, m_txt in enumerate(["◆ 股房比值达 22.04× 极值", "◆ 实证 1973–2026", "◆ 30页双语言体系", "◆ 2027–2029 轮动序列"]):
        mp = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.92 + i * 2.85), Inches(5.05), Inches(2.70), Inches(0.38))
        mp.fill.solid(); mp.fill.fore_color.rgb = C_CARD2; mp.line.color.rgb = C_BORDER
        pm = mp.text_frame.paragraphs[0]; pm.alignment = PP_ALIGN.CENTER
        run(pm, m_txt, size=10.5, color=C_MUTE, bold=True)
    tk_bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(6.92), Inches(13.333), Inches(0.58))
    tk_bar.fill.solid(); tk_bar.fill.fore_color.rgb = RGBColor(0x04, 0x06, 0x0C); tk_bar.line.color.rgb = C_BORDER
    tf_tk = tb(s, 0.5, 7.02, 12.3, 0.36, anchor=MSO_ANCHOR.MIDDLE)
    run(tf_tk.paragraphs[0], "标普500 7,401  |  Case-Shiller 335.75 (+2.1% 名义 / -1.6% 实际)  |  S&P/房价 22.04×  |  二手房 3.75M  |  30Y房贷 7.21%  |  10Y美债 5.06%  |  <5%锁息 65.6%", size=10.5, color=C_GOLD, bold=True, font=FONT_MONO)

    # ---- 02 · AGENDA ----
    s = new_slide([("投研全景脉络：", C_TXT), ("历史实证 → 底层机制 → 周期诊断 → 轮动剧本", C_GOLD)], "研究议程与分析框架", tag="50 分钟 · 30 页", src="跨资产 GIR 研究框架", idx=2)
    ag_rows = [
        ("00", "核心判断、实时股房看板与定价方程", "五大结构性投研结论、2026年12月实时跨资产温度与用户成本/估值剪刀差方程", "07 分钟 · 01–05"),
        ("I",  "五十年长周期实证：共振、领先与杠杆真相", "22.04×百年剪刀差 · 2–4季领先滞后 · 四大范式相关性 · 1973–2026六大周期 · 三层传导", "15 分钟 · 06–12"),
        ("II", "六大底层传导逻辑：为何本轮规律“失效”？", "贴现率久期非对称 · 30年固定金手铐 · $74T股票vs$49.8T房产 · 信贷垫与缩久期 · 区域分化", "14 分钟 · 13–19"),
        ("III","周期诊断：16个月隐性出清与“解冻临界点”", "实际房价-1.6%阴跌真相 · 三资产温差仪 · 按揭解冻模型 · 2000 vs 2008 vs 2026对比", "07 分钟 · 20–24"),
        ("IV", "2027–2029 轮动推演、压力测试与配置顺序", "四大轮动情景树 · 非对称扇形收敛图 · 七大资产热力图 · 可证伪路标 · 三步配置序列", "07 分钟 · 25–30"),
    ]
    for i, (num, t, d, m) in enumerate(ag_rows):
        y = 1.32 + i * 1.08
        add_card(s, 0.62, y, 12.09, 0.94, accent=C_CYAN if i % 2 == 0 else C_GOLD)
        tf_n = tb(s, 0.85, y + 0.12, 0.9, 0.7, anchor=MSO_ANCHOR.MIDDLE)
        run(tf_n.paragraphs[0], num, size=30, color=C_DIM, bold=True, font=FONT_MONO)
        tf_m = tb(s, 1.75, y + 0.08, 8.2, 0.78, anchor=MSO_ANCHOR.MIDDLE)
        run(tf_m.paragraphs[0], t, size=16, color=C_WHITE, bold=True)
        p2 = tf_m.add_paragraph(); p2.space_before = Pt(3)
        run(p2, d, size=11, color=C_MUTE)
        tf_t = tb(s, 10.1, y + 0.18, 2.35, 0.56, anchor=MSO_ANCHOR.MIDDLE)
        pt = tf_t.paragraphs[0]; pt.alignment = PP_ALIGN.RIGHT
        run(pt, m, size=12, color=C_GOLD, bold=True, font=FONT_MONO)

    # ---- 03 · EXEC SUMMARY ----
    s = new_slide([("统领全篇的", C_TXT), ("五大跨资产结构性判断", C_GOLD)], "核心摘要", tag="五大结构性结论", src="S&P DJI、FRED、NAR、FHFA、美联储 Z.1", idx=3)
    calls = [
        ("01", "股市领先 2–4 季", "常态下股市是流动性与财富效应的先行指标，领先房价6–12个月；唯有次贷式杠杆破产才会反向引爆股市。", "2–4 Qtrs", "常规周期股市领先时滞", C_CYAN),
        ("02", "比值飙至 22.04×", "标普500 (7,401) 相对 Case-Shiller (335.75) 达 22.04倍，远超2000峰值 (15.0×) 与2006峰值 (7.0×)。", "22.04×", "S&P / Case-Shiller 新高", C_GOLD),
        ("03", "实际已阴跌 16 个月", "9月名义房价仅 +2.1%，扣除 3.7% CPI 后实际房价同比 −1.6%，已连续16个月负增长，靠时间消化泡沫。", "−1.6%", "实际房价连跌16个月", C_RED),
        ("04", "65.6%锁仓 + 71.9%净值", "三分之二存量房贷低于5% (49.1%低于4%)，叠加 $35.8T 房屋净值 (LTV仅28.1%)，封堵了2008式抛售。", "65.6% <5%", "低息锁仓 · LTV 28.1%", C_ORANGE),
        ("05", "三步流动性轮动", "2027–2029 高概率温和收敛 (45%)。配置应遵循：1.公募REITs → 2.住宅建筑商 → 3.实体优质地产。", "3-Stage", "VNQ已先行 · 盯6.25%利率", C_GREEN),
    ]
    for i, (num, hd, body, kpi, ksub, col) in enumerate(calls):
        x = 0.62 + i * 2.45
        add_card(s, x, 1.35, 2.28, 5.45, accent=col)
        tf = tb(s, x + 0.16, 1.48, 1.96, 3.85)
        run(tf.paragraphs[0], num, size=34, color=C_DIM, bold=True, font=FONT_MONO)
        p2 = tf.add_paragraph(); p2.space_before = Pt(8)
        run(p2, hd, size=14.5, color=C_WHITE, bold=True)
        p3 = tf.add_paragraph(); p3.space_before = Pt(8)
        run(p3, body, size=11, color=RGBColor(0xC5, 0xCD, 0xE2))
        tfk = tb(s, x + 0.16, 5.55, 1.96, 1.15, anchor=MSO_ANCHOR.BOTTOM)
        run(tfk.paragraphs[0], kpi, size=20, color=col, bold=True, font=FONT_MONO)
        pk2 = tfk.add_paragraph(); pk2.space_before = Pt(3)
        run(pk2, ksub, size=9.8, color=C_MUTE)

    # ---- 04 · DASHBOARD ----
    s = new_slide([("当下跨资产温差：", C_TXT), ("7,401 点炽热美股 vs 3.75M 冰点二手房成交", C_GOLD)], "实时股房跨资产盘面", tag="截至 2026年12月5日", src="FRED、NAR (10月)、美联储 Z.1 (Q2-26)、FHFA、Morningstar", idx=4)
    kpis = [
        ("标普 500 指数", "7,401", "12月2日收盘；AI开支 $230B/季支撑", "极值", C_RED, C_GREEN, "spx"),
        ("Case-Shiller 指数", "335.8", "9月名义+2.1%；实际−1.6%(连跌16月)", "滞胀平", C_GOLD, C_TXT, "hpi"),
        ("S&P / 房价比值", "22.04×", "远超2000峰值(15.0×)与2006(7.0×)", "历史新高", C_RED, C_GOLD, "ratio"),
        ("二手房年化销量", "3.75M", "10月环比−5.5%(2010来最冷)；5.1月库存", "16年新低", C_CYAN, C_CYAN, "sales"),
        ("30年期房贷利率", "7.21%", "10月均7.33%；较存量4.0%高 +321bp", "紧绷", C_RED, C_RED, "mtg"),
        ("10年期美债收益率", "5.06%", "12月1日破5%；MBS利差 ~215–227bp", "贴现锚", C_RED, C_TXT, "ten"),
        ("NAR 购房负担指数", "105.2", "中位价$416.7k(4.7×收入)；租买缺口$14k+", "冰点", C_GOLD, C_TXT, "aff"),
        ("家庭房屋净值", "$35.8T", "房产$49.8T − 房贷$14.0T (LTV 28.1%)", "厚垫", C_GREEN, C_GREEN, "heq"),
        ("家庭持有股票市值", "$74.0T", "股票 / 自住房产比值达 1.49× 新高", "股强房弱", C_RED, C_CYAN, "eqw"),
        ("REITs vs 建筑商", "分化", "VNQ双位数修复 vs XHB受利率拖累震荡", "先行修复", C_GREEN, C_GOLD, "reit"),
    ]
    for i, (lab, val, ctx, btxt, bcol, vcol, spk) in enumerate(kpis):
        col_i, row_i = i % 5, i // 5
        x, y = 0.62 + col_i * 2.45, 1.32 + row_i * 2.82
        add_card(s, x, y, 2.28, 2.66)
        bd = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x + 1.48), Inches(y + 0.14), Inches(0.68), Inches(0.24))
        bd.fill.solid(); bd.fill.fore_color.rgb = RGBColor(0x16, 0x1E, 0x36); bd.line.color.rgb = bcol; bd.line.width = Pt(0.8)
        pb = bd.text_frame.paragraphs[0]; pb.alignment = PP_ALIGN.CENTER
        run(pb, btxt, size=8.0, color=bcol, bold=True)
        tf = tb(s, x + 0.16, y + 0.14, 1.32, 0.40)
        run(tf.paragraphs[0], lab, size=9.6, color=C_MUTE, bold=True)
        tfv = tb(s, x + 0.16, y + 0.56, 1.96, 0.65)
        run(tfv.paragraphs[0], val, size=27, color=vcol, bold=True, font=FONT_MONO)
        tfc = tb(s, x + 0.16, y + 1.24, 1.96, 0.72)
        run(tfc.paragraphs[0], ctx, size=9.5, color=RGBColor(0xAD, 0xB6, 0xCF))
        s.shapes.add_picture(str(ASSETS / f"spark_{spk}.png"), Inches(x + 0.14), Inches(y + 1.98), width=Inches(2.0))

    # ---- 05 · METHODOLOGY ----
    s = new_slide([("严谨的跨资产研究框架：", C_TXT), ("五大步骤与三大核心定价方程", C_GOLD)], "跨资产投研方法论", tag="理论锚点与定量恒等式", src="Poterba 用户成本框架、美联储 Z.1 & FHFA 数据模型", idx=5)
    steps = [
        ("STEP 01", "长周期实证对齐", "消除通胀幻觉与杠杆差异，用名义/实际指数+含杠杆总回报刻画50年股房关系。"),
        ("STEP 02", "宏观范式识别", "区分流动性共振、贴现率压制、杠杆危机与成本通胀四大体制下的相关性符号。"),
        ("STEP 03", "微观传导拆解", "穿透按揭金手铐、现金流久期、Z.1财富效应与沃什 SOMA 缩久期挤压。"),
        ("STEP 04", "情景树与临界模拟", "量化10Y美债与MBS利差跌破多少才能解冻65.6%锁仓，驱动估值收敛。"),
        ("STEP 05", "链条时序映射", "按流动性梯度落地交易：公募REITs → 建筑商股票 → 实体住宅/CRE。"),
    ]
    for i, (sn, st, sd) in enumerate(steps):
        x = 0.62 + i * 2.46
        add_card(s, x, 1.35, 2.24, 2.20, accent=C_CYAN)
        tf = tb(s, x + 0.16, 1.48, 1.92, 1.95)
        run(tf.paragraphs[0], sn, size=10.5, color=C_CYAN, bold=True, font=FONT_MONO)
        p2 = tf.add_paragraph(); p2.space_before = Pt(5)
        run(p2, st, size=14, color=C_WHITE, bold=True)
        p3 = tf.add_paragraph(); p3.space_before = Pt(5)
        run(p3, sd, size=10.5, color=C_MUTE)
    eqs = [
        ("Poterba 住房用户成本方程", "uc = (i_m + τ_p)(1−τ_y) + δ + m − E[π_h]"),
        ("股房相对收益率利差", "Spread = Earnings_Yield − (Cap_Rate + g_rent − δ)"),
        ("按揭金手铐锁定楔子", "Wedge = r_market (7.21%) − r_stock (~4.0%) = +321bp"),
    ]
    for i, (ek, ev) in enumerate(eqs):
        x = 0.62 + i * 4.08
        add_card(s, x, 3.75, 3.92, 1.05, fill=RGBColor(0x0B, 0x17, 0x2B), border=C_CYAN)
        tf = tb(s, x + 0.18, 3.85, 3.56, 0.85, anchor=MSO_ANCHOR.MIDDLE)
        run(tf.paragraphs[0], ek, size=10, color=C_CYAN, bold=True)
        p2 = tf.add_paragraph(); p2.space_before = Pt(4)
        run(p2, ev, size=11.2, color=C_WHITE, bold=True, font=FONT_MONO)
    lenses = [
        ("◆ 资金与利率渠道", "贴现率久期、按揭传导与SOMA久期收缩", C_CYAN),
        ("◆ 资产负债表渠道", "双向财富效应(MPC)与28.1% LTV安全垫", C_GOLD),
        ("◆ 实体供给与通胀", "锁定缩减二手供给 + 重置成本硬底", C_ORANGE),
        ("◆ 资本市场映射", "REITs/建筑商领先实体6–18个月发现价格", C_VIOLET),
    ]
    for i, (lt, ld, lc) in enumerate(lenses):
        x = 0.62 + i * 3.06
        add_card(s, x, 5.05, 2.90, 1.65, accent=lc)
        tf = tb(s, x + 0.18, 5.18, 2.54, 1.4, anchor=MSO_ANCHOR.MIDDLE)
        run(tf.paragraphs[0], lt, size=13, color=lc, bold=True)
        p2 = tf.add_paragraph(); p2.space_before = Pt(6)
        run(p2, ld, size=11, color=C_MUTE)

    # ---- 06 · DIVIDER I ----
    add_divider(prs, "I", "第一章 · 1973–2026 五十年历史实证", "共振，还是\n跷跷板？", "从滞胀70年代、科网泡沫的“股跌房涨”、2008年信贷反转引爆，到2022–2026年“高利率下的百年剪刀差”。", "bg_div_1.png")

    # ---- 07 · RATIO 22.04x ----
    s = new_slide([("百年剪刀差：", C_TXT), ("标普500 / 房价指数比值飙至 22.04× 历史极值", C_GOLD)], "五十年相对估值长周期", "单位标普500点数可兑换的 Case-Shiller 全美房价指数倍数（1975–2026）", "S&P 500 / Case-Shiller", "S&P Dow Jones Indices、FRED (`CSUSHPINSA`, `SP500`)，1975–2026年12月", idx=7)
    s.shapes.add_picture(str(ASSETS / "ratio_hist.png"), Inches(0.62), Inches(1.48), width=Inches(7.55))
    add_stat_card(s, 8.38, 1.48, 4.33, 1.38, "22.04×", "2026年12月比值 (7,401 / 335.75)，较长期中枢 (~10.5×) 溢价逾一倍", C_GOLD, C_GOLD)
    add_bullet_card(s, 8.38, 3.02, 4.33, 2.38, "历史极值后的均值回归规律", [
        ("2000 科网峰值 (15.0×)：", "随后3年标普腰斩、房价大涨，比值急落至 6.8×。"),
        ("2006 地产泡沫底 (7.0×)：", "房市过热而股市估值温和，随后5年地产出清。"),
        ("2021 零利率峰值 (17.1×)：", "2022回落至13.1×，AI浪潮将其推破 22×。"),
    ], C_CYAN, C_CYAN, size=10.2)
    add_callout(s, 8.38, 5.56, 4.33, 1.24, "核心推论：", "极端比值决定了未来 3–5 年边际赔率明显向实体及上市地产资产倾斜。")

    # ---- 08 · LEAD-LAG ----
    s = new_slide([("谁领先谁？", C_TXT), ("常规周期股市领先 2–4 季，信贷危机房市反向引爆", C_GOLD)], "计量实证：领先-滞后结构", "标普500 同比变化与滞后 k 季度 Case-Shiller 同比变化的相关系数分布", "VAR 交叉相关", "美联储 FEDS 研究、达拉斯联储综述；1988–2025滚动样本", idx=8)
    s.shapes.add_picture(str(ASSETS / "lead_lag.png"), Inches(0.62), Inches(1.48), width=Inches(7.55))
    add_stat_card(s, 8.38, 1.48, 4.33, 1.42, "+2 至 +4 季", "常规周期中股市对实体房价的峰值领先窗口（相关性 ~0.45–0.58）", C_CYAN, C_CYAN)
    add_bullet_card(s, 8.38, 3.08, 4.33, 3.72, "为何股市总比房子快半拍？", [
        ("交易摩擦差异：", "股票毫秒级连续报价；房产需看房、批贷、过户，平均周期 45–90 天。"),
        ("指数统计平滑：", "Case-Shiller 采用3个月移动平均与重复交易法，天然再滞后 2–3 个月。"),
        ("例外情景 (2006–08)：", "当房价下跌触发银行抵押品减值与缩表时，房市领先股市下跌 (k < 0)。"),
    ], C_GOLD, C_GOLD, size=10.8)

    # ---- 09 · REGIME CORRELATION ----
    s = new_slide([("相关性并非常数：", C_TXT), ("决定股房“同涨”或“跷跷板”的四大宏观范式", C_GOLD)], "非平稳相关性矩阵", "基于美联储“信贷条件 × 冲击来源”二维矩阵：单一平均相关系数 (~0.25) 极具误导性", "四大体制图谱", "美联储非平稳相关性与金融周期文献", idx=9)
    regimes = [
        ("范式 A · 流动性/QE 同向扩张", "ρ ≈ +0.72", "2012–2019、2020–2021 (零利率 + QE)", "贴现率全面下行，股市估值扩张与低按揭利率同步推升需求，财富效应正反馈。", C_GREEN),
        ("范式 B · 估值轮动跷跷板", "ρ ≈ −0.55", "2000–2002 (科网泡沫破裂 + 降息托底)", "权益估值刺破但居民杠杆健康，降息引流资金进入房贷：标普−45% vs 房价+30%。", C_CYAN),
        ("范式 C · 信贷坍塌双杀", "ρ ≈ +0.84", "2007–2009 (次贷危机与银行去杠杆)", "抵押品暴跌摧毁银行信用创造，流动性枯竭通杀所有风险资产：房价−27%、标普−57%。", C_RED),
        ("范式 D · 高利率与AI楔子 (当下)", "量缩价僵", "2022–2026 (快加息 + 锁息 + AI算力)", "7%按揭冻结二手交易但存量锁仓保价；低债科技巨头靠AI大涨，名义房价横盘实际阴跌。", C_GOLD),
    ]
    for i, (t, rho, yrs, desc, col) in enumerate(regimes):
        c, r = i % 2, i // 2
        x, y = 0.62 + c * 6.14, 1.50 + r * 2.72
        add_card(s, x, y, 5.95, 2.52, accent=col)
        tf = tb(s, x + 0.22, y + 0.16, 4.1, 0.45)
        run(tf.paragraphs[0], t, size=15.5, color=col, bold=True)
        tfr = tb(s, x + 4.25, y + 0.16, 1.48, 0.45)
        pr = tfr.paragraphs[0]; pr.alignment = PP_ALIGN.RIGHT
        run(pr, rho, size=16, color=col, bold=True, font=FONT_MONO)
        tfb = tb(s, x + 0.22, y + 0.68, 5.45, 1.68)
        run(tfb.paragraphs[0], "典型年份：" + yrs, size=11.5, color=C_WHITE, bold=True)
        p2 = tfb.add_paragraph(); p2.space_before = Pt(8)
        run(p2, desc, size=11.5, color=RGBColor(0xC5, 0xCD, 0xE2))

    # ---- 10 · SIX HISTORICAL CYCLES ----
    s = new_slide([("六大历史周期全景对照：", C_TXT), ("通胀、利率与杠杆如何重塑股房胜负", C_GOLD)], "历史周期解剖学", tag="1973–2026 六大跨资产回合", src="BEA、BLS、S&P DJI、Case-Shiller、Freddie Mac PMMS", idx=10)
    add_table(
        s, 0.62, 1.38, 12.09, 5.40,
        ["历史时期", "核心宏观催化", "标普 500 表现", "全美房价 (名义 / 实际)", "利率环境", "跨资产核心赢家"],
        [
            ["1973–1982\n大滞胀年代", "两次石油危机 + 通胀预期失控", "名义平滞 / 实际 −50%+", "名义大涨 / 实际稳健微升", "30Y房贷冲至 18.4%", "实物房产 & 大宗商品"],
            ["1990–1991\n储贷危机", "海湾战争 + S&L 坏账出清", "快速回撤 −20% 后V反", "名义平盘 / 东北加州下跌", "联储降息至 3.0%", "美股快速夺回领先"],
            ["2000–2003\n科网破裂", "TMT估值刺破 + 连续降息", "最大回撤 −49%", "名义 +35% / 实际 +24%", "房贷从 8.5% 降至 5.2%", "住宅房产完胜 (跷跷板)"],
            ["2006–2011\n次贷危机", "高LTV次贷违约 + 银行枯竭", "2007–09 腰斩 −57%", "名义 −27% / 实际 −34%", "0%利率 + QE1/2", "系统双杀 (美债避险)"],
            ["2012–2021\nQE长牛", "居民去杠杆 + ZIRP + $5T刺激", "十年翻近4倍 (1,258→4,766)", "2012–21翻倍 (134→279)", "房贷跌至 2.65% 新低", "股房全面共振大牛市"],
            ["2022–2026\n双冲击+AI", "+525bp加息 + 油价 + AI基建", "22跌−19%后飙至 7,401", "名义+20% / 25–26实际−1.6%", "房贷飙至 7.21% (锁息)", "AI美股 & 算力REITs"],
        ],
        [1.55, 2.40, 2.05, 2.25, 1.85, 1.99],
        highlight_rows=(2, 5),
        row_colors={(0, 5): C_GOLD, (2, 5): C_GREEN, (3, 5): C_RED, (5, 5): C_GOLD},
        font_sz=9.8
    )

    # ---- 11 · RETURN & LEVERAGE ----
    s = new_slide([("长期收益真相：", C_TXT), ("无杠杆房产跑输美股，30年固定杠杆改变游戏规则", C_GOLD)], "风险收益归因", "1990–2026 年化复合回报率与年化波动率对比", "收益 vs 杠杆", "S&P DJI、NAREIT、FHFA、JST 数据库框架", idx=11)
    s.shapes.add_picture(str(ASSETS / "ret_lev.png"), Inches(0.62), Inches(1.48), width=Inches(7.55))
    add_stat_card(s, 8.38, 1.48, 4.33, 1.42, "10.6% vs 4.7%", "标普500年化全收益 (~10.6%) 显著跑赢全美无杠杆房价涨幅 (~4.7%)", C_GREEN, C_GREEN)
    add_bullet_card(s, 8.38, 3.08, 4.33, 3.72, "美国居民买房的真正“作弊码”", [
        ("无追保固定杠杆：", "20%首付 (5倍初始杠杆) + 30年固定不追保 (No Margin Call) 期权。"),
        ("净租金+免税红利：", "隐含约 3.2% 净等价租金，且自住房增值享 $250k/$500k 资本利得免税。"),
        ("2026年悖论：", "当房贷 (7.21%) 高于全美住宅毛租售比 (~4.5–5.0%) 时，新买家正杠杆暂时反转为负利差。"),
    ], C_GOLD, C_GOLD, size=10.6)

    # ---- 12 · 3-LAYER CASCADE ----
    s = new_slide([("地产链三层传导时序：", C_TXT), ("公募 REITs → 住宅建筑商 → 实体房价", C_GOLD)], "地产内部价格发现链", "从交易所二级市场到水泥砖瓦，存在清晰的 6–18 个月流动性传导梯队", "传导梯队", "FTSE NAREIT、S&P Homebuilders、Case-Shiller、NCREIF", idx=12)
    s.shapes.add_picture(str(ASSETS / "cascade.png"), Inches(0.62), Inches(1.48), width=Inches(7.55))
    add_bullet_card(s, 8.38, 1.48, 4.33, 3.92, "三棒流动性梯队与2026错位", [
        ("第一棒：公募 REITs (领先 9–18 月)：", "22–23年提前重挫出清；2026年凭低 P/FFO 估值与算力数据中心租约率先修复。"),
        ("第二棒：住宅建筑商 XHB (领先 6–12 月)：", "前三年靠买断利率替代二手房，2026下半年受 7.21% 利率与许可下滑转为震荡。"),
        ("第三棒：实体住宅 & CRE (滞后 12–18 月)：", "反应最慢，往往在 REITs 见底一年半后才迎来成交与实际价格实质性反转。"),
    ], C_CYAN, C_CYAN, size=10.3)
    add_callout(s, 8.38, 5.56, 4.33, 1.24, "配置铁律：", "跨资产轮动必须按流动性由高到低逐级切入：先 REITs，再建筑商，最后实体。")

    # ---- 13 · DIVIDER II ----
    add_divider(prs, "II", "第二章 · 微观结构与宏观齿轮", "六大底层逻辑：\n为何本轮规律“失效”？", "贴现率久期非对称 · 30年固定按揭金手铐 · 双向财富效应 · 净值护城河与沃什缩久期 · 重置成本底 · 区域业态裂变。", "bg_div_2.png")

    # ---- 14 · MECHANISM 1: DURATION ASYMMETRY ----
    s = new_slide([("贴现率非对称：", C_TXT), ("为何 5.06% 美债冻死房市，却未杀伤美股巨头？", C_GOLD)], "传导机制 01 · 利率敏感度", "5%无风险锚对边际购房者造成 +85% 月供冲击，而标普科技龙头净现金充沛且AI盈利爆发", "分子 vs 分母", "FactSet、SEC 10-Q、Freddie Mac PMMS", idx=14)
    s.shapes.add_picture(str(ASSETS / "dur_asym.png"), Inches(0.62), Inches(1.48), width=Inches(7.55))
    add_stat_card(s, 8.38, 1.48, 4.33, 1.42, "+85% 月供冲击", "买 $416.7k 中位住宅 (20%首付)，利率从 3.0% 升至 7.21%，月供从 $1,406 暴增至 $2,267", C_RED, C_RED)
    add_bullet_card(s, 8.38, 3.08, 4.33, 3.72, "标普500 为何对 5% 美债“免疫”？", [
        ("企业锁低息长债：", "标普非金融企业平均债务久期超7年，净利息占EBIT比处历史低位。"),
        ("AI 分子端爆发：", "Big-5 每季 $230B 资本开支由经营现金流内生驱动，EPS 增长压过贴现率上行。"),
        ("真正脆弱的尾巴：", "小盘高杠杆股 (Russell 2000) 与写字楼 CRE 已承受 5% 利率重创。"),
    ], C_CYAN, C_CYAN, size=10.5)

    # ---- 15 · MECHANISM 2: MORTGAGE LOCK-IN ----
    s = new_slide([("30年固定房贷“金手铐”：", C_TXT), ("65.6% 锁定 5% 以下，造就“量缩价僵”", C_GOLD)], "传导机制 02 · 供给锁定壁垒", "全美存量未偿还房贷按利率区间分布 vs 7.21% 市场新发放利率", "FHFA 分布", "FHFA National Mortgage Database、Realtor.com、NAR", idx=15)
    s.shapes.add_picture(str(ASSETS / "lock_in.png"), Inches(0.62), Inches(1.48), width=Inches(7.55))
    add_stat_card(s, 8.38, 1.48, 4.33, 1.38, "49.1% < 4%", "19.2% 存量低于 3%，29.9% 处于 3–4%，65.6% 低于 5%——史上最厚供给护城河", C_GOLD, C_GOLD)
    add_stat_card(s, 8.38, 3.02, 4.33, 1.38, "3.75M SAAR", "二手房成交量跌回 2010 年谷底，但总挂牌库存仅 1.59M（远低于 ~2.0M 常态）", C_CYAN, C_CYAN)
    add_callout(s, 8.38, 4.58, 4.33, 2.22, "供需双杀的均衡解：", "7.21% 利率打掉需求的同时，+321bp 锁息楔子同步扣住了二手房源供给，造就了“成交冰冻、名义价格僵持”的罕见均衡。")

    # ---- 16 · MECHANISM 3: WEALTH EFFECT & Z.1 ----
    s = new_slide([("双向财富效应：", C_TXT), ("$74.0T 股票市值 vs $49.8T 自住房产（比值 1.49× 新高）", C_GOLD)], "传导机制 03 · 美联储 Z.1 资产负债表", "居民直接/间接持有的公司股票与自住房产市值演变 (2000–2026 Q2)", "Z.1 Q2-2026", "美联储 Z.1 Financial Accounts (2026-09-11)、NBER 财富效应实证", idx=16)
    s.shapes.add_picture(str(ASSETS / "z1_wealth.png"), Inches(0.62), Inches(1.48), width=Inches(7.55))
    add_stat_card(s, 8.38, 1.48, 4.33, 1.40, "1.49× 新高", "26Q2 居民持股 ($74.0T) 与自住房产 ($49.8T) 比值，远超 2000 科网时期的 ~1.1×", C_CYAN, C_CYAN)
    add_bullet_card(s, 8.38, 3.05, 4.33, 3.75, "为什么房子比股票更能带动实体消费？", [
        ("边际消费倾向 (MPC) 差异：", "房价每涨 $1 带动消费 5–9 美分；股票每涨 $1 仅带动 2–3 美分。"),
        ("覆盖面与 HELOC 变现：", "住房普及率 ~65% 且可通过 HELOC (Q3单季+$23B) 直接提取消费；股票高度集中于头部群体。"),
        ("逆向风险警告：", "若AI美股出现 20% 级别回撤，科技重镇高端住宅买盘将首当其冲失速。"),
    ], C_GOLD, C_GOLD, size=10.4)

    # ---- 17 · MECHANISM 4: CREDIT CUSHION & WARSH MBS ----
    s = new_slide([("信贷周期双面镜：", C_TXT), ("71.9% 净值厚垫防崩盘，沃什 SOMA 缩久期撑高按揭利差", C_GOLD)], "传导机制 04 · 信贷防线与央行操作", "28.1% 超低 LTV 排除了断供踩踏，但 215bp 按揭利差拖慢了利率传导", "LTV vs MBS利差", "美联储 Z.1 & H.4.1、Freddie Mac PMMS、US Treasury", idx=17)
    s.shapes.add_picture(str(ASSETS / "credit_mbs.png"), Inches(0.62), Inches(1.48), width=Inches(7.55))
    add_stat_card(s, 8.38, 1.48, 4.33, 1.40, "28.1% LTV", "全美自住房产 $49.8T 对应房贷仅 $14.0T，房屋净值安全垫达 71.9% (2009年仅 ~46%)", C_GREEN, C_GREEN)
    add_bullet_card(s, 8.38, 3.05, 4.33, 3.75, "沃什 (Warsh) 联储对房市的隐性紧缩", [
        ("30Y房贷–10Y美债利差 ~215bp：", "高于疫情前 ~170bp 常态约 45bp，源于银行与联储减持 MBS。"),
        ("SOMA 缩久期工作组：", "沃什主张联储资产端减少长债与机构 MBS 持仓、转向短久期国库券。"),
        ("配置后果：", "即便短端见顶，MBS 利差收窄缓慢仍将使房贷利率在较长时期粘在 6.5%+。"),
    ], C_ORANGE, C_ORANGE, size=10.5)

    # ---- 18 · MECHANISM 5: INFLATION & REPLACEMENT COST ----
    s = new_slide([("通胀机制与重置成本底：", C_TXT), ("短期利率杀估值，长期造价托住房价底线", C_GOLD)], "传导机制 05 · 通胀冲击极性", "需求拉动 vs 供给推升下的股房表现，以及关税/建筑人工构建的物理硬地板", "重置成本底", "BLS CPI Shelter/OER、人口普查局建筑成本、Yale Budget Lab", idx=18)
    add_table(
        s, 0.62, 1.48, 6.85, 5.20,
        ["通胀体制", "标普 500", "实体房产 / REITs", "内在机理"],
        [
            ["温和通胀 (2–3%)", "领跑", "稳健上涨", "盈利扩表 + 利率温和"],
            ["供给冲击 (>3.5%)", "承压杀估值", "名义抗跌 / 实际微跌", "挤压毛利 vs 租金造价托底"],
            ["恶性滞胀 (1970s)", "实际腰斩", "实际保值", "硬资产抗法币购买力贬值"],
            ["通缩衰退 (<1%)", "盈利暴跌", "去杠杆承压", "名义现金流与抵押品双缩"],
        ],
        [1.65, 1.35, 1.75, 2.10],
        highlight_rows=(1,),
        row_colors={(0, 1): C_GREEN, (1, 2): C_GOLD, (2, 2): C_GREEN},
        font_sz=10.0
    )
    add_bullet_card(s, 7.68, 1.48, 5.03, 5.20, "物理重置成本 (Replacement Cost) 的硬地板", [
        ("关税与建材刚性：", "有效关税率维持在 11.2% → 13.9% (301条款)，叠加熟练建筑工人短缺，新屋建造成本居高不下。"),
        ("建筑商自动缩量：", "2026下半年独栋住宅许可降至多年低位——房价逼近造价时新屋自动减产，锁死下跌空间。"),
        ("CPI 房租滞后红利：", "OER 滞后市场租金约12个月正缓慢下行，2027年有助于核心通胀降温并间接松绑按揭。"),
    ], C_GOLD, C_GOLD, size=10.8)

    # ---- 19 · MECHANISM 6: REGIONAL & CRE BIFURCATION ----
    s = new_slide([("区域与业态大裂变：", C_TXT), ("东北部领涨 vs 阳光带回调，AI机房狂飙 vs 写字楼出清", C_GOLD)], "传导机制 06 · 结构性裂变", "“全美均值 (+2.1%)”掩盖了剧烈分化：配置必须精选都市圈与地产子业态", "2026分化版图", "S&P Case-Shiller 20城 (9月)、NAREIT、CBRE / Green Street", idx=19)
    s.shapes.add_picture(str(ASSETS / "metro_cre.png"), Inches(0.62), Inches(1.48), width=Inches(7.55))
    add_bullet_card(s, 8.38, 1.48, 4.33, 2.58, "住宅区域裂变：两类股市映射", [
        ("东北部/中西部 (+5%至+7%)：", "芝加哥(+6.9%)、纽约(+5.8%)靠低库存与低估值跑赢。"),
        ("科技重镇/阳光带 (−2%至+1%)：", "西雅图(−1.9%)、部分阳光带受新房库存与税险承压，敏感于科技股。"),
    ], C_CYAN, C_CYAN, size=10.2)
    add_bullet_card(s, 8.38, 4.24, 4.33, 2.56, "商业地产 (CRE) 冰火重构", [
        ("新基建赢家：", "AI 数据中心 (EQIX/DLR)、医疗与近岸工业满租溢价，对接AI开支。"),
        ("旧经济出清：", "传统 B/C 级写字楼估值距峰值已跌 −35% 至 −50%，仍在债权重组。"),
    ], C_GOLD, C_GOLD, size=10.2)

    # ---- 20 · DIVIDER III ----
    add_divider(prs, "III", "第三章 · 周期定位与定量实验室", "2026年12月：\n我们站在周期何处？", "揭开“16个月实际隐性出清”的真相，对比三资产温差，并用定量模型测算“按揭解冻临界点”。", "bg_div_3.png")

    # ---- 21 · STEALTH REAL CORRECTION ----
    s = new_slide([("隐藏的真相：", C_TXT), ("美国房价已通过“16个月实际阴跌 (−1.6%)”完成温和出清", C_GOLD)], "名义幻觉 vs 实际购买力出清", "Case-Shiller 名义同比 (+2.1%) vs 经 CPI 通胀平减后的实际房价同比 (−1.6%)", "实际房价周期", "FRED (`CSUSHPINSA`, `CPIAUCSL`)、Freddie Mac", idx=21)
    s.shapes.add_picture(str(ASSETS / "real_hpi.png"), Inches(0.62), Inches(1.48), width=Inches(7.55))
    add_stat_card(s, 8.38, 1.48, 4.33, 1.42, "连续 16 个月", "2025年6月至2026年9月，实际房价同比持续为负，累计隐性消化近 4–5% 泡沫", C_RED, C_RED)
    add_bullet_card(s, 8.38, 3.08, 4.33, 3.72, "“以时间换空间”的宏观意义", [
        ("名义不跌保稳定：", "名义价格维持 +2% 微涨，未触发止损线或银行抵押品危机。"),
        ("收入悄悄追赶：", "过去三年名义薪资累计增长 ~12–13%，正在缓慢修复房价收入比。"),
        ("仍需时间过渡：", "目前房价收入比 (~4.7×) 仍高于疫情前 (~3.8×)，仍需 1–2 年消化或降息配合。"),
    ], C_CYAN, C_CYAN, size=10.6)

    # ---- 22 · 3-ASSET THERMOMETER ----
    s = new_slide([("八维跨资产温差仪：", C_TXT), ("美股偏热 (82) · REITs 修复 (58) · 实体房市冰封 (24)", C_GOLD)], "三资产多因子体检", tag="0=冰冻/低估 → 100=炽热/高估", src="过去20年历史分位数构建的跨资产冷热雷达", idx=22)
    tri_rows = [
        ("相对估值分位", "P/E · P/FFO · 房价收入比", 90, 42, 84, "美股PE偏贵；REITs性价比高；房价收入比4.7×"),
        ("成交/流动性活跃度", "换手率与成交周期", 86, 68, 14, "美股火热；二手房3.75M创16年最冷换手"),
        ("贴现率受压敏感度", "利率与按揭挤压", 76, 52, 18, "AI盈利对冲5.06%美债；7.21%锁死新买盘"),
        ("盈利/现金流成长", "EPS · FFO · 市场租金", 88, 64, 38, "AI资本开支拉动EPS；机房REITs高增；租金趋平"),
        ("杠杆健康度", "净现金 vs LTV安全垫", 82, 60, 80, "巨头净现金充沛；家庭房屋LTV仅28.1%极稳健"),
        ("供给约束稀缺性", "回购 vs 锁息库存", 74, 56, 65, "美股回购持续；二手房库存1.59M受锁息制约"),
        ("资金净流入动量", "ETF流向与家庭配置", 91, 62, 16, "家庭持股市值$74T；实体买气处谷底"),
        ("未来3年均值回归赔率", "2027–2029 隐含胜率", 42, 78, 72, "比值22.04×后，赔率重心全面转向地产链"),
    ]
    tf_lg = tb(s, 4.1, 1.18, 5.2, 0.30)
    plg = tf_lg.paragraphs[0]
    run(plg, "● 标普500(82)     ", size=10.5, color=C_GREEN, bold=True)
    run(plg, "● 公募REITs(58)     ", size=10.5, color=C_GOLD, bold=True)
    run(plg, "● 实体住宅(24)", size=10.5, color=C_CYAN, bold=True)
    for i, (nm, sub, p_eq, p_rt, p_hs, rd) in enumerate(tri_rows):
        y = 1.52 + i * 0.67
        tfn = tb(s, 0.62, y, 2.75, 0.56, anchor=MSO_ANCHOR.MIDDLE)
        run(tfn.paragraphs[0], nm, size=12, color=C_WHITE, bold=True)
        pn2 = tfn.add_paragraph(); pn2.space_before = Pt(1)
        run(pn2, sub, size=9, color=C_MUTE)
        bar = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(3.55), Inches(y + 0.22), Inches(4.75), Inches(0.11))
        bar.fill.solid(); bar.fill.fore_color.rgb = RGBColor(0x1C, 0x29, 0x47); bar.line.fill.background()
        for pos, dcol in [(p_hs, C_CYAN), (p_rt, C_GOLD), (p_eq, C_GREEN)]:
            dot = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(3.55 + 4.75 * (pos / 100.0) - 0.10), Inches(y + 0.175), Inches(0.20), Inches(0.20))
            dot.fill.solid(); dot.fill.fore_color.rgb = dcol; dot.line.color.rgb = C_INK; dot.line.width = Pt(1.5)
        tfr = tb(s, 8.55, y, 4.15, 0.56, anchor=MSO_ANCHOR.MIDDLE)
        run(tfr.paragraphs[0], rd, size=10.5, color=RGBColor(0xBF, 0xC8, 0xDE))

    # ---- 23 · UNFREEZE THRESHOLD LAB ----
    s = new_slide([("跨资产临界模型：", C_TXT), ("10年美债与 MBS 利差降至何处才能“解冻”房市？", C_GOLD)], "定量灵敏度分析", "四情景下的 30Y 房贷利率、解锁存量比例与 12 个月股房预期相对回报", "临界线: 房贷<6.25%", "Poterba 购买力弹性与 FHFA 存量解锁分布测算", idx=23)
    s.shapes.add_picture(str(ASSETS / "unfreeze_sim.png"), Inches(0.62), Inches(1.50), width=Inches(6.95))
    add_table(
        s, 7.75, 1.50, 4.96, 3.65,
        ["宏观情景参数", "30Y房贷", "解锁释放", "预测销量", "12M赢家"],
        [
            ["2026-12 冻结现状\n(10Y 5.06% + 215bp)", "7.21%", "8%", "3.75M", "REITs / 现金"],
            ["高r*滞胀高压\n(10Y 5.35% + 225bp)", "7.60%", "5%", "3.50M", "黄金 / 能源"],
            ["2027 温和收敛\n(10Y 4.35% + 185bp)", "6.20%", "21%", "4.58M", "REITs & XHB"],
            ["2000式 AI降温交棒\n(10Y 3.75% + 175bp)", "5.50%", "34%", "5.12M", "XHB & 实体房"],
        ],
        [1.70, 0.78, 0.78, 0.80, 0.90],
        highlight_rows=(2, 3),
        row_colors={(2, 4): C_CYAN, (3, 4): C_GREEN},
        font_sz=9.5
    )
    add_callout(s, 7.75, 5.35, 4.96, 1.42, "核心量化阈值：", "当 10Y 美债回落至 4.35% 且 MBS 利差收敛至 185bp（即房贷跌破 6.25%），将释放超 20% 观望换房盘并把销量推回 4.5M+。（HTML 版含 4 滑块实时交互模拟器）")

    # ---- 24 · 3-ERA FORENSIC COMPARISON ----
    s = new_slide([("为什么不是 2008，也不全同于 2000？", C_TXT), ("2026 的独特结构坐标", C_GOLD)], "跨时代法医级对比", tag="2000 科网 vs 2008 次贷 vs 2026 AI主导", src="BEA、BLS、美联储 Z.1、FRED", idx=24)
    add_table(
        s, 0.62, 1.38, 12.09, 5.42,
        ["结构性解剖维度", "2000年 科网泡沫顶峰", "2008年 次贷危机前夕", "2026年12月 (当前位置)"],
        [
            ["S&P / Case-Shiller 比值", "15.0× (股市偏高)", "7.0× (房市泡沫极值)", "22.04× (现代金融史新高)"],
            ["股市龙头融资结构", "高市梦率无盈利 + 电信举债", "金融与周期股高杠杆", "Big-5 科技巨头充沛自由现金流"],
            ["居民房屋净值垫 (LTV)", "~58% 净值 (约42% LTV)", "次贷泛滥；09年跌至 ~46%", "71.9% 超厚安全垫 (28.1% LTV)"],
            ["存量按揭利率结构", "7.5–8.5% 浮动/高息重贷", "大量 2/28 ARM 跳息毒贷", "65.6% 锁定 <5% 30年固定利率"],
            ["新屋供给 / 库存水平", "供需温和平衡", "严重过剩 (库存超10个月)", "整体偏紧 (5.1个月，结构区域分化)"],
            ["美联储货币约束", "通胀温和 (2–3%)，降息空间大", "通胀回落，可火速降息至0%", "核心PCE >3% + 连超66个月，制约宽松"],
            ["财政政策空间", "财政盈余 (~2% GDP)", "危机后快速推出 TARP", "6.2% 和平期赤字 + 100% 公债/GDP"],
            ["随后跨资产演变宿命", "剧烈跷跷板 (股跌房大涨)", "系统性双杀 (股−57%/房−27%)", "温和收敛 / 条件轮动 (高概率非崩盘)"],
        ],
        [2.35, 3.15, 3.15, 3.44],
        highlight_rows=(7,),
        row_colors={(7, 1): C_CYAN, (7, 2): C_RED, (7, 3): C_GOLD},
        font_sz=9.8
    )

    # ---- 25 · DIVIDER IV ----
    add_divider(prs, "IV", "第四章 · 情景推演与跨资产配置", "2027–2029：\n接力棒如何交接？", "四大概率加权轮动路径、非对称收敛扇形图、七大资产压力测试矩阵，与三步走落地顺序。", "bg_div_4.png")

    # ---- 26 · 4-SCENARIO EXPLORER ----
    s = new_slide([("2027–2029 四大轮动情景：", C_TXT), ("22.04× 剪刀差将如何收敛？", C_GOLD)], "概率加权轮动情景树", tag="期望 E[2029比值] ≈ 20.22×", src="显式状态依存跨资产路径；E[X] = Σ pᵢ·Xᵢ", idx=26)
    scn_cards = [
        ("45%", "温和收敛 (基准)", "19.8× | 标普+16% · 房价+12%", C_CYAN),
        ("22%", "AI 高r* 续牛", "23.8× | 标普+38% · 房价+5%", C_GREEN),
        ("18%", "2000式 AI 交棒", "15.5× | 标普−12% · 房价+18%", C_VIOLET),
        ("15%", "能源滞胀重压", "19.2× | 黄金能源绝对跑赢", C_RED),
    ]
    for i, (p, nm, ds, col) in enumerate(scn_cards):
        x = 0.62 + i * 3.06
        add_card(s, x, 1.32, 2.90, 1.32, accent=col)
        tf = tb(s, x + 0.18, 1.40, 2.54, 1.15)
        run(tf.paragraphs[0], p + "  ", size=22, color=col, bold=True, font=FONT_MONO)
        run(tf.paragraphs[0], nm, size=13, color=C_WHITE, bold=True)
        p2 = tf.add_paragraph(); p2.space_before = Pt(5)
        run(p2, ds, size=10.2, color=C_MUTE)
    s.shapes.add_picture(str(ASSETS / "scenario_rot_paths.png"), Inches(0.62), Inches(2.80), width=Inches(6.55))
    add_bullet_card(s, 7.38, 2.80, 5.33, 2.68, "四大路径核心传导逻辑", [
        ("温和收敛 (45%)：", "27H2温和降息+利差收窄，28年房贷破6.25%解冻换房，比值缓降19.8×。"),
        ("AI 高r* (22%)：", "5%+长端压制传统住宅，AI与算力REITs继续吸金，比值走阔至23.8×。"),
        ("2000式交棒 (18%)：", "云巨头削减Capex逼出急降息至3%，房贷破5.6%引爆地产全面接棒。"),
        ("能源滞胀 (15%)：", "8%房贷冰封地产+杀股市估值，仅黄金、能源与TIPS获正收益。"),
    ], C_GOLD, C_GOLD, size=10.0)
    add_callout(s, 7.38, 5.62, 5.33, 1.18, "概率加权期望 E[2029E]：", "比值由 22.04× 收敛至 20.22×——下行均值回归概率合计 78%（情景1+3+4）。")

    # ---- 27 · BOE FAN CHARTS ----
    s = new_slide([("看清未来三年偏态：", C_TXT), ("股房比值尾向下收敛，实际房价将于 27H2 筑底转正", C_GOLD)], "跨资产风险偏态分布", "借鉴英格兰银行 (BoE) 的两片正态非对称 50% / 70% / 90% 置信区间扇形图", "非对称扇形图", "基于四大轮动情景矩特征校准 (历史源自 FRED / S&P DJI)", idx=27)
    add_card(s, 0.62, 1.48, 5.90, 5.30)
    tf1 = tb(s, 0.85, 1.60, 5.4, 0.35)
    run(tf1.paragraphs[0], "S&P 500 / Case-Shiller 比值路径 (×)", size=13.5, color=C_GOLD, bold=True)
    s.shapes.add_picture(str(ASSETS / "boe_ratio.png"), Inches(0.75), Inches(2.02), width=Inches(5.65))
    tf1b = tb(s, 0.85, 5.88, 5.4, 0.78)
    run(tf1b.paragraphs[0], "2029E 90% 置信区间横跨 14.8× 至 24.5×——受 AI 开支断档风险影响呈显著向下收敛偏态。", size=10.5, color=C_MUTE)

    add_card(s, 6.81, 1.48, 5.90, 5.30)
    tf2 = tb(s, 7.04, 1.60, 5.4, 0.35)
    run(tf2.paragraphs[0], "美国实际房价同比增速 (% Real YoY)", size=13.5, color=C_CYAN, bold=True)
    s.shapes.add_picture(str(ASSETS / "boe_real_hpi.png"), Inches(6.94), Inches(2.02), width=Inches(5.65))
    tf2b = tb(s, 7.04, 5.88, 5.4, 0.78)
    run(tf2b.paragraphs[0], "经历16个月实际负增长后，基准情景预计 2027 下半年实际同比转正，2028 年随按揭解冻加速。", size=10.5, color=C_MUTE)

    # ---- 28 · STRESS HEATMAP ----
    s = new_slide([("股房七大细分资产压力测试：", C_TXT), ("超配算力/核心 REITs 与机构 MBS，择时左侧建筑商", C_GOLD)], "全天候配置与压力测试", "未来 12–24 个月各细分资产在四大情景下的收益区间与战术评级", "1–5分确信度", "仅作机构研究框架演示，非具体投资建议", idx=28)
    add_table(
        s, 0.62, 1.42, 12.09, 5.36,
        ["股房细分资产", "温和收敛 (45%)", "AI续牛 (22%)", "AI断档交棒 (18%)", "能源滞胀 (15%)", "当前战术评级"],
        [
            ["标普 500 指数 (宽基)", "+4% 至 +8%", "+16% 至 +24%", "−18% 至 −25%", "−8% 至 −15%", "3/5 中性 · 减高PE"],
            ["AI 数据中心 / 基建 REITs", "+10% 至 +15%", "+18% 至 +26%", "−10% 至 −16%", "−2% 至 +4%", "5/5 超配 · 跨界桥梁"],
            ["核心公募 REITs (工业/医疗)", "+10% 至 +14%", "+5% 至 +9%", "+12% 至 +18%", "−3% 至 +3%", "4/5 超配 · 估值重估"],
            ["住宅建筑商股票 (XHB/ITB)", "+8% 至 +14%", "−2% 至 +5%", "+18% 至 +28%", "−12% 至 −18%", "3/5 右侧 (盯6.5%)"],
            ["实体住宅地产 (直投/独栋)", "+3% 至 +6%", "0% 至 +3%", "+8% 至 +13%", "名义+2%/实际−2%", "3/5 精选低库存区"],
            ["机构 MBS / 5Y–10Y 美债", "+6% 至 +9%", "+2% 至 +4%", "+14% 至 +20%", "−4% 至 −8%", "4/5 超配 · 高息+凸性"],
            ["传统 B/C 级写字楼 CRE", "−8% 至 −15%", "−10% 至 −18%", "−15% 至 −25%", "−15% 至 −28%", "1/5 坚决规避"],
        ],
        [2.65, 1.72, 1.72, 1.80, 1.80, 2.40],
        highlight_rows=(1, 2, 5),
        row_colors={
            (1, 1): C_GREEN, (1, 2): C_GREEN, (1, 5): C_GREEN,
            (2, 1): C_GREEN, (2, 3): C_GREEN, (2, 5): C_GREEN,
            (3, 3): C_GREEN, (5, 3): C_GREEN, (5, 5): C_GREEN,
            (6, 1): C_RED, (6, 2): C_RED, (6, 3): C_RED, (6, 4): C_RED, (6, 5): C_RED,
        },
        font_sz=9.8
    )

    # ---- 29 · SIGNPOSTS & CALENDAR ----
    s = new_slide([("五大可证伪轮动路标 & ", C_TXT), ("未来 12 个月关键催化日历", C_GOLD)], "交易触发与跟踪系统", tag="什么定量信号确认轮动开启？", src="FOMC、SEC 10-Q、Freddie Mac、NAR 催化跟踪日历", idx=29)
    trigs = [
        ("01", "30Y 房贷利率连续 4 周跌破 6.25%", "金手铐批量解锁；将住宅建筑商 (XHB) 与家居建材股调至最高超配。", C_GREEN),
        ("02", "二手房库存月数升破 6.0 个月 (目前 5.1 月)", "买方市场回归前兆；实体购房谈价权与成交放量窗口正式打开。", C_CYAN),
        ("03", "Big-5 中任两家下调 2027 AI Capex 指引", "“2000式交棒 (18%)”触发器；减持科技权重，切入美债与 REITs。", C_VIOLET),
        ("04", "沃什 SOMA 放缓 MBS 减持或利差 < 180bp", "按揭融资摩擦消除；房贷可望在不依赖剧烈降息下独立回落 40bp。", C_GOLD),
        ("05", "10Y 美债突破 5.35% 且核心 PCE > 3.2%", "滞胀警报；削减高PE成长股与建筑商，重仓黄金 ($3,567+)、能源与TIPS。", C_RED),
    ]
    for i, (num, hd, desc, col) in enumerate(trigs):
        y = 1.48 + i * 1.08
        add_card(s, 0.62, y, 5.90, 0.94, accent=col)
        tf = tb(s, 0.85, y + 0.08, 5.5, 0.78, anchor=MSO_ANCHOR.MIDDLE)
        run(tf.paragraphs[0], f"{num} · {hd}", size=12.5, color=col, bold=True)
        p2 = tf.add_paragraph(); p2.space_before = Pt(3)
        run(p2, desc, size=10.2, color=C_MUTE)
    cals = [
        ("2026年12月8–9日", "FOMC 议息会议 + 沃什最新 SEP 点阵图", "关注加息至 4.00–4.25% 后对 2027 r* 与 SOMA 缩久期的定调"),
        ("2027年1月下旬", "Big-5 云巨头 Q4 财报与 2027 Capex 指引", "检验 $230B+/季 AI 开支延续性，直接决定标普 7,401 点估值锚"),
        ("2027年2–3月", "春招旺季前房贷利率与建筑商订单预览", "观察 30Y 房贷能否脱离 7%+ 区间、XHB 订单与买断补贴力度"),
        ("2027年Q2", "BLS 房租 OER 滞后下行与油价基数回落", "核心通胀能否降至 2.7% 下方，决定下半年降息窗口是否打开"),
        ("2027年Q3–Q4", "实际房价同比 (Real HPI) 预期筑底转正", "经历 ~24 个月消化后，实体成交量有望重回 4.3–4.6M 轨道"),
        ("2028年全年", "第120届国会大选周期与地产补库共振", "若房贷稳定在 5.8–6.2%，被压抑 5 年的千禧一代刚需释放接力"),
    ]
    add_card(s, 6.81, 1.48, 5.90, 5.26, accent=C_CYAN)
    for i, (dt, wh, so) in enumerate(cals):
        y = 1.62 + i * 0.84
        tf = tb(s, 7.12, y, 5.4, 0.76)
        run(tf.paragraphs[0], dt + "   ", size=10.5, color=C_CYAN, bold=True, font=FONT_MONO)
        run(tf.paragraphs[0], wh, size=11.5, color=C_WHITE, bold=True)
        p2 = tf.add_paragraph(); p2.space_before = Pt(2)
        run(p2, so, size=9.8, color=C_MUTE)

    # ---- 30 · CONCLUSION & SEQUENCING ----
    s = new_slide([("带入 2027–2029 轮动周期的", C_TXT), ("五大结论与三步配置顺序", C_GOLD)], "收官战略总结", tag="公募到私募的可执行轮动序列", src="FRED、NAR、FHFA、美联储 Z.1、BEA、BLS、NAREIT、Yale Budget Lab", idx=30)
    tks = [
        ("01", "敬畏“股领房随”的流动性时差，警惕 22.04× 极值后的赔率倾斜", "股市定价未来6个月流动性，房市定价融资成本与收入比。在22倍历史极值处，未来3年赔率站向地产链。"),
        ("02", "“实际房价16个月阴跌 + 71.9%净值垫”排除了 2008 式崩溃", "65.6%的低息锁定决定了本轮只能通过“时间 + 温和通胀”出清，名义暴跌不具备信贷触发条件。"),
        ("03", "AI 与利率共同决定了“接力棒”交接的速度而非方向", "若AI高生产率推高 r*，轮动是缓慢收敛 (45%)；若AI Capex放缓逼出降息，将复刻2000式接棒 (18%)。"),
        ("04", "拒绝买平均数：紧扣算力 CRE 与低库存都市圈，远离老写字楼", "数据中心/工业/医疗 REITs 与东北部低库存城市具备独立阿尔法；传统 B/C 级写字楼出清尚未结束。"),
    ]
    for i, (n, h, b) in enumerate(tks):
        y = 1.32 + i * 0.96
        add_card(s, 0.62, y, 12.09, 0.84, accent=C_GOLD)
        tfn = tb(s, 0.85, y + 0.12, 0.7, 0.6, anchor=MSO_ANCHOR.MIDDLE)
        run(tfn.paragraphs[0], n, size=24, color=C_GOLD, bold=True, font=FONT_MONO)
        tfb = tb(s, 1.55, y + 0.08, 10.9, 0.68, anchor=MSO_ANCHOR.MIDDLE)
        run(tfb.paragraphs[0], h, size=13.5, color=C_WHITE, bold=True)
        p2 = tfb.add_paragraph(); p2.space_before = Pt(2)
        run(p2, b, size=10.5, color=RGBColor(0xBC, 0xC5, 0xDC))

    seqs = [
        ("STAGE 01 · 当下 (2026Q4–27Q1)", "公募 REITs 与机构 MBS", "高股息/票息保护，受益估值修复与AI算力基建，领先实体9–18个月。", C_GOLD),
        ("STAGE 02 · 利率破6.5% (2027H1–H2)", "住宅建筑商与家居链", "30Y房贷向6.25%回落时，XHB/ITB 享受“新房替代+销量恢复”双击。", C_CYAN),
        ("STAGE 03 · 解冻后 (2027末–2028+)", "实体住宅与优质直投", "库存突破 5.5–6.0 月、月供缺口收窄时，切入低LTV/高净租金实体房产。", C_GREEN),
    ]
    for i, (st, sb, sd, col) in enumerate(seqs):
        x = 0.62 + i * 4.10
        add_card(s, x, 5.26, 3.88, 1.50, fill=RGBColor(0x0B, 0x16, 0x2B), border=col, accent=col)
        tf = tb(s, x + 0.18, 5.36, 3.52, 1.30, anchor=MSO_ANCHOR.MIDDLE)
        run(tf.paragraphs[0], st, size=10, color=col, bold=True, font=FONT_MONO)
        p2 = tf.add_paragraph(); p2.space_before = Pt(4)
        run(p2, sb, size=14.5, color=C_WHITE, bold=True)
        p3 = tf.add_paragraph(); p3.space_before = Pt(4)
        run(p3, sd, size=10.2, color=C_MUTE)

    assert len(prs.slides) == TOTAL_SLIDES, f"Expected {TOTAL_SLIDES} slides, got {len(prs.slides)}"
    assert len(notes) == TOTAL_SLIDES, f"Expected {TOTAL_SLIDES} HTML notes, got {len(notes)}"
    for i, slide in enumerate(prs.slides):
        en, zh = notes[i]
        set_notes(slide, en, zh)

    prs.save(str(OUT_PPTX))
    print(f"Saved {OUT_PPTX} ({len(prs.slides)} slides, {OUT_PPTX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_deck()
