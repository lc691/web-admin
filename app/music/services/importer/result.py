from __future__ import annotations

from dataclasses import dataclass, field


# ==========================================================
# IMPORT ERROR
# ==========================================================

@dataclass(slots=True)
class ImportError:
    """
    Import validation error.
    """

    row: int

    message: str


# ==========================================================
# IMPORT RESULT
# ==========================================================

@dataclass(slots=True)
class ImportResult:
    """
    Import execution result.
    """

    total: int = 0

    inserted: int = 0

    updated: int = 0

    failed: int = 0

    errors: list[ImportError] = field(
        default_factory=list,
    )

    # ======================================================
    # PROPERTIES
    # ======================================================

    @property
    def success(self) -> int:
        """
        Total successful rows.
        """

        return self.inserted + self.updated

    @property
    def has_errors(self) -> bool:
        """
        True if import contains errors.
        """

        return bool(self.errors)

    @property
    def is_success(self) -> bool:
        """
        True if every row succeeded.
        """

        return self.failed == 0

    # ======================================================
    # METHODS
    # ======================================================

    def add_error(
        self,
        row: int,
        message: str,
    ) -> None:
        """
        Append import error.
        """

        self.failed += 1

        self.errors.append(
            ImportError(
                row=row,
                message=message,
            )
        )

    def merge(
        self,
        other: "ImportResult",
    ) -> None:
        """
        Merge another import result.
        """

        self.total += other.total
        self.inserted += other.inserted
        self.updated += other.updated
        self.failed += other.failed

        self.errors.extend(
            other.errors,
        )

    def to_dict(self) -> dict:
        """
        Convert to API response.
        """

        return {
            "total": self.total,
            "success": self.success,
            "inserted": self.inserted,
            "updated": self.updated,
            "failed": self.failed,
            "has_errors": self.has_errors,
            "errors": [
                {
                    "row": error.row,
                    "message": error.message,
                }
                for error in self.errors
            ],
        }
