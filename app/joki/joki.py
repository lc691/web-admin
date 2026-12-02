from fastapi import APIRouter, Form, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from starlette.status import HTTP_302_FOUND

from app.core.templates import templates
from app.utils.logger import log

from ..portal_joki.repositories.master.joki_repo import JokiRepository


router = APIRouter(
    prefix="/joki",
    tags=["Master Joki"],
)


# ==========================================================
# INDEX
# ==========================================================

@router.get("", response_class=HTMLResponse)
def index(
    request: Request,
    keyword: str = Query(
        "",
        description="Kata kunci pencarian",
    ),
    page: int = Query(
        1,
        ge=1,
        description="Halaman",
    ),
    per_page: int = Query(
        20,
        ge=5,
        le=100,
        description="Jumlah per halaman",
    ),
):
    """
    Menampilkan daftar Master Joki.
    """

    result = JokiRepository.get_paginated(
        keyword=keyword,
        page=page,
        per_page=per_page,
    )

    stats = JokiRepository.get_statistics()

    return templates.TemplateResponse(
        "joki/index.html",
        {
            "request": request,
            "title": "Master Joki",
            "data": result["data"],
            "stats": stats,
            "keyword": keyword,
            "page": result["page"],
            "per_page": result["per_page"],
            "total": result["total"],
            "total_pages": result["total_pages"],
        },
    )


# ==========================================================
# ADD FORM
# ==========================================================

@router.get(
    "/add",
    response_class=HTMLResponse,
)
def add_form(request: Request):

    return templates.TemplateResponse(
        "joki/form.html",
        {
            "request": request,
            "title": "Tambah Joki",
            "mode": "add",
            "item": None,
        },
    )


# ==========================================================
# ADD SUBMIT
# ==========================================================

@router.post("/add")
def add(
    kode: str = Form(...),
    nama: str = Form(...),
    harga_per_judul: float = Form(...),
    password: str = Form(...),
    password_confirm: str = Form(...),
    no_hp: str = Form(""),
    keterangan: str = Form(""),
    aktif: bool = Form(True),
):
    """
    Menambahkan Joki baru.

    Password wajib untuk akun Joki baru.
    """

    # ------------------------------------------------------
    # NORMALISASI
    # ------------------------------------------------------

    kode = kode.strip()
    nama = nama.strip()
    no_hp = no_hp.strip()
    keterangan = keterangan.strip()

    log.info(
        f"[JOKI] tambah: kode={kode}, nama={nama}"
    )

    # ------------------------------------------------------
    # VALIDASI KODE
    # ------------------------------------------------------

    if not kode:
        raise HTTPException(
            status_code=400,
            detail="Kode Joki wajib diisi.",
        )

    if JokiRepository.exists_kode(kode):
        raise HTTPException(
            status_code=400,
            detail="Kode sudah digunakan.",
        )

    # ------------------------------------------------------
    # VALIDASI NAMA
    # ------------------------------------------------------

    if not nama:
        raise HTTPException(
            status_code=400,
            detail="Nama Joki wajib diisi.",
        )

    if JokiRepository.exists_nama(nama):
        raise HTTPException(
            status_code=400,
            detail="Nama sudah digunakan.",
        )

    # ------------------------------------------------------
    # VALIDASI HARGA
    # ------------------------------------------------------

    if harga_per_judul <= 0:
        raise HTTPException(
            status_code=400,
            detail="Harga per judul harus lebih dari 0.",
        )

    # ------------------------------------------------------
    # VALIDASI PASSWORD
    # ------------------------------------------------------

    if not password:
        raise HTTPException(
            status_code=400,
            detail="Password Joki wajib diisi.",
        )

    if len(password) < 6:
        raise HTTPException(
            status_code=400,
            detail="Password minimal 6 karakter.",
        )

    if password != password_confirm:
        raise HTTPException(
            status_code=400,
            detail="Konfirmasi password tidak sama.",
        )

    # ------------------------------------------------------
    # CREATE
    # ------------------------------------------------------

    JokiRepository.create(
        kode=kode,
        nama=nama,
        harga_per_judul=harga_per_judul,
        no_hp=no_hp,
        keterangan=keterangan,
        aktif=aktif,
        password=password,
    )

    log.info(
        f"[JOKI] berhasil tambah: {kode}"
    )

    return RedirectResponse(
        "/joki?success=1",
        status_code=HTTP_302_FOUND,
    )


