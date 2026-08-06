"""
Songs Presenter
===============

Facade untuk seluruh presenter Songs.

Router hanya berinteraksi dengan class ini.
"""

from __future__ import annotations

from .presenters.detail import build_detail
from .presenters.form import build_form
from .presenters.index import build_index
from .presenters.statistics import build_statistics
from .presenters.table import build_table


class SongPresenter:
    """
    Facade presenter untuk feature Songs.
    """

    # ==========================================================
    # INDEX
    # ==========================================================

    index = staticmethod(
        build_index,
    )

    # ==========================================================
    # TABLE
    # ==========================================================

    table = staticmethod(
        build_table,
    )

    # ==========================================================
    # FORM
    # ==========================================================

    form = staticmethod(
        build_form,
    )

    # ==========================================================
    # DETAIL
    # ==========================================================

    detail = staticmethod(
        build_detail,
    )

    # ==========================================================
    # STATISTICS
    # ==========================================================

    statistics = staticmethod(
        build_statistics,
    )
