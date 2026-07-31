"""
Artists Duplicate Repository - Complete Implementation
======================================================

Repository untuk pengecekan dan manajemen artist duplikat dengan:
- Check duplicate by name per channel
- Find duplicate artists
- List all duplicates
- Duplicate statistics
- Bulk duplicate check
- Duplicate resolution helpers
- Merge artists (with songs)

Repository hanya bertanggung jawab menjalankan query PostgreSQL.
"""

from __future__ import annotations

from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime

from app.core.database import get_dict_cursor, get_dict_cursor_with_commit

from .types import ArtistDuplicateCheck


# ==========================================================
# FIND DUPLICATE NAME
# ==========================================================

def find_duplicate_name(
    *,
    channel_id: int,
    name: str,
    exclude_artist_id: Optional[int] = None,
) -> bool:
    """
    Return True if duplicate name exists in the same channel.
    
    Args:
        channel_id: Channel ID
        name: Artist name to check
        exclude_artist_id: Exclude this ID for updates
        
    Returns:
        True if duplicate exists
    """
    sql = """
        SELECT EXISTS(
            SELECT 1
            FROM artists
            WHERE
                channel_id = %s
                AND LOWER(TRIM(name)) = LOWER(TRIM(%s))
    """
    params: List[Any] = [channel_id, name]

    if exclude_artist_id is not None:
        sql += " AND id <> %s"
        params.append(exclude_artist_id)

    sql += " ) AS exists"

    with get_dict_cursor() as (cursor, _):
        cursor.execute(sql, params)
        return cursor.fetchone()["exists"]


def find_duplicate_name_case_insensitive(
    *,
    channel_id: int,
    name: str,
    exclude_artist_id: Optional[int] = None,
) -> bool:
    """
    Alias for find_duplicate_name.
    """
    return find_duplicate_name(
        channel_id=channel_id,
        name=name,
        exclude_artist_id=exclude_artist_id,
    )


# ==========================================================
# FIND DUPLICATE ARTIST
# ==========================================================

def find_duplicate_artist(
    *,
    channel_id: int,
    name: str,
    exclude_artist_id: Optional[int] = None,
) -> Optional[Dict[str, Any]]:
    """
    Return duplicate artist if exists.
    
    Args:
        channel_id: Channel ID
        name: Artist name
        exclude_artist_id: Exclude this ID
        
    Returns:
        Artist dict or None
    """
    sql = """
        SELECT
            a.id,
            a.channel_id,
            c.name AS channel_name,
            a.name,
            COUNT(DISTINCT s.id) AS song_count,
            a.created_at,
            a.updated_at
        FROM artists a
        INNER JOIN channels c ON c.id = a.channel_id
        LEFT JOIN songs s ON s.artist_id = a.id
        WHERE
            a.channel_id = %s
            AND LOWER(TRIM(a.name)) = LOWER(TRIM(%s))
    """
    params: List[Any] = [channel_id, name]

    if exclude_artist_id is not None:
        sql += " AND a.id <> %s"
        params.append(exclude_artist_id)

    sql += """
        GROUP BY a.id, a.channel_id, c.name, a.name, a.created_at, a.updated_at
        LIMIT 1
    """

    with get_dict_cursor() as (cursor, _):
        cursor.execute(sql, params)
        row = cursor.fetchone()
        return dict(row) if row else None


def find_duplicate_artist_by_id(
    artist_id: int,
) -> Optional[Dict[str, Any]]:
    """
    Find duplicate artists for a specific artist.
    
    Args:
        artist_id: Artist ID
        
    Returns:
        Duplicate artist or None
    """
    with get_dict_cursor() as (cursor, _):
        # Get artist details
        cursor.execute("""
            SELECT channel_id, name
            FROM artists
            WHERE id = %s
        """, (artist_id,))
        artist = cursor.fetchone()
        
        if not artist:
            return None
        
        # Find duplicate
        return find_duplicate_artist(
            channel_id=artist['channel_id'],
            name=artist['name'],
            exclude_artist_id=artist_id,
        )


# ==========================================================
# FIND DUPLICATES LIST
# ==========================================================

