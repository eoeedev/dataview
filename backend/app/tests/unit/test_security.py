"""보안 유틸리티 단위 테스트"""
import pytest

from app.core.security import decrypt_password, encrypt_password


def test_암호화_복호화_일치():
    plain = "my_secret_password_123"
    encrypted = encrypt_password(plain)
    assert encrypted != plain
    assert decrypt_password(encrypted) == plain


def test_암호화_결과는_매번_다를_수_있음():
    # Fernet은 IV가 랜덤이므로 같은 입력도 다른 출력 가능
    p = "same_password"
    e1 = encrypt_password(p)
    e2 = encrypt_password(p)
    # 복호화 결과는 같아야 함
    assert decrypt_password(e1) == decrypt_password(e2) == p


def test_빈_문자열도_암호화됨():
    encrypted = encrypt_password("")
    assert decrypt_password(encrypted) == ""
