from typing import Optional

from app.core.auth import hash_password
from app.core.database import get_clean_dict_cursor
from app.utils.logger import log


class JokiRepository:
    """
    Repository untuk Master Joki.

    Tanggung jawab:
    - CRUD Master Joki
    - Validasi kode/nama
    - Status aktif/nonaktif
    - Data autentikasi Joki
    - Statistik Joki

    Catatan keamanan:
    - password_hash hanya digunakan untuk proses autentikasi.
    - Query listing tidak mengembalikan password_hash.
    """

    # ==========================================================
    # READ
    # ==========================================================

    @staticmethod
    def get_all(keyword: Optional[str] = None):
        """
        Mengambil seluruh data joki untuk kebutuhan listing.

        password_hash sengaja tidak diambil.
        """
        sql = """
            SELECT
                id,
                kode,
                nama,
                harga_per_judul,
                no_hp,
                keterangan,
                aktif,
                created_at,
                updated_at
            FROM joki
        """

        params = []

        if keyword:
            sql += """
                WHERE LOWER(kode) LIKE LOWER(%s)
                   OR LOWER(nama) LIKE LOWER(%s)
            """
            keyword_pattern = f"%{keyword}%"
            params.extend([keyword_pattern, keyword_pattern])

        sql += " ORDER BY nama ASC"

        with get_clean_dict_cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    @staticmethod
    def get_paginated(
        page: int = 1,
        per_page: int = 20,
        keyword: Optional[str] = None,
        aktif: Optional[bool] = None,
    ) -> dict:
        """
        Mengambil data joki dengan pagination.
        """

        offset = (page - 1) * per_page

        where_conditions = []
        params = []

        if keyword:
            where_conditions.append(
                "(LOWER(kode) LIKE LOWER(%s) OR LOWER(nama) LIKE LOWER(%s))"
            )

            keyword_pattern = f"%{keyword}%"
            params.extend([keyword_pattern, keyword_pattern])

        if aktif is not None:
            where_conditions.append("aktif = %s")
            params.append(aktif)

        where_clause = ""

        if where_conditions:
            where_clause = "WHERE " + " AND ".join(where_conditions)

        # ------------------------------------------------------
        # COUNT
        # ------------------------------------------------------

        count_sql = f"""
            SELECT COUNT(*) AS total
            FROM joki
            {where_clause}
        """

        with get_clean_dict_cursor() as cur:
            cur.execute(count_sql, params)
            row = cur.fetchone()
            total = row["total"] if row else 0

        if total == 0:
            return {
                "data": [],
                "total": 0,
                "page": page,
                "per_page": per_page,
                "total_pages": 0,
            }

        # ------------------------------------------------------
        # DATA
        # ------------------------------------------------------

        sql = f"""
            SELECT
                id,
                kode,
                nama,
                harga_per_judul,
                no_hp,
                keterangan,
                aktif,
                created_at,
                updated_at
            FROM joki
            {where_clause}
            ORDER BY nama ASC
            LIMIT %s OFFSET %s
        """

        data_params = list(params)
        data_params.extend([per_page, offset])

        with get_clean_dict_cursor() as cur:
            cur.execute(sql, data_params)
            data = cur.fetchall()

        return {
            "data": data,
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": (total + per_page - 1) // per_page,
        }

    @staticmethod
    def get_by_id(joki_id: int):
        """
        Mengambil data lengkap Joki berdasarkan ID.

        Digunakan untuk kebutuhan internal/admin.
        Dapat mengandung password_hash.
        """
        with get_clean_dict_cursor() as cur:
            cur.execute(
                "SELECT * FROM joki WHERE id = %s",
                (joki_id,),
            )
            return cur.fetchone()

    @staticmethod
    def get_by_id_public(joki_id: int):
        """
        Mengambil data Joki tanpa password_hash.

        Digunakan untuk API/public response.
        """
        with get_clean_dict_cursor() as cur:
            cur.execute(
                """
                SELECT
                    id,
                    kode,
                    nama,
                    harga_per_judul,
                    no_hp,
                    keterangan,
                    aktif,
                    created_at,
                    updated_at
                FROM joki
                WHERE id = %s
                """,
                (joki_id,),
            )
            return cur.fetchone()

    @staticmethod
    def get_by_kode(kode: str) -> Optional[dict]:
        """
        Mengambil data lengkap Joki berdasarkan kode.

        Digunakan untuk autentikasi Joki sehingga
        password_hash tetap tersedia secara internal.
        """
        if not kode:
            return None

        with get_clean_dict_cursor() as cur:
            cur.execute(
                """
                SELECT *
                FROM joki
                WHERE LOWER(kode) = LOWER(%s)
                """,
                (kode.strip(),),
            )
            return cur.fetchone()

    @staticmethod
    def get_by_name(nama: str) -> Optional[dict]:
        """Mengambil data Joki berdasarkan nama."""

        if not nama:
            return None

        with get_clean_dict_cursor() as cur:
            cur.execute(
                """
                SELECT *
                FROM joki
                WHERE LOWER(nama) = LOWER(%s)
                """,
                (nama.strip(),),
            )
            return cur.fetchone()

    @staticmethod
    def get_by_ids(ids: list[int]) -> list[dict]:
        """Mengambil data Joki berdasarkan list ID."""

        if not ids:
            return []

        placeholders = ",".join(["%s"] * len(ids))

        with get_clean_dict_cursor() as cur:
            cur.execute(
                f"""
                SELECT
                    id,
                    kode,
                    nama,
                    harga_per_judul,
                    no_hp,
                    keterangan,
                    aktif,
                    created_at,
                    updated_at
                FROM joki
                WHERE id IN ({placeholders})
                ORDER BY nama ASC
                """,
                ids,
            )
            return cur.fetchall()

    @staticmethod
    def get_harga(joki_id: int):
        with get_clean_dict_cursor() as cur:
            cur.execute(
                """
                SELECT harga_per_judul
                FROM joki
                WHERE id = %s
                """,
                (joki_id,),
            )

            row = cur.fetchone()

            return row["harga_per_judul"] if row else 0

    @staticmethod
    def get_name(joki_id: int):
        with get_clean_dict_cursor() as cur:
            cur.execute(
                """
                SELECT nama
                FROM joki
                WHERE id = %s
                """,
                (joki_id,),
            )

            row = cur.fetchone()

            return row["nama"] if row else None

    @staticmethod
    def get_active():
        with get_clean_dict_cursor() as cur:
            cur.execute(
                """
                SELECT
                    id,
                    kode,
                    nama,
                    harga_per_judul
                FROM joki
                WHERE aktif = TRUE
                ORDER BY nama
                """
            )

            return cur.fetchall()

    # ==========================================================
    # AUTHENTICATION
    # ==========================================================

    @staticmethod
    def get_login_data(kode: str) -> Optional[dict]:
        """
        Mengambil data yang diperlukan untuk login Joki.

        Hanya digunakan oleh proses autentikasi.
        password_hash tetap berada di server.
        """

        if not kode:
            return None

        with get_clean_dict_cursor() as cur:
            cur.execute(
                """
                SELECT
                    id,
                    kode,
                    nama,
                    password_hash,
                    aktif
                FROM joki
                WHERE LOWER(kode) = LOWER(%s)
                LIMIT 1
                """,
                (kode.strip(),),
            )

            return cur.fetchone()

    # ==========================================================
    # CREATE
    # ==========================================================

    @staticmethod
    def create(
        kode: str,
        nama: str,
        harga_per_judul: float,
        no_hp: str = "",
        keterangan: str = "",
        aktif: bool = True,
        password: Optional[str] = None,
    ):
        """
        Membuat Joki baru.

        Password wajib diberikan untuk akun Joki baru.
        Password langsung di-hash sebelum disimpan.
        """

        if not password:
            raise ValueError("Password Joki wajib diisi.")

        password_hash = hash_password(password)

        with get_clean_dict_cursor(commit=True) as cur:
            cur.execute(
                """
                INSERT INTO joki (
                    kode,
                    nama,
                    harga_per_judul,
                    no_hp,
                    keterangan,
                    aktif,
                    password_hash
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id
                """,
                (
                    kode,
                    nama,
                    harga_per_judul,
                    no_hp,
                    keterangan,
                    aktif,
                    password_hash,
                ),
            )

            row = cur.fetchone()
            new_id = row["id"]

        log.info(f"[JOKI] berhasil tambah id={new_id}, kode={kode}")

        return new_id

    # ==========================================================
    # UPDATE
    # ==========================================================

    @staticmethod
    def update(
        joki_id: int,
        kode: str,
        nama: str,
        harga_per_judul: float,
        no_hp: str,
        keterangan: str,
        aktif: bool,
        password: Optional[str] = None,
    ):
        """
        Update data Joki.

        Jika password kosong/None:
            password lama dipertahankan.

        Jika password diberikan:
            password baru di-hash dan disimpan.
        """

        with get_clean_dict_cursor(commit=True) as cur:

            if password:
                password_hash = hash_password(password)

                cur.execute(
                    """
                    UPDATE joki
                    SET
                        kode = %s,
                        nama = %s,
                        harga_per_judul = %s,
                        no_hp = %s,
                        keterangan = %s,
                        aktif = %s,
                        password_hash = %s,
                        updated_at = NOW()
                    WHERE id = %s
                    """,
                    (
                        kode,
                        nama,
                        harga_per_judul,
                        no_hp,
                        keterangan,
                        aktif,
                        password_hash,
                        joki_id,
                    ),
                )

                log.info(
                    f"[JOKI] update id={joki_id} termasuk password"
                )

            else:
                cur.execute(
                    """
                    UPDATE joki
                    SET
                        kode = %s,
                        nama = %s,
                        harga_per_judul = %s,
                        no_hp = %s,
                        keterangan = %s,
                        aktif = %s,
                        updated_at = NOW()
                    WHERE id = %s
                    """,
                    (
                        kode,
                        nama,
                        harga_per_judul,
                        no_hp,
                        keterangan,
                        aktif,
                        joki_id,
                    ),
                )

                log.info(
                    f"[JOKI] update id={joki_id} tanpa perubahan password"
                )

    # ==========================================================
    # PASSWORD
    # ==========================================================

    @staticmethod
    def update_password(joki_id: int, password: str):
        """
        Mengubah password Joki secara langsung.
        """

        if not password:
            raise ValueError("Password tidak boleh kosong.")

        password_hash = hash_password(password)

        with get_clean_dict_cursor(commit=True) as cur:
            cur.execute(
                """
                UPDATE joki
                SET
                    password_hash = %s,
                    updated_at = NOW()
                WHERE id = %s
                """,
                (
                    password_hash,
                    joki_id,
                ),
            )

        log.info(f"[JOKI] password diperbarui id={joki_id}")

    # ==========================================================
    # BULK UPDATE STATUS
    # ==========================================================

    @staticmethod
    def bulk_update_status(ids: list[int], aktif: bool) -> int:
        """Update status multiple Joki."""

        if not ids:
            return 0

        placeholders = ",".join(["%s"] * len(ids))

        with get_clean_dict_cursor(commit=True) as cur:
            cur.execute(
                f"""
                UPDATE joki
                SET
                    aktif = %s,
                    updated_at = NOW()
                WHERE id IN ({placeholders})
                """,
                [aktif] + ids,
            )

            updated = cur.rowcount

        log.info(
            f"[JOKI] bulk update status "
            f"{updated} joki to {aktif}"
        )

        return updated

    # ==========================================================
    # DELETE
    # ==========================================================

    @staticmethod
    def delete(joki_id: int):
        with get_clean_dict_cursor(commit=True) as cur:
            cur.execute(
                """
                DELETE FROM joki
                WHERE id = %s
                """,
                (joki_id,),
            )

        log.info(f"[JOKI] delete id={joki_id}")

    # ==========================================================
    # TOGGLE
    # ==========================================================

    @staticmethod
    def toggle_status(joki_id: int):
        with get_clean_dict_cursor(commit=True) as cur:
            cur.execute(
                """
                UPDATE joki
                SET
                    aktif = NOT aktif,
                    updated_at = NOW()
                WHERE id = %s
                RETURNING aktif
                """,
                (joki_id,),
            )

            result = cur.fetchone()

            return result["aktif"] if result else None

    # ==========================================================
    # VALIDATION
    # ==========================================================

    @staticmethod
    def exists_nama(
        nama: str,
        exclude_id: Optional[int] = None,
    ) -> bool:

        sql = """
            SELECT 1
            FROM joki
            WHERE LOWER(nama) = LOWER(%s)
        """

        params = [nama]

        if exclude_id is not None:
            sql += " AND id <> %s"
            params.append(exclude_id)

        with get_clean_dict_cursor() as cur:
            cur.execute(sql, params)

            return cur.fetchone() is not None

    @staticmethod
    def exists_kode(
        kode: str,
        exclude_id: Optional[int] = None,
    ) -> bool:

        sql = """
            SELECT 1
            FROM joki
            WHERE LOWER(kode) = LOWER(%s)
        """

        params = [kode]

        if exclude_id is not None:
            sql += " AND id <> %s"
            params.append(exclude_id)

        with get_clean_dict_cursor() as cur:
            cur.execute(sql, params)

            return cur.fetchone() is not None

    # ==========================================================
    # STATISTICS
    # ==========================================================

    @staticmethod
    def get_statistics():

        with get_clean_dict_cursor() as cur:
            cur.execute(
                """
                SELECT
                    COUNT(*) AS total,

                    COUNT(*) FILTER (
                        WHERE aktif = TRUE
                    ) AS aktif,

                    COUNT(*) FILTER (
                        WHERE aktif = FALSE
                    ) AS nonaktif,

                    COALESCE(
                        MIN(harga_per_judul),
                        0
                    ) AS harga_terendah,

                    COALESCE(
                        MAX(harga_per_judul),
                        0
                    ) AS harga_tertinggi,

                    COALESCE(
                        ROUND(AVG(harga_per_judul), 0),
                        0
                    ) AS rata_harga,

                    COALESCE(
                        (
                            SELECT COUNT(DISTINCT joki_id)
                            FROM catatan
                        ),
                        0
                    ) AS digunakan

                FROM joki
                """
            )

            return cur.fetchone()