def find_duplicates(
    channel_id: Optional[int] = None,
    min_count: int = 2,
    include_details: bool = False,
) -> List[Dict[str, Any]]:
    """
    Return all duplicate artists grouped by channel and name.
    
    Args:
        channel_id: Optional channel filter
        min_count: Minimum count to include
        include_details: Include duplicate details
        
    Returns:
        List of duplicate groups
    """
    sql = """
        SELECT
            a.channel_id,
            c.name AS channel_name,
            LOWER(TRIM(a.name)) AS normalized_name,
            COUNT(*) AS total,
            STRING_AGG(a.id::text, ', ' ORDER BY a.id) AS artist_ids,
            STRING_AGG(a.name, ', ' ORDER BY a.id) AS artist_names,
            MIN(a.created_at) AS oldest,
            MAX(a.created_at) AS newest,
            SUM(song_counts.song_count) AS total_songs
        FROM artists a
        INNER JOIN channels c ON c.id = a.channel_id
        LEFT JOIN (
            SELECT artist_id, COUNT(*) AS song_count
            FROM songs
            GROUP BY artist_id
        ) song_counts ON song_counts.artist_id = a.id
        WHERE 1=1
    """
    params: List[Any] = []

    if channel_id:
        sql += " AND a.channel_id = %s"
        params.append(channel_id)

    sql += """
        GROUP BY a.channel_id, c.name, LOWER(TRIM(a.name))
        HAVING COUNT(*) >= %s
        ORDER BY total DESC, normalized_name
    """
    params.append(min_count)

    with get_dict_cursor() as (cursor, _):
        cursor.execute(sql, params)
        duplicates = [dict(row) for row in cursor.fetchall()]
        
        if include_details and duplicates:
            for dup in duplicates:
                artist_ids = [int(id) for id in dup['artist_ids'].split(', ')]
                dup['artists'] = get_artists_by_ids(artist_ids)
        
        return duplicates


def find_duplicates_by_channel(channel_id: int) -> List[Dict[str, Any]]:
    """
    Find duplicates in a specific channel.
    
    Args:
        channel_id: Channel ID
        
    Returns:
        List of duplicate groups
    """
    return find_duplicates(channel_id=channel_id)


def find_duplicates_with_songs(
    channel_id: Optional[int] = None,
    min_count: int = 2,
) -> List[Dict[str, Any]]:
    """
    Find duplicate artists that have songs.
    
    Args:
        channel_id: Optional channel filter
        min_count: Minimum count to include
        
    Returns:
        List of duplicate groups with song info
    """
    sql = """
        SELECT
            a.channel_id,
            c.name AS channel_name,
            LOWER(TRIM(a.name)) AS normalized_name,
            COUNT(*) AS total,
            STRING_AGG(a.id::text, ', ' ORDER BY a.id) AS artist_ids,
            STRING_AGG(a.name, ', ' ORDER BY a.id) AS artist_names,
            SUM(song_counts.song_count) AS total_songs,
            MIN(a.created_at) AS oldest,
            MAX(a.created_at) AS newest
        FROM artists a
        INNER JOIN channels c ON c.id = a.channel_id
        INNER JOIN (
            SELECT artist_id, COUNT(*) AS song_count
            FROM songs
            GROUP BY artist_id
        ) song_counts ON song_counts.artist_id = a.id
        WHERE 1=1
    """
    params: List[Any] = []

    if channel_id:
        sql += " AND a.channel_id = %s"
        params.append(channel_id)

    sql += """
        GROUP BY a.channel_id, c.name, LOWER(TRIM(a.name))
        HAVING COUNT(*) >= %s AND SUM(song_counts.song_count) > 0
        ORDER BY total DESC, normalized_name
    """
    params.append(min_count)

    with get_dict_cursor() as (cursor, _):
        cursor.execute(sql, params)
        return [dict(row) for row in cursor.fetchall()]


# ==========================================================
# GET ARTISTS BY IDS
# ==========================================================

