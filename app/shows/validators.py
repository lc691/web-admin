# from urllib.parse import urlparse


# def is_valid_url(url: str) -> bool:
#     try:
#         u = urlparse(url)
#         return u.scheme in ("http", "https") and bool(u.netloc)
#     except Exception:
#         return False


from urllib.parse import urlparse


def is_valid_url(url: str) -> bool:
    try:
        u = urlparse(url.strip())

        return (
            u.scheme in ("http", "https")
            and bool(u.hostname)
            and not u.username
            and not u.password
        )
    except (ValueError, AttributeError):
        return False
