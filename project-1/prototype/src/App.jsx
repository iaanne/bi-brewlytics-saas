import { useEffect, useMemo, useState } from "react";
import {
  Activity,
  ArrowLeft,
  ArrowRight,
  ArrowUpRight,
  BarChart3,
  CalendarDays,
  Check,
  ChevronDown,
  Coffee,
  CreditCard,
  Download,
  FileText,
  Filter,
  Gauge,
  Lightbulb,
  Menu,
  MousePointer2,
  Package,
  RefreshCw,
  Sparkles,
  Store,
  TrendingUp,
  UsersRound,
  X,
} from "lucide-react";
const formatCurrency = (value) =>
  new Intl.NumberFormat("id-ID", {
    style: "currency",
    currency: "IDR",
    maximumFractionDigits: 0,
  }).format(Number(value || 0));

const compactCurrency = (value) =>
  new Intl.NumberFormat("id-ID", {
    style: "currency",
    currency: "IDR",
    notation: "compact",
    maximumFractionDigits: 1,
  }).format(Number(value || 0));

const formatNumber = (value) => new Intl.NumberFormat("id-ID").format(Number(value || 0));
const formatPercent = (value) =>
  (Number(value || 0) * 100).toLocaleString("id-ID", { maximumFractionDigits: 2 }) + "%";

const monthLabel = (value) => {
  if (!value) return "";
  const date = new Date(value + "-01T00:00:00");
  return new Intl.DateTimeFormat("id-ID", { month: "short", year: "2-digit" }).format(date);
};

const shortDate = (value) => {
  if (!value) return "";
  return new Intl.DateTimeFormat("id-ID", { day: "2-digit", month: "short", year: "numeric" }).format(new Date(value + "T00:00:00"));
};

const trendPath = (points) => {
  if (!points || points.length < 2) return "";
  const values = points.map((point) => Number(point.totalSales || 0));
  const low = Math.min(...values);
  const high = Math.max(...values);
  const spread = high - low || 1;
  const coordinates = values.map((value, index) => ({
    x: (680 * index) / (values.length - 1),
    y: 99 - ((value - low) / spread) * 79,
  }));
  return coordinates.map((point, index) => (index ? "L " : "M ") + point.x.toFixed(1) + " " + point.y.toFixed(1)).join(" ");
};

const chartPalette = ["#98613d", "#d59b64", "#6b8b74", "#e6c08e", "#9ba98b", "#c17f5b"];

function SalesTrendChart({ points }) {
  if (!points?.length) return <EmptyChart label="Tidak ada transaksi pada periode ini" />;
  const width = 760;
  const height = 225;
  const left = 72;
  const right = 10;
  const top = 12;
  const bottom = 30;
  const plotWidth = width - left - right;
  const plotHeight = height - top - bottom;
  const maximum = Math.max(...points.map((point) => Number(point.totalSales || 0)), 1);
  const coordinates = points.map((point, index) => ({
    ...point,
    x: left + (points.length === 1 ? plotWidth / 2 : (index / (points.length - 1)) * plotWidth),
    y: top + plotHeight - (Number(point.totalSales || 0) / maximum) * plotHeight,
  }));
  const line = coordinates.map((point, index) => (index ? "L " : "M ") + point.x.toFixed(1) + " " + point.y.toFixed(1)).join(" ");
  const area = line + " L " + coordinates[coordinates.length - 1].x.toFixed(1) + " " + (top + plotHeight) + " L " + coordinates[0].x.toFixed(1) + " " + (top + plotHeight) + " Z";
  const xTicks = coordinates.length <= 6
    ? coordinates
    : [coordinates[0], coordinates[Math.floor((coordinates.length - 1) / 4)], coordinates[Math.floor((coordinates.length - 1) / 2)], coordinates[Math.floor(((coordinates.length - 1) * 3) / 4)], coordinates[coordinates.length - 1]];

  return (
    <svg className="monthly-chart-svg" viewBox={"0 0 " + width + " " + height} preserveAspectRatio="none" role="img" aria-label="Tren nilai transaksi per bulan">
      <defs><linearGradient id="monthlySalesFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#bd7845" stopOpacity=".24" /><stop offset="100%" stopColor="#bd7845" stopOpacity=".015" /></linearGradient></defs>
      {[0, 0.25, 0.5, 0.75, 1].map((fraction) => {
        const y = top + plotHeight * (1 - fraction);
        return <g key={fraction}><line x1={left} x2={width - right} y1={y} y2={y} className="monthly-grid-line" /><text x={left - 9} y={y + 3} textAnchor="end" className="monthly-axis-label">{compactCurrency(maximum * fraction)}</text></g>;
      })}
      <path d={area} fill="url(#monthlySalesFill)" />
      <path d={line} className="monthly-sales-line" />
      {coordinates.map((point) => <circle key={point.month} cx={point.x} cy={point.y} r="3.2" className="monthly-sales-dot"><title>{monthLabel(point.month) + ": " + formatCurrency(point.totalSales)}</title></circle>)}
      {xTicks.map((point) => <text key={point.month} x={point.x} y={height - 7} textAnchor="middle" className="monthly-axis-label">{monthLabel(point.month)}</text>)}
    </svg>
  );
}

