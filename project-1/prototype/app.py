from itertools import combinations
from pathlib import Path
import re

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Brewlytics | Menu insights", page_icon="â˜•", layout="wide")
DATA_DIR = Path(__file__).parent / "data"
DUMMY = DATA_DIR / "dummy_pos_transactions.csv"

st.markdown("""
<style>
.stApp {background:#f6f4ed;color:#172521}
[data-testid="stSidebar"] {background:#edf1e8;border-right:1px solid #dce3d8}
[data-testid="stSidebar"] * {color:#263b32}
[data-testid="stSidebar"] [data-baseweb="tag"] * {color:#fff}
[data-testid="stMetric"] {background:#fffdf8;border:1px solid #dce3d8;padding:18px;border-radius:14px;box-shadow:0 5px 18px #1725210b}
[data-testid="stMetricLabel"], [data-testid="stMetricValue"], [data-testid="stMetricDelta"] {color:#172521 !important}
[data-testid="stMetricLabel"] {font-weight:600}
.block-container {padding-top:1.3rem; max-width:1500px}
h1,h2,h3 {color:#173e30}
.hint {background:#fff7e8;border:1px solid #f0dfc4;border-left:4px solid #df9458;padding:13px 16px;border-radius:8px;margin:12px 0 20px}
[data-testid="stTabs"] button {font-weight:650;color:#52655c}
[data-testid="stTabs"] button[aria-selected="true"] {color:#195b45;border-bottom-color:#195b45}
[data-testid="stDataFrame"] {border:1px solid #dce3d8;border-radius:10px;overflow:hidden}
.stButton button {border-radius:8px}
.stPlotlyChart {background:#fffdf8;border:1px solid #e4e8df;border-radius:12px;padding:8px}
.app-kicker {font-size:11px;letter-spacing:.16em;text-transform:uppercase;color:#648074;font-weight:700;margin-bottom:-10px}
</style>
""", unsafe_allow_html=True)

ALIASES = {
    "date": ["date", "tanggal", "transaction_date", "transaction_datetime", "order_date", "datetime"],
    "time": ["time", "waktu", "transaction_time", "order_time"],
    "receipt": ["receipt_number", "receipt", "transaction_id", "order_id", "invoice", "no_transaksi"],
    "product": ["product_name", "product", "item", "items", "menu", "nama_produk"],
    "qty": ["qty", "quantity", "jumlah", "totalitem"],
    "unit_price": ["unit_price", "price", "harga", "product_price"],
    "sales": ["net_sales", "total_amount", "sales", "amount", "subtotal", "total"],
    "discount": ["discount", "discount_amount", "diskon"],
    "category": ["category", "kategori", "product_category"],
    "outlet": ["outlet", "branch", "store", "cabang", "location"],
    "payment": ["payment_method", "payment", "metode_pembayaran"],
    "promo": ["promo", "promotion", "campaign", "promo_name"],
}

def norm_col(x):
    return re.sub(r"[^a-z0-9]+", "_", str(x).strip().lower()).strip("_")

def load_data(file):
    raw = pd.read_csv(file)
    mapping = {norm_col(c): c for c in raw.columns}
    chosen = {}
    for target, names in ALIASES.items():
        for name in names:
            if name in mapping:
                chosen[target] = mapping[name]
                break
    if "product" not in chosen or not ("receipt" in chosen or "date" in chosen):
        raise ValueError("Data minimal perlu kolom nama produk dan nomor transaksi atau tanggal.")
    d = pd.DataFrame()
    for target, col in chosen.items():
        d[target] = raw[col]
    if "date" in d:
        d["date"] = pd.to_datetime(d["date"], errors="coerce", dayfirst=False)
        if "time" not in d and d["date"].notna().any():
            d["time"] = d["date"].dt.strftime("%H:%M:%S")
            d["date"] = d["date"].dt.normalize()
    if "time" in d:
        d["time"] = d["time"].astype(str)
    elif "date" in d:
        d["time"] = d["date"].dt.strftime("%H:%M:%S")
    else:
        d["time"] = "00:00:00"
    if "receipt" not in d:
        d["receipt"] = d["date"].astype(str) + "_" + d.index.astype(str)
    d["receipt"] = d["receipt"].fillna("Transaksi-").astype(str)
    d["product"] = d["product"].fillna("Produk tidak diketahui").astype(str).str.strip()
    def series_or(target, default):
        return d[target] if target in d else pd.Series([default] * len(d), index=d.index)
    d["qty"] = pd.to_numeric(series_or("qty", 1), errors="coerce").fillna(1)
    if "sales" in d:
        d["sales"] = pd.to_numeric(d["sales"], errors="coerce")
    else:
        d["unit_price"] = pd.to_numeric(series_or("unit_price", 0), errors="coerce").fillna(0)
        d["sales"] = d["qty"] * d["unit_price"]
    d["sales"] = d["sales"].fillna(0)
    d["discount"] = pd.to_numeric(series_or("discount", 0), errors="coerce").fillna(0)
    d["outlet"] = d.get("outlet", pd.Series(["Semua outlet"] * len(d))).fillna("Tidak diketahui").astype(str)
    d["category"] = d.get("category", pd.Series(["Tidak dikategorikan"] * len(d))).fillna("Tidak dikategorikan").astype(str)
    d["promo"] = d.get("promo", pd.Series(["Tanpa label promo"] * len(d))).fillna("Tanpa label promo").astype(str)
    d["payment"] = d.get("payment", pd.Series(["Tidak diketahui"] * len(d))).fillna("Tidak diketahui").astype(str)
    d["hour"] = pd.to_datetime(d["time"], errors="coerce", format="mixed").dt.hour
    # If the source stores several product names in one receipt-level cell, expand it.
    # The receipt value remains shared so sales are summed once per receipt for KPIs;
    # divided line sales are only an estimate for product ranking.
    multi = d["product"].str.contains(",", regex=False)
    if multi.any():
        expanded=[]
        for _, row in d.iterrows():
            names=[x.strip() for x in row["product"].split(",") if x.strip()]
            if len(names)>1:
                value=row.copy()
                value["product"]=names[0]
                value["qty"]=1
                value["sales"]=row["sales"]/len(names)
                expanded.append(value)
                for name in names[1:]:
                    other=row.copy(); other["product"]=name; other["qty"]=1; other["sales"]=row["sales"]/len(names)
                    expanded.append(other)
            else:
                expanded.append(row)
        d=pd.DataFrame(expanded).reset_index(drop=True)
    if "date" not in d:
        d["date"] = pd.NaT
    return d.dropna(subset=["product"])

