from __future__ import annotations

from collections import Counter
from html import escape
from itertools import combinations
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Market Basket Analytics | Proyek 2 BI",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded",
)

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = REPO_ROOT / "data" / "processed" / "proyek2"


def inject_styles() -> None:
    """Inject dark monochrome glassmorphic CSS inspired by the Vision UI reference."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        }
        .stApp {
            background: radial-gradient(circle at 15% 10%, #1c1e24 0%, #121316 55%, #0d0e11 100%);
            color: #f3f4f6;
        }
        .block-container {
            padding-top: 1.25rem;
            padding-bottom: 2.5rem;
            max-width: 1480px;
        }
        [data-testid="stSidebar"] {
            background: #1a1c21;
            border-right: 1px solid rgba(255, 255, 255, 0.06);
        }
        [data-testid="stSidebar"] .block-container {
            padding-top: 1.5rem;
        }
        header[data-testid="stHeader"] {
            background: transparent;
        }

        /* Sidebar brand */
        .brand-row {
            display: flex;
            align-items: center;
            gap: 11px;
            padding: 4px 4px 18px 4px;
            margin-bottom: 10px;
            border-bottom: 1px solid rgba(255,255,255,0.06);
        }
        .brand-icon {
            width: 30px;
            height: 30px;
            border-radius: 9px;
            background: linear-gradient(145deg, #ffffff 0%, #9ca3af 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            color: #111317;
            font-weight: 800;
            font-size: 14px;
            box-shadow: 0 4px 14px rgba(255,255,255,0.14);
            flex-shrink: 0;
        }
        .brand-title {
            font-size: 15px;
            font-weight: 700;
            letter-spacing: -0.01em;
            color: #f9fafb;
            line-height: 1.2;
        }
        .brand-sub {
            font-size: 11px;
            color: #8b92a1;
            font-weight: 500;
        }

        /* Sidebar radio as Vision nav pills */
        [data-testid="stSidebar"] div[role="radiogroup"] {
            gap: 6px;
        }
        [data-testid="stSidebar"] div[role="radiogroup"] label {
            background: transparent;
            border-radius: 12px;
            padding: 9px 12px;
            border: 1px solid transparent;
            transition: all 0.15s ease;
        }
        [data-testid="stSidebar"] div[role="radiogroup"] label:hover {
            background: rgba(255, 255, 255, 0.05);
        }
        [data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
            background: #ffffff !important;
            color: #111317 !important;
            box-shadow: 0 6px 20px rgba(0, 0, 0, 0.35);
        }
        [data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) *,
        [data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p,
        [data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) span,
        [data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) div {
            color: #111317 !important;
            font-weight: 700 !important;
        }
        [data-testid="stSidebar"] div[role="radiogroup"] label p {
            font-size: 13.5px;
            color: #b7becb;
            font-weight: 500;
        }
        [data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {
            display: none;
        }

        /* Sidebar multiselect tags: dark slate pill with crisp light text */
        section[data-testid="stSidebar"] span[data-baseweb="tag"],
        [data-baseweb="tag"] {
            background: #2b2f3a !important;
            background-color: #2b2f3a !important;
            border: 1px solid rgba(255, 255, 255, 0.18) !important;
            border-radius: 8px !important;
            color: #f3f4f6 !important;
        }
        section[data-testid="stSidebar"] span[data-baseweb="tag"] *,
        [data-baseweb="tag"] * {
            color: #f3f4f6 !important;
            fill: #f3f4f6 !important;
        }

        .side-section {
            font-size: 11px;
            text-transform: uppercase;
            letter-spacing: 0.12em;
            color: #6b7280;
            font-weight: 700;
            margin: 18px 0 8px 2px;
        }

        /* Top bar */
        .date-pill {
            background: #23262d;
            border: 1px solid rgba(255,255,255,0.08);
            color: #d1d5db;
            padding: 9px 16px;
            border-radius: 12px;
            font-size: 12.5px;
            font-weight: 600;
            text-align: center;
            white-space: nowrap;
        }

        /* Hero card */
        .hero-card {
            position: relative;
            overflow: hidden;
            background: radial-gradient(circle at 82% 28%, rgba(255,255,255,0.08) 0%, rgba(255,255,255,0) 46%),
                        linear-gradient(145deg, #16181e 0%, #0d0e12 100%);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 22px;
            padding: 26px 28px 22px 28px;
            box-shadow: 0 20px 45px rgba(0, 0, 0, 0.45);
            min-height: 282px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }
        .hero-orb {
            position: absolute;
            top: -26px;
            right: 26px;
            width: 175px;
            height: 175px;
            border-radius: 50%;
            background: radial-gradient(circle at 32% 28%, #525763 0%, #1c1e24 38%, #07080a 78%, #000000 100%);
            box-shadow: inset -14px -18px 34px rgba(0,0,0,0.85),
                        inset 6px 8px 18px rgba(255,255,255,0.22),
                        0 20px 40px rgba(0,0,0,0.65);
            opacity: 0.92;
            pointer-events: none;
        }
        .hero-eyebrow {
            font-size: 13px;
            font-weight: 600;
            color: #9ca3af;
            letter-spacing: 0.02em;
            margin-bottom: 6px;
            position: relative;
            z-index: 2;
        }
        .hero-title {
            font-size: 27px;
            font-weight: 800;
            color: #ffffff;
            letter-spacing: -0.02em;
            line-height: 1.22;
            max-width: 72%;
            margin-bottom: 20px;
            position: relative;
            z-index: 2;
        }
        .kpi-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 14px;
            position: relative;
            z-index: 2;
        }
        .kpi-subcard {
            background: linear-gradient(155deg, rgba(40,43,52,0.86) 0%, rgba(20,22,27,0.92) 100%);
            border: 1px solid rgba(255, 255, 255, 0.09);
            border-radius: 16px;
            padding: 16px 18px;
            backdrop-filter: blur(10px);
        }
        .kpi-head {
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 0.08em;
            color: #9ca3af;
            text-transform: uppercase;
            margin-bottom: 8px;
        }
        .kpi-dot {
            width: 20px;
            height: 20px;
            border-radius: 50%;
            background: rgba(255,255,255,0.1);
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-size: 11px;
            color: #e5e7eb;
        }
        .kpi-val {
            font-size: 25px;
            font-weight: 800;
            color: #ffffff;
            letter-spacing: -0.02em;
            line-height: 1.15;
        }
        .kpi-sub {
            font-size: 11.5px;
            color: #9ca3af;
            margin-top: 5px;
            font-weight: 500;
        }

        /* Ring card (right top) */
        .ring-card {
            background: linear-gradient(160deg, #1b1d23 0%, #121318 100%);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 22px;
            padding: 22px 22px 18px 22px;
            box-shadow: 0 20px 45px rgba(0, 0, 0, 0.42);
            min-height: 282px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: space-between;
            text-align: center;
        }
        .ring-title {
            width: 100%;
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 14px;
            font-weight: 700;
            color: #f3f4f6;
        }
        .ring-wrap {
            position: relative;
            width: 148px;
            height: 148px;
            display: flex;
            align-items: center;
            justify-content: center;
            margin: 6px 0;
        }
        .ring-pct {
            position: absolute;
            font-size: 28px;
            font-weight: 800;
            color: #ffffff;
            letter-spacing: -0.02em;
        }
        .ring-caption {
            font-size: 12px;
            color: #9ca3af;
            line-height: 1.4;
        }

        /* Generic dark panel */
        .dark-panel {
            background: #1a1c22;
            border: 1px solid rgba(255, 255, 255, 0.07);
            border-radius: 20px;
            padding: 18px 20px;
            box-shadow: 0 14px 32px rgba(0, 0, 0, 0.28);
        }
        .panel-head {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 12px;
        }
        .panel-title {
            font-size: 15px;
            font-weight: 700;
            color: #f3f4f6;
        }
        .panel-sub {
            font-size: 12px;
            color: #8b92a1;
        }

        /* Vision table */
        .vision-table-wrap {
            overflow-x: auto;
        }
        table.vision-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 12.5px;
        }
        table.vision-table th {
            text-align: left;
            color: #7d8594;
            font-weight: 600;
            font-size: 11.5px;
            padding: 8px 10px 12px 10px;
            border-bottom: 1px solid rgba(255,255,255,0.07);
        }
        table.vision-table td {
            padding: 11px 10px;
            color: #e5e7eb;
            border-bottom: 1px solid rgba(255,255,255,0.04);
            vertical-align: middle;
        }
        table.vision-table tr:hover td {
            background: rgba(255,255,255,0.025);
        }
        .pill {
            display: inline-block;
            padding: 4px 10px;
            border-radius: 8px;
            font-size: 11px;
            font-weight: 700;
            white-space: nowrap;
        }
        .pill-teal { background: rgba(45, 212, 191, 0.14); color: #5eead4; border: 1px solid rgba(45, 212, 191, 0.28); }
        .pill-slate { background: rgba(148, 163, 184, 0.14); color: #cbd5e1; border: 1px solid rgba(148, 163, 184, 0.24); }
        .pill-coral { background: rgba(248, 113, 113, 0.14); color: #fca5a5; border: 1px solid rgba(248, 113, 113, 0.24); }
        .pill-neutral { background: rgba(255, 255, 255, 0.08); color: #d1d5db; border: 1px solid rgba(255, 255, 255, 0.14); }

        /* History / Ranking cards */
        .hist-item {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 10px;
            padding: 10px 12px;
            border-radius: 14px;
            background: rgba(255,255,255,0.025);
            border: 1px solid rgba(255,255,255,0.05);
            margin-bottom: 9px;
        }
        .hist-left {
            display: flex;
            align-items: center;
            gap: 11px;
            min-width: 0;
        }
        .hist-avatar {
            width: 36px;
            height: 36px;
            border-radius: 11px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 800;
            font-size: 12px;
            color: #ffffff;
            flex-shrink: 0;
        }
        .hist-name {
            font-size: 13px;
            font-weight: 700;
            color: #f3f4f6;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }
        .hist-meta {
            font-size: 11px;
            color: #8b92a1;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }
        .hist-badge {
            background: #2dd4bf;
            color: #062823;
            font-weight: 800;
            font-size: 11.5px;
            padding: 5px 10px;
            border-radius: 9px;
            white-space: nowrap;
            flex-shrink: 0;
        }

        /* Insight cards */
        .insight-card {
            background: linear-gradient(155deg, #1d2027 0%, #15171c 100%);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-left: 4px solid #2dd4bf;
            border-radius: 14px;
            padding: 15px 18px;
            margin-bottom: 10px;
        }
        .insight-card h4 {
            margin: 0 0 6px 0;
            font-size: 14px;
            font-weight: 700;
            color: #f9fafb;
        }
        .insight-card p {
            margin: 0;
            font-size: 12.5px;
            color: #b7becb;
            line-height: 1.5;
        }

        /* Plotly container polish */
        .stPlotlyChart {
            background: #1a1c22;
            border: 1px solid rgba(255,255,255,0.07);
            border-radius: 20px;
            padding: 10px 12px 4px 12px;
        }

        @media (max-width: 900px) {
            .hero-title { max-width: 100%; font-size: 22px; }
            .hero-orb { display: none; }
            .kpi-grid { grid-template-columns: 1fr; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data(show_spinner=False)
def load_processed_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load cleaned Proyek 2 datasets and precomputed MBA rules."""
    tx = pd.read_csv(DATA_DIR / "transactions_clean.csv")
    items = pd.read_csv(DATA_DIR / "transaction_items_clean.csv")
    products = pd.read_csv(DATA_DIR / "products_clean.csv")
    rules = pd.read_csv(DATA_DIR / "mba_association_rules.csv")

    tx["TransactionDate"] = pd.to_datetime(tx["TransactionDate"])
    items["Date"] = pd.to_datetime(items["Date"])
    return tx, items, products, rules


