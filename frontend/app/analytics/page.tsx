"use client";
import { useEffect, useState } from "react";
import * as api from "../../lib/api";
import AuthGuard from "../../components/AuthGuard";

function AnalyticsInner() {
  const [rules, setRules] = useState<any[]>([]);
  const [rfm, setRfm] = useState<any>(null);
  useEffect(() => { (async () => { const mb = await api.getMarketBasket(); setRules(mb.rules || []); setRfm(await api.getRfm()); })(); }, []);
  const top = [...rules].sort((a,b)=>b.lift-a.lift).slice(0,5);
  return <main className="page-shell"><header className="page-head"><div><span className="eyebrow">ANALYTICS & INSIGHTS</span><h1>Pahami pola belanja pelanggan</h1><p>Market Basket Analysis menemukan produk yang cenderung muncul dalam transaksi yang sama.</p></div><span className="source-chip">Apriori · data transaksi</span></header>
    <section className="insight-grid"><article className="insight-card"><small>ATURAN TERANALISIS</small><strong>{rules.length}</strong><span>kombinasi produk ditemukan</span></article><article className="insight-card"><small>RATA-RATA RECENCY</small><strong>{rfm?.avg_recency_days ?? "—"}<i> hari</i></strong><span>jarak sejak transaksi terakhir*</span></article><article className="insight-card"><small>FREKUENSI RATA-RATA</small><strong>{rfm?.avg_frequency ?? "—"}<i> item</i></strong><span>baris produk per transaksi*</span></article></section>
    <section className="panel"><div className="panel-title"><div><h2>Aturan asosiasi terkuat</h2><p>Lift lebih dari 1 menunjukkan kemunculan bersama lebih tinggi daripada kebetulan independen.</p></div><span className="source-chip">Urut berdasarkan lift</span></div><div className="table-wrap"><table className="data-table"><thead><tr><th>Jika membeli</th><th>Cenderung juga membeli</th><th>Support</th><th>Confidence</th><th>Lift</th></tr></thead><tbody>{top.map((r,i)=><tr key={i}><td>{r.antecedent.join(", ")}</td><td><b>{r.consequent.join(", ")}</b></td><td>{(r.support*100).toFixed(1)}%</td><td>{(r.confidence*100).toFixed(1)}%</td><td><span className="lift-pill">{r.lift.toFixed(2)}×</span></td></tr>)}</tbody></table>{!rules.length&&<div className="empty-state">Belum ada aturan yang memenuhi ambang analisis. Coba unggah data transaksi.</div>}</div></section>
    <section className="action-panel"><div><span className="eyebrow">DARI INSIGHT KE AKSI</span><h2>Uji bundling kecil terlebih dahulu</h2><p>Pilih pasangan dengan lift tinggi, buat promo terbatas, lalu bandingkan nilai transaksi rata-rata sebelum dan selama promo.</p></div><div className="action-mark">↗</div></section><p className="method-note">* RFM saat ini dihitung sebagai ringkasan per transaksi, bukan per pelanggan unik. Tanggal acuan adalah tanggal terbaru pada data. Association rule menunjukkan keterkaitan, bukan sebab-akibat.</p>
  </main>;
}
export default function Analytics() { return <AuthGuard><AnalyticsInner /></AuthGuard>; }