def association_table(data):
    baskets = data.groupby("receipt")["product"].apply(lambda x: set(x)).tolist()
    n = len(baskets)
    if not n:
        return pd.DataFrame()
    item_count = {}
    pair_count = {}
    for basket in baskets:
        for item in basket:
            item_count[item] = item_count.get(item, 0) + 1
        for a, b in combinations(sorted(basket), 2):
            pair_count[(a, b)] = pair_count.get((a, b), 0) + 1
    rows = []
    for (a, b), count in pair_count.items():
        support = count / n
        conf_ab, conf_ba = count / item_count[a], count / item_count[b]
        lift = support / ((item_count[a] / n) * (item_count[b] / n))
        rows.append({"Menu A": a, "Menu B": b, "Transaksi bersama": count,
                     "Support (%)": support * 100, "Confidence Aâ†’B (%)": conf_ab * 100,
                     "Confidence Bâ†’A (%)": conf_ba * 100, "Lift": lift})
    return pd.DataFrame(rows).sort_values(["Lift", "Transaksi bersama"], ascending=False) if rows else pd.DataFrame()

st.markdown('<div class="app-kicker">Business intelligence for coffee shops</div>', unsafe_allow_html=True)
st.title("Brewlytics")
st.caption("Dari data kasir ke peluang menu yang bisa diuji")
with st.sidebar:
    st.header("Data transaksi")
    mode = st.radio("Sumber data", ["Data dummy POS", "Unggah CSV"], help="Data dummy dibuat sintetis untuk demonstrasi, bukan data kedai nyata.")
    uploaded = st.file_uploader("Pilih file CSV", type=["csv"]) if mode == "Unggah CSV" else None
    st.markdown("---")
    st.caption("Format yang didukung: satu baris per item transaksi (nomor struk, tanggal, produk, jumlah, harga/nilai) atau satu baris per struk dengan kolom Items berisi nama menu dipisahkan koma.")

try:
    if mode == "Unggah CSV":
        if uploaded is None:
            st.info("Unggah CSV untuk mulai melihat analisis.")
            st.stop()
        df = load_data(uploaded)
        source_label = "File yang diunggah"
    else:
        df = load_data(DUMMY)
        source_label = "Data dummy sintetis"
except Exception as e:
    st.error(f"Data belum dapat dibaca: {e}")
    st.stop()

st.markdown(f'<div class="hint"><b>{source_label}.</b> Insight ini bersifat deskriptif. Pola pembelian bukan bukti bahwa promo menyebabkan penjualan naik.</div>', unsafe_allow_html=True)
if df["date"].notna().any():
    low, high = df["date"].min().date(), df["date"].max().date()
    with st.sidebar:
        dates = st.date_input("Periode", value=(low, high), min_value=low, max_value=high)
        outlets = st.multiselect("Outlet", sorted(df.outlet.unique()), default=sorted(df.outlet.unique()))
    if isinstance(dates, tuple) and len(dates) == 2:
        df = df[df.date.dt.date.between(dates[0], dates[1])]
    df = df[df.outlet.isin(outlets)]

