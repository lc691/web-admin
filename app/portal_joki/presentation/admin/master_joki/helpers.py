"""Helper bersama untuk endpoint Master Joki."""

from fastapi.responses import RedirectResponse


BASE_URL = "/admin/portal-joki/joki"


def redirect_joki(*, success: str | None = None, error: str | None = None):
    """Redirect kembali ke halaman Master Joki dengan status singkat."""
    if success:
        url = f"{BASE_URL}?success={success}"
    elif error:
        url = f"{BASE_URL}?error={error}"
    else:
        url = BASE_URL

    return RedirectResponse(url, status_code=303)
