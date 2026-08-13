"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useState } from "react";
import { apiFetch } from "@/lib/api";

function ResetPasswordForm() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const token = searchParams.get("token") || "";

  const [password, setPassword] = useState("");
  const [password2, setPassword2] = useState("");
  const [err, setErr] = useState<string | null>(null);
  const [done, setDone] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr(null);
    setDone(null);
    if (!token || token.length < 20) {
      setErr("Falta el enlace de restablecimiento o no es válido. Solicita uno nuevo.");
      return;
    }
    if (password.length < 8) {
      setErr("La contraseña debe tener al menos 8 caracteres.");
      return;
    }
    if (password !== password2) {
      setErr("Las contraseñas no coinciden.");
      return;
    }
    setLoading(true);
    try {
      const res = (await apiFetch("/api/auth/reset-password", {
        method: "POST",
        body: JSON.stringify({ token, password }),
      })) as { message: string };
      setDone(res.message);
      setTimeout(() => router.push("/panel/login"), 1500);
    } catch (e2) {
      setErr(e2 instanceof Error ? e2.message : "Error");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container" style={{ padding: "3rem 0", maxWidth: 420 }}>
      <h1 style={{ marginTop: 0 }}>Nueva contraseña</h1>
      <p style={{ color: "var(--muted)" }}>Elige una contraseña nueva para tu acceso al panel.</p>
      <form className="card" style={{ padding: "1.5rem" }} onSubmit={submit}>
        <div className="field">
          <label htmlFor="new-password">Nueva contraseña</label>
          <input
            id="new-password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            minLength={8}
            autoComplete="new-password"
          />
        </div>
        <div className="field">
          <label htmlFor="new-password2">Repetir contraseña</label>
          <input
            id="new-password2"
            type="password"
            value={password2}
            onChange={(e) => setPassword2(e.target.value)}
            required
            minLength={8}
            autoComplete="new-password"
          />
        </div>
        {err ? <p className="notice">{err}</p> : null}
        {done ? <p className="notice" style={{ color: "var(--ok, #1a7f4b)" }}>{done}</p> : null}
        <button className="btn btn-primary" type="submit" disabled={loading || !!done}>
          {loading ? "Guardando…" : "Guardar contraseña"}
        </button>
      </form>
      <p style={{ marginTop: "1rem", fontSize: "0.95rem" }}>
        <Link href="/panel/forgot-password">Pedir otro enlace</Link>
        {" · "}
        <Link href="/panel/login">Login</Link>
      </p>
    </div>
  );
}

export default function PanelResetPasswordPage() {
  return (
    <Suspense
      fallback={
        <div className="container" style={{ padding: "3rem 0", maxWidth: 420 }}>
          <p style={{ color: "var(--muted)" }}>Cargando…</p>
        </div>
      }
    >
      <ResetPasswordForm />
    </Suspense>
  );
}
