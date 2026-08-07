from __future__ import annotations

from datetime import date

from app.music.repositories.importer.types import (
    ImportMode,
    ParsedResult,
    ParsedSong,
)


class ParseService:
    """
    Parse imported text.
    """

    DELIMITERS = (
        "\t",
        ",",
        "|",
    )

    @classmethod
    def text(
        cls,
        content: str,
    ) -> ParsedResult:

        songs: list[ParsedSong] = []

        mode: ImportMode | None = None

        for row, line in enumerate(
            content.splitlines(),
            start=1,
        ):

            line = line.strip()

            if not line:
                continue

            parts = None

            for delimiter in cls.DELIMITERS:

                values = [
                    part.strip()
                    for part in line.split(delimiter)
                ]

                if len(values) in (2, 3, 4):
                    parts = values
                    break

            if parts is None:
                raise ValueError(
                    f"Baris {row}: Format tidak valid."
                )

            # ------------------------------------------
            # Detect mode
            # ------------------------------------------

            if mode is None:

                mode = {
                    2: ImportMode.RELEASE_DATE,
                    3: ImportMode.NORMAL,
                    4: ImportMode.FULL,
                }[
                    len(parts)
                ]

            elif len(parts) != {
                ImportMode.RELEASE_DATE: 2,
                ImportMode.NORMAL: 3,
                ImportMode.FULL: 4,
            }[
                mode
            ]:
                raise ValueError(
                    f"Baris {row}: Jumlah kolom tidak konsisten."
                )

            # ------------------------------------------
            # Parse
            # ------------------------------------------

            if mode is ImportMode.RELEASE_DATE:

                title, release_date = parts

                songs.append(
                    ParsedSong(
                        title=title,
                        release_date=date.fromisoformat(
                            release_date,
                        ),
                    )
                )

            elif mode is ImportMode.NORMAL:

                title, artist, status = parts

                songs.append(
                    ParsedSong(
                        title=title,
                        artist=artist,
                        status=status.casefold().replace(
                            " ",
                            "_",
                        ),
                    )
                )

            else:

                (
                    title,
                    artist,
                    status,
                    release_date,
                ) = parts

                songs.append(
                    ParsedSong(
                        title=title,
                        artist=artist,
                        status=status.casefold().replace(
                            " ",
                            "_",
                        ),
                        release_date=date.fromisoformat(
                            release_date,
                        ),
                    )
                )

        return ParsedResult(
            mode=mode or ImportMode.NORMAL,
            songs=songs,
        )