receipts = df.receipt.nunique()
sales = df.groupby("receipt").sales.sum()
average = sales.mean() if len(sales) else 0
c1,c2,c3,c4=st.columns(4)
c1.metric("Penjualan tercatat", f"Rp{df.sales.sum()/1_000_000:,.1f} jt")
c2.metric("Transaksi", f"{receipts:,}")
c3.metric("Rata-rata nilai transaksi", f"Rp{average/1_000:,.1f} rb")
c4.metric("Menu unik", f"{df['product'].nunique():,}")

tab1,tab2,tab3,tab4=st.tabs(["Ringkasan", "Performa menu", "Menu dibeli bersama", "Evaluasi promo"])
with tab1:
    left,right=st.columns(2)
    dated=df.dropna(subset=["date"]).copy()
    dated["Tanggal"]=dated["date"].dt.date
    daily=dated.groupby("Tanggal",as_index=False)["sales"].sum().rename(columns={"sales":"Penjualan"})
    if not daily.empty:
        left.subheader("Tren penjualan")
        left.plotly_chart(px.line(daily,x="Tanggal",y="Penjualan",markers=True,template="plotly_white",color_discrete_sequence=["#195b45"]),width="stretch")
    hourly=df.dropna(subset=["hour"]).groupby("hour")["receipt"].nunique().rename_axis("Jam").reset_index(name="Transaksi")
    if not hourly.empty:
        right.subheader("Transaksi menurut jam")
        right.plotly_chart(px.bar(hourly,x="Jam",y="Transaksi",template="plotly_white",color_discrete_sequence=["#7ea184"]),width="stretch")
    st.subheader("Perbandingan outlet")
    by_outlet=df.groupby("outlet",as_index=False).agg(Penjualan=("sales","sum"),Transaksi=("receipt","nunique"))
    st.dataframe(by_outlet,hide_index=True,width="stretch")
with tab2:
    product_perf=df.groupby(["product","category"],as_index=False).agg(Terjual=("qty","sum"),Penjualan=("sales","sum"),Transaksi=("receipt","nunique"))
    product_perf=product_perf.sort_values("Penjualan",ascending=False)
    col1,col2=st.columns([1.2,1])
    col1.subheader("Menu berdasarkan penjualan")
    col1.plotly_chart(px.bar(product_perf.head(12),x="Penjualan",y="product",color="category",orientation="h",template="plotly_white",color_discrete_sequence=["#195b45","#df9458","#7c9c80","#c1d59a"]),width="stretch")
    col2.subheader("Rincian menu")
    col2.dataframe(product_perf,hide_index=True,width="stretch")
    st.caption("Penjualan bukan laba. Analisis margin memerlukan data biaya per produk yang tepercaya.")
with tab3:
    assoc=association_table(df)
    st.subheader("Pasangan menu yang muncul dalam satu struk")
    if assoc.empty:
        st.info("Belum ada transaksi yang berisi dua menu atau lebih pada periode ini.")
    else:
        min_count=st.slider("Minimum transaksi bersama",1,int(max(1,assoc["Transaksi bersama"].max())),1)
        shown=assoc[assoc["Transaksi bersama"]>=min_count]
        st.dataframe(shown.round(2),hide_index=True,width="stretch")
        st.caption("Support = proporsi semua struk yang memuat pasangan. Confidence = peluang menu pasangan muncul dalam struk yang memuat menu awal. Lift > 1 menunjukkan pasangan lebih sering muncul bersama daripada perkiraan dari frekuensi masing-masing, namun tidak membuktikan sebab-akibat.")
with tab4:
    st.subheader("Bandingkan transaksi berlabel promo dan tanpa label promo")
    promo=df.groupby("promo",as_index=False).agg(Penjualan=("sales","sum"),Transaksi=("receipt","nunique"),Rata_rata_transaksi=("sales",lambda x: x.groupby(df.loc[x.index,"receipt"]).sum().mean()))
    st.dataframe(promo.round(0),hide_index=True,width="stretch")
    st.warning("Perbedaan antarlabel promo bersifat deskriptif. Untuk menyimpulkan dampak promosi, tentukan periode pembanding yang sepadan dan kendalikan faktor lain seperti hari, jam, outlet, stok, serta perubahan harga.")
    st.markdown("**Contoh rancangan uji:** pilih satu peluang menu, tetapkan outlet dan jam, durasi, periode pembanding, serta metrik sebelum promosi dijalankan.")
    st.text_input("Hipotesis eksperimen", value="Bundling menu A+B pada jam 07.00â€“10.00 meningkatkan jumlah pasangan terjual")
    st.text_input("Periode / outlet uji", value="Tentukan sebelum uji dimulai")
    st.text_input("Metrik utama", value="Jumlah pasangan terjual; nilai transaksi sebagai metrik pendukung")

with st.expander("Kualitas dan struktur data"):
    st.write(f"Baris item: {len(df):,} Â· Struk unik: {receipts:,} Â· Produk kosong: {int(df['product'].isna().sum())} Â· Nilai penjualan kosong: {int(df.sales.isna().sum())}")
    st.caption("Prototype ini menggunakan data dummy sintetis dan belum terhubung otomatis dengan sistem POS.")

