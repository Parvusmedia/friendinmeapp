"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { createPortal } from "react-dom";
import { hasValidSession } from "@/lib/auth";
import { getStoredAdopterId } from "@/lib/adopter-session";

const navLinks = [
  { href: "/#perros", label: "Perros" },
  { href: "/#como-funciona", label: "Cómo funciona" },
  { href: "/refugio/solicitud", label: "Refugios" },
  { href: "/privacidad", label: "Privacidad" },
];

export function SiteHeader() {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);
  const [panelHref, setPanelHref] = useState("/panel/login");
  const [hasAdopter, setHasAdopter] = useState(false);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  useEffect(() => {
    setPanelHref(hasValidSession() ? "/panel/dashboard" : "/panel/login");
    setHasAdopter(Boolean(getStoredAdopterId()));
  }, [pathname]);

  useEffect(() => {
    setOpen(false);
  }, [pathname]);

  useEffect(() => {
    if (open) {
      document.body.style.overflow = "hidden";
    } else {
      document.body.style.overflow = "";
    }
    return () => {
      document.body.style.overflow = "";
    };
  }, [open]);

  useEffect(() => {
    const mq = window.matchMedia("(min-width: 1024px)");
    const onChange = () => {
      if (mq.matches) setOpen(false);
    };
    mq.addEventListener("change", onChange);
    return () => mq.removeEventListener("change", onChange);
  }, []);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setOpen(false);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open]);

  const mobileSheet =
    open && mounted
      ? createPortal(
          <div
            id="site-mobile-nav"
            className="site-nav-mobile-sheet"
            role="dialog"
            aria-modal="true"
            aria-label="Menú"
          >
            <div className="site-nav-mobile-head">
              <Link href="/" className="site-logo site-logo--sheet" onClick={() => setOpen(false)}>
                FriendInMe
              </Link>
              <button type="button" className="site-nav-close" aria-label="Cerrar menú" onClick={() => setOpen(false)}>
                ✕
              </button>
            </div>
            <nav className="site-nav-mobile-links" aria-label="Principal móvil">
              {navLinks.map((l) => (
                <Link key={l.href} href={l.href} className="site-nav-mobile-link" onClick={() => setOpen(false)}>
                  {l.label}
                </Link>
              ))}
              {hasAdopter ? (
                <Link href="/mis-solicitudes" className="site-nav-mobile-link" onClick={() => setOpen(false)}>
                  Mis solicitudes
                </Link>
              ) : null}
              <Link href={panelHref} className="btn btn-primary site-nav-mobile-panel" onClick={() => setOpen(false)}>
                Ir al panel
              </Link>
            </nav>
          </div>,
          document.body
        )
      : null;

  return (
    <>
      <header className="site-header">
        <div className="container site-header-inner">
          <Link href="/" className="site-logo" onClick={() => setOpen(false)}>
            <span className="site-logo-mark" aria-hidden>
              🐾
            </span>
            FriendInMe
          </Link>

          <button
            type="button"
            className="site-menu-btn"
            aria-label={open ? "Cerrar menú" : "Abrir menú"}
            aria-expanded={open}
            aria-controls="site-mobile-nav"
            data-open={open}
            onClick={() => setOpen((v) => !v)}
          >
            <span aria-hidden />
            <span aria-hidden />
            <span aria-hidden />
          </button>

          <nav className="site-nav-desktop" aria-label="Principal">
            {navLinks.map((l) => (
              <Link key={l.href} href={l.href} className="site-nav-link">
                {l.label}
              </Link>
            ))}
            {hasAdopter ? (
              <Link href="/mis-solicitudes" className="site-nav-link">
                Mis solicitudes
              </Link>
            ) : null}
            <Link href={panelHref} className="btn btn-secondary site-nav-panel-btn">
              <span aria-hidden>👤</span> Panel
            </Link>
          </nav>
        </div>
      </header>
      {mobileSheet}
    </>
  );
}
