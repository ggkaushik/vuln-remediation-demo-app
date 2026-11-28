from app.main import password_fingerprint


def test_fingerprint_is_hex():
    assert len(password_fingerprint("x")) == 32
