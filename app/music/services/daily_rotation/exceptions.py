class DailyRotationError(Exception):
    """Kesalahan bisnis Daily Rotation."""

class NoEligibleSongsError(DailyRotationError):
    """Tidak ada judul yang memenuhi cooldown 72 jam."""