@st.cache_data(show_spinner=False)
def compute_mba_rules(
    receipt_products_df: pd.DataFrame,
    total_receipts: int,
    min_pair_receipts: int,
) -> pd.DataFrame:
    """Compute pairwise association rules (Support, Confidence, Lift) from filtered receipt items."""
    if total_receipts == 0 or receipt_products_df.empty:
        return pd.DataFrame()

    dedup = receipt_products_df[
        ["ReceiptNumber", "ProductKey", "ProductLabel", "Category"]
    ].drop_duplicates(["ReceiptNumber", "ProductKey"])

    item_counts = Counter(dedup["ProductKey"].tolist())
    meta = (
        dedup[["ProductKey", "ProductLabel", "Category"]]
        .drop_duplicates("ProductKey")
        .set_index("ProductKey")
        .to_dict("index")
    )

    pair_counts: Counter[tuple[int, int]] = Counter()
    for _, grp in dedup.groupby("ReceiptNumber", sort=False):
        keys = sorted(grp["ProductKey"].tolist())
        if len(keys) >= 2:
            for a, b in combinations(keys, 2):
                pair_counts[(a, b)] += 1

    rows = []
    for (a, b), pair_n in pair_counts.items():
        if pair_n < min_pair_receipts:
            continue
        sup_a = item_counts[a] / total_receipts
        sup_b = item_counts[b] / total_receipts
        sup_ab = pair_n / total_receipts

        for ant, con, sup_ant, sup_con in ((a, b, sup_a, sup_b), (b, a, sup_b, sup_a)):
            conf = sup_ab / sup_ant if sup_ant > 0 else 0.0
            lift = conf / sup_con if sup_con > 0 else 0.0
            rows.append(
                {
                    "AntecedentProductKey": ant,
                    "Antecedent": meta[ant]["ProductLabel"],
                    "AntecedentCategory": meta[ant]["Category"],
                    "ConsequentProductKey": con,
                    "Consequent": meta[con]["ProductLabel"],
                    "ConsequentCategory": meta[con]["Category"],
                    "PairReceipts": pair_n,
                    "Support": sup_ab,
                    "Confidence": conf,
                    "Lift": lift,
                }
            )

    if not rows:
        return pd.DataFrame()

    out = pd.DataFrame(rows).sort_values(
        by=["Lift", "Confidence", "PairReceipts", "Antecedent", "Consequent"],
        ascending=[False, False, False, True, True],
    )
    out.insert(0, "RuleRank", range(1, len(out) + 1))
    return out.reset_index(drop=True)