# ==========================================================
# EDIT FORM
# ==========================================================

@router.get(
    "/edit/{joki_id}",
    response_class=HTMLResponse,
)
def edit_form(
    request: Request,
    joki_id: int,
):
    """
    Menampilkan form edit Joki.
    """

    item = JokiRepository.get_by_id(joki_id)

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Joki tidak ditemukan.",
        )

    return templates.TemplateResponse(
        "joki/form.html",
        {
            "request": request,
            "title": "Edit Joki",
            "mode": "edit",
            "item": item,
        },
    )


# ==========================================================
# EDIT SUBMIT
# ==========================================================

@router.post("/edit/{joki_id}")
def edit(
    joki_id: int,
    kode: str = Form(...),
    nama: str = Form(...),
    harga_per_judul: float = Form(...),
    password: str = Form(""),
    password_confirm: str = Form(""),
    no_hp: str = Form(""),
    keterangan: str = Form(""),
    aktif: bool = Form(True),
):
    """
    Memperbarui data Joki.

    Password:
    - kosong -> password lama tetap
    - diisi -> password diganti
    """

    # ------------------------------------------------------
    # NORMALISASI
    # ------------------------------------------------------

    kode = kode.strip()
    nama = nama.strip()
    password = password.strip()
    password_confirm = password_confirm.strip()
    no_hp = no_hp.strip()
    keterangan = keterangan.strip()

    log.info(
        f"[JOKI] update id={joki_id}"
    )

    # ------------------------------------------------------
    # CEK DATA
    # ------------------------------------------------------

    item = JokiRepository.get_by_id(joki_id)

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Joki tidak ditemukan.",
        )

    # ------------------------------------------------------
    # VALIDASI KODE
    # ------------------------------------------------------

    if not kode:
        raise HTTPException(
            status_code=400,
            detail="Kode Joki wajib diisi.",
        )

    if JokiRepository.exists_kode(
        kode,
        joki_id,
    ):
        raise HTTPException(
            status_code=400,
            detail="Kode sudah digunakan.",
        )

    # ------------------------------------------------------
    # VALIDASI NAMA
    # ------------------------------------------------------

    if not nama:
        raise HTTPException(
            status_code=400,
            detail="Nama Joki wajib diisi.",
        )

    if JokiRepository.exists_nama(
        nama,
        joki_id,
    ):
        raise HTTPException(
            status_code=400,
            detail="Nama sudah digunakan.",
        )

    # ------------------------------------------------------
    # VALIDASI HARGA
    # ------------------------------------------------------

    if harga_per_judul <= 0:
        raise HTTPException(
            status_code=400,
            detail="Harga per judul harus lebih dari 0.",
        )

    # ------------------------------------------------------
    # VALIDASI PASSWORD
    # ------------------------------------------------------

    if password:

        if len(password) < 6:
            raise HTTPException(
                status_code=400,
                detail="Password minimal 6 karakter.",
            )

        if password != password_confirm:
            raise HTTPException(
                status_code=400,
                detail="Konfirmasi password tidak sama.",
            )

    elif password_confirm:
        raise HTTPException(
            status_code=400,
            detail="Password baru belum diisi.",
        )

    # ------------------------------------------------------
    # UPDATE
    # ------------------------------------------------------

    JokiRepository.update(
        joki_id=joki_id,
        kode=kode,
        nama=nama,
        harga_per_judul=harga_per_judul,
        no_hp=no_hp,
        keterangan=keterangan,
        aktif=aktif,
        password=password or None,
    )

    log.info(
        f"[JOKI] berhasil update id={joki_id}"
    )

    return RedirectResponse(
        "/joki?success=1",
        status_code=HTTP_302_FOUND,
    )


# ==========================================================
# DELETE
# ==========================================================

