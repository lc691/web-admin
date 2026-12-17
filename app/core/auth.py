"""
Authentication utilities untuk session management dan password handling.

Mendukung:
- Web Portal
- Android API
- Signed-cookie session authentication
- Session expiration
- CSRF session token
- Password bcrypt
- Legacy MD5 password compatibility
"""

import hashlib
import hmac
import math

from datetime import datetime, timezone
from functools import wraps
from typing import Any, Dict, Optional

import bcrypt

from itsdangerous import (
    URLSafeTimedSerializer,
    BadSignature,
    SignatureExpired,
)

from fastapi import HTTPException, Request

from app.core.csrf import (
    CSRF_SESSION_KEY,
    generate_csrf_token,
    get_csrf_token,
)

from app.core.config import settings
from app.utils.logger import log


# =========================================================
# CONFIGURATION
# =========================================================

DEFAULT_SESSION_MAX_AGE = int(
    settings.AUTH_COOKIE_MAX_AGE
)

# Remember Me maksimal 7 hari.
REMEMBER_SESSION_MAX_AGE = 7 * 24 * 60 * 60

# Batas maksimum masa berlaku signed session.
MAX_SESSION_MAX_AGE = max(
    DEFAULT_SESSION_MAX_AGE,
    REMEMBER_SESSION_MAX_AGE,
)

# Signed session serializer.
serializer = URLSafeTimedSerializer(
    settings.SECRET_KEY
)


# =========================================================
# SESSION HANDLING
# =========================================================

def create_session(
    user_data: Dict[str, Any],
    expires_in: Optional[int] = None,
) -> str:
    """
    Membuat signed session token.

    Args:
        user_data:
            Data user yang akan disimpan dalam session.

        expires_in:
            Masa berlaku token dalam detik.
            Default mengikuti AUTH_COOKIE_MAX_AGE.

    Returns:
        Signed session token.

    Raises:
        TypeError:
            Jika tipe data tidak valid.

        ValueError:
            Jika masa berlaku tidak valid atau melebihi batas.
    """

    if not isinstance(user_data, dict):
        raise TypeError(
            "user_data harus berupa dictionary"
        )

    if expires_in is None:
        expires_in = DEFAULT_SESSION_MAX_AGE

    if (
        not isinstance(expires_in, int)
        or isinstance(expires_in, bool)
    ):
        raise TypeError(
            "expires_in harus berupa integer"
        )

    if expires_in <= 0:
        raise ValueError(
            "expires_in harus lebih besar dari 0"
        )

    if expires_in > MAX_SESSION_MAX_AGE:
        raise ValueError(
            f"Masa berlaku session tidak boleh melebihi "
            f"{MAX_SESSION_MAX_AGE} detik"
        )

    # Salin data agar dictionary asli tidak berubah.
    payload = dict(user_data)

    # Pastikan session memiliki CSRF token.
    if get_csrf_token(payload) is None:
        payload[CSRF_SESSION_KEY] = generate_csrf_token()

    # Gunakan UTC untuk konsistensi waktu.
    now = datetime.now(timezone.utc).timestamp()

    # Simpan waktu kedaluwarsa.
    payload["exp"] = now + expires_in

    # Buat signed token.
    token = serializer.dumps(payload)

    log.debug(
        "Session created | username=%s | expires_in=%s",
        payload.get("username", "unknown"),
        expires_in,
    )

    return token


