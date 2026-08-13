"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";
import { getToken, parseJwt } from "@/lib/auth";
import {
  EMPTY_SHELTER_FORM,
  SHELTER_TEXT_FIELDS,
  shelterPayload,
  shelterToForm,
  type ShelterFormState,
} from "@/lib/shelter-fields";

export default function PanelPerfilRefugioPage() {
  const router = useRouter();
  const [form, setForm] = useState<ShelterFormState>(EMPTY_SHELTER_FORM);
  const [shelterId, setShelterId] = useState<number | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [ok, setOk] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [booting, setBooting] = useState(true);

  const load = useCallback(async () => {
    const t = getToken();
    const p = t ? parseJwt(t) : null;
    if (!t || p?.role !== "shelter" || !p.shelter_id) {
      router.replace("/panel/dashboard");
      return;
    }
    setShelterId(p.shelter_id);
    const s = (await apiFetch("/api/shelters/me")) as ShelterFormState & { id: number };
    setForm(shelterToForm(s));
    setShelterId(s.id);
  }, [router]);

  useEffect(() => {
    load()
      .catch((e) => setErr(e instanceof Error ? e.message : "Error al cargar"))
      .finally(() => setBooting(false));
  }, [load]);

  const save = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!shelterId) return;
    setErr(null);
    setOk(null);
    setLoading(true);
    try {
      await apiFetch(`/api/shelters/${shelterId}`, {
        method: "PUT",
        body: JSON.stringify(shelterPayload(form)),
      });
      setOk("Perfil guardado.");
      await load();
    } catch (e2) {
      setErr(e2 instanceof Error ? e2.message : "Error al guardar");
    } finally {
      setLoading(false);
    }
  };

  if (booting) {
    return (
      <div className="container" style={{ padding: "2rem 0", maxWidth: 640 }}>
        <p style={{ color: "var(--muted)" }}>Cargando perfil…</p>
      </div>
    );
  }

  return (
    <div className="container" style={{ padding: "2rem 0", maxWidth: 640 }}>
      <p>
        <Link href="/panel/dashboard">← Dashboard</Link>
      </p>
      <h1 style={{ marginTop: 0 }}>Perfil del refugio</h1>
      <p style={{ color: "var(--muted)" }}>
        Datos públicos de contacto que ven los adoptantes en las fichas. Para cambiar la contraseña del
        panel usa{" "}
        <Link href="/panel/forgot-password">restablecer contraseña</Link>.
      </p>

      <form className="card" style={{ padding: "1.5rem" }} onSubmit={save}>
        {SHELTER_TEXT_FIELDS.map(({ key, label, required, type, placeholder }) => (
          <div className="field" key={key}>
            <label htmlFor={`shelter-${key}`}>
              {label}
              {required ? " *" : ""}
            </label>
            <input
              id={`shelter-${key}`}
              type={type || "text"}
              value={form[key]}
              onChange={(e) => setForm({ ...form, [key]: e.target.value })}
              required={!!required}
              placeholder={placeholder}
            />
          </div>
        ))}
        <div className="field">
          <label htmlFor="shelter-description">Descripción</label>
          <textarea
            id="shelter-description"
            rows={4}
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
          />
        </div>
        {err ? <p className="notice">{err}</p> : null}
        {ok ? <p className="notice" style={{ color: "var(--ok, #1a7f4b)" }}>{ok}</p> : null}
        <button className="btn btn-primary" type="submit" disabled={loading}>
          {loading ? "Guardando…" : "Guardar cambios"}
        </button>
      </form>
    </div>
  );
}
