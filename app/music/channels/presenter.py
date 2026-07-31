"""
Channel Presenter - Orchestrator

Orchestrator yang mengimport dan mengekspos semua presenter dari folder presenters/.
Setiap file di presenters/ menangani satu fungsi spesifik.
"""

from app.music.channels.presenters.index import IndexPresenter
from app.music.channels.presenters.create import CreatePresenter
from app.music.channels.presenters.edit import EditPresenter
from app.music.channels.presenters.detail import DetailPresenter
from app.music.channels.presenters.statistics import StatisticsPresenter
from app.music.channels.presenters.bulk import BulkPresenter
from app.music.channels.presenters.formatters import FormattersPresenter
from app.music.channels.presenters.badges import BadgesPresenter
from app.music.channels.presenters.errors import ErrorPresenter


class ChannelPresenter(
    IndexPresenter,
    CreatePresenter,
    EditPresenter,
    DetailPresenter,
    StatisticsPresenter,
    BulkPresenter,
    FormattersPresenter,
    BadgesPresenter,
    ErrorPresenter,
):
    """
    Channel Presenter - Gabungan semua presenter.
    
    Menggabungkan semua presenter dari folder presenters/ menjadi satu class.
    """
    pass


# Export semua method yang dibutuhkan
__all__ = ['ChannelPresenter']