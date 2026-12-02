"""Validasi parameter Daily Rotation."""


def validate_target(target: int | None) -> None:
    if target is not None and target < 1:
        raise ValueError("Target harus lebih besar dari 0.")
    if target is not None and target > 10000:
        raise ValueError("Target maksimal 10.000 lagu per batch.")


def validate_batch_id(batch_id: int) -> None:
    if batch_id < 1:
        raise ValueError("Batch ID tidak valid.")
