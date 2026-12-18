"""Repository for administrator activity history."""
from typing import Any, Dict, List, Optional, Tuple
from app.core.database import get_dict_cursor

class ActivityRepository:
    @staticmethod
    def record(*, admin_id: Optional[int], username: str, action: str, module: str,
               entity: str, entity_id: Optional[str] = None, ip_address: Optional[str] = None,
               user_agent: Optional[str] = None, description: Optional[str] = None) -> None:
        with get_dict_cursor(commit=True) as (cursor, _):
            cursor.execute(
                """INSERT INTO admin_audit_logs
                    (admin_id, username, action, module, entity, entity_id,
                     ip_address, user_agent, description)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                (admin_id, username[:255], action[:120], module[:80], entity[:160],
                 entity_id[:120] if entity_id else None, ip_address[:255] if ip_address else None,
                 user_agent[:1000] if user_agent else None, description),
            )

    @staticmethod
    def list_page(*, page: int = 1, page_size: int = 40, module: Optional[str] = None,
                  search: Optional[str] = None) -> Tuple[List[Dict[str, Any]], int]:
        clauses = []
        params: list[Any] = []
        if module:
            clauses.append("LOWER(module) = LOWER(%s)")
            params.append(module)
        if search:
            clauses.append(
                "(username ILIKE %s OR action ILIKE %s OR entity ILIKE %s "
                "OR COALESCE(description, '') ILIKE %s OR COALESCE(entity_id, '') ILIKE %s)"
            )
            value = f"%{search}%"
            params.extend([value, value, value, value, value])
        where = " WHERE " + " AND ".join(clauses) if clauses else ""
        safe_page = max(1, int(page))
        safe_size = max(1, min(int(page_size), 100))
        offset = (safe_page - 1) * safe_size
        with get_dict_cursor() as (cursor, _):
            cursor.execute("SELECT COUNT(*) AS total FROM admin_audit_logs" + where, tuple(params))
            total_row = cursor.fetchone() or {}
            total = int(total_row.get("total", 0))
            cursor.execute(
                """SELECT id, admin_id, username, action, module, entity, entity_id,
                          ip_address, description, created_at
                   FROM admin_audit_logs"""
                + where + " ORDER BY created_at DESC, id DESC LIMIT %s OFFSET %s",
                tuple(params + [safe_size, offset]),
            )
            rows = [dict(row) for row in cursor.fetchall()]
        return rows, total

    @staticmethod
    def list_modules() -> List[str]:
        with get_dict_cursor() as (cursor, _):
            cursor.execute(
                """SELECT DISTINCT module FROM admin_audit_logs
                   WHERE module IS NOT NULL AND module <> '' ORDER BY module"""
            )
            return [str(row["module"]) for row in cursor.fetchall()]