@router.post("/delete/{joki_id}")
def delete(joki_id: int):

    log.info(
        f"[JOKI] delete id={joki_id}"
    )

    item = JokiRepository.get_by_id(joki_id)

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Joki tidak ditemukan.",
        )

    JokiRepository.delete(joki_id)

    log.info(
        f"[JOKI] berhasil delete id={joki_id}"
    )

    return RedirectResponse(
        "/joki?deleted=1",
        status_code=HTTP_302_FOUND,
    )


# ==========================================================
# TOGGLE STATUS
# ==========================================================

@router.post("/toggle/{joki_id}")
def toggle(joki_id: int):

    log.info(
        f"[JOKI] toggle id={joki_id}"
    )

    item = JokiRepository.get_by_id(joki_id)

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Joki tidak ditemukan.",
        )

    new_status = JokiRepository.toggle_status(
        joki_id
    )

    log.info(
        f"[JOKI] status baru "
        f"id={joki_id}: {new_status}"
    )

    return RedirectResponse(
        "/joki?toggled=1",
        status_code=HTTP_302_FOUND,
    )


# ==========================================================
# BULK DELETE
# ==========================================================

@router.post("/bulk-delete")
def bulk_delete(
    ids: str = Form(...),
):

    if not ids:
        raise HTTPException(
            status_code=400,
            detail="IDs tidak boleh kosong.",
        )

    id_list = [
        int(i)
        for i in ids.split(",")
        if i.strip().isdigit()
    ]

    if not id_list:
        raise HTTPException(
            status_code=400,
            detail="IDs tidak valid.",
        )

    log.info(
        f"[JOKI] bulk delete: "
        f"{len(id_list)} joki"
    )

    deleted = 0

    for joki_id in id_list:

        try:
            item = JokiRepository.get_by_id(joki_id)

            if not item:
                continue

            JokiRepository.delete(joki_id)
            deleted += 1

        except Exception as e:
            log.error(
                f"[JOKI] gagal delete "
                f"id={joki_id}: {e}"
            )

    log.info(
        f"[JOKI] berhasil bulk delete: "
        f"{deleted} joki"
    )

    return RedirectResponse(
        f"/joki?deleted={deleted}",
        status_code=HTTP_302_FOUND,
    )


# ==========================================================
# BULK UPDATE STATUS
# ==========================================================

@router.post("/bulk-status")
def bulk_status(
    ids: str = Form(...),
    aktif: bool = Form(...),
):

    if not ids:
        raise HTTPException(
            status_code=400,
            detail="IDs tidak boleh kosong.",
        )

    id_list = [
        int(i)
        for i in ids.split(",")
        if i.strip().isdigit()
    ]

    if not id_list:
        raise HTTPException(
            status_code=400,
            detail="IDs tidak valid.",
        )

    log.info(
        f"[JOKI] bulk update status: "
        f"{len(id_list)} joki -> {aktif}"
    )

    updated = JokiRepository.bulk_update_status(
        id_list,
        aktif,
    )

    log.info(
        f"[JOKI] berhasil bulk update status: "
        f"{updated} joki"
    )

    return RedirectResponse(
        f"/joki?updated={updated}",
        status_code=HTTP_302_FOUND,
    )


# ==========================================================
# API ENDPOINTS
# ==========================================================

@router.get("/api")
def api_get_all(
    keyword: str = "",
):
    """
    API daftar Joki.

    Tidak mengembalikan password_hash.
    """

    data = JokiRepository.get_all(keyword)

    return {
        "success": True,
        "data": data,
        "total": len(data),
    }


@router.get("/api/{joki_id}")
def api_get_by_id(
    joki_id: int,
):
    """
    API detail Joki.

    password_hash tidak dikembalikan.
    """

    item = JokiRepository.get_by_id_public(
        joki_id
    )

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Joki tidak ditemukan.",
        )

    return {
        "success": True,
        "data": item,
    }


@router.get("/api/stats")
def api_get_stats():

    stats = JokiRepository.get_statistics()

    return {
        "success": True,
        "data": stats,
    }
