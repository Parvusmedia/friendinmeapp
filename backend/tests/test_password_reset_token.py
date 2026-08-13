from datetime import timedelta

from app.utils.security import (
    create_password_reset_token,
    decode_password_reset_token,
    decode_token,
)


def test_password_reset_token_roundtrip():
    token = create_password_reset_token(42)
    assert decode_password_reset_token(token) == 42
    payload = decode_token(token)
    assert payload is not None
    assert payload.get("sub") == "password_reset"


def test_password_reset_token_rejects_other_sub():
    from app.utils.security import create_access_token

    token = create_access_token(
        {"sub": "adopter_results", "user_id": 99},
        expires_delta=timedelta(minutes=10),
    )
    assert decode_password_reset_token(token) is None
