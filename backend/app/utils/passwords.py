"""Generación de contraseñas temporales para altas de panel."""

from __future__ import annotations

import secrets
import string

_ALPHABET = string.ascii_letters + string.digits


def generate_temporary_password(length: int = 16) -> str:
    """Contraseña aleatoria URL-safe para enviar por email una sola vez."""
    if length < 12:
        length = 12
    return "".join(secrets.choice(_ALPHABET) for _ in range(length))
