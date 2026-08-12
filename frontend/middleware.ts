import { NextRequest, NextResponse } from "next/server";

/** Host legacy → dominio canónico (refuerzo; el 301 principal es Nginx). */
const LEGACY_HOST = "friendinme.pmediaplus.com";
const CANONICAL_ORIGIN = "https://friendinme.app";

export function middleware(request: NextRequest) {
  const host = (request.headers.get("host") || "").split(":")[0].toLowerCase();
  if (host === LEGACY_HOST || host === `www.${LEGACY_HOST}`) {
    const dest = new URL(request.nextUrl.pathname + request.nextUrl.search, CANONICAL_ORIGIN);
    return NextResponse.redirect(dest, 301);
  }
  return NextResponse.next();
}

export const config = {
  matcher: ["/((?!_next/static|_next/image|favicon.ico).*)"],
};