def get_artists_by_ids(artist_ids: List[int]) -> List[Dict[str, Any]]:
    """
    Get artists by list of IDs with song counts.
    
    Args:
        artist_ids: List of artist IDs
        
    Returns:
        List of artists
    """
    if not artist_ids:
        return []

    with get_dict_cursor() as (cursor, _):
        cursor.execute("""
            SELECT
                a.id,
                a.name,
                a.channel_id,
                c.name AS channel_name,
                COUNT(DISTINCT s.id) AS song_count,
                a.created_at,
                a.updated_at
            FROM artists a
            INNER JOIN channels c ON c.id = a.channel_id
            LEFT JOIN songs s ON s.artist_id = a.id
            WHERE a.id = ANY(%s)
            GROUP BY a.id, a.name, a.channel_id, c.name, a.created_at, a.updated_at
            ORDER BY a.id
        """, (artist_ids,))
        return [dict(row) for row in cursor.fetchall()]


# ==========================================================
# DUPLICATE STATISTICS
# ==========================================================

def get_duplicate_statistics() -> Dict[str, Any]:
    """
    Get statistics about duplicates.
    
    Returns:
        Dict with duplicate statistics
    """
    with get_dict_cursor() as (cursor, _):
        # Total duplicates
        cursor.execute("""
            SELECT
                COUNT(*) AS total_duplicate_groups,
                SUM(count) AS total_duplicate_artists
            FROM (
                SELECT
                    channel_id,
                    LOWER(TRIM(name)) AS normalized_name,
                    COUNT(*) AS count
                FROM artists
                GROUP BY channel_id, LOWER(TRIM(name))
                HAVING COUNT(*) > 1
            ) duplicates
        """)
        stats = dict(cursor.fetchone())
        
        # Top duplicate channels
        cursor.execute("""
            SELECT
                c.id,
                c.name,
                COUNT(*) AS duplicate_groups,
                SUM(dup.count) AS duplicate_artists
            FROM (
                SELECT
                    channel_id,
                    LOWER(TRIM(name)) AS normalized_name,
                    COUNT(*) AS count
                FROM artists
                GROUP BY channel_id, LOWER(TRIM(name))
                HAVING COUNT(*) > 1
            ) dup
            JOIN channels c ON dup.channel_id = c.id
            GROUP BY c.id, c.name
            ORDER BY duplicate_artists DESC
            LIMIT 10
        """)
        stats['top_channels'] = [dict(row) for row in cursor.fetchall()]
        
        # Duplicates with songs
        cursor.execute("""
            SELECT
                COUNT(*) AS duplicates_with_songs
            FROM (
                SELECT
                    a.channel_id,
                    LOWER(TRIM(a.name)) AS normalized_name,
                    COUNT(*) AS count
                FROM artists a
                INNER JOIN songs s ON s.artist_id = a.id
                GROUP BY a.channel_id, LOWER(TRIM(a.name))
                HAVING COUNT(*) > 1
            ) duplicates
        """)
        stats['duplicates_with_songs'] = cursor.fetchone()['duplicates_with_songs']
        
        # Total duplicate songs
        cursor.execute("""
            SELECT
                SUM(song_count) AS total_duplicate_songs
            FROM (
                SELECT
                    a.id,
                    COUNT(s.id) AS song_count
                FROM artists a
                INNER JOIN songs s ON s.artist_id = a.id
                WHERE EXISTS (
                    SELECT 1
                    FROM artists a2
                    WHERE a2.channel_id = a.channel_id
                      AND LOWER(TRIM(a2.name)) = LOWER(TRIM(a.name))
                      AND a2.id != a.id
                )
                GROUP BY a.id
            ) duplicate_artist_songs
        """)
        stats['total_duplicate_songs'] = cursor.fetchone()['total_duplicate_songs'] or 0
        
        return stats


# ==========================================================
# RESOLVE DUPLICATES
# ==========================================================

