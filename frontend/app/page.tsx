import Link from "next/link";

const features = [
  { n: "01", title: "Kenali performa kedai", body: "Pantau omzet, jumlah transaksi, nilai belanja rata-rata, dan produk unggulan dalam satu tampilan." },
  { n: "02", title: "Temukan pasangan produk", body: "Analisis keranjang belanja membantu menemukan produk yang sering dibeli bersama untuk ide bundling." },
  { n: "03", title: "Ubah data jadi aksi", body: "Dapatkan saran promo dan penempatan produk berbasis pola transaksi, bukan sekadar tebakan." },
];

export default function Home() {
  return <main className="landing">
    <nav className="landing-nav"><Link className="brand" href="/">☕ Brewlytics</Link><div><Link href="/login">Masuk</Link><Link className="nav-cta" href="/register">Mulai gratis ↗</Link></div></nav>
    <section className="hero"><div className="hero-copy"><span className="eyebrow">ANALITIK YANG PAHAM BISNIS KOPI</span><h1>Setiap cangkir<br/>menyimpan <em>insight.</em></h1><p>Ambil keputusan lebih percaya diri dengan data penjualan kedai. Brewlytics merangkum performa, pola belanja, dan peluang bundling dalam satu tempat.</p><div className="hero-actions"><Link className="button-primary" href="/register">Coba Brewlytics <span>→</span></Link><Link className="text-link" href="/login">Sudah punya akun?</Link></div><div className="hero-note"><span>✦</span> Dibuat untuk UMKM kopi yang ingin tumbuh dengan data</div></div><div className="hero-art"><div className="sun"></div><div className="cup">☕</div><div className="float-card"><small>INSIGHT MINGGU INI</small><strong>Bundling favorit</strong><span>Latte + pastry <b>↑</b></span></div><div className="art-caption">GOOD COFFEE.<br/><i>SMARTER BUSINESS.</i></div></div></section>
    <section className="proof"><div><b>Lebih jelas</b><span>lihat kondisi kedai</span></div><div><b>Lebih cermat</b><span>susun promo dan bundling</span></div><div><b>Lebih terarah</b><span>rencanakan pertumbuhan</span></div></section>
    <section className="features"><div className="section-heading"><span className="eyebrow">DARI DATA KE KEPUTUSAN</span><h2>Operasional lebih ringan.<br/><em>Keputusan lebih tajam.</em></h2></div><div className="feature-grid">{features.map(f=><article key={f.n}><span>{f.n}</span><h3>{f.title}</h3><p>{f.body}</p></article>)}</div></section>
    <footer><Link className="brand" href="/">☕ Brewlytics</Link><span>Smart Coffee Shop Analytics · Surabaya</span><Link href="/register">Mulai sekarang ↗</Link></footer>
  </main>;
}