function OutletBarChart({ outlets }) {
  const maximum = Math.max(...(outlets || []).map((outlet) => outlet.totalSales), 1);
  if (!outlets?.length) return <EmptyChart label="Data outlet belum tersedia" />;
  return (
    <div className="outlet-bars">
      {outlets.map((outlet) => (
        <div className="outlet-bar-row" key={outlet.outlet}>
          <div className="outlet-bar-heading"><span>{outlet.outlet}</span><strong>{formatCurrency(outlet.totalSales)}</strong></div>
          <div className="outlet-bar-track"><i style={{ width: (outlet.totalSales / maximum * 100) + "%" }} /></div>
          <small>{formatNumber(outlet.transactions)} struk</small>
        </div>
      ))}
    </div>
  );
}

function CategoryDonut({ categories }) {
  const total = (categories || []).reduce((sum, category) => sum + category.appearances, 0);
  if (!categories?.length || !total) return <EmptyChart label="Kategori belum tersedia" />;
  let running = 0;
  const stops = categories.map((category, index) => {
    const start = running;
    running += (category.appearances / total) * 100;
    return chartPalette[index % chartPalette.length] + " " + start.toFixed(2) + "% " + running.toFixed(2) + "%";
  }).join(", ");
  return (
    <div className="category-donut-wrap">
      <div className="category-donut" style={{ background: "conic-gradient(" + stops + ")" }}>
        <div className="category-donut-center"><strong>{formatNumber(total)}</strong><span>kemunculan<br />item</span></div>
      </div>
    </div>
  );
}

function HourBars({ hours }) {
  const maximum = Math.max(...(hours || []).map((item) => item.transactions), 1);
  if (!hours?.length) return <EmptyChart label="Belum ada data waktu" />;
  return (
    <div className="hour-chart-bars">
      {hours.map((item, index) => (
        <div className="hour-column" key={item.hour} title={String(item.hour).padStart(2, "0") + ".00 · " + formatNumber(item.transactions) + " struk"}>
          <div className="hour-bar-track"><i style={{ height: Math.max(4, item.transactions / maximum * 100) + "%" }} /></div>
          <span>{index % 3 === 0 || index === hours.length - 1 ? String(item.hour).padStart(2, "0") : ""}</span>
        </div>
      ))}
    </div>
  );
}

function Brand({ onClick, inverse = false }) {
  return (
    <button className={"brand " + (inverse ? "brand-inverse" : "")} onClick={onClick} type="button" aria-label="Brewlytics, kembali ke beranda">
      <span className="brand-mark"><Coffee size={17} strokeWidth={2.2} /></span>
      <span>brewlytics<span className="brand-period">.</span></span>
    </button>
  );
}

function DataBadge({ compact = false }) {
  return (
    <span className={"data-badge " + (compact ? "data-badge-compact" : "")}>
      <span className="status-dot" />
      Data transaksi Proyek 2
    </span>
  );
}