def read_session(
    token: str,
) -> Dict[str, Any]:
    """
    Memvalidasi dan membaca signed session token.

    Pemeriksaan:
    - Format token.
    - Signature token.
    - Maksimum usia token.
    - Format payload.
    - Expiration timestamp.
    - Batas maksimum masa berlaku session.

    Raises:
        BadSignature:
            Jika token invalid atau kedaluwarsa.
    """

    if (
        not isinstance(token, str)
        or not token
    ):
        raise BadSignature(
            "Invalid session token"
        )

    try:
        # Batas usia token berdasarkan timestamp
        # penerbitan yang ditandatangani serializer.
        data = serializer.loads(
            token,
            max_age=MAX_SESSION_MAX_AGE,
        )

    except SignatureExpired as exc:
        log.warning(
            "Session signature expired"
        )

        raise BadSignature(
            "Token expired"
        ) from exc

    except BadSignature:
        log.warning(
            "Invalid session signature"
        )

        raise

    # Pastikan payload berupa dictionary.
    if not isinstance(data, dict):
        raise BadSignature(
            "Invalid session payload"
        )

    # Ambil expiration timestamp.
    exp = data.get("exp")

    # bool merupakan subclass int di Python,
    # sehingga harus ditolak secara eksplisit.
    if (
        not isinstance(exp, (int, float))
        or isinstance(exp, bool)
        or not math.isfinite(exp)
    ):
        raise BadSignature(
            "Invalid session expiration"
        )

    now = datetime.now(timezone.utc).timestamp()

    # Periksa apakah session sudah kedaluwarsa.
    if exp <= now:
        log.warning(
            "Session expired | username=%s",
            data.get("username", "unknown"),
        )

        raise BadSignature(
            "Token expired"
        )

    # Pastikan sisa masa berlaku tidak melebihi
    # batas maksimum yang diperbolehkan.
    remaining_lifetime = exp - now

    if remaining_lifetime > MAX_SESSION_MAX_AGE:
        log.warning(
            "Session expiration exceeds maximum | username=%s",
            data.get("username", "unknown"),
        )

        raise BadSignature(
            "Session expiration exceeds maximum lifetime"
        )

    return data


def destroy_session(
    token: str,
) -> bool:
    """
    Memvalidasi token sebelum proses logout.

    Catatan:
    Fungsi ini belum melakukan pencabutan token di server.

    Signed stateless token tetap dapat digunakan sampai
    kedaluwarsa jika salinannya masih dimiliki pihak lain.

    Penghapusan cookie dilakukan oleh endpoint logout.

    Returns:
        True jika proses validasi logout dapat dilanjutkan.
        False jika terjadi kesalahan internal.
    """

    try:
        read_session(token)

        log.debug(
            "Session validated for logout"
        )

        return True

    except BadSignature:
        # Token invalid atau sudah kedaluwarsa.
        # Logout tetap dapat dilanjutkan karena cookie
        # akan dihapus oleh endpoint logout.
        return True

    except Exception:
        log.exception(
            "Error while validating session for logout"
        )

        return False


def get_user_from_session(
    token: str,
) -> Optional[Dict[str, Any]]:
    """
    Mengambil data user dari session token.

    Returns:
        Data user jika session valid.
        None jika token tidak valid atau terjadi kesalahan.
    """

    try:
        return read_session(token)

    except BadSignature:
        return None

    except Exception:
        log.exception(
            "Error getting user from session"
        )

        return None


# =========================================================
# PASSWORD HANDLING
# =========================================================

def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    """
    Verifikasi password dengan dukungan bcrypt
    dan MD5 lama.

    Password baru menggunakan bcrypt.
    MD5 dipertahankan untuk kompatibilitas data lama.
    """

    if (
        not isinstance(plain_password, str)
        or not plain_password
        or not isinstance(hashed_password, str)
        or not hashed_password
    ):
        return False

    # Bcrypt: $2a$, $2b$, $2y$
    if hashed_password.startswith("$2"):
        try:
            return bcrypt.checkpw(
                plain_password.encode("utf-8"),
                hashed_password.encode("utf-8"),
            )

        except Exception:
            log.exception(
                "Bcrypt verification error"
            )

            return False

    # Legacy MD5.
    legacy_hash = hashlib.md5(
        plain_password.encode("utf-8")
    ).hexdigest()

    return hmac.compare_digest(
        legacy_hash,
        hashed_password,
    )


def hash_password(
    password: str,
    use_bcrypt: bool = True,
) -> str:
    """
    Membuat password hash.

    Default menggunakan bcrypt dengan cost factor 12.

    MD5 hanya dipertahankan untuk kompatibilitas lama.

    Args:
        password:
            Password asli.

        use_bcrypt:
            True menggunakan bcrypt.
            False menggunakan MD5.

    Returns:
        Password hash.
    """

    if (
        not isinstance(password, str)
        or not password
    ):
        raise ValueError(
            "Password cannot be empty"
        )

    if use_bcrypt:
        try:
            hashed = bcrypt.hashpw(
                password.encode("utf-8"),
                bcrypt.gensalt(rounds=12),
            ).decode("utf-8")

            log.debug(
                "Password hashed with bcrypt"
            )

            return hashed

        except Exception:
            log.exception(
                "Bcrypt hashing error"
            )

            raise

    log.warning(
        "Using legacy MD5 hashing"
    )

    return hashlib.md5(
        password.encode("utf-8")
    ).hexdigest()


