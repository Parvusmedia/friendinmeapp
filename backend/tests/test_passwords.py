from app.utils.passwords import generate_temporary_password


def test_generate_temporary_password_length_and_charset():
    pw = generate_temporary_password(16)
    assert len(pw) == 16
    assert pw.isalnum()
    # Uniqueness across calls (extremely unlikely to collide)
    other = generate_temporary_password(16)
    assert pw != other


def test_generate_temporary_password_min_length():
    pw = generate_temporary_password(4)
    assert len(pw) >= 12
