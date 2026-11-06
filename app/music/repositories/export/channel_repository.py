from __future__ import annotations


class ChannelExportRepository:
    """
    Repository untuk export lagu per channel dan seluruh channel.
    """

    @staticmethod
    def songs_by_channel(cursor, channel_id: int):
        cursor.execute(
            """
            SELECT
                s.id AS song_id,
                s.artist_id AS artist_id,
                a.channel_id AS channel_id,
                c.name AS channel_name,
                s.title,
                a.name AS artist,
                s.release_date,
                s.status,
                s.youtube_url

            FROM songs s

            JOIN artists a
                ON a.id = s.artist_id

            JOIN channels c
                ON c.id = a.channel_id

            WHERE a.channel_id = %s

            ORDER BY s.id
            """,
            (channel_id,),
        )

        return cursor.fetchall()

    @staticmethod
    def all_channels(cursor):
        cursor.execute(
            """
            SELECT
                s.id AS song_id,
                s.artist_id AS artist_id,
                a.channel_id AS channel_id,
                c.name AS channel_name,
                s.title,
                a.name AS artist,
                s.release_date,
                s.status,
                s.youtube_url

            FROM songs s

            JOIN artists a
                ON a.id = s.artist_id

            JOIN channels c
                ON c.id = a.channel_id

            ORDER BY
                c.name,
                s.id
            """
        )

        return cursor.fetchall()