def fmt_rp(value: float) -> str:
    """Format number as Indonesian Rupiah without decimals."""
    return f"Rp {value:,.0f}".replace(",", ".")


def fmt_compact_rp(value: float) -> str:
    """Format large Rupiah values concisely (jt / M)."""
    if value >= 1_000_000_000:
        return f"Rp {value / 1_000_000_000:,.2f} M".replace(",", ".")
    if value >= 1_000_000:
        return f"Rp {value / 1_000_000:,.1f} jt".replace(",", ".")
    return fmt_rp(value)


def style_plotly(fig: go.Figure, height: int = 330) -> go.Figure:
    """Apply consistent dark charcoal styling to Plotly figures."""
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=14, r=14, t=42, b=14),
        font=dict(family="Plus Jakarta Sans, sans-serif", color="#d1d5db", size=12),
        title_font=dict(size=15, color="#f3f4f6"),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor="rgba(0,0,0,0)",
        ),
        xaxis=dict(gridcolor="rgba(255,255,255,0.06)", zerolinecolor="rgba(255,255,255,0.08)"),
        yaxis=dict(gridcolor="rgba(255,255,255,0.06)", zerolinecolor="rgba(255,255,255,0.08)"),
    )
    return fig


def toggle_active_page() -> None:
    """Switch between Business Overview and Market Basket Insights via button callback."""
    current = st.session_state.get("active_page", "1. Business Overview")
    st.session_state["active_page"] = (
        "2. Market Basket Insights"
        if str(current).startswith("1.")
        else "1. Business Overview"
    )