function LandingPage({ data, error, onOpenDashboard }) {
  const [menuOpen, setMenuOpen] = useState(false);
  const metrics = data?.summary;
  const metadata = data?.meta;

  const jumpTo = (id) => {
    setMenuOpen(false);
    document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  return (
    <main className="landing">
      <div className="landing-aurora" aria-hidden="true">
        <span className="aurora-orb orb-one" />
        <span className="aurora-orb orb-two" />
        <span className="aurora-orb orb-three" />
        <span className="grain-layer" />
      </div>
      <header className="landing-nav">
        <Brand onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })} inverse />
        <nav className={menuOpen ? "landing-links is-open" : "landing-links"} aria-label="Navigasi utama">
          <button onClick={() => jumpTo("fitur")}>Fitur</button>
          <button onClick={() => jumpTo("alur")}>Cara Kerja</button>
          <button onClick={() => jumpTo("paket")}>Paket</button>
          <button onClick={onOpenDashboard}>Dashboard</button>
        </nav>
        <div className="nav-actions">
          <button className="nav-login" onClick={onOpenDashboard}>Masuk Demo</button>
          <button className="button button-amber button-small" onClick={onOpenDashboard}>
            Jelajahi <ArrowRight size={15} />
          </button>
        </div>
        <button className="mobile-menu-button" onClick={() => setMenuOpen((open) => !open)} aria-label={menuOpen ? "Tutup menu" : "Buka menu"}>
          {menuOpen ? <X size={21} /> : <Menu size={21} />}
        </button>
      </header>

      {error && <div className="landing-status">{error}</div>}

      <section className="hero-section">
        <div className="hero-copy">
          <div className="hero-eyebrow"><span className="eyebrow-line" /> COFFEE BUSINESS, CLEARER</div>
          <h1>Every cup.<br /><span>Every insight.</span></h1>
          <p className="hero-lede">Data yang lebih cerdas. Bisnis kopi yang lebih berkembang.</p>
          <p className="hero-description">Ubah catatan transaksi menjadi gambaran penjualan, menu favorit, dan pola pembelian yang lebih mudah dipahami.</p>
          <div className="hero-buttons">
            <button className="button button-cream" onClick={onOpenDashboard}>Buka dashboard demo <ArrowRight size={16} /></button>
            <button className="button button-glass" onClick={() => jumpTo("fitur")}><MousePointer2 size={16} /> Lihat cara kerja</button>
          </div>
          <div className="hero-proof">
            <span><span className="proof-dot" /> Demo berbasis data transaksi</span>
            <span>{metadata ? formatNumber(metadata.transactionRows) + " struk" : "Memuat dataset"} dari Proyek 2</span>
          </div>
        </div>

        <div className="hero-visual" aria-label="Pratinjau analitik Brewlytics">
          <div className="visual-glow" />
          <div className="coffee-art">
            <span className="steam steam-a" />
            <span className="steam steam-b" />
            <span className="steam steam-c" />
            <div className="cup-handle" />
            <div className="cup-bowl">
              <div className="cup-gloss" />
              <div className="coffee-surface"><span /></div>
            </div>
            <div className="cup-foot" />
            <div className="cup-saucer" />
          </div>
          <div className="floating-data-card card-sales">
            <div className="floating-card-top"><span>Nilai transaksi</span><span className="tiny-icon"><TrendingUp size={14} /></span></div>
            <strong>{metrics ? compactCurrency(metrics.totalSales) : "—"}</strong>
            <span className="floating-card-caption">Dataset transaksi Proyek 2</span>
          </div>
          <div className="floating-data-card card-orders">
            <div className="mini-bars" aria-hidden="true">
              {(data?.trend || []).slice(-7).map((point, index) => (
                <span key={point.month} style={{ height: (20 + Math.max(0, point.transactions / Math.max(...(data?.trend || []).map((item) => item.transactions), 1)) * 42) + "px", animationDelay: index * 60 + "ms" }} />
              ))}
              {!data?.trend?.length && <span className="mini-chart-empty" />}
            </div>
            <div><strong>{metrics ? formatNumber(metrics.transactionCount) : "—"}</strong><span>struk tercatat</span></div>
          </div>
          <div className="floating-data-card card-note">
            <span className="note-icon"><Sparkles size={15} /></span>
            <span>Setiap transaksi<br /><b>punya cerita.</b></span>
          </div>
          <div className="visual-caption"><span className="visual-caption-line" /> Analisis nyata dari data yang diolah</div>
          <div className="orbit orbit-one" />
          <div className="orbit orbit-two" />
        </div>
        <div className="hero-scroll-hint"><span /> GULIR UNTUK MENJELAJAH</div>
      </section>

      <section className="story-section" id="fitur">
        <div className="section-overline"><span>01</span> TANTANGAN HARIAN</div>
        <div className="story-grid">
          <h2>Menjalankan kedai kopi bukan cuma soal meracik kopi.</h2>
          <div className="story-copy">
            <p>Catatan transaksi menyimpan banyak petunjuk. Namun tanpa ringkasan yang tepat, tren penjualan dan kombinasi menu mudah terlewat.</p>
            <div className="problem-list">
              <div><span>01</span><p>Sulit melihat perubahan penjualan dari waktu ke waktu.</p></div>
              <div><span>02</span><p>Menu populer dan menu yang sering dibeli bersama belum terlihat jelas.</p></div>
              <div><span>03</span><p>Keputusan promosi sering dibuat tanpa pembanding yang rapi.</p></div>
            </div>
          </div>
        </div>
        <div className="ribbon-line" aria-hidden="true"><span /><span /><span /></div>
      </section>

      <section className="platform-section">
        <div className="platform-heading">
          <div>
            <div className="section-overline"><span>02</span> DARI DATA KE KEPUTUSAN</div>
            <h2>Semua insight kedai kopimu,<br /><em>dalam satu alur.</em></h2>
          </div>
          <p>Brewlytics adalah konsep platform analitik untuk kedai kopi. Prototype ini menampilkan data transaksi yang sudah dibersihkan untuk Proyek 2.</p>
        </div>
        <div className="platform-preview">
          <div className="preview-frame">
            <div className="preview-topbar">
              <div className="preview-brand"><span className="preview-mark"><Coffee size={13} /></span> brewlytics<span>.</span></div>
              <div className="preview-date"><CalendarDays size={13} /> {data?.filters?.from ? shortDate(data.filters.from) + " - " + shortDate(data.filters.to) : "Memuat dataset"}</div>
              <span className="preview-live"><i /> Dataset Proyek 2</span>
            </div>
            <div className="preview-body">
              <div className="preview-sidebar"><span className="preview-sidebar-active"><Gauge size={13} /></span><span><BarChart3 size={13} /></span><span><Package size={13} /></span><span><FileText size={13} /></span></div>
              <div className="preview-content">
                <div className="preview-title"><div><span>RINGKASAN BISNIS</span><strong>Performa kedai kopi</strong></div><span className="preview-outlet"><Store size={12} /> Semua outlet</span></div>
                <div className="preview-kpis">
                  <div><span>Nilai transaksi</span><strong>{metrics ? compactCurrency(metrics.totalSales) : "—"}</strong><small>Dari seluruh struk</small></div>
                  <div><span>Jumlah struk</span><strong>{metrics ? formatNumber(metrics.transactionCount) : "—"}</strong><small>Periode dataset</small></div>
                  <div><span>Menu unik</span><strong>{metrics ? formatNumber(metrics.uniqueMenus) : "—"}</strong><small>Dari katalog transaksi</small></div>
                </div>
                <div className="preview-chart">
                  <div className="preview-chart-heading"><span>Tren transaksi bulanan</span><span>2025</span></div>
                  <div className="preview-chart-area">
                    <svg viewBox="0 0 680 115" preserveAspectRatio="none" role="img" aria-label="Garis tren transaksi bulanan">
                      <defs><linearGradient id="chartFill" x1="0" x2="0" y1="0" y2="1"><stop offset="0%" stopColor="#d9995a" stopOpacity=".28" /><stop offset="100%" stopColor="#d9995a" stopOpacity="0" /></linearGradient></defs>
                      {data?.trend?.length > 1 && <path d={trendPath(data.trend) + " L 680 115 L 0 115 Z"} fill="url(#chartFill)" />}
                      {data?.trend?.length > 1 && <path d={trendPath(data.trend)} fill="none" stroke="#c9874c" strokeWidth="2.4" />}
                    </svg>
                  </div>
                  <div className="preview-months">{(data?.trend || []).map((point) => <span key={point.month}>{monthLabel(point.month).split(" ")[0]}</span>)}</div>
                </div>
              </div>
            </div>
          </div>
          <div className="preview-shadow" />
        </div>
      </section>

      <section className="features-section">
        <div className="section-overline"><span>03</span> PRODUK YANG DIBANGUN DARI DATA</div>
        <div className="feature-grid">
          <article className="feature-card feature-card-main">
            <div className="feature-icon"><Activity size={18} /></div>
            <span className="feature-number">01 / RINGKASAN</span>
            <h3>Kenali ritme penjualan.</h3>
            <p>Lihat nilai transaksi, rata-rata struk, dan tren bulanan dengan filter tanggal serta outlet.</p>
            <span className="feature-watermark">01</span>
          </article>
          <article className="feature-card feature-card-sage">
            <div className="feature-icon"><Package size={18} /></div>
            <span className="feature-number">02 / PERFORMA MENU</span>
            <h3>Temukan menu favorit.</h3>
            <p>Bandingkan menu dan kategori berdasarkan seberapa sering menu hadir dalam struk.</p>
            <span className="feature-watermark">02</span>
          </article>
          <article className="feature-card feature-card-amber">
            <div className="feature-icon"><Lightbulb size={18} /></div>
            <span className="feature-number">03 / POLA PEMBELIAN</span>
            <h3>Lihat menu yang berjalan berpasangan.</h3>
            <p>Gunakan support, confidence, dan lift untuk menyusun ide uji bundling yang terukur.</p>
            <span className="feature-watermark">03</span>
          </article>
        </div>
      </section>

      <section className="workflow-section" id="alur">
        <div className="workflow-copy">
          <div className="section-overline"><span>04</span> CARA KERJA</div>
          <h2>Dari struk kasir<br />menjadi <em>langkah berikutnya.</em></h2>
          <p>Alur demo ini memakai data yang telah dibersihkan di notebook Proyek 2. Nilai transaksi dihitung dari tabel struk, sementara pola menu dihitung dari tabel item per struk.</p>
        </div>
        <div className="workflow-steps">
          <div className="workflow-step"><span className="workflow-step-icon"><FileText size={17} /></span><div><small>LANGKAH 01</small><strong>Data transaksi disiapkan</strong><p>Kolom transaksi, produk, waktu, dan outlet dirapikan.</p></div></div>
          <div className="workflow-connector" />
          <div className="workflow-step"><span className="workflow-step-icon"><BarChart3 size={17} /></span><div><small>LANGKAH 02</small><strong>Ringkasan dihitung</strong><p>Penjualan, tren, dan menu dihitung dari data yang sesuai.</p></div></div>
          <div className="workflow-connector" />
          <div className="workflow-step"><span className="workflow-step-icon"><Lightbulb size={17} /></span><div><small>LANGKAH 03</small><strong>Insight diuji</strong><p>Temuan historis menjadi kandidat eksperimen, bukan janji hasil.</p></div></div>
        </div>
      </section>

      <section className="pricing-section" id="paket">
        <div className="pricing-heading">
          <div className="section-overline"><span>05</span> PILIH TAHAP PERTUMBUHAN</div>
          <h2>Paket yang tumbuh<br /><em>bersama kedaimu.</em></h2>
          <p>Rancangan paket berlangganan Brewlytics untuk konsep Proyek 1.</p>
        </div>
        <div className="pricing-grid">
          <article className="pricing-card pricing-trial">
            <div className="pricing-plan-row"><span>Demo / Trial</span><span className="plan-status plan-available"><i /> Demo</span></div>
            <div className="pricing-price">Rp 0<span></span></div>
            <p className="pricing-description">Coba alur dashboard dengan data transaksi Proyek 2 sebelum berlangganan.</p>
            <ul><li><Check size={14} /> Ringkasan transaksi</li><li><Check size={14} /> Analisis menu dasar</li><li><Check size={14} /> Data demo akademik</li></ul>
            <button className="pricing-button pricing-button-light" onClick={onOpenDashboard}>Buka demo <ArrowRight size={15} /></button>
          </article>
          <article className="pricing-card">
            <div className="pricing-plan-row"><span>Starter</span><span className="plan-status">Rencana</span></div>
            <div className="pricing-price">Rp 29 rb<span>/bln</span></div>
            <p className="pricing-description">Untuk kedai dengan satu outlet yang ingin memahami penjualan dan menu.</p>
            <ul><li><Check size={14} /> 1 outlet</li><li><Check size={14} /> Ringkasan penjualan</li><li><Check size={14} /> Analisis dasar pasangan menu</li></ul>
            <button className="pricing-button" onClick={onOpenDashboard}>Lihat demo produk <ArrowRight size={15} /></button>
          </article>
          <article className="pricing-card pricing-growth">
            <div className="pricing-plan-row"><span>Growth</span><span className="plan-status plan-status-amber">Rencana</span></div>
            <div className="pricing-price">Rp 89 rb<span>/bln</span></div>
            <p className="pricing-description">Untuk bisnis multi-outlet yang membutuhkan laporan dan pemantauan.</p>
            <ul><li><Check size={14} /> Multi-outlet</li><li><Check size={14} /> Ekspor laporan</li><li><Check size={14} /> Pemantauan uji promosi</li></ul>
            <button className="pricing-button pricing-button-dark" onClick={onOpenDashboard}>Lihat demo produk <ArrowRight size={15} /></button>
          </article>
        </div>
        <div className="pricing-note"><Sparkles size={14} /> Harga Starter dan Growth adalah asumsi rancangan konsep. Prototype ini belum memproses pembayaran atau langganan aktif.</div>
      </section>

      <footer className="landing-footer">
        <div><Brand onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })} inverse /><p>Brew smarter. Grow better.</p></div>
        <div className="footer-source">
          <span>Data demo akademik · Januari–September 2025</span>
          <a href={metadata?.attributionUrl || "https://doi.org/10.17632/kcgf45y24m.1"} target="_blank" rel="noreferrer">Sumber dan atribusi dataset <ArrowUpRight size={13} /></a>
        </div>
        <span className="footer-copyright">Konsep SaaS · Proyek 1 &amp; 2</span>
      </footer>
    </main>
  );
}

