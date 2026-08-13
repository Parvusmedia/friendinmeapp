from fastapi import HTTPException

from app.utils.adopter_access import require_adopter_access


class _FakeDb:
    def __init__(self, row):
        self._row = row

    def get(self, _model, _id):
        return self._row


class _Row:
    def __init__(self, email: str):
        self.email = email


def test_require_adopter_access_email_ok():
    row = _Row("a@example.com")
    got = require_adopter_access(_FakeDb(row), 1, email="A@example.com")
    assert got is row


def test_require_adopter_access_email_forbidden():
    row = _Row("a@example.com")
    try:
        require_adopter_access(_FakeDb(row), 1, email="other@example.com")
        assert False, "expected 403"
    except HTTPException as exc:
        assert exc.status_code == 403


def test_require_adopter_access_missing_profile():
    try:
        require_adopter_access(_FakeDb(None), 99, email="x@example.com")
        assert False, "expected 404"
    except HTTPException as exc:
        assert exc.status_code == 404