def resolve_duplicate(
    keep_artist_id: int,
    delete_artist_ids: List[int],
    merge_songs: bool = True,
) -> Dict[str, Any]:
    """
    Resolve duplicates by keeping one and deleting others.
    
    Args:
        keep_artist_id: ID to keep
        delete_artist_ids: IDs to delete
        merge_songs: Move songs from deleted artists to kept artist
        
    Returns:
        Resolution result
    """
    if not delete_artist_ids:
        return {
            'success': True,
            'kept': keep_artist_id,
            'deleted': [],
            'merged_songs': 0,
            'message': 'No duplicates to delete',
        }
    
    with get_dict_cursor_with_commit() as (cursor, conn):
        # Check keep artist exists
        cursor.execute("SELECT EXISTS(SELECT 1 FROM artists WHERE id = %s)", (keep_artist_id,))
        if not cursor.fetchone()['exists']:
            return {
                'success': False,
                'error': f'Artist {keep_artist_id} not found',
            }
        
        merged_songs = 0
        
        # Merge songs if requested
        if merge_songs:
            cursor.execute("""
                UPDATE songs
                SET artist_id = %s
                WHERE artist_id = ANY(%s)
                RETURNING id
            """, (keep_artist_id, delete_artist_ids))
            merged_songs = cursor.rowcount
        
        # Delete duplicates
        cursor.execute("""
            DELETE FROM artists
            WHERE id = ANY(%s) AND id != %s
            RETURNING id
        """, (delete_artist_ids, keep_artist_id))
        
        deleted = [row['id'] for row in cursor.fetchall()]
        
        return {
            'success': True,
            'kept': keep_artist_id,
            'deleted': deleted,
            'merged_songs': merged_songs,
            'message': f'Deleted {len(deleted)} duplicates, merged {merged_songs} songs',
        }


