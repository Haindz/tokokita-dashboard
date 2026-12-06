import html
import math
import re
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Tokokita | Ringkasan penjualan", layout="wide")

BG = "#191632"
BG_DEEP = "#14112B"
CARD = "#29264A"
CARD_2 = "#302C52"
BORDER = "#3C3860"
BORDER_SOFT = "#343055"
TEXT = "#F4F5FA"
MUTED = "#B4B1C9"
DIM = "#8B87A8"
CYAN = "#4EA8DE"
YELLOW = "#F2C14E"
GREEN = "#52C56A"
CORAL = "#EF6A6A"
PERIWINKLE = "#6C7BFF"
TRACK = "#3D3960"
CHART_BG = "rgba(0,0,0,0)"

BULAN = {
    1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "Mei", 6: "Jun",
    7: "Jul", 8: "Agu", 9: "Sep", 10: "Okt", 11: "Nov", 12: "Des",
}
BULAN_PANJANG = {
    1: "Januari", 2: "Februari", 3: "Maret", 4: "April", 5: "Mei", 6: "Juni",
    7: "Juli", 8: "Agustus", 9: "September", 10: "Oktober", 11: "November", 12: "Desember",
}

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600..800&family=Inter:wght@400;500;600;700;800&display=swap');

    :root {
        --bg: #191632;
        --bg-deep: #14112B;
        --card: #29264A;
        --card-2: #302C52;
        --border: #3C3860;
        --border-soft: #343055;
        --text: #F4F5FA;
        --muted: #B4B1C9;
        --dim: #8B87A8;
        --cyan: #4EA8DE;
        --yellow: #F2C14E;
        --green: #52C56A;
        --coral: #EF6A6A;
        --periwinkle: #6C7BFF;
        --track: #3D3960;
    }

    html, body, [data-testid="stAppViewContainer"] {
        background: var(--bg);
        color: var(--text);
        font-family: 'Inter', 'Segoe UI', sans-serif;
        font-feature-settings: "tnum" 1, "cv11" 1;
    }
    [data-testid="stHeader"], footer { visibility: hidden; }
    .block-container { max-width: 1480px; padding: 20px 26px 0; }

    h1, h2, h3, h4, h5, h6, p, span, div, label { color: var(--text); }

    .dash-top {
        display: flex; align-items: flex-start; justify-content: space-between;
        gap: 24px; flex-wrap: wrap; padding: 2px 0 18px;
    }
    .dash-kicker {
        margin-bottom: 7px; font-size: .7rem; font-weight: 600;
        letter-spacing: .13em; text-transform: uppercase; color: var(--dim);
    }
    .dash-head {
        flex: 1 1 64rem; min-width: 0; max-width: 64rem;
    }
    .dash-title {
        font-family: 'Bricolage Grotesque', sans-serif;
        font-size: clamp(1.55rem, 2.45vw, 2.05rem);
        font-weight: 700; letter-spacing: -.03em; line-height: 1.12;
        max-width: 100%;
    }
    .dash-insight { margin-top: 6px; font-size: .82rem; color: var(--muted); max-width: 82ch; }
    .dash-meta { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; justify-content: flex-end; }
    .period { font-size: .76rem; color: var(--dim); }
    .tag {
        display: inline-flex; align-items: center; gap: 7px;
        background: var(--card); border: 1px solid var(--border);
        color: var(--muted); font-size: .72rem; font-weight: 600;
        padding: 6px 11px; border-radius: 999px;
        white-space: nowrap; max-width: 48vw; overflow: hidden; text-overflow: ellipsis;
    }
    .tag::before { content: ""; width: 5px; height: 5px; border-radius: 50%; background: var(--cyan); flex: 0 0 5px; }
    .tag-muted::before { background: var(--dim); }

    div.stButton { display: flex; justify-content: flex-end; margin: -8px 0 10px; }
    div.stButton > button {
        background: transparent; border: 1px solid var(--border); border-radius: 999px;
        color: var(--muted); font-family: 'Inter', sans-serif; font-size: .72rem; font-weight: 600;
        padding: 6px 12px; line-height: 1.2;
    }
    div.stButton > button:hover { border-color: var(--cyan); color: var(--text); background: transparent; }
    div.stButton > button:focus-visible { outline: 2px solid var(--cyan); outline-offset: 3px; }

    .dash-grid {
        display: grid; grid-template-columns: 1.32fr 1fr .96fr 1.02fr 1.36fr;
        gap: 14px; align-items: stretch; margin-bottom: 14px;
    }
    .card {
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 17px 18px 16px;
        min-height: 246px;
        position: relative;
        display: flex; flex-direction: column;
    }
    .card-label { font-size: .92rem; font-weight: 600; letter-spacing: .005em; color: var(--muted); }
    .card-sub { font-size: .7rem; color: var(--dim); line-height: 1.45; }
    .card-meta { font-size: .68rem; color: var(--dim); }
    .card-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; margin-bottom: 12px; }

    .kpi-big {
        font-size: clamp(1.9rem, 2.5vw, 2.65rem); font-weight: 650;
        letter-spacing: -.045em; line-height: 1.05; margin: 10px 0 4px;
        font-variant-numeric: tabular-nums;
    }
    .kpi-mid {
        font-size: 1.65rem; font-weight: 620; letter-spacing: -.035em;
        line-height: 1.1; margin: 2px 0 2px; font-variant-numeric: tabular-nums;
    }
    .kpi-sub { font-size: .76rem; color: var(--muted); display: flex; align-items: center; gap: 7px; }
    .kpi-foot { margin-top: auto; padding-top: 10px; font-size: .7rem; color: var(--dim); line-height: 1.45; }
    .dot { width: 7px; height: 7px; border-radius: 50%; display: inline-block; flex: 0 0 7px; }
    .dot.green { background: var(--green); }
    .dot.cyan { background: var(--cyan); }
    .dot.yellow { background: var(--yellow); }
    .dot.coral { background: var(--coral); }
    .thin-rule { border-top: 1px solid var(--border-soft); margin: 12px 0 8px; }

    .subcard {
        flex: 1; display: flex; flex-direction: column; justify-content: center;
        margin-top: 12px; padding: 10px 12px;
        background: rgba(48,44,82,.55);
        border: 1px solid var(--border-soft);
        border-radius: 10px;
    }
    .subcard-num { font-size: 1.45rem; font-weight: 650; letter-spacing: -.03em; line-height: 1; font-variant-numeric: tabular-nums; }
    .subcard-label { margin-top: 4px; font-size: .68rem; color: var(--dim); }
    .subcard-foot { margin-top: 8px; padding-top: 8px; border-top: 1px solid var(--border-soft); font-size: .66rem; color: var(--dim); line-height: 1.4; }

    .gauge-card { justify-content: flex-start; }
    .gauge-wrap { margin: 4px 0 0; }
    .gauge-wrap svg { width: 100%; height: auto; display: block; }

    .accent-card {
        border-color: var(--coral);
        background: linear-gradient(155deg, rgba(58,45,77,.92), rgba(41,38,74,.96));
    }
    .accent-card.good { border-color: var(--green); }
    .alert-badge {
        position: absolute; right: -8px; bottom: -8px;
        width: 44px; height: 44px; border-radius: 50%;
        background: var(--coral); color: var(--bg-deep);
        display: grid; place-items: center;
        font-size: 1.25rem; font-weight: 800;
        box-shadow: 0 6px 16px rgba(0,0,0,.28);
    }
    .accent-card.good .alert-badge { background: var(--green); }

    .cat-row { display: flex; align-items: center; justify-content: space-between; gap: 10px; padding: 7px 0; border-bottom: 1px solid var(--border-soft); }
    .cat-row:last-child { border-bottom: 0; padding-bottom: 0; }
    .cat-row.sel { background: rgba(108,123,255,.08); margin: 0 -8px; padding-left: 8px; padding-right: 8px; border-radius: 6px; border-bottom-color: transparent; }
    .cat-name { display: flex; align-items: center; gap: 8px; min-width: 0; font-size: .77rem; color: var(--muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .cat-dot { width: 6px; height: 6px; border-radius: 50%; background: var(--track); flex: 0 0 6px; }
    .cat-dot.top { background: var(--cyan); }
    .cat-dot.sel { background: var(--yellow); }
    .cat-val { font-size: .74rem; color: var(--text); font-variant-numeric: tabular-nums; white-space: nowrap; }

    .st-key-card_trend, .st-key-card_margin, .st-key-card_products {
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 16px 18px 12px;
        min-height: 416px;
    }
    .st-key-card_trend div[data-testid="stPlotlyChart"],
    .st-key-card_products div[data-testid="stPlotlyChart"] { margin-top: 4px; }
    .legend { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; font-size: .68rem; color: var(--muted); }
    .legend-item { display: inline-flex; align-items: center; gap: 6px; }
    .legend-dot { width: 7px; height: 7px; border-radius: 50%; display: inline-block; }

    .chart-sub { margin-top: 3px; font-size: .7rem; color: var(--dim); }

    .margin-row { display: flex; align-items: center; gap: 9px; padding: 8px 0; }
    .margin-row.sel { background: rgba(108,123,255,.08); margin: 0 -8px; padding-left: 8px; padding-right: 8px; border-radius: 6px; }
    .margin-name { width: 38%; font-size: .72rem; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .margin-track { position: relative; flex: 1; height: 8px; background: var(--track); border-radius: 99px; }
    .margin-fill { display: block; height: 100%; border-radius: 99px; }
    .margin-fill.green { background: var(--green); }
    .margin-fill.coral { background: var(--coral); }
    .margin-avg { position: absolute; top: -3px; height: 14px; border-left: 1px dashed rgba(244,245,250,.35); }
    .margin-val { width: 40px; text-align: right; font-size: .72rem; color: var(--text); font-variant-numeric: tabular-nums; }
    .margin-legend { display: flex; align-items: center; gap: 14px; margin-top: 7px; font-size: .68rem; color: var(--dim); }
    .margin-legend .dot { width: 6px; height: 6px; flex-basis: 6px; }
    .card-note { margin-top: 8px; padding-top: 10px; border-top: 1px solid var(--border-soft); font-size: .7rem; color: var(--dim); line-height: 1.5; }
    .card-note b { color: var(--muted); font-weight: 600; }
    .cat-card .card-note { margin-top: auto; }

    [data-testid="stExpander"] {
        background: transparent; border: 0;
        border-top: 1px solid var(--border); border-radius: 0;
        margin-top: 14px;
    }
    [data-testid="stExpander"] details {
        background: transparent; border: 0; border-radius: 0; box-shadow: none;
    }
    [data-testid="stExpander"] summary {
        padding: 12px 0;
        font-family: 'Inter', sans-serif; font-size: .76rem;
        font-weight: 600; color: var(--muted);
    }
    [data-testid="stExpander"] summary:hover { color: var(--text); }
    [data-testid="stExpander"] p, [data-testid="stExpander"] li {
        font-size: .76rem; color: var(--muted); line-height: 1.6;
    }
    [data-testid="stExpander"] code {
        background: var(--card-2); color: var(--cyan); border-radius: 4px; padding: 1px 4px;
    }

    .dash-bottom {
        width: 100vw; margin-left: calc(50% - 50vw); margin-top: 18px;
        background: var(--bg-deep); border-top: 1px solid var(--border);
        padding: 13px 26px;
        display: flex; align-items: center; justify-content: space-between;
        gap: 18px; flex-wrap: wrap;
    }
    .brand {
        display: flex; align-items: center; gap: 10px;
        font-family: 'Bricolage Grotesque', sans-serif;
        font-size: 1.05rem; font-weight: 700; letter-spacing: -.02em;
    }
    .brand-mark {
        width: 26px; height: 26px; border-radius: 7px; background: var(--green);
        color: var(--bg-deep); display: grid; place-items: center;
        font-size: .9rem; font-weight: 800;
    }
    .brand-sep { color: var(--border); font-weight: 400; }
    .brand-sub {
        font-family: 'Inter', sans-serif; font-size: .72rem;
        color: var(--dim); font-weight: 500; letter-spacing: 0;
    }
    .bottom-meta { font-size: .7rem; color: var(--dim); }

    div[data-testid="stPlotlyChart"] {
        background: transparent; border: 0; padding: 0; box-shadow: none;
    }

    @media (max-width: 1240px) {
        .dash-grid { grid-template-columns: repeat(3, 1fr); }
        .dash-grid .card:last-child { grid-column: span 2; }
    }
    @media (max-width: 900px) {
        .block-container { padding: 16px 18px 0; }
        .dash-grid { grid-template-columns: repeat(2, 1fr); }
        .dash-grid .card:last-child { grid-column: span 2; }
        .st-key-card_trend, .st-key-card_margin, .st-key-card_products { min-height: 0; }
        .dash-title { font-size: 1.3rem; }
    }
    @media (max-width: 620px) {
        .dash-grid { grid-template-columns: 1fr; }
        .dash-grid .card:last-child { grid-column: auto; }
        .dash-meta { justify-content: flex-start; }
        .tag { max-width: 82vw; }
    }
    @media (prefers-reduced-motion: reduce) {
        * { animation: none !important; transition: none !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def rp_short(value):
    value = float(value)
    if abs(value) >= 1_000_000_000:
        text = f"{value / 1_000_000_000:.2f} miliar"
    elif abs(value) >= 1_000_000:
        text = f"{value / 1_000_000:.1f} juta"
    elif abs(value) >= 1_000:
        text = f"{value / 1_000:.0f} ribu"
    else:
        text = f"{value:.0f}"
    return ("Rp " + text).replace(".", ",")


def num(value):
    return f"{value:,.0f}".replace(",", ".")


def pct(value):
    return f"{value:.1f}%".replace(".", ",")


def truncate(text, width=24):
    text = str(text)
    return text if len(text) <= width else text[: width - 1].rstrip() + "…"


def esc(text):
    return html.escape(str(text))


def pretty_cat(text):
    result = re.sub(r"(\w)(\w*)", lambda m: m.group(1).upper() + m.group(2).lower(), str(text))
    return re.sub(r"(?<=-)\w", lambda m: m.group(0).lower(), result)


def pretty_product(text):
    words = []
    for word in str(text).split():
        if word.upper() in {"KG", "GR", "ML", "LT"}:
            words.append(word.lower())
        elif word.isupper() and len(word) <= 3 and not word.isdigit():
            words.append(word)
        else:
            words.append(word.capitalize())
    return " ".join(words)


@st.cache_data
def load_data():
    file_path = Path(__file__).with_name("Tokokita.xlsx")
    try:
        df = pd.read_excel(file_path, engine="openpyxl")
    except Exception:
        return pd.DataFrame()

    df.columns = df.columns.str.strip()
    date_col = next((c for c in df.columns if "tanggal" in c.lower()), None)
    if date_col is None or "Nama Barang" not in df.columns:
        return pd.DataFrame()

    df = df.rename(columns={date_col: "Tanggal"})
    df = df.dropna(subset=["Tanggal", "Nama Barang"]).copy()
    df["Tanggal"] = pd.to_datetime(df["Tanggal"], errors="coerce")
    df = df.dropna(subset=["Tanggal"])

    for col in ["Qty", "Penjualan", "Pembelian"]:
        if col not in df.columns:
            df[col] = 0
        if df[col].dtype == "object":
            df[col] = df[col].astype(str).str.replace(r"[^\d.\-]", "", regex=True)
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    if "Kategori" not in df.columns:
        df["Kategori"] = "Lainnya"
    df["Kategori"] = df["Kategori"].astype(str).str.upper().str.strip()
    df["Profit"] = df["Penjualan"] - df["Pembelian"]
    return df


df_raw = load_data()
if df_raw.empty:
    st.error("Data Tokokita.xlsx tidak ditemukan atau tidak bisa dibaca.")
    st.stop()

if "selected_product" not in st.session_state:
    st.session_state.selected_product = None
if "chart_version" not in st.session_state:
    st.session_state.chart_version = 0

selected = st.session_state.selected_product
if selected is not None and selected not in set(df_raw["Nama Barang"]):
    selected = None
    st.session_state.selected_product = None

df_scope = df_raw[df_raw["Nama Barang"] == selected] if selected else df_raw

total_sales = df_raw["Penjualan"].sum()
total_profit = df_raw["Profit"].sum()
overall_margin = total_profit / total_sales * 100 if total_sales else 0

cat_sales = df_raw.groupby("Kategori")["Penjualan"].sum().sort_values(ascending=False)
cat_profit = df_raw.groupby("Kategori")["Profit"].sum()
margin_df = pd.DataFrame({"Penjualan": cat_sales, "Profit": cat_profit})
margin_df["margin"] = margin_df["Profit"] / margin_df["Penjualan"] * 100
margin_df = margin_df[margin_df["Penjualan"] > 0]

top_cat = cat_sales.index[0]
top_share = cat_sales.iloc[0] / total_sales * 100
top_margin = margin_df.loc[top_cat, "margin"]
top_relation = "di bawah" if top_margin < overall_margin else "di atas"

focus_pool = cat_sales.head(8).index
best_margin_cat = margin_df.loc[focus_pool, "margin"].idxmax()
best_margin = margin_df.loc[best_margin_cat, "margin"]

selected_cat = df_scope["Kategori"].iloc[0] if selected else None

min_date = df_raw["Tanggal"].min()
max_date = df_raw["Tanggal"].max()
period = (
    f"{BULAN_PANJANG[min_date.month]} {min_date.year}"
    f" sampai {BULAN_PANJANG[max_date.month]} {max_date.year}"
)

scope_sales = df_scope["Penjualan"].sum()
scope_profit = df_scope["Profit"].sum()
scope_margin = scope_profit / scope_sales * 100 if scope_sales else 0
scope_qty = df_scope["Qty"].sum()
scope_trx = len(df_scope)
scope_avg = scope_sales / scope_trx if scope_trx else 0
share = scope_sales / total_sales * 100

period_short = (
    f"{BULAN[min_date.month]} {min_date.year} – {BULAN[max_date.month]} {max_date.year}"
)

if selected:
    relation = "di atas" if scope_margin >= overall_margin else "di bawah"
    insight_text = (
        f"{pretty_product(selected)} · {pct(share)} penjualan · margin {pct(scope_margin)} "
        f"({relation} rata-rata toko {pct(overall_margin)})"
    )
    tag_text = truncate(pretty_product(selected), 26)
    tag_class = "tag"
    highlight_label = "Margin produk"
    highlight_value = scope_margin
    highlight_name = truncate(pretty_product(selected), 24)
    highlight_foot = f"Kategori {pretty_cat(selected_cat)}"
    accent_good = scope_margin >= overall_margin
    accent_class = "card accent-card good" if accent_good else "card accent-card"
    alert_glyph = "✓" if accent_good else "!"
else:
    insight_text = (
        f"{pretty_cat(top_cat)} menggerakkan penjualan; "
        f"{pretty_cat(best_margin_cat)} menggerakkan margin."
    )
    tag_text = "Semua produk"
    tag_class = "tag tag-muted"
    highlight_label = "Peluang margin"
    highlight_value = best_margin
    highlight_name = pretty_cat(best_margin_cat)
    highlight_foot = "Tertinggi di kelompok teratas"
    accent_class = "card accent-card"
    alert_glyph = "!"

# ── gauge toko ───────────────────────────────────────────────────────────────
gauge_value = overall_margin
gauge_max = 40
gauge_frac = max(0.0, min(gauge_value / gauge_max, 1.0))
gauge_angle = math.radians(180 - gauge_frac * 180)
gauge_x = 100 + 60 * math.cos(gauge_angle)
gauge_y = 100 - 60 * math.sin(gauge_angle)
arc_len = math.pi * 80
seg_len = arc_len * gauge_frac
gauge_svg = f"""
<svg viewBox="0 0 200 148" role="img" aria-label="Margin toko {pct(gauge_value)}">
  <path d="M 20 100 A 80 80 0 0 1 180 100" fill="none" stroke="{TRACK}" stroke-width="16" stroke-linecap="round"/>
  <path d="M 20 100 A 80 80 0 0 1 180 100" fill="none" stroke="{GREEN}" stroke-width="16"
        stroke-linecap="round" stroke-dasharray="{seg_len:.2f} 999"/>
  <line x1="100" y1="100" x2="{gauge_x:.2f}" y2="{gauge_y:.2f}"
        stroke="{TEXT}" stroke-width="3" stroke-linecap="round"/>
  <circle cx="100" cy="100" r="5.5" fill="{TEXT}" stroke="{CARD}" stroke-width="2"/>
  <text x="20" y="126" text-anchor="middle" font-size="10" fill="{DIM}"
        font-family="Inter, sans-serif">0%</text>
  <text x="180" y="126" text-anchor="middle" font-size="10" fill="{DIM}"
        font-family="Inter, sans-serif">40%</text>
  <text x="100" y="127" text-anchor="middle" font-size="27" font-weight="650"
        fill="{TEXT}" font-family="Inter, sans-serif">{pct(gauge_value)}</text>
  <text x="100" y="142" text-anchor="middle" font-size="9" fill="{DIM}"
        font-family="Inter, sans-serif">dari penjualan</text>
</svg>
"""

# ── kategori teratas ─────────────────────────────────────────────────────────
top_cat_display = cat_sales.head(6).copy()
if selected_cat and selected_cat not in top_cat_display.index:
    top_cat_display = pd.concat([top_cat_display, cat_sales.loc[[selected_cat]]])

cat_rows = []
for cat, value in top_cat_display.items():
    row_class = "cat-row"
    dot_class = "cat-dot top" if cat == top_cat else "cat-dot"
    if selected_cat and cat == selected_cat:
        row_class += " sel"
        dot_class = "cat-dot sel"
    cat_rows.append(
        f'<div class="{row_class}">'
        f'<span class="cat-name"><span class="{dot_class}"></span>{esc(pretty_cat(cat))}</span>'
        f'<span class="cat-val">{rp_short(value)}</span>'
        f"</div>"
    )
cat_rows = "".join(cat_rows)

# ── tren bulanan: penjualan vs profit ───────────────────────────────────────
all_periods = pd.period_range(
    min_date.to_period("M"),
    max_date.to_period("M"),
    freq="M",
)
trend = (
    df_scope.groupby(df_scope["Tanggal"].dt.to_period("M"))[["Penjualan", "Profit"]]
    .sum()
    .reindex(all_periods, fill_value=0)
)
trend_labels = [f"{BULAN[p.month]} {str(p.year)[2:]}" for p in trend.index]
trend_ticks = trend_labels[::3]
trend_sales = (trend["Penjualan"] / 1_000_000).round(2)
trend_profit = (trend["Profit"] / 1_000_000).round(2)
peak_period = trend["Penjualan"].idxmax()
peak_value = trend["Penjualan"].max()
peak_label_long = f"{BULAN_PANJANG[peak_period.month]} {peak_period.year}"
trend_sub = f"Per bulan · puncak {peak_label_long} ({rp_short(peak_value)})"

fig_trend = go.Figure()
fig_trend.add_trace(
    go.Scatter(
        x=trend_labels,
        y=trend_sales,
        mode="lines",
        line=dict(color=CYAN, width=3),
        name="Penjualan",
        hovertemplate="Penjualan: Rp%{y:.1f} juta<extra></extra>",
    )
)
fig_trend.add_trace(
    go.Scatter(
        x=trend_labels,
        y=trend_profit,
        mode="lines",
        line=dict(color=YELLOW, width=3),
        name="Profit",
        hovertemplate="Profit: Rp%{y:.1f} juta<extra></extra>",
    )
)
fig_trend.update_layout(
    height=332,
    margin=dict(l=4, r=8, t=8, b=28),
    paper_bgcolor=CHART_BG,
    plot_bgcolor=CHART_BG,
    font=dict(family="Inter, sans-serif", color=MUTED, size=11.5),
    showlegend=False,
    hovermode="x unified",
    hoverlabel=dict(
        bgcolor=BG_DEEP,
        bordercolor=BORDER,
        font=dict(family="Inter, sans-serif", color=TEXT, size=12),
    ),
)
fig_trend.update_xaxes(
    showgrid=False,
    showline=False,
    automargin=True,
    tickangle=0,
    tickmode="array",
    tickvals=trend_ticks,
    ticks="",
    tickfont=dict(family="Inter, sans-serif", size=11, color=MUTED),
)
fig_trend.update_yaxes(
    showgrid=True,
    gridcolor=BORDER_SOFT,
    gridwidth=1,
    zeroline=False,
    showline=False,
    automargin=True,
    ticks="",
    rangemode="tozero",
    tickfont=dict(family="Inter, sans-serif", size=11, color=MUTED),
)

# ── margin kategori (bar HTML) ──────────────────────────────────────────────
margin_cats = cat_sales.head(8).index.tolist()
if selected_cat and selected_cat not in margin_cats:
    margin_cats.append(selected_cat)
margin_plot = margin_df.loc[margin_cats].sort_values("margin", ascending=False)
max_margin = margin_plot["margin"].max()
avg_left = overall_margin / max_margin * 100 if max_margin else 0

margin_rows = []
for cat, row in margin_plot.iterrows():
    row_class = "margin-row"
    if selected_cat and cat == selected_cat:
        row_class += " sel"
    fill_class = "green" if row["margin"] >= overall_margin else "coral"
    width = row["margin"] / max_margin * 100 if max_margin else 0
    margin_rows.append(
        f'<div class="{row_class}">'
        f'<span class="margin-name">{esc(pretty_cat(cat))}</span>'
        f'<span class="margin-track">'
        f'<span class="margin-fill {fill_class}" style="width:{width:.1f}%"></span>'
        f'<span class="margin-avg" style="left:{avg_left:.1f}%"></span>'
        f"</span>"
        f'<span class="margin-val">{pct(row["margin"])}</span>'
        f"</div>"
    )
margin_rows = "".join(margin_rows)
margin_note = (
    f"<b>{esc(pretty_cat(top_cat))}</b> {pct(top_margin)} · "
    f"<b>{esc(pretty_cat(best_margin_cat))}</b> {pct(best_margin)}. "
    "Bauran produk menentukan margin."
)

# ── produk terlaris ─────────────────────────────────────────────────────────
top_products = df_raw.groupby("Nama Barang")["Penjualan"].sum().nlargest(10).sort_values()
top_full = top_products.index.tolist()
top_pretty = [truncate(pretty_product(name), 24) for name in top_full]
if selected:
    top_colors = [YELLOW if name == selected else CYAN for name in top_full]
else:
    top_colors = [YELLOW if name == top_full[-1] else CYAN for name in top_full]
top_sub = (
    f"Terpilih: {truncate(pretty_product(selected), 26)} · klik batang lain"
    if selected
    else "Penjualan, juta rupiah · klik batang untuk detail"
)

fig_top = go.Figure(
    go.Bar(
        x=top_products.values,
        y=top_full,
        orientation="h",
        marker=dict(color=top_colors, cornerradius=4),
        text=[f"{v / 1_000_000:.1f}".replace(".", ",") for v in top_products.values],
        textposition="outside",
        textfont=dict(family="Inter, sans-serif", size=11, color=MUTED),
        cliponaxis=False,
        customdata=list(zip(top_pretty, [rp_short(v) for v in top_products.values])),
        hovertemplate="%{customdata[0]}<br>%{customdata[1]}<extra></extra>",
    )
)
fig_top.update_layout(
    height=332,
    margin=dict(l=4, r=10, t=0, b=0),
    paper_bgcolor=CHART_BG,
    plot_bgcolor=CHART_BG,
    font=dict(family="Inter, sans-serif", color=MUTED, size=11.5),
    showlegend=False,
    clickmode="event+select",
    bargap=0.38,
    hoverlabel=dict(
        bgcolor=BG_DEEP,
        bordercolor=BORDER,
        font=dict(family="Inter, sans-serif", color=TEXT, size=12),
    ),
)
fig_top.update_xaxes(visible=False, range=[0, top_products.max() * 1.32])
fig_top.update_yaxes(
    showgrid=False,
    showline=False,
    automargin=True,
    tickmode="array",
    tickvals=top_full,
    ticktext=top_pretty,
    ticks="",
    tickfont=dict(family="Inter, sans-serif", size=10.5, color=MUTED),
)

# ── header ──────────────────────────────────────────────────────────────────
st.markdown(
    f"""
    <div class="dash-top">
        <div class="dash-head">
            <div class="dash-kicker">Ringkasan penjualan</div>
            <div class="dash-title">{esc(insight_text)}</div>
        </div>
        <div class="dash-meta">
            <span class="period">{esc(period_short)}</span>
            <span class="{tag_class}">{esc(tag_text)}</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if selected:
    if st.button("Tampilkan semua produk", key="reset_scope"):
        st.session_state.selected_product = None
        st.session_state.chart_version += 1
        st.rerun()

# ── kartu atas ──────────────────────────────────────────────────────────────
st.markdown(
    f"""
    <div class="dash-grid">
        <div class="card">
            <div class="card-label">Penjualan</div>
            <div class="kpi-big">{rp_short(scope_sales)}</div>
            <div class="card-sub">Total periode</div>
            <div class="subcard">
                <div class="subcard-num">{num(scope_trx)}</div>
                <div class="subcard-label">transaksi</div>
                <div class="subcard-foot">Rata-rata {rp_short(scope_avg)} per transaksi</div>
            </div>
        </div>
        <div class="card">
            <div class="card-label">Profit</div>
            <div class="kpi-big">{rp_short(scope_profit)}</div>
            <div class="kpi-sub"><span class="dot green"></span>Margin {pct(scope_margin)}</div>
            <div class="thin-rule"></div>
            <div class="kpi-mid">{num(scope_qty)}</div>
            <div class="kpi-sub">item terjual</div>
            <div class="kpi-foot">{num(scope_trx)} transaksi · {rp_short(scope_avg)} rata-rata</div>
        </div>
        <div class="card gauge-card">
            <div class="card-label">Margin toko</div>
            <div class="gauge-wrap">{gauge_svg}</div>
            <div class="kpi-foot">Skala 0–40% · profit ÷ penjualan</div>
        </div>
        <div class="{accent_class}">
            <div class="card-label">{esc(highlight_label)}</div>
            <div class="kpi-big">{pct(highlight_value)}</div>
            <div class="kpi-sub">{esc(highlight_name)}</div>
            <div class="kpi-foot">{esc(highlight_foot)}</div>
            <div class="alert-badge">{alert_glyph}</div>
        </div>
        <div class="card cat-card">
            <div class="card-head">
                <span class="card-label">Kategori teratas</span>
                <span class="card-meta">Penjualan</span>
            </div>
            {cat_rows}
            <div class="card-note">{esc(pretty_cat(top_cat))} menopang {pct(top_share)} penjualan.</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── baris kedua ─────────────────────────────────────────────────────────────
col_chart, col_margin, col_products = st.columns([1.55, 1.05, 0.9], gap="small")

with col_chart:
    with st.container(key="card_trend"):
        st.markdown(
            f"""
            <div class="card-head">
                <div>
                    <div class="card-label">Penjualan vs profit</div>
                    <div class="chart-sub">{esc(trend_sub)}</div>
                </div>
                <div class="legend">
                    <span class="legend-item"><span class="legend-dot" style="background:{CYAN}"></span>Penjualan</span>
                    <span class="legend-item"><span class="legend-dot" style="background:{YELLOW}"></span>Profit</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(fig_trend, width="stretch", config={"displayModeBar": False})

with col_margin:
    with st.container(key="card_margin"):
        st.markdown(
            f"""
            <div class="card-head">
                <div>
                    <div class="card-label">Margin kategori</div>
                    <div class="chart-sub">Garis putus-putus = rata-rata {pct(overall_margin)}</div>
                </div>
            </div>
            {margin_rows}
            <div class="margin-legend">
                <span class="legend-item"><span class="dot green"></span>≥ rata-rata</span>
                <span class="legend-item"><span class="dot coral"></span>&lt; rata-rata</span>
            </div>
            <div class="card-note">{margin_note}</div>
            """,
            unsafe_allow_html=True,
        )

with col_products:
    with st.container(key="card_products"):
        st.markdown(
            f"""
            <div class="card-head">
                <div>
                    <div class="card-label">Produk terlaris</div>
                    <div class="chart-sub">{esc(top_sub)}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        chart_key = f"top10_{st.session_state.chart_version}"
        event = st.plotly_chart(
            fig_top,
            width="stretch",
            config={"displayModeBar": False},
            on_select="rerun",
            key=chart_key,
        )

if event and event.get("selection", {}).get("points"):
    clicked = event["selection"]["points"][0].get("y")
    if clicked and clicked != st.session_state.selected_product:
        st.session_state.selected_product = clicked
        st.rerun()

with st.expander("Tentang data dan definisi"):
    st.markdown(
        f"""
Periode data {period}. Sumbernya `Tokokita.xlsx` dengan {num(len(df_raw))} baris dan
{num(df_raw['Nama Barang'].nunique())} nama produk.

- Penjualan adalah total nilai jual dalam rupiah.
- Profit adalah penjualan dikurangi pembelian.
- Margin adalah profit dibagi penjualan.
- Satu baris data dihitung sebagai satu transaksi.
- Data harian sangat renggang, jadi tren disajikan per bulan agar tidak menyesatkan.
- Klik salah satu batang pada kartu produk terlaris untuk melihat detail produk.
"""
    )

st.markdown(
    f"""
    <div class="dash-bottom">
        <div class="brand">
            <span class="brand-mark">T</span>
            <span>Tokokita</span>
            <span class="brand-sep">/</span>
            <span class="brand-sub">Ringkasan penjualan</span>
        </div>
        <div class="bottom-meta">Sumber: Tokokita.xlsx · {esc(period_short)} · {num(len(df_raw))} transaksi</div>
    </div>
    """,
    unsafe_allow_html=True,
)