function MetricCard({ icon: Icon, label, value, helper, tint = "cream" }) {
  return (
    <article className={"metric-card metric-" + tint}>
      <div className="metric-head"><span>{label}</span><span className="metric-icon"><Icon size={17} /></span></div>
      <strong>{value}</strong>
      <small>{helper}</small>
    </article>
  );
}

function EmptyChart({ label }) {
  return <div className="empty-chart"><BarChart3 size={22} /><span>{label}</span></div>;
}

function DashboardPage({ data, error, loading, filters, setFilters, onBack, onOpenPlans }) {
  const [activeTab, setActiveTab] = useState("overview");
  const topRule = data?.associationRules?.[0];
  const mostBought = data?.topProducts?.[0];
  const peakHour = useMemo(() => {
    return [...(data?.hourly || [])].sort((a, b) => b.transactions - a.transactions)[0];
  }, [data?.hourly]);

  const scrollTo = (id, tab) => {
    setActiveTab(tab);
    document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  const exportRows = () => {
    if (!data?.associationRules?.length) return;
    const columns = ["Menu awal", "Menu pasangan", "Struk bersama", "Support", "Confidence", "Lift"];
    const body = data.associationRules.map((rule) => [
      rule.antecedent,
      rule.consequent,
      rule.pairReceipts,
      formatPercent(rule.support),
      formatPercent(rule.confidence),
      rule.lift.toFixed(3),
    ]);
    const csv = [columns, ...body].map((row) => row.map((cell) => '"' + String(cell).replaceAll('"', '""') + '"').join(",")).join("\n");
    const link = document.createElement("a");
    link.href = URL.createObjectURL(new Blob(["\ufeff" + csv], { type: "text/csv;charset=utf-8" }));
    link.download = "brewlytics-association-rules.csv";
    link.click();
    URL.revokeObjectURL(link.href);
  };

  return (
    <main className="dashboard-shell">
      <aside className="dashboard-sidebar">
        <div className="sidebar-top">
          <Brand onClick={onBack} />
          <button className="workspace-switcher" type="button">
            <span className="workspace-avatar"><Coffee size={16} /></span>
            <span><strong>Kedai Demo</strong><small>Workspace akademik</small></span>
            <ChevronDown size={15} />
          </button>
          <div className="sidebar-label">WORKSPACE</div>
          <button className={"sidebar-link " + (activeTab === "overview" ? "active" : "")} onClick={() => scrollTo("overview", "overview")}><Gauge size={17} /> Ringkasan</button>
          <button className={"sidebar-link " + (activeTab === "menus" ? "active" : "")} onClick={() => scrollTo("menus", "menus")}><Package size={17} /> Performa menu</button>
          <button className={"sidebar-link " + (activeTab === "baskets" ? "active" : "")} onClick={() => scrollTo("baskets", "baskets")}><Sparkles size={17} /> Menu berpasangan</button>
          <button className={"sidebar-link " + (activeTab === "reports" ? "active" : "")} onClick={() => scrollTo("reports", "reports")}><FileText size={17} /> Laporan</button>
          <div className="sidebar-label sidebar-label-lower">PREFERENSI</div>
          <button className="sidebar-link sidebar-static"><Store size={17} /> Outlet</button>
          <button className="sidebar-link" onClick={onOpenPlans}><CreditCard size={17} /> Paket langganan</button>
        </div>
        <div className="sidebar-bottom">
          <div className="sidebar-plan"><span className="plan-pulse" /><div><small>PAKET SAAT INI</small><strong>Demo / Trial</strong></div><span className="plan-free">Gratis</span></div>
          <button className="sidebar-profile" onClick={onBack}><span className="profile-avatar">B</span><span><strong>Brewlytics</strong><small>Prototype Proyek 1</small></span><ArrowLeft size={15} /></button>
        </div>
      </aside>

      <section className="dashboard-main">
        <header className="dashboard-topbar">
          <div className="breadcrumb"><span>Workspace</span><span>/</span><strong>Analitik</strong></div>
          <div className="topbar-actions"><DataBadge compact /><button className="icon-button" onClick={() => setFilters((current) => ({ ...current, from: data?.meta.dateStart || "", to: data?.meta.dateEnd || "", outlet: "all" }))} aria-label="Reset filter"><RefreshCw size={16} /></button><button className="avatar-button" onClick={onBack} aria-label="Kembali ke halaman Brewlytics">B</button></div>
        </header>

        <div className="dashboard-content">
          <section className="dashboard-intro" id="overview">
            <div>
              <div className="dashboard-kicker"><span className="status-dot" /> BUSINESS OVERVIEW</div>
              <h1>Selamat datang di <em>Brewlytics.</em></h1>
              <p>Ringkasan performa transaksi kedai kopi dari dataset akademik Proyek 2.</p>
            </div>
            <div className="date-filter">
              <label><CalendarDays size={15} /><span>Dari</span><input type="date" min={data?.meta.dateStart} max={data?.meta.dateEnd} value={filters.from} onChange={(event) => setFilters((current) => ({ ...current, from: event.target.value, to: current.to < event.target.value ? event.target.value : current.to }))} /></label>
              <span className="date-separator">—</span>
              <label><span>Sampai</span><input type="date" min={data?.meta.dateStart} max={data?.meta.dateEnd} value={filters.to} onChange={(event) => setFilters((current) => ({ ...current, to: event.target.value, from: current.from > event.target.value ? event.target.value : current.from }))} /></label>
              <label className="outlet-filter"><Filter size={14} /><select value={filters.outlet} onChange={(event) => setFilters((current) => ({ ...current, outlet: event.target.value }))}><option value="all">Semua outlet</option>{data?.meta.outlets.map((item) => <option key={item.value} value={item.value}>{item.label}</option>)}</select></label>
            </div>
          </section>

          {error && <div className="dashboard-error"><span>{error}</span><button onClick={() => window.location.reload()}>Muat ulang</button></div>}
          <div className="academic-note"><span className="academic-note-icon"><FileText size={16} /></span><span><strong>Prototype akademik</strong> · Menggunakan data transaksi Proyek 2 yang sudah diolah. Nilai dan aturan mengikuti isi dataset, bukan data pelanggan Brewlytics.</span><span className="academic-period">{data?.meta.dateStart || "—"} s.d. {data?.meta.dateEnd || "—"}</span></div>

          <section className="metric-grid">
            <MetricCard icon={CreditCard} label="Nilai transaksi" value={data ? formatCurrency(data.summary.totalSales) : "—"} helper="Jumlah nilai total struk" tint="amber" />
            <MetricCard icon={TrendingUp} label="Penjualan bersih" value={data ? formatCurrency(data.summary.netSales) : "—"} helper="Sebelum nilai pajak" tint="sage" />
            <MetricCard icon={ReceiptIcon} label="Jumlah struk" value={data ? formatNumber(data.summary.transactionCount) : "—"} helper={data ? formatNumber(data.summary.multiItemTransactions) + " struk berisi lebih dari 1 menu" : "Memuat data transaksi"} tint="cream" />
            <MetricCard icon={Gauge} label="Rata-rata struk" value={data ? formatCurrency(data.summary.averageReceipt) : "—"} helper="Nilai transaksi per struk" tint="lavender" />
          </section>

          <section className="dashboard-grid charts-grid">
            <article className="panel panel-trend">
              <div className="panel-heading">
                <div><span className="panel-eyebrow">KINERJA PENJUALAN</span><h2>Perjalanan transaksi</h2><p>Nilai total struk per bulan</p></div>
                <span className="panel-chip"><CalendarDays size={13} /> Per bulan</span>
              </div>
              <div className="chart-area">
                {data?.trend?.length ? <SalesTrendChart points={data.trend} /> : <EmptyChart label={loading ? "Memuat data transaksi..." : "Tidak ada transaksi pada periode ini"} />}
              </div>
              <div className="chart-footer"><span><i className="legend-dot" /> Nilai transaksi</span><span>Nilai total dihitung satu kali per struk.</span></div>
            </article>

            <article className="panel panel-outlets">
              <div className="panel-heading">
                <div><span className="panel-eyebrow">PERBANDINGAN OUTLET</span><h2>Kontribusi outlet</h2><p>Jumlah nilai transaksi pada periode ini</p></div>
                <span className="panel-icon-soft"><Store size={16} /></span>
              </div>
              <div className="outlet-chart">
                <OutletBarChart outlets={data?.outlets} />
              </div>
            </article>
          </section>

          <section className="dashboard-grid insight-grid" id="menus">
            <article className="panel menu-panel">
              <div className="panel-heading">
                <div><span className="panel-eyebrow">PERFORMA MENU</span><h2>Menu yang paling sering muncul</h2><p>Dihitung dari jumlah struk yang memuat menu</p></div>
                <span className="panel-icon-soft"><Package size={16} /></span>
              </div>
              <div className="top-menu-list">
                {data?.topProducts?.length ? data.topProducts.slice(0, 7).map((product, index) => {
                  const max = data.topProducts[0].receipts || 1;
                  return <div className="top-menu-row" key={product.name}><span className="menu-rank">{String(index + 1).padStart(2, "0")}</span><div className="top-menu-name"><strong>{product.name}</strong><small>{product.category}</small><span className="menu-bar"><i style={{ width: (product.receipts / max * 100) + "%" }} /></span></div><span className="menu-receipts">{formatNumber(product.receipts)} <small>struk</small></span></div>;
                }) : <EmptyChart label={loading ? "Memuat menu..." : "Tidak ada menu pada periode ini"} />}
              </div>
              <div className="data-limit"><span><Lightbulb size={14} /></span><p>Data tidak menyediakan nilai penjualan aktual per menu. Peringkat ini berdasarkan kemunculan dalam struk, bukan omzet atau laba.</p></div>
            </article>

            <article className="panel category-panel">
              <div className="panel-heading">
                <div><span className="panel-eyebrow">KOMPOSISI MENU</span><h2>Kategori dalam transaksi</h2><p>Kemunculan item pada struk</p></div>
                <span className="panel-icon-soft"><Coffee size={16} /></span>
              </div>
              <div className="category-chart">
                <CategoryDonut categories={data?.categories} />
              </div>
              <div className="category-legend">{data?.categories?.slice(0, 6).map((category, index) => <div key={category.name}><span><i style={{ background: chartPalette[index % chartPalette.length] }} />{category.name}</span><strong>{formatNumber(category.appearances)}</strong></div>)}</div>
            </article>
          </section>

          <section className="panel association-panel" id="baskets">
            <div className="panel-heading association-heading">
              <div><span className="panel-eyebrow">MARKET BASKET ANALYSIS</span><h2>Menu yang sering dibeli bersama</h2><p>Aturan dihitung ulang sesuai filter outlet dan periode yang dipilih</p></div>
              <button className="button button-outline button-small" onClick={exportRows} disabled={!data?.associationRules?.length}><Download size={14} /> Ekspor CSV</button>
            </div>
            {topRule && <div className="association-callout"><span className="association-spark"><Sparkles size={16} /></span><div><small>KANDIDAT DENGAN LIFT TERTINGGI</small><strong>{topRule.antecedent} <ArrowRight size={14} /> {topRule.consequent}</strong><span>Muncul bersama dalam {formatNumber(topRule.pairReceipts)} struk · lift {topRule.lift.toFixed(3)}</span></div><span className={"lift-badge " + (topRule.lift > 1 ? "lift-positive" : "")}>{topRule.lift > 1 ? "Lift > 1" : "Lift ≤ 1"}</span></div>}
            <div className="rules-table-wrap">
              <table className="rules-table">
                <thead><tr><th>Menu awal</th><th>Menu pasangan</th><th>Struk bersama</th><th>Support</th><th>Confidence</th><th>Lift</th></tr></thead>
                <tbody>
                  {data?.associationRules?.slice(0, 10).map((rule, index) => <tr key={rule.antecedent + rule.consequent}><td><span className="rule-rank">{String(index + 1).padStart(2, "0")}</span>{rule.antecedent}</td><td><span className="rule-arrow"><ArrowRight size={13} /></span>{rule.consequent}</td><td>{formatNumber(rule.pairReceipts)}</td><td>{formatPercent(rule.support)}</td><td>{formatPercent(rule.confidence)}</td><td><span className={"table-lift " + (rule.lift > 1 ? "table-lift-positive" : "")}>{rule.lift.toFixed(3)}</span></td></tr>)}
                  {!data?.associationRules?.length && <tr><td colSpan="6" className="table-empty">{loading ? "Menghitung pola transaksi..." : "Tidak ada pasangan yang memenuhi minimum 5 struk."}</td></tr>}
                </tbody>
              </table>
            </div>
            <div className="association-footnote"><span><Lightbulb size={14} /></span><p>Support menunjukkan proporsi seluruh struk yang memuat pasangan; confidence menunjukkan peluang pasangan muncul bersama menu awal; lift membandingkan kemunculannya dengan frekuensi biasa. Lift tinggi dari sedikit struk perlu dibaca hati-hati. Pola ini belum membuktikan bundling menyebabkan penjualan naik.</p></div>
          </section>

          <section className="dashboard-grid lower-grid" id="reports">
            <article className="panel hourly-panel">
              <div className="panel-heading"><div><span className="panel-eyebrow">MOMEN TRANSAKSI</span><h2>Jam kedai paling ramai</h2><p>Jumlah struk berdasarkan waktu transaksi</p></div><span className="panel-icon-soft"><CalendarDays size={16} /></span></div>
              <div className="hour-chart">
                <HourBars hours={data?.hourly} />
              </div>
            </article>
            <article className="panel insight-panel">
              <div className="panel-heading"><div><span className="panel-eyebrow">CATATAN DATA</span><h2>Insight yang perlu diingat</h2><p>Baca angka bersama batas dataset</p></div><span className="panel-icon-soft"><Lightbulb size={16} /></span></div>
              <div className="insight-stack">
                <div className="insight-item"><span className="insight-symbol insight-symbol-green"><Package size={15} /></span><div><small>MENU TERATAS</small><strong>{mostBought?.name || "Belum tersedia"}</strong><p>{mostBought ? "Tercatat pada " + formatNumber(mostBought.receipts) + " struk di periode terpilih." : "Menu akan muncul setelah data tersedia."}</p></div></div>
                <div className="insight-item"><span className="insight-symbol insight-symbol-amber"><CalendarDays size={15} /></span><div><small>JAM DENGAN STRUK TERBANYAK</small><strong>{peakHour ? String(peakHour.hour).padStart(2, "0") + ".00" : "Belum tersedia"}</strong><p>{peakHour ? formatNumber(peakHour.transactions) + " struk tercatat pada jam tersebut." : "Jam transaksi belum tersedia."}</p></div></div>
                <div className="insight-item"><span className="insight-symbol insight-symbol-lilac"><UsersRound size={15} /></span><div><small>BATAS ANALISIS</small><strong>Analisis per struk</strong><p>Dataset tidak menyediakan ID pelanggan yang konsisten untuk analisis perilaku pelanggan.</p></div></div>
              </div>
            </article>
          </section>

          <footer className="dashboard-footer">
            <span>© 2025 Brewlytics · Prototype akademik</span>
            <span>{data?.meta.transactionRows ? formatNumber(data.meta.transactionRows) + " struk · " + formatNumber(data.meta.itemRows) + " item" : "Menghubungkan dataset..."}</span>
            <a href={data?.meta.attributionUrl || "https://doi.org/10.17632/kcgf45y24m.1"} target="_blank" rel="noreferrer">Sumber dataset <ArrowUpRight size={13} /></a>
          </footer>
        </div>
      </section>
    </main>
  );
}

function ReceiptIcon({ size = 17 }) {
  return <CreditCard size={size} />;
}

export default function App() {
  const [view, setView] = useState("landing");
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({ from: "", to: "", outlet: "all" });

  useEffect(() => {
    const params = new URLSearchParams();
    if (filters.from) params.set("from", filters.from);
    if (filters.to) params.set("to", filters.to);
    if (filters.outlet && filters.outlet !== "all") params.set("outlet", filters.outlet);
    let active = true;
    setLoading(true);
    fetch("/api/analytics?" + params.toString())
      .then(async (response) => {
        const payload = await response.json();
        if (!response.ok) throw new Error(payload.error || "Data tidak dapat dimuat.");
        return payload;
      })
      .then((payload) => {
        if (!active) return;
        setData(payload);
        setError("");
        setFilters((current) => ({
          ...current,
          from: current.from || payload.meta.dateStart,
          to: current.to || payload.meta.dateEnd,
        }));
      })
      .catch((cause) => {
        if (active) setError(cause.message || "Server data belum terhubung. Jalankan prototype dengan npm run dev.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [filters.from, filters.to, filters.outlet]);

  if (view === "dashboard") {
    const returnHome = () => {
      setFilters({ from: "", to: "", outlet: "all" });
      setView("landing");
    };
    const openPlans = () => {
      setFilters({ from: "", to: "", outlet: "all" });
      setView("landing");
      window.setTimeout(() => document.getElementById("paket")?.scrollIntoView({ behavior: "smooth", block: "start" }), 120);
    };
    return <DashboardPage data={data} error={error} loading={loading} filters={filters} setFilters={setFilters} onBack={returnHome} onOpenPlans={openPlans} />;
  }
  return <LandingPage data={data} error={error} onOpenDashboard={() => setView("dashboard")} />;
}