def merge_duplicates(
    keep_artist_id: int,
    delete_artist_ids: List[int],
    merge_data: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Merge duplicate artists into one.
    
    Args:
        keep_artist_id: ID to keep
        delete_artist_ids: IDs to delete
        merge_data: Additional data to merge (name, channel_id)
        
    Returns:
        Merge result
    """
    with get_dict_cursor_with_commit() as (cursor, conn):
        # Get keep artist
        cursor.execute("SELECT * FROM artists WHERE id = %s", (keep_artist_id,))
        keep_artist = cursor.fetchone()
        if not keep_artist:
            return {'success': False, 'error': f'Artist {keep_artist_id} not found'}
        
        # Update keep artist with merge data if provided
        if merge_data:
            set_clauses = []
            params = []
            for key, value in merge_data.items():
                if key in ['name', 'channel_id']:
                    set_clauses.append(f"{key} = %s")
                    params.append(value)
            
            if set_clauses:
                set_clauses.append("updated_at = NOW()")
                params.append(keep_artist_id)
                cursor.execute(f"""
                    UPDATE artists
                    SET {', '.join(set_clauses)}
                    WHERE id = %s
                """, params)
        
        # Move songs from deleted artists to keep artist
        cursor.execute("""
            UPDATE songs
            SET artist_id = %s
            WHERE artist_id = ANY(%s)
            RETURNING id
        """, (keep_artist_id, delete_artist_ids))
        merged_songs = cursor.rowcount
        
        # Delete duplicates
        cursor.execute("""
            DELETE FROM artists
            WHERE id = ANY(%s) AND id != %s
            RETURNING id
        """, (delete_artist_ids, keep_artist_id))
        
        deleted = [row['id'] for row in cursor.fetchall()]
        
        return {
            'success': True,
            'kept': keep_artist_id,
            'deleted': deleted,
            'merged_songs': merged_songs,
            'message': f'Merged {len(deleted)} duplicates into artist {keep_artist_id}, moved {merged_songs} songs',
        }


# ==========================================================
# DUPLICATE CHECK BULK
# ==========================================================

def check_duplicates_bulk(
    artists: List[Dict[str, Any]],
) -> List[ArtistDuplicateCheck]:
    """
    Check duplicates for multiple artists.
    
    Args:
        artists: List of artist dicts with channel_id and name
        
    Returns:
        List of duplicate check results
    """
    results = []
    
    with get_dict_cursor() as (cursor, _):
        for artist in artists:
            channel_id = artist.get('channel_id')
            name = artist.get('name')
            
            if not channel_id or not name:
                results.append({
                    'is_duplicate': False,
                    'existing_id': None,
                    'existing_name': None,
                    'channel_id': channel_id or 0,
                    'name': name or '',
                    'error': 'Missing channel_id or name',
                })
                continue
            
            cursor.execute("""
                SELECT
                    id,
                    name
                FROM artists
                WHERE channel_id = %s
                  AND LOWER(TRIM(name)) = LOWER(TRIM(%s))
                LIMIT 1
            """, (channel_id, name))
            
            existing = cursor.fetchone()
            
            results.append({
                'is_duplicate': existing is not None,
                'existing_id': existing['id'] if existing else None,
                'existing_name': existing['name'] if existing else None,
                'channel_id': channel_id,
                'name': name,
            })
    
    return results


# ==========================================================
# DUPLICATE SUMMARY
# ==========================================================

def get_duplicate_summary() -> Dict[str, Any]:
    """
    Get summary of duplicate issues.
    
    Returns:
        Dict with duplicate summary
    """
    duplicates = find_duplicates(min_count=2)
    
    total_duplicates = len(duplicates)
    total_duplicate_artists = sum(d.get('total', 0) for d in duplicates)
    total_affected_channels = len(set(d.get('channel_id') for d in duplicates))
    total_songs_in_duplicates = sum(d.get('total_songs', 0) for d in duplicates)
    
    return {
        'total_duplicate_groups': total_duplicates,
        'total_duplicate_artists': total_duplicate_artists,
        'total_affected_channels': total_affected_channels,
        'total_songs_in_duplicates': total_songs_in_duplicates,
        'duplicates': duplicates,
        'has_duplicates': total_duplicates > 0,
    }


# ==========================================================
# FIND POTENTIAL DUPLICATES
# ==========================================================

def find_potential_duplicates(
    channel_id: Optional[int] = None,
    similarity_threshold: float = 0.8,
) -> List[Dict[str, Any]]:
    """
    Find potential duplicates using similarity matching.
    
    Args:
        channel_id: Optional channel filter
        similarity_threshold: Similarity threshold (0-1)
        
    Returns:
        List of potential duplicate pairs
    """
    # Note: This uses PostgreSQL trigram similarity
    # Requires pg_trgm extension
    sql = """
        SELECT
            a1.id AS id1,
            a1.name AS name1,
            a2.id AS id2,
            a2.name AS name2,
            a1.channel_id,
            c.name AS channel_name,
            SIMILARITY(a1.name, a2.name) AS similarity,
            COUNT(DISTINCT s1.id) AS songs1,
            COUNT(DISTINCT s2.id) AS songs2
        FROM artists a1
        JOIN artists a2 ON a1.channel_id = a2.channel_id AND a1.id < a2.id
        JOIN channels c ON c.id = a1.channel_id
        LEFT JOIN songs s1 ON s1.artist_id = a1.id
        LEFT JOIN songs s2 ON s2.artist_id = a2.id
        WHERE SIMILARITY(a1.name, a2.name) > %s
          AND a1.id != a2.id
    """
    params: List[Any] = [similarity_threshold]

    if channel_id:
        sql += " AND a1.channel_id = %s"
        params.append(channel_id)

    sql += """
        GROUP BY a1.id, a1.name, a2.id, a2.name, a1.channel_id, c.name
        ORDER BY similarity DESC
        LIMIT 50
    """

    with get_dict_cursor() as (cursor, _):
        cursor.execute(sql, params)
        return [dict(row) for row in cursor.fetchall()]


# ==========================================================
# EXPORT
# ==========================================================

__all__ = [
    # Check
    'find_duplicate_name',
    'find_duplicate_name_case_insensitive',
    'find_duplicate_artist',
    'find_duplicate_artist_by_id',
    
    # List
    'find_duplicates',
    'find_duplicates_by_channel',
    'find_duplicates_with_songs',
    'get_artists_by_ids',
    
    # Statistics
    'get_duplicate_statistics',
    'get_duplicate_summary',
    
    # Resolution
    'resolve_duplicate',
    'merge_duplicates',
    
    # Bulk
    'check_duplicates_bulk',
    
    # Potential
    'find_potential_duplicates',
]