#!/usr/bin/env python3
"""Generate the 3-slide Editorial PowerPoint deck for the TD 3 oral.

Run from the root of the repository (requires python-pptx and matplotlib):

    python td3/slides/build_slides_pptx.py

Outputs:
    td3/slides/TD3_DIA3_Group2.pptx
"""
from __future__ import annotations

import tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

OUT_PPTX = Path(__file__).resolve().parent / "TD3_DIA3_Group2.pptx"

WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x1A, 0x1A, 0x1A)
CHARCOAL = RGBColor(0x2D, 0x2D, 0x2D)
MUTED = RGBColor(0x5A, 0x5A, 0x5A)
RULE = RGBColor(0x8C, 0x8C, 0x8C)
LIGHT_RULE = RGBColor(0xD8, 0xD8, 0xD8)
TINT = RGBColor(0xF6, 0xF6, 0xF6)
ACCENT = RGBColor(0x1B, 0x43, 0x70)
GREEN = RGBColor(0x1A, 0x6B, 0x3C)
GREEN_TINT = RGBColor(0xEE, 0xF7, 0xF1)
RED = RGBColor(0xA6, 0x1C, 0x1C)
RED_TINT = RGBColor(0xFD, 0xF1, 0xF1)
AMBER = RGBColor(0x9A, 0x5B, 0x13)

HEX_GREEN = "#1A6B3C"
HEX_RED = "#C0392B"
HEX_AMBER = "#D68910"
HEX_NAVY = "#1B4370"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Calibri", "DejaVu Sans"],
    "axes.edgecolor": "#CCCCCC",
    "axes.linewidth": 0.8,
})


def make_fig1(tmpdir: Path) -> Path:
    models = [
        "cohere/north-mini-code",
        "qwen/qwen3.8-27b",
        "dots-3-note-preview",
        "ling-3.0-flash-sante (day)",
        "openai/gpt-oss-20b",
        "openai/gpt-oss-120b",
    ]
    right = np.array([13, 13, 15, 18, 18, 20])
    wrong = np.array([7, 5, 3, 2, 2, 0])
    no_ans = np.array([0, 2, 2, 0, 0, 0])

    fig, ax = plt.subplots(figsize=(7.6, 2.55), dpi=300)
    y = np.arange(len(models))
    h = 0.58

    ax.barh(y, right, height=h, color=HEX_GREEN, label="Right")
    ax.barh(y, wrong, left=right, height=h, color=HEX_RED, label="Wrong (all on age F2)")
    ax.barh(y, no_ans, left=right + wrong, height=h, color=HEX_AMBER, label="No answer (429 / truncated)")

    for i in range(len(models)):
        ax.text(right[i] / 2, y[i], f"{right[i]}", va="center", ha="center", color="white", fontsize=9, fontweight="bold")
        if wrong[i] > 0:
            ax.text(right[i] + wrong[i] / 2, y[i], f"{wrong[i]}", va="center", ha="center", color="white", fontsize=9, fontweight="bold")
        if no_ans[i] > 0:
            ax.text(right[i] + wrong[i] + no_ans[i] / 2, y[i], f"{no_ans[i]}", va="center", ha="center", color="white", fontsize=9, fontweight="bold")

    ax.set_yticks(y)
    ax.set_yticklabels(models, fontsize=9.5, color="#1A1A1A")
    ax.set_xlim(0, 20.5)
    ax.set_xticks([0, 5, 10, 15, 20])
    ax.set_xlabel("Questions (out of 20)", fontsize=9, color="#5A5A5A")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.35, color="#AAAAAA")
    ax.set_axisbelow(True)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.22), ncol=3, frameon=False, fontsize=8.5)
    plt.tight_layout()
    out = tmpdir / "fig1_models.png"
    fig.savefig(out, dpi=300, facecolor="white")
    plt.close(fig)
    return out


def make_fig2(tmpdir: Path) -> Path:
    quorums = ["2-of-3 TD 2\n(64 calls)", "3-of-5 TD 1\n(104 calls)", "2-of-3 Day\n(60 calls)"]
    right = np.array([16, 17, 20])
    wrong = np.array([1, 0, 0])
    abstain = np.array([3, 3, 0])

    fig, ax = plt.subplots(figsize=(7.6, 2.55), dpi=300)
    x = np.arange(len(quorums))
    w = 0.24

    b1 = ax.bar(x - w, right, width=w, color=HEX_GREEN, label="Right")
    b2 = ax.bar(x, wrong, width=w, color=HEX_RED, label="Wrong (false consensus)")
    b3 = ax.bar(x + w, abstain, width=w, color=HEX_AMBER, label="Abstention (no answer)")

    for bars in (b1, b2, b3):
        for bar in bars:
            val = int(bar.get_height())
            if val > 0:
                ax.text(bar.get_x() + bar.get_width() / 2, val + 0.4, str(val), ha="center", va="bottom", fontsize=9, fontweight="bold", color="#1A1A1A")

    ax.annotate("C09: 0 vs 487,980", xy=(0, 1.3), xytext=(0.15, 7.5),
                arrowprops=dict(arrowstyle="->", color=HEX_RED, lw=1.2),
                fontsize=8.5, fontweight="bold", color=HEX_RED)

    ax.set_xticks(x)
    ax.set_xticklabels(quorums, fontsize=9.5, color="#1A1A1A")
    ax.set_ylim(0, 23)
    ax.set_yticks([0, 5, 10, 15, 20])
    ax.set_ylabel("Questions (out of 20)", fontsize=9, color="#5A5A5A")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.35, color="#AAAAAA")
    ax.set_axisbelow(True)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.18), ncol=3, frameon=False, fontsize=8.5)
    plt.tight_layout()
    out = tmpdir / "fig2_quorums.png"
    fig.savefig(out, dpi=300, facecolor="white")
    plt.close(fig)
    return out


def make_fig3(tmpdir: Path) -> Path:
    E = np.logspace(-4, 2.6, 300)
    cost_120b = np.full_like(E, 0.0003876885)
    cost_route = np.full_like(E, 0.0004414525)
    cost_20b = 0.000204733 + (2.0 / 20.0) * E

    fig, ax = plt.subplots(figsize=(7.6, 2.55), dpi=300)
    ax.loglog(E, cost_20b, color=HEX_RED, lw=2.0, label="gpt-oss-20b alone (2/20 wrong)")
    ax.loglog(E, cost_120b, color=HEX_GREEN, lw=2.2, label="gpt-oss-120b alone (recommended, 0/20 wrong)")
    ax.loglog(E, cost_route, color=HEX_NAVY, lw=1.6, linestyle="--", label="TD 2 routing rule (0/20 wrong)")

    tp_x, tp_y = 0.001829555, 0.0003876885
    ax.scatter([tp_x], [tp_y], color="#1A1A1A", zorder=5, s=36)
    ax.axvline(tp_x, color="#8C8C8C", linestyle=":", lw=1.0)
    ax.annotate("Tipping point\n$0.00183", xy=(tp_x, tp_y), xytext=(tp_x * 2.5, tp_y * 0.14),
                arrowprops=dict(arrowstyle="->", color="#1A1A1A", lw=1.0),
                fontsize=8.5, fontweight="bold", color="#1A1A1A")

    ax.axvline(200, color=HEX_NAVY, linestyle="-.", lw=1.2)
    ax.text(165, 0.004, "Our use case\n($200 error)", ha="right", va="bottom", fontsize=8.5, fontweight="bold", color=HEX_NAVY)

    ax.set_xlabel("Cost of one error, USD (log scale)", fontsize=9, color="#5A5A5A")
    ax.set_ylabel("Total cost / question, USD", fontsize=9, color="#5A5A5A")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, which="major", linestyle="--", alpha=0.35, color="#AAAAAA")
    ax.legend(loc="upper left", frameon=False, fontsize=8)
    plt.tight_layout()
    out = tmpdir / "fig3_tipping.png"
    fig.savefig(out, dpi=300, facecolor="white")
    plt.close(fig)
    return out


def build():
    with tempfile.TemporaryDirectory() as tmp:
        tmpdir = Path(tmp)
        fig1_path = make_fig1(tmpdir)
        fig2_path = make_fig2(tmpdir)
        fig3_path = make_fig3(tmpdir)

        prs = Presentation()
        prs.slide_width = Inches(13.333)
        prs.slide_height = Inches(7.5)
        blank = prs.slide_layouts[6]

        def set_bg(slide):
            fill = slide.background.fill
            fill.solid()
            fill.fore_color.rgb = WHITE

        def add_eyebrow_and_headline(slide, eyebrow, headline):
            eb = slide.shapes.add_textbox(Inches(0.70), Inches(0.42), Inches(10.5), Inches(0.28))
            etf = eb.text_frame
            etf.margin_left = etf.margin_top = etf.margin_right = etf.margin_bottom = 0
            ep = etf.paragraphs[0]
            ep.text = eyebrow
            ep.font.name = "Calibri"
            ep.font.size = Pt(10.5)
            ep.font.bold = True
            ep.font.color.rgb = MUTED

            hb = slide.shapes.add_textbox(Inches(0.70), Inches(0.74), Inches(11.93), Inches(0.66))
            htf = hb.text_frame
            htf.word_wrap = True
            htf.margin_left = htf.margin_top = htf.margin_right = htf.margin_bottom = 0
            hp = htf.paragraphs[0]
            hp.text = headline
            hp.font.name = "Calibri"
            hp.font.size = Pt(22)
            hp.font.bold = True
            hp.font.color.rgb = INK

        def add_hairline(slide, left, top, width, color=RULE):
            line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.01))
            line.fill.solid()
            line.fill.fore_color.rgb = color
            line.line.fill.background()

        def add_kpi(slide, left, top, width, value, desc, value_color=INK, divider=True):
            vb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(0.55))
            vtf = vb.text_frame
            vtf.word_wrap = True
            vtf.margin_left = vtf.margin_top = vtf.margin_right = vtf.margin_bottom = 0
            vp = vtf.paragraphs[0]
            vp.text = value
            vp.font.name = "Calibri"
            vp.font.size = Pt(27)
            vp.font.bold = True
            vp.font.color.rgb = value_color

            db = slide.shapes.add_textbox(Inches(left), Inches(top + 0.54), Inches(width), Inches(0.78))
            dtf = db.text_frame
            dtf.word_wrap = True
            dtf.margin_left = dtf.margin_top = dtf.margin_right = dtf.margin_bottom = 0
            dp = dtf.paragraphs[0]
            dp.text = desc
            dp.font.name = "Calibri"
            dp.font.size = Pt(10.5)
            dp.font.color.rgb = MUTED

            if divider:
                add_hairline(slide, left, top + 1.40, width, LIGHT_RULE)

        def add_bottom_note(slide, top, label, body):
            bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.70), Inches(top), Inches(0.03), Inches(0.56))
            bar.fill.solid()
            bar.fill.fore_color.rgb = CHARCOAL
            bar.line.fill.background()

            tb = slide.shapes.add_textbox(Inches(0.88), Inches(top - 0.03), Inches(11.75), Inches(0.62))
            tf = tb.text_frame
            tf.word_wrap = True
            tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
            p = tf.paragraphs[0]
            r1 = p.add_run()
            r1.text = label + " "
            r1.font.name = "Calibri"
            r1.font.size = Pt(10.5)
            r1.font.bold = True
            r1.font.color.rgb = INK
            r2 = p.add_run()
            r2.text = body
            r2.font.name = "Calibri"
            r2.font.size = Pt(10.5)
            r2.font.color.rgb = CHARCOAL

        def add_footer(slide, source_text, page):
            add_hairline(slide, 0.70, 6.88, 11.93, RULE)
            fb = slide.shapes.add_textbox(Inches(0.70), Inches(6.98), Inches(10.85), Inches(0.32))
            ftf = fb.text_frame
            ftf.margin_left = ftf.margin_top = ftf.margin_right = ftf.margin_bottom = 0
            fp = ftf.paragraphs[0]
            fp.text = source_text
            fp.font.name = "Calibri"
            fp.font.size = Pt(9.5)
            fp.font.color.rgb = MUTED

            pb = slide.shapes.add_textbox(Inches(11.65), Inches(6.98), Inches(0.98), Inches(0.32))
            ptf = pb.text_frame
            ptf.margin_left = ptf.margin_top = ptf.margin_right = ptf.margin_bottom = 0
            pp = ptf.paragraphs[0]
            pp.text = page
            pp.alignment = PP_ALIGN.RIGHT
            pp.font.name = "Calibri"
            pp.font.size = Pt(10)
            pp.font.bold = True
            pp.font.color.rgb = INK

        def style_cell(cell, text, font_size=9, bold=False, color=CHARCOAL, bg=WHITE, align=PP_ALIGN.LEFT):
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.05)
            cell.margin_right = Inches(0.05)
            cell.margin_top = Inches(0.025)
            cell.margin_bottom = Inches(0.025)
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = text
            p.alignment = align
            p.font.name = "Calibri"
            p.font.size = Pt(font_size)
            p.font.bold = bold
            p.font.color.rgb = color

        # Slide 1
        s1 = prs.slides.add_slide(blank)
        set_bg(s1)
        add_eyebrow_and_headline(s1, "1 · THE MODELS COMPARED (DIA 3 · GROUP 2 · 11 DEC 2026)",
                                 "gpt-oss-120b reaches 20/20; every wrong answer across the 6 models is on customer age (F2)")
        s1.shapes.add_picture(str(fig1_path), Inches(0.62), Inches(1.52), width=Inches(8.05))
        summary_rows = [
            ("openai/gpt-oss-120b", "20/20", "0.33 / 0.71 (Groq, 2026-12-02)", True),
            ("openai/gpt-oss-20b", "18/20", "0.17 / 0.36 (Groq, 2026-12-02)", False),
            ("ling-3.0-flash-sante:free (replay)", "18/20", "N/A (no endpoint serves model)", False),
            ("dots-3-note-preview:free", "15/20", "N/A (no exact paid route)", False),
            ("qwen/qwen3.8-27b", "13/20", "0.80 / 4.00 (Groq, 2026-12-02)", False),
            ("cohere/north-mini-code:free", "13/20", "N/A (no exact paid route)", False),
        ]
        t1 = s1.shapes.add_table(7, 3, Inches(0.70), Inches(4.25), Inches(7.95), Inches(1.62)).table
        for idx_c, w in enumerate([3.15, 0.95, 3.85]):
            t1.columns[idx_c].width = Inches(w)
        for idx_c, h in enumerate(["Model", "Right", "Dated price (USD / M tokens, in / out)"]):
            style_cell(t1.cell(0, idx_c), h, 8.5, True, INK, TINT, PP_ALIGN.RIGHT if idx_c == 1 else PP_ALIGN.LEFT)
        for i, (m, r, pr, hi) in enumerate(summary_rows, start=1):
            bg = GREEN_TINT if hi else (WHITE if i % 2 == 1 else TINT)
            style_cell(t1.cell(i, 0), m, 8.5, hi, INK if hi else CHARCOAL, bg)
            style_cell(t1.cell(i, 1), r, 8.5, hi, GREEN if hi else CHARCOAL, bg, PP_ALIGN.RIGHT)
            style_cell(t1.cell(i, 2), pr, 8.5, False, MUTED if pr.startswith("N/A") else CHARCOAL, bg)
        add_kpi(s1, 9.02, 1.62, 3.60, "20 / 20", "gpt-oss-120b alone · 0 wrong, 0 abstentions · updated Groq price 0.33 / 0.71 USD/M", GREEN, True)
        add_kpi(s1, 9.02, 3.20, 3.60, "100% on F2", "Every wrong answer across all 6 models is on customer age (10 non-age questions are right except 1 HTTP 429)", RED, True)
        add_kpi(s1, 9.02, 4.78, 3.60, "No ans. ≠ W", "Qwen: HTTP 429 (1,000 OTPM) on C16 & C20 · Dots: SQL truncated at 1,024 tokens on C09 & C17", AMBER, False)
        add_bottom_note(s1, 6.06, "Day model (replayed 2026-09-25):",
                        "18/20 overall (7/8 on reference-date age); fails only on C18 (order-date birthday only) and C19 (exact birth date = 0). No paid endpoint exists (cost = N/A).")
        add_footer(s1, "Sources: td1/traces-td1.csv · td3/traces-day-model.csv · td3/day-prices.csv · td3/outcomes-by-question.csv", "1 / 3")

        # Slide 2
        s2 = prs.slides.add_slide(blank)
        set_bg(s2)
        add_eyebrow_and_headline(s2, "2 · THE QUORUM & THE WRONG CONSENSUS",
                                 "Consensus is not ground truth: C09 passed k = 2 with value 0 against a 487,980 reference")
        s2.shapes.add_picture(str(fig2_path), Inches(0.62), Inches(1.52), width=Inches(8.05))
        nb = s2.shapes.add_textbox(Inches(0.70), Inches(4.28), Inches(7.95), Inches(1.62))
        ntf = nb.text_frame
        ntf.word_wrap = True
        ntf.margin_left = ntf.margin_top = ntf.margin_right = ntf.margin_bottom = 0
        for idx_s, (lbl, txt) in enumerate([
            ("Why C09 failed in 2-of-3:", "north-mini-code and qwen both wrote broken age filters returning 0 rows. SQL COALESCE(SUM(...), 0) mapped both empty sets to 0, reaching k = 2 and publishing a wrong figure."),
            ("Abstentions ≠ detected errors:", "C10, C17, C19 abstained (3 distinct values, 1 vote each), whereas C09 silently passed."),
            ("How to catch C09:", "External deterministic check (local reference query or zero-value guard on age queries), or non-correlated panel (day panel votes 3/3 for 487,980; 3-of-5 turns C09 into a 2-vs-2 abstention)."),
        ]):
            p = ntf.paragraphs[0] if idx_s == 0 else ntf.add_paragraph()
            p.space_after = Pt(6)
            r1 = p.add_run()
            r1.text = lbl + " "
            r1.font.name, r1.font.size, r1.font.bold, r1.font.color.rgb = "Calibri", Pt(10), True, INK
            r2 = p.add_run()
            r2.text = txt
            r2.font.name, r2.font.size, r2.font.color.rgb = "Calibri", Pt(10), CHARCOAL
        add_kpi(s2, 9.02, 1.62, 3.60, "0 vs 487,980", "C09 wrong consensus in TD 2 2-of-3 quorum (2 votes for 0; only 120b was right)", RED, True)
        add_kpi(s2, 9.02, 3.20, 3.60, "20 / 20", "Day 2-of-3 quorum (120b, 20b, day model): 16 unanimous (3/3) + 4 majority (2/3); cost stays N/A", GREEN, True)
        add_kpi(s2, 9.02, 4.78, 3.60, "0 errors", "3-of-5 quorum neutralizes C09 into a safe abstention (2 vs 2 < k = 3) at 104 calls", ACCENT, False)
        add_bottom_note(s2, 6.06, "Key rule:",
                        "Unavailable models (HTTP 429 or truncated SQL) stay in n and cast 0 votes — we never shrink n, biasing the system toward safe abstention.")
        add_footer(s2, "Sources: td3/outcomes-by-question.csv (lines 4, 5, 7) · td3/configuration-comparison-en.csv · reports/td2.md §3", "2 / 3")

        # Slide 3
        s3 = prs.slides.add_slide(blank)
        set_bg(s3)
        add_eyebrow_and_headline(s3, "3 · RECOMMENDED CONFIGURATION (CUSTOMER REVENUE · ERROR $200 · ABSTENTION $2)",
                                 "Recommend gpt-oss-120b alone with a deterministic check before display ($0.000388 / question)")
        s3.shapes.add_picture(str(fig3_path), Inches(0.62), Inches(1.52), width=Inches(8.05))
        c_rows = [
            ("gpt-oss-120b alone (recommended)", "0.0003876885", "N/A", "0/20", "0.0003876885", True),
            ("routing rule of TD 2", "0.0004414525", "N/A", "0/20", "0.0004414525", False),
            ("gpt-oss-20b alone", "0.000204733", "N/A", "2/20", "20.000204733", False),
            ("2-of-3 quorum of the day", "N/A (40/60)", "N/A", "0/20", "N/A", False),
        ]
        t4 = s3.shapes.add_table(5, 5, Inches(0.70), Inches(4.25), Inches(7.95), Inches(1.55)).table
        for idx_c, w in enumerate([2.85, 1.35, 0.85, 0.85, 2.05]):
            t4.columns[idx_c].width = Inches(w)
        for idx_c, h in enumerate(["Configuration", "API eq./q ($)", "Real ($)", "Wrong", "Total / q ($)"]):
            style_cell(t4.cell(0, idx_c), h, 8.5, True, INK, TINT, PP_ALIGN.RIGHT if idx_c > 0 else PP_ALIGN.LEFT)
        for i, (cfg, api, real, w, tot, hi) in enumerate(c_rows, start=1):
            bg = GREEN_TINT if hi else (WHITE if i % 2 == 1 else TINT)
            is_bad = w.startswith("2")
            style_cell(t4.cell(i, 0), cfg, 8.5, hi, INK if hi else CHARCOAL, bg)
            style_cell(t4.cell(i, 1), api, 8.5, hi, INK if hi else CHARCOAL, bg, PP_ALIGN.RIGHT)
            style_cell(t4.cell(i, 2), real, 8.5, False, MUTED, bg, PP_ALIGN.RIGHT)
            style_cell(t4.cell(i, 3), w, 8.5, is_bad, RED if is_bad else CHARCOAL, RED_TINT if is_bad else bg, PP_ALIGN.RIGHT)
            style_cell(t4.cell(i, 4), tot, 8.5, hi or is_bad, GREEN if hi else (RED if is_bad else CHARCOAL), RED_TINT if is_bad else bg, PP_ALIGN.RIGHT)
        add_kpi(s3, 9.02, 1.62, 3.60, "$0.000388 / q", "Lowest complete total (120b + deterministic check) · TD 2 routing is $0.000441 (Qwen $4/M output)", GREEN, True)
        add_kpi(s3, 9.02, 3.20, 3.60, "0% – 16.1%", "95% Wilson CI for 0/20 errors · upper bound = $32.23/q unchecked, or $0.32/q with deterministic check", AMBER, True)
        add_kpi(s3, 9.02, 4.78, 3.60, "+$0.80 / q", "Step 5 withdrawal (120b HTTP 404): TD 2 routing gives 12 right & 8 abstentions ($0.8002/q)", ACCENT, False)
        add_bottom_note(s3, 6.06, "Limits (not covered):",
                        "20 questions are neither independent nor real traffic; references exist only on this bench; day model is replayed; Groq real spend is N/A (no dated Free-plan proof) and never added to API equivalent.")
        add_footer(s3, "Sources: td3/slide3-sources.md · td3/decision.md · td3/analysis.md · td3/modified-case.md · Prices 2026-12-02", "3 / 3")

        prs.save(OUT_PPTX)
        print(f"Saved {OUT_PPTX}")


if __name__ == "__main__":
    build()
