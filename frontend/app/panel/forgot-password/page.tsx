"use client";

import Link from "next/link";
import { useState } from "react";
import { apiFetch } from "@/lib/api";

export default function PanelForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [err, setErr] = useState<string | null>(null);
  const [done, setDone] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr(null);
    setDone(null);
    setLoading(true);
    try {
      const res = (await apiFetch("/api/auth/forgot-password", {
        method: "POST",
        body: JSON.stringify({ email }),
      })) as { message: string };
      setDone(res.message);
    } catch (e2) {
      setErr(e2 instanceof Error ? e2.message : "Error");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container" style={{ padding: "3rem 0", maxWidth: 420 }}>
      <h1 style={{ marginTop: 0 }}>Restablecer contraseña</h1>
      <p style={{ color: "var(--muted)" }}>
        Indica el email de tu cuenta de panel. Si existe, te enviaremos un enlace (válido 1 hora).
      </p>
      <form className="card" style={{ padding: "1.5rem" }} onSubmit={submit}>
        <div className="field">
          <label htmlFor="forgot-email">Email</label>
          <input
            id="forgot-email"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            autoComplete="email"
          />
        </div>
        {err ? <p className="notice">{err}</p> : null}
        {done ? <p className="notice" style={{ color: "var(--ok, #1a7f4b)" }}>{done}</p> : null}
        <button className="btn btn-primary" type="submit" disabled={loading}>
          {loading ? "Enviando…" : "Enviar enlace"}
        </button>
      </form>
      <p style={{ marginTop: "1rem", fontSize: "0.95rem" }}>
        <Link href="/panel/login">← Volver al login</Link>
      </p>
    </div>
  );
}
