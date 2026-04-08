"""
보안 유틸리티: 비밀번호 암호화/복호화.
Fernet 대칭 암호화를 사용한다. 키는 APP_SECRET_KEY에서 파생한다.
비밀번호는 절대 평문으로 저장/로깅하지 않는다.
"""
import base64
import hashlib

from cryptography.fernet import Fernet

from app.core.config import get_settings


def _get_fernet() -> Fernet:
    """
    앱 시크릿 키에서 Fernet 키를 파생해 Fernet 인스턴스를 반환한다.
    키 길이가 맞지 않아도 SHA-256으로 32바이트를 만들어 안전하게 처리한다.
    """
    settings = get_settings()
    raw_key = settings.APP_SECRET_KEY.encode()
    # SHA-256으로 32바이트 추출 → base64url 인코딩
    derived = hashlib.sha256(raw_key).digest()
    fernet_key = base64.urlsafe_b64encode(derived)
    return Fernet(fernet_key)


def encrypt_password(plain: str) -> str:
    """평문 비밀번호를 암호화해 문자열로 반환한다."""
    return _get_fernet().encrypt(plain.encode()).decode()


def decrypt_password(encrypted: str) -> str:
    """암호화된 비밀번호를 복호화해 평문을 반환한다."""
    return _get_fernet().decrypt(encrypted.encode()).decode()
