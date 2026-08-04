# app/music/services/import/result.py

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class ImportError:
    row: int
    message: str


@dataclass(slots=True)
class ImportResult:
    total: int = 0
    inserted: int = 0
    updated: int = 0
    failed: int = 0
    errors: list[ImportError] = field(default_factory=list)

    @property
    def success(self) -> int:
        return self.inserted + self.updated

    @property
    def has_errors(self) -> bool:
        return bool(self.errors)

    def add_error(self, row: int, message: str) -> None:
        self.failed += 1
        self.errors.append(
            ImportError(
                row=row,
                message=message,
            )
        )
