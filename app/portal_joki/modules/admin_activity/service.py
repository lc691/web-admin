"""Audit logging and query service for admin activities."""
import logging
from typing import Any, Dict, List, Optional, Tuple
from app.portal_joki.repositories.admin_activity.activity_repository import ActivityRepository

logger = logging.getLogger(__name__)

class AdminActivityService:
    @staticmethod
    def record(*, admin_id: Optional[int], username: str, action: str, module: str,
               entity: str, entity_id: Optional[str] = None, ip_address: Optional[str] = None,
               user_agent: Optional[str] = None, description: Optional[str] = None) -> bool:
        try:
            ActivityRepository.record(
                admin_id=admin_id, username=username, action=action, module=module,
                entity=entity, entity_id=entity_id, ip_address=ip_address,
                user_agent=user_agent, description=description,
            )
            return True
        except Exception:
            logger.exception("Failed to write admin activity")
            return False

    @classmethod
    def record_admin_request(cls, *, user: Dict[str, Any], method: str, path: str,
                             route_name: Optional[str], route_path: Optional[str],
                             status_code: int, ip_address: Optional[str],
                             user_agent: Optional[str]) -> bool:
        raw_id = user.get("user_id") if user.get("auth_source") == "portal_joki_admin_users" else None
        try:
            admin_id = int(raw_id) if raw_id is not None else None
        except (TypeError, ValueError):
            admin_id = None
        numeric_segments = [part for part in path.split("/") if part.isdigit()]
        return cls.record(
            admin_id=admin_id,
            username=str(user.get("username") or "unknown"),
            action=(route_name or method.upper())[:120],
            module="PORTAL_JOKI",
            entity=(route_path or path)[:160],
            entity_id=numeric_segments[-1] if numeric_segments else None,
            ip_address=ip_address,
            user_agent=user_agent,
            description=f"{method.upper()} {path} completed with HTTP {status_code}",
        )

    @staticmethod
    def list_page(*, page: int = 1, page_size: int = 40, module: Optional[str] = None,
                  search: Optional[str] = None) -> Tuple[List[Dict[str, Any]], int]:
        return ActivityRepository.list_page(page=page, page_size=page_size, module=module, search=search)

    @staticmethod
    def list_modules() -> List[str]:
        return ActivityRepository.list_modules()