def render_hero_and_ring(tx_filtered: pd.DataFrame, current_page: str) -> None:
    """Render the top bento row: Hero card + percentage-only Multi-Item ring card."""
    total_sales = float(tx_filtered["TotalAmount"].sum())
    total_tx = int(len(tx_filtered))
    active_days = max(int(tx_filtered["TransactionDate"].nunique()), 1)
    sales_per_day = total_sales / active_days
    tx_per_day = total_tx / active_days

    multi_tx = int((tx_filtered["TotalItem"] >= 2).sum())
    multi_pct = (multi_tx / total_tx * 100.0) if total_tx > 0 else 0.0

    radius = 58
    circumference = 2 * 3.14159265 * radius
    dash_filled = circumference * min(max(multi_pct / 100.0, 0.0), 1.0)

    col_hero, col_ring = st.columns([2.15, 1.0], gap="medium")

    with col_hero:
        st.markdown(
            f"""
            <div class="hero-card">
                <div class="hero-orb"></div>
                <div>
                    <div class="hero-eyebrow">Market Basket</div>
                    <div class="hero-title">Penjualan Kopi di Berbagai Cabang Coffeeshop</div>
                </div>
                <div class="kpi-grid">
                    <div class="kpi-subcard">
                        <div class="kpi-head"><span class="kpi-dot">Rp</span>TOTAL PENJUALAN</div>
                        <div class="kpi-val">{fmt_compact_rp(total_sales)}</div>
                        <div class="kpi-sub">{fmt_rp(sales_per_day)} / Hari ({active_days} hari aktif)</div>
                    </div>
                    <div class="kpi-subcard">
                        <div class="kpi-head"><span class="kpi-dot">🧾</span>TOTAL TRANSAKSI</div>
                        <div class="kpi-val">{total_tx:,}</div>
                        <div class="kpi-sub">{tx_per_day:,.1f} Struk / Hari · {tx_filtered['Outlet'].nunique()} Cabang</div>
                    </div>
                </div>
            </div>
            """.replace(",", "."),
            unsafe_allow_html=True,
        )

    with col_ring:
        st.markdown(
            f"""
            <div class="ring-card">
                <div class="ring-title">
                    <span>Multi-Item Basket</span>
                    <span style="color:#6b7280;">•••</span>
                </div>
                <div class="ring-wrap">
                    <svg width="148" height="148" viewBox="0 0 148 148">
                        <circle cx="74" cy="74" r="{radius}" fill="none"
                                stroke="rgba(255,255,255,0.12)" stroke-width="14" />
                        <circle cx="74" cy="74" r="{radius}" fill="none"
                                stroke="#ffffff" stroke-width="14" stroke-linecap="round"
                                stroke-dasharray="{dash_filled:.2f} {circumference:.2f}"
                                transform="rotate(-90 74 74)" />
                    </svg>
                    <div class="ring-pct">{multi_pct:.1f}%</div>
                </div>
                <div class="ring-caption">Proporsi struk berisi ≥2 item</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        btn_label = "Lihat Analisis Market Basket →" if current_page == "overview" else "← Kembali ke Business Overview"
        st.button(
            btn_label,
            use_container_width=True,
            key="hero_switch_btn",
            on_click=toggle_active_page,
        )


def render_overview_page(
    tx_filtered: pd.DataFrame,
    items_filtered: pd.DataFrame,
    search_query: str,
) -> None:
    """Render Halaman 1: Business Overview."""
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    c_trend, c_comp = st.columns([1.45, 1.0], gap="medium")
    with c_trend:
        granularity = st.radio(
            "Granularitas Tren",
            ["Harian", "Mingguan", "Bulanan"],
            horizontal=True,
            label_visibility="collapsed",
        )
        freq_map = {"Harian": "D", "Mingguan": "W-MON", "Bulanan": "MS"}
        trend_df = (
            tx_filtered.set_index("TransactionDate")
            .groupby([pd.Grouper(freq=freq_map[granularity]), "Outlet"])["TotalAmount"]
            .sum()
            .reset_index()
        )
        fig_trend = px.line(
            trend_df,
            x="TransactionDate",
            y="TotalAmount",
            color="Outlet",
            title=f"Tren Penjualan {granularity} per Cabang (Tidak Bertumpuk)",
            color_discrete_sequence=["#ffffff", "#2dd4bf", "#94a3b8"],
        )
        fig_trend.update_traces(line=dict(width=2.2))
        fig_trend.update_layout(xaxis_title="", yaxis_title="Penjualan (Rp)")
        st.plotly_chart(style_plotly(fig_trend, height=330), use_container_width=True)

    with c_comp:
        view_mode = st.radio(
            "Perbandingan",
            ["Per Kategori", "Per Jam Sibuk"],
            horizontal=True,
            label_visibility="collapsed",
        )
        if view_mode == "Per Kategori":
            cat_df = (
                items_filtered.groupby("Category", as_index=False)
                .agg(ItemTerjual=("ReceiptNumber", "count"))
                .sort_values("ItemTerjual", ascending=True)
            )
            fig_comp = px.bar(
                cat_df,
                x="ItemTerjual",
                y="Category",
                orientation="h",
                title="Volume Item Terjual per Kategori",
                color="ItemTerjual",
                color_continuous_scale=["#374151", "#2dd4bf", "#ffffff"],
            )
            fig_comp.update_layout(coloraxis_showscale=False, xaxis_title="Jumlah Item", yaxis_title="")
        else:
            hour_df = (
                tx_filtered.groupby("Hour", as_index=False)
                .agg(Transaksi=("ReceiptNumber", "count"))
                .sort_values("Hour")
            )
            fig_comp = px.bar(
                hour_df,
                x="Hour",
                y="Transaksi",
                title="Distribusi Transaksi per Jam Operasional",
                color="Transaksi",
                color_continuous_scale=["#374151", "#2dd4bf", "#ffffff"],
            )
            fig_comp.update_layout(coloraxis_showscale=False, xaxis_title="Jam", yaxis_title="Jumlah Struk")
        st.plotly_chart(style_plotly(fig_comp, height=330), use_container_width=True)

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    col_tbl, col_hist = st.columns([2.05, 1.0], gap="medium")
    with col_tbl:
        tbl_source = tx_filtered
        if search_query:
            q = search_query.lower()
            tbl_source = tbl_source[
                tbl_source["Items"].str.lower().str.contains(q, na=False)
                | tbl_source["ReceiptNumber"].str.lower().str.contains(q, na=False)
                | tbl_source["Outlet"].str.lower().str.contains(q, na=False)
            ]
        latest = tbl_source.sort_values(["Date", "Time"], ascending=False).head(8)

        rows_html = []
        for _, row in latest.iterrows():
            pay = str(row["PaymentMethod"])
            pay_cls = "pill-teal" if pay == "BCA" else ("pill-slate" if pay == "Cash" else "pill-coral")
            basket_cls = "pill-teal" if int(row["TotalItem"]) >= 2 else "pill-neutral"
            basket_lbl = f"{int(row['TotalItem'])} Item"
            items_txt = escape(str(row["Items"]))
            if len(items_txt) > 42:
                items_txt = items_txt[:39] + "..."
            rows_html.append(
                f"<tr>"
                f"<td><b>{escape(str(row['ReceiptNumber']))}</b></td>"
                f"<td>{escape(str(row['Outlet']))}</td>"
                f"<td>{items_txt}</td>"
                f"<td>{escape(str(row['Date']))} {escape(str(row['Time'])[:5])}</td>"
                f"<td><b>{fmt_rp(float(row['TotalAmount']))}</b></td>"
                f"<td><span class='pill {pay_cls}'>{escape(pay)}</span></td>"
                f"<td><span class='pill {basket_cls}'>{basket_lbl}</span></td>"
                f"</tr>"
            )

        body_html = "".join(rows_html) if rows_html else "<tr><td colspan='7'>Tidak ada transaksi yang cocok.</td></tr>"
        st.markdown(
            f"""
            <div class="dark-panel">
                <div class="panel-head">
                    <div>
                        <div class="panel-title">Transaksi Terbaru</div>
                        <div class="panel-sub">Menampilkan 8 transaksi terakhir sesuai filter</div>
                    </div>
                    <span class="pill pill-neutral">{len(tbl_source):,} struk</span>
                </div>
                <div class="vision-table-wrap">
                    <table class="vision-table">
                        <thead>
                            <tr>
                                <th>No. Struk</th>
                                <th>Cabang</th>
                                <th>Menu</th>
                                <th>Waktu</th>
                                <th>Total</th>
                                <th>Bayar</th>
                                <th>Keranjang</th>
                            </tr>
                        </thead>
                        <tbody>{body_html}</tbody>
                    </table>
                </div>
            </div>
            """.replace(",", "."),
            unsafe_allow_html=True,
        )

    with col_hist:
        outlet_summary = (
            tx_filtered.groupby("Outlet", as_index=False)
            .agg(Penjualan=("TotalAmount", "sum"), Struk=("ReceiptNumber", "count"))
            .sort_values("Penjualan", ascending=False)
        )
        top_products = (
            items_filtered.groupby(["ProductLabel", "Category"], as_index=False)
            .agg(Terjual=("ReceiptNumber", "count"))
            .sort_values("Terjual", ascending=False)
            .head(3)
        )

        gradients = [
            "linear-gradient(135deg,#2dd4bf,#0f766e)",
            "linear-gradient(135deg,#64748b,#334155)",
            "linear-gradient(135deg,#94a3b8,#475569)",
            "linear-gradient(135deg,#14b8a6,#115e59)",
        ]
        cards_html = []
        for idx, (_, r) in enumerate(outlet_summary.iterrows()):
            grad = gradients[idx % len(gradients)]
            cards_html.append(
                f'<div class="hist-item">'
                f'<div class="hist-left">'
                f'<div class="hist-avatar" style="background:{grad}">{escape(str(r["Outlet"])[-2:])}</div>'
                f'<div style="min-width:0">'
                f'<div class="hist-name">{escape(str(r["Outlet"]))}</div>'
                f'<div class="hist-meta">{int(r["Struk"]):,} transaksi</div>'
                f'</div></div>'
                f'<div class="hist-badge">{fmt_compact_rp(float(r["Penjualan"]))}</div>'
                f'</div>'.replace(",", ".")
            )

        for idx, (_, r) in enumerate(top_products.iterrows()):
            grad = gradients[(idx + 1) % len(gradients)]
            cards_html.append(
                f'<div class="hist-item">'
                f'<div class="hist-left">'
                f'<div class="hist-avatar" style="background:{grad}">#{idx+1}</div>'
                f'<div style="min-width:0">'
                f'<div class="hist-name">{escape(str(r["ProductLabel"]))}</div>'
                f'<div class="hist-meta">Top Menu · {escape(str(r["Category"]))}</div>'
                f'</div></div>'
                f'<div class="hist-badge">{int(r["Terjual"]):,} cup</div>'
                f'</div>'.replace(",", ".")
            )

        st.markdown(
            f'<div class="dark-panel">'
            f'<div class="panel-head"><div>'
            f'<div class="panel-title">Ringkasan Cabang & Top Menu</div>'
            f'<div class="panel-sub">Kontribusi cabang dan produk terlaris</div>'
            f'</div></div>'
            f'{"".join(cards_html)}'
            f'</div>',
            unsafe_allow_html=True,
        )


def render_mba_page(
    tx_filtered: pd.DataFrame,
    items_filtered: pd.DataFrame,
    precomputed_rules: pd.DataFrame,
    is_full_dataset: bool,
    search_query: str,
) -> None:
    """Render Halaman 2: Market Basket Analytics & Insights."""
    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    c1, c2, c3 = st.columns([1.1, 1.1, 1.0])
    with c1:
        min_pair = st.slider("Minimum Struk Pasangan", min_value=2, max_value=15, value=5, step=1)
    with c2:
        sort_by = st.selectbox("Urutkan Aturan Berdasarkan", ["Lift", "Confidence", "PairReceipts", "Support"])
    with c3:
        cross_cat = st.toggle("Hanya Pasangan Lintas Kategori", value=False)

    if is_full_dataset and min_pair == 5:
        rules = precomputed_rules.copy()
    else:
        rules = compute_mba_rules(items_filtered, len(tx_filtered), min_pair)

    if not rules.empty and cross_cat:
        rules = rules[rules["AntecedentCategory"] != rules["ConsequentCategory"]].copy()

    if not rules.empty and search_query:
        q = search_query.lower()
        rules = rules[
            rules["Antecedent"].str.lower().str.contains(q, na=False)
            | rules["Consequent"].str.lower().str.contains(q, na=False)
        ].copy()

    if not rules.empty:
        rules = rules.sort_values(by=[sort_by, "PairReceipts"], ascending=[False, False]).reset_index(drop=True)
        rules["RuleRank"] = range(1, len(rules) + 1)

    c_left, c_right = st.columns([1.35, 1.0], gap="medium")
    with c_left:
        if rules.empty:
            st.info("Tidak ada aturan asosiasi yang memenuhi threshold saat ini. Coba turunkan Minimum Struk Pasangan.")
        else:
            top_bar = rules.head(12).copy()
            top_bar["RuleLabel"] = top_bar["Antecedent"] + " → " + top_bar["Consequent"]
            top_bar = top_bar.iloc[::-1]
            metric_col = sort_by
            metric_label = {
                "Lift": "Lift",
                "Confidence": "Confidence",
                "PairReceipts": "Jumlah Struk Pasangan",
                "Support": "Support",
            }[metric_col]
            fig_rules = px.bar(
                top_bar,
                x=metric_col,
                y="RuleLabel",
                orientation="h",
                color="Lift",
                text=top_bar[metric_col].map(
                    lambda v: (
                        f"{v:.3f}"
                        if metric_col == "Lift"
                        else (
                            f"{v * 100:.2f}%"
                            if metric_col == "Confidence"
                            else (f"{v * 100:.4f}%" if metric_col == "Support" else f"{int(v)}")
                        )
                    )
                ),
                hover_data={
                    "PairReceipts": True,
                    "Support": ":.6f",
                    "Confidence": ":.4f",
                    "Lift": ":.3f",
                },
                title=f"Top 12 Aturan Asosiasi Berdasarkan {metric_label}",
                color_continuous_scale=["#374151", "#2dd4bf", "#ffffff"],
            )
            fig_rules.update_traces(textposition="outside", cliponaxis=False)
            if metric_col == "Lift":
                fig_rules.add_vline(
                    x=1.0,
                    line_dash="dash",
                    line_color="rgba(255,255,255,0.45)",
                    annotation_text="Lift = 1",
                    annotation_position="top",
                )
            fig_rules = style_plotly(fig_rules, height=360)
            fig_rules.update_layout(
                coloraxis_showscale=False,
                xaxis_title=metric_label,
                yaxis_title="",
                margin=dict(l=14, r=46, t=46, b=14),
            )
            st.plotly_chart(fig_rules, use_container_width=True)

    with c_right:
        right_mode = st.radio(
            "Visualisasi Kanan",
            ["Matriks Kategori", "Multi-Item per Cabang"],
            horizontal=True,
            label_visibility="collapsed",
        )
        if right_mode == "Matriks Kategori" and not rules.empty:
            cat_mat = (
                rules.groupby(["AntecedentCategory", "ConsequentCategory"], as_index=False)["PairReceipts"]
                .sum()
                .pivot(index="AntecedentCategory", columns="ConsequentCategory", values="PairReceipts")
                .fillna(0)
            )
            fig_heat = px.imshow(
                cat_mat,
                text_auto=True,
                aspect="auto",
                title="Heatmap Pasangan Antar Kategori (Total Struk)",
                color_continuous_scale=["#1a1c22", "#115e59", "#2dd4bf", "#ffffff"],
            )
            fig_heat = style_plotly(fig_heat, height=320)
            fig_heat.update_layout(
                coloraxis_showscale=False,
                xaxis_title="Kategori Y (Consequent)",
                yaxis_title="Kategori X (Antecedent)",
                margin=dict(l=16, r=32, t=42, b=32),
            )
            fig_heat.update_xaxes(tickangle=-25)
            st.plotly_chart(fig_heat, use_container_width=True)
        else:
            outlet_basket = (
                tx_filtered.assign(IsMulti=(tx_filtered["TotalItem"] >= 2).astype(int))
                .groupby("Outlet", as_index=False)
                .agg(Total=("ReceiptNumber", "count"), Multi=("IsMulti", "sum"))
            )
            outlet_basket["MultiRatePct"] = outlet_basket["Multi"] / outlet_basket["Total"] * 100
            outlet_sorted = outlet_basket.sort_values("MultiRatePct", ascending=False)
            fig_outlet_mba = px.bar(
                outlet_sorted,
                x="Outlet",
                y="MultiRatePct",
                title="Rasio Keranjang Multi-Item per Cabang (%)",
                text=outlet_sorted["MultiRatePct"].map(lambda v: f"{v:.1f}%"),
                color="MultiRatePct",
                color_continuous_scale=["#374151", "#2dd4bf", "#ffffff"],
            )
            fig_outlet_mba.update_layout(coloraxis_showscale=False, xaxis_title="Cabang", yaxis_title="Multi-Item Rate (%)")
            st.plotly_chart(style_plotly(fig_outlet_mba, height=320), use_container_width=True)

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    col_tbl, col_cards = st.columns([2.05, 1.0], gap="medium")
    with col_tbl:
        if rules.empty:
            st.warning("Belum ada aturan asosiasi untuk ditampilkan pada tabel.")
        else:
            top_rules = rules.head(10)
            rows_html = []
            for _, r in top_rules.iterrows():
                lift_val = float(r["Lift"])
                lift_cls = "pill-teal" if lift_val >= 1.0 else ("pill-slate" if lift_val >= 0.85 else "pill-neutral")
                rows_html.append(
                    f"<tr>"
                    f"<td><b>#{int(r['RuleRank'])}</b></td>"
                    f"<td>{escape(str(r['Antecedent']))}</td>"
                    f"<td>{escape(str(r['Consequent']))}</td>"
                    f"<td>{escape(str(r['AntecedentCategory']))} → {escape(str(r['ConsequentCategory']))}</td>"
                    f"<td><b>{int(r['PairReceipts'])}</b></td>"
                    f"<td>{float(r['Support']) * 100:.4f}%</td>"
                    f"<td>{float(r['Confidence']) * 100:.2f}%</td>"
                    f"<td><span class='pill {lift_cls}'>{lift_val:.3f}</span></td>"
                    f"</tr>"
                )
            st.markdown(
                f"""
                <div class="dark-panel">
                    <div class="panel-head">
                        <div>
                            <div class="panel-title">Tabel Aturan Asosiasi (Antecedent → Consequent)</div>
                            <div class="panel-sub">Menampilkan 10 aturan teratas dari {len(rules)} aturan yang ditemukan</div>
                        </div>
                        <span class="pill pill-teal">{len(rules)} aturan</span>
                    </div>
                    <div class="vision-table-wrap">
                        <table class="vision-table">
                            <thead>
                                <tr>
                                    <th>Rank</th>
                                    <th>Produk X (Antecedent)</th>
                                    <th>Produk Y (Consequent)</th>
                                    <th>Kategori (X → Y)</th>
                                    <th>Struk</th>
                                    <th>Support</th>
                                    <th>Confidence</th>
                                    <th>Lift</th>
                                </tr>
                            </thead>
                            <tbody>{''.join(rows_html)}</tbody>
                        </table>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with col_cards:
        gradients = [
            "linear-gradient(135deg,#2dd4bf,#0f766e)",
            "linear-gradient(135deg,#64748b,#334155)",
            "linear-gradient(135deg,#94a3b8,#475569)",
            "linear-gradient(135deg,#14b8a6,#115e59)",
        ]
        pair_cards = []
        if not rules.empty:
            dedup_pairs = rules.copy()
            dedup_pairs["PairKey"] = dedup_pairs.apply(
                lambda x: " + ".join(sorted([str(x["Antecedent"]), str(x["Consequent"])])), axis=1
            )
            dedup_pairs = dedup_pairs.drop_duplicates("PairKey").head(5)
            for idx, (_, r) in enumerate(dedup_pairs.iterrows()):
                grad = gradients[idx % len(gradients)]
                pair_cards.append(
                    f'<div class="hist-item">'
                    f'<div class="hist-left">'
                    f'<div class="hist-avatar" style="background:{grad}">#{idx+1}</div>'
                    f'<div style="min-width:0">'
                    f'<div class="hist-name">{escape(str(r["Antecedent"]))} + {escape(str(r["Consequent"]))}</div>'
                    f'<div class="hist-meta">{int(r["PairReceipts"])} struk · Conf {float(r["Confidence"])*100:.2f}%</div>'
                    f'</div></div>'
                    f'<div class="hist-badge">Lift {float(r["Lift"]):.3f}</div>'
                    f'</div>'
                )
        st.markdown(
            f'<div class="dark-panel">'
            f'<div class="panel-head"><div>'
            f'<div class="panel-title">Kandidat Bundling Terkuat</div>'
            f'<div class="panel-sub">Pasangan unik teratas untuk diuji</div>'
            f'</div></div>'
            f'{"".join(pair_cards) if pair_cards else "<div class=panel-sub>Tidak ada pasangan pada filter ini.</div>"}'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    total_tx = max(len(tx_filtered), 1)
    multi_pct = (tx_filtered["TotalItem"] >= 2).sum() / total_tx * 100
    top_pair_text = (
        f"{rules.iloc[0]['Antecedent']} + {rules.iloc[0]['Consequent']} (Lift {rules.iloc[0]['Lift']:.3f}, {int(rules.iloc[0]['PairReceipts'])} struk)"
        if not rules.empty
        else "belum ada pasangan di atas threshold"
    )
    i1, i2 = st.columns(2, gap="medium")
    with i1:
        st.markdown(
            f"""
            <div class="insight-card">
                <h4>Temuan Utama (Insights)</h4>
                <p>Hanya <b>{multi_pct:.1f}%</b> transaksi yang berisi lebih dari 1 item, sedangkan sisanya adalah pembelian tunggal.
                Kombinasi terkuat saat ini adalah <b>{escape(top_pair_text)}</b>, yang menandakan pembelian pasangan masih terjadi secara organik dengan lift di sekitar 1.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with i2:
        st.markdown(
            """
            <div class="insight-card">
                <h4>Rekomendasi Keputusan Bisnis</h4>
                <p>Uji paket bundling lintas kategori (<b>Coffee + Snacks</b>) pada jam sibuk dan terapkan skrip upselling kasir untuk <b>Add-on / Extra Shot</b>.
                Pantau kenaikan <i>Multi-Item Basket Rate</i> terhadap periode pembanding di cabang trafik tinggi (<b>SHOP001</b> & <b>SHOP003</b>).</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def main() -> None:
    inject_styles()
    tx, items, _, precomputed_rules = load_processed_data()

    if "active_page" not in st.session_state:
        st.session_state["active_page"] = "1. Business Overview"

    with st.sidebar:
        st.markdown(
            """
            <div class="brand-row">
                <div class="brand-icon">MB</div>
                <div>
                    <div class="brand-title">Market Basket Analytics</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("<div class='side-section'>Halaman Dashboard</div>", unsafe_allow_html=True)
        page = st.radio(
            "Navigasi",
            ["1. Business Overview", "2. Market Basket Insights"],
            key="active_page",
            label_visibility="collapsed",
        )

        st.markdown("<div class='side-section'>Filter Data</div>", unsafe_allow_html=True)
        all_outlets = sorted(tx["Outlet"].unique().tolist())
        selected_outlets = st.multiselect("Cabang Coffeeshop", all_outlets, default=all_outlets)

        min_date = tx["TransactionDate"].min().date()
        max_date = tx["TransactionDate"].max().date()
        date_range = st.date_input("Rentang Tanggal", value=(min_date, max_date), min_value=min_date, max_value=max_date)

        all_cats = sorted(items["Category"].unique().tolist())
        selected_cats = st.multiselect("Kategori Menu", all_cats, default=all_cats)

        all_pay = sorted(tx["PaymentMethod"].unique().tolist())
        selected_pay = st.multiselect("Metode Pembayaran", all_pay, default=all_pay)

    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        start_d, end_d = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
    else:
        start_d, end_d = pd.Timestamp(date_range), pd.Timestamp(date_range)

    tx_filtered = tx[
        tx["Outlet"].isin(selected_outlets)
        & tx["PaymentMethod"].isin(selected_pay)
        & (tx["TransactionDate"] >= start_d)
        & (tx["TransactionDate"] <= end_d)
    ].copy()

    items_filtered = items[
        items["ReceiptNumber"].isin(tx_filtered["ReceiptNumber"])
        & items["Category"].isin(selected_cats)
    ].copy()

    if len(selected_cats) < len(all_cats):
        valid_receipts = items_filtered["ReceiptNumber"].unique()
        tx_filtered = tx_filtered[tx_filtered["ReceiptNumber"].isin(valid_receipts)].copy()

    is_full_dataset = (
        len(selected_outlets) == len(all_outlets)
        and len(selected_cats) == len(all_cats)
        and len(selected_pay) == len(all_pay)
        and start_d.date() == min_date
        and end_d.date() == max_date
    )

    col_search, col_date = st.columns([3.2, 1.0], gap="medium")
    with col_search:
        search_query = st.text_input(
            "Cari",
            placeholder="Cari menu, cabang, atau nomor struk...",
            label_visibility="collapsed",
        )
    with col_date:
        st.markdown(
            f"<div class='date-pill'>{start_d.strftime('%d %b %Y')} – {end_d.strftime('%d %b %Y')}</div>",
            unsafe_allow_html=True,
        )

    if tx_filtered.empty:
        st.warning("Tidak ada data transaksi untuk kombinasi filter yang dipilih.")
        return

    current_key = "overview" if page.startswith("1.") else "mba"
    render_hero_and_ring(tx_filtered, current_key)

    if current_key == "overview":
        render_overview_page(tx_filtered, items_filtered, search_query)
    else:
        render_mba_page(tx_filtered, items_filtered, precomputed_rules, is_full_dataset, search_query)


if __name__ == "__main__":
    main()
