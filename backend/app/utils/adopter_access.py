"""Verificación de acceso a perfiles de adoptante (email o magic link)."""

from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.adopter import AdopterProfile
from app.utils.security import decode_adopter_results_token


def require_adopter_access(
    db: Session,
    adopter_id: int,
    *,
    email: str | None = None,
    access_token: str | None = None,
) -> AdopterProfile:
    """Exige email coincidente o un magic-link de resultados válido para ese id."""
    row = db.get(AdopterProfile, adopter_id)
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Perfil no encontrado")

    if access_token:
        token_id = decode_adopter_results_token(access_token.strip())
        if token_id == adopter_id:
            return row

    if email and row.email.strip().lower() == email.strip().lower():
        return row

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="No autorizado. Usa el email de tu perfil o un enlace válido.",
    )
