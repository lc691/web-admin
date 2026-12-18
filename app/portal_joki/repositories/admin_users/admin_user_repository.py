"""Database access for Portal Joki web-admin accounts."""
from typing import Any, Dict, List, Optional
from app.core.database import get_dict_cursor

class AdminUserRepository:
    TABLE = "portal_joki_admin_users"
    SAFE_COLUMNS = """
        id, username, full_name, is_active, created_by_username,
        last_login_at, created_at, updated_at
    """

    @classmethod
    def list_all(cls) -> List[Dict[str, Any]]:
        with get_dict_cursor() as (cursor, _):
            cursor.execute(f"SELECT {cls.SAFE_COLUMNS} FROM {cls.TABLE} ORDER BY is_active DESC, username ASC")
            return [dict(row) for row in cursor.fetchall()]

    @classmethod
    def get_by_id(cls, user_id: int) -> Optional[Dict[str, Any]]:
        with get_dict_cursor() as (cursor, _):
            cursor.execute(f"SELECT {cls.SAFE_COLUMNS} FROM {cls.TABLE} WHERE id = %s", (user_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    @classmethod
    def get_by_username(cls, username: str) -> Optional[Dict[str, Any]]:
        with get_dict_cursor() as (cursor, _):
            cursor.execute(
                f"""SELECT id, username, full_name, password_hash, is_active,
                           created_by_username, last_login_at, created_at, updated_at
                    FROM {cls.TABLE} WHERE LOWER(username) = LOWER(%s) LIMIT 1""",
                (username,),
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    @classmethod
    def create(cls, *, username: str, full_name: str, password_hash: str,
               created_by_username: str) -> Dict[str, Any]:
        with get_dict_cursor(commit=True) as (cursor, _):
            cursor.execute(
                f"""INSERT INTO {cls.TABLE}
                    (username, full_name, password_hash, created_by_username)
                    VALUES (%s, %s, %s, %s) RETURNING {cls.SAFE_COLUMNS}""",
                (username, full_name, password_hash, created_by_username),
            )
            row = cursor.fetchone()
            return dict(row) if row else {}

    @classmethod
    def update_profile(cls, user_id: int, *, username: str, full_name: str) -> Optional[Dict[str, Any]]:
        with get_dict_cursor(commit=True) as (cursor, _):
            cursor.execute(
                f"""UPDATE {cls.TABLE} SET username = %s, full_name = %s, updated_at = NOW()
                    WHERE id = %s RETURNING {cls.SAFE_COLUMNS}""",
                (username, full_name, user_id),
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    @classmethod
    def set_active(cls, user_id: int, is_active: bool) -> Optional[Dict[str, Any]]:
        with get_dict_cursor(commit=True) as (cursor, _):
            cursor.execute(
                f"""UPDATE {cls.TABLE} SET is_active = %s, updated_at = NOW()
                    WHERE id = %s RETURNING {cls.SAFE_COLUMNS}""",
                (is_active, user_id),
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    @classmethod
    def set_password(cls, user_id: int, password_hash: str) -> bool:
        with get_dict_cursor(commit=True) as (cursor, _):
            cursor.execute(
                f"UPDATE {cls.TABLE} SET password_hash = %s, updated_at = NOW() WHERE id = %s",
                (password_hash, user_id),
            )
            return cursor.rowcount == 1

    @classmethod
    def update_last_login(cls, user_id: int) -> None:
        with get_dict_cursor(commit=True) as (cursor, _):
            cursor.execute(
                f"UPDATE {cls.TABLE} SET last_login_at = NOW() WHERE id = %s AND is_active = TRUE",
                (user_id,),
            )

    @classmethod
    def is_active(cls, user_id: int) -> bool:
        with get_dict_cursor() as (cursor, _):
            cursor.execute(f"SELECT is_active FROM {cls.TABLE} WHERE id = %s", (user_id,))
            row = cursor.fetchone()
            return bool(row and row["is_active"])