def is_password_weak(
    password: str,
) -> bool:
    """
    Memeriksa apakah password terlalu lemah.
    """

    if (
        not isinstance(password, str)
        or len(password) < 8
    ):
        return True

    common_passwords = {
        "password",
        "12345678",
        "qwerty123",
        "admin123",
        "password123",
        "123456789",
        "admin",
        "root",
    }

    return password.lower() in common_passwords


def migrate_password_to_bcrypt(
    plain_password: str,
    md5_hash: str,
) -> Optional[str]:
    """
    Migrasi password MD5 ke bcrypt jika password valid.

    Returns:
        Hash bcrypt baru jika verifikasi berhasil.
        None jika password tidak cocok.
    """

    if (
        not isinstance(plain_password, str)
        or not plain_password
        or not isinstance(md5_hash, str)
        or not md5_hash
    ):
        return None

    legacy_hash = hashlib.md5(
        plain_password.encode("utf-8")
    ).hexdigest()

    if not hmac.compare_digest(
        legacy_hash,
        md5_hash,
    ):
        return None

    return hash_password(
        plain_password,
        use_bcrypt=True,
    )


# =========================================================
# REQUEST HELPERS
# =========================================================

def get_current_user(
    request: Request,
) -> Optional[Dict[str, Any]]:
    """
    Mengambil user dari request.state.
    """

    return getattr(
        request.state,
        "user",
        None,
    )


def get_current_user_id(
    request: Request,
) -> Optional[int]:
    """
    Mengambil ID user yang sedang login.
    """

    user = get_current_user(request)

    if not user:
        return None

    return user.get("user_id")


def get_current_username(
    request: Request,
) -> Optional[str]:
    """
    Mengambil username user yang sedang login.
    """

    user = get_current_user(request)

    if not user:
        return None

    return user.get("username")


def is_authenticated(
    request: Request,
) -> bool:
    """
    Memeriksa status autentikasi request.
    """

    return get_current_user(request) is not None


def is_admin(
    request: Request,
) -> bool:
    """
    Memeriksa apakah user merupakan Admin.

    Pemeriksaan:
    - Role eksplisit harus admin jika tersedia.
    - User ID harus terdaftar sebagai Admin
      atau username harus sesuai ADMIN_USERNAME.
    """

    user = get_current_user(request)

    if not user:
        return False

    # Role eksplisit harus Admin.
    role = user.get("role")

    if role:
        if str(role).lower() != "admin":
            return False

    user_id = user.get("user_id")

    if user_id is not None:
        try:
            if int(user_id) in settings.admin_ids_list:
                return True

        except (TypeError, ValueError):
            pass

    username = user.get("username")

    return username == settings.ADMIN_USERNAME


# =========================================================
# SESSION DECORATORS
# =========================================================

def require_auth(func):
    """
    Decorator untuk endpoint yang membutuhkan autentikasi.
    """

    @wraps(func)
    async def wrapper(
        request: Request,
        *args,
        **kwargs,
    ):

        if not is_authenticated(request):
            raise HTTPException(
                status_code=401,
                detail="Authentication required",
            )

        return await func(
            request,
            *args,
            **kwargs,
        )

    return wrapper


def require_admin(func):
    """
    Decorator untuk endpoint khusus Admin.
    """

    @wraps(func)
    async def wrapper(
        request: Request,
        *args,
        **kwargs,
    ):

        if not is_authenticated(request):
            raise HTTPException(
                status_code=401,
                detail="Authentication required",
            )

        if not is_admin(request):
            raise HTTPException(
                status_code=403,
                detail="Admin access required",
            )

        return await func(
            request,
            *args,
            **kwargs,
        )

    return wrapper


# =========================================================
# SESSION TOKEN UTILITIES
# =========================================================

def generate_session_token(
    user_id: int,
    username: str,
    extra_data: Optional[dict] = None,
) -> str:
    """
    Membuat session token dengan data standar.

    Args:
        user_id:
            ID user.

        username:
            Username user.

        extra_data:
            Data tambahan yang ingin disimpan dalam session.

    Returns:
        Signed session token.
    """

    session_data = {
        "user_id": user_id,
        "username": username,
        **(extra_data or {}),
    }

    return create_session(
        session_data
    )
