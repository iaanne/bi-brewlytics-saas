"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import * as api from "../../lib/api";
import { saveToken } from "../../lib/auth";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError("");
    const res = await api.login(email, password);
    if (res.access_token) {
      saveToken(res.access_token);
      router.push("/dashboard");
    } else {
      setError(res.detail || "Login gagal");
    }
    setLoading(false);
  }

  return (
    <main className="min-h-screen flex items-center justify-center px-6">
      <form onSubmit={submit} className="w-full max-w-sm bg-white p-8 rounded-xl border shadow-sm">
        <h1 className="text-2xl font-bold mb-6">Masuk Brewlytics</h1>
        {error && <p className="text-red-600 text-sm mb-4">{error}</p>}
        <label className="block text-sm mb-1">Email</label>
        <input type="email" required value={email} onChange={(e) => setEmail(e.target.value)}
          className="w-full border rounded-lg px-3 py-2 mb-4" />
        <label className="block text-sm mb-1">Password</label>
        <input type="password" required value={password} onChange={(e) => setPassword(e.target.value)}
          className="w-full border rounded-lg px-3 py-2 mb-6" />
        <button disabled={loading} className="w-full bg-amber-600 text-white py-2 rounded-lg disabled:opacity-50">
          {loading ? "Memproses..." : "Masuk"}
        </button>
        <p className="text-sm text-gray-600 mt-4">
          Belum punya akun? <Link href="/register" className="text-amber-700 underline">Daftar</Link>
        </p>
      </form>
    </main>
  );
}