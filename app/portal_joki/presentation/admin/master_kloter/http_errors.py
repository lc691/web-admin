"""Translate Kloter application errors into legacy Web HTTP responses."""

from fastapi import HTTPException

from app.portal_joki.modules.master_kloter.service import KloterError


def web_http_exception(error: KloterError) -> HTTPException:
    status_code = {
        "validation": 400,
        "conflict": 400,
        "not_found": 404,
        "operation_failed": 500,
    }.get(error.code, 500)
    return HTTPException(status_code=status_code, detail=error.message)
