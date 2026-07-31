"""
Channels Duplicate Repository - Complete Implementation
=======================================================

Repository untuk pengecekan dan manajemen channel duplikat dengan:
- Check duplicate by name
- Check duplicate by email
- Find duplicate channels
- List all duplicates
- Duplicate statistics
- Bulk duplicate check
- Duplicate resolution helpers
- Channel merging (with artists and songs)

Repository hanya bertanggung jawab menjalankan query PostgreSQL.
"""

from __future__ import annotations

from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime

from app.core.database import get_dict_cursor, get_dict_cursor_with_commit

from .types import ChannelDuplicateCheck


# ==========================================================
# FIND DUPLICATE NAME
# ==========================================================

def find_duplicate_name(
    *,
    name: str,
    exclude_channel_id: Optional[int] = None,
) -> bool:
    """
    Return True if duplicate name exists.
    
    Args:
        name: Channel name to check
        exclude_channel_id: Exclude this ID for updates
        
    Returns:
        True if duplicate exists
    """
    sql = """
        SELECT EXISTS(
            SELECT 1
            FROM channels
            WHERE LOWER(TRIM(name)) = LOWER(TRIM(%s))
    """
    params: List[Any] = [name]

    if exclude_channel_id is not None:
        sql += " AND id <> %s"
        params.append(exclude_channel_id)

    sql += " ) AS exists"

    with get_dict_cursor() as (cursor, _):
        cursor.execute(sql, params)
        return cursor.fetchone()["exists"]


def find_duplicate_name_case_insensitive(
    *,
    name: str,
    exclude_channel_id: Optional[int] = None,
) -> bool:
    """
    Alias for find_duplicate_name.
    """
    return find_duplicate_name(
        name=name,
        exclude_channel_id=exclude_channel_id,
    )


# ==========================================================
# FIND DUPLICATE EMAIL
# ==========================================================

def find_duplicate_email(
    *,
    email: str,
    exclude_channel_id: Optional[int] = None,
) -> bool:
    """
    Return True if duplicate email exists.
    
    Args:
        email: Channel email to check
        exclude_channel_id: Exclude this ID for updates
        
    Returns:
        True if duplicate exists
    """
    if not email:
        return False

    sql = """
        SELECT EXISTS(
            SELECT 1
            FROM channels
            WHERE email = %s
    """
    params: List[Any] = [email]

    if exclude_channel_id is not None:
        sql += " AND id <> %s"
        params.append(exclude_channel_id)

    sql += " ) AS exists"

    with get_dict_cursor() as (cursor, _):
        cursor.execute(sql, params)
        return cursor.fetchone()["exists"]


# ==========================================================
# FIND DUPLICATE CHANNEL
# ==========================================================

def find_duplicate_channel(
    *,
    name: str,
    email: Optional[str] = None,
    exclude_channel_id: Optional[int] = None,
) -> Optional[Dict[str, Any]]:
    """
    Return duplicate channel if exists.
    
    Args:
        name: Channel name
        email: Optional channel email
        exclude_channel_id: Exclude this ID
        
    Returns:
        Channel dict or None
    """
    sql = """
        SELECT
            c.id,
            c.name,
            c.email,
            c.vermuk,
            c.notes,
            COUNT(DISTINCT a.id) AS artist_count,
            COUNT(DISTINCT s.id) AS song_count,
            c.created_at,
            c.updated_at
        FROM channels c
        LEFT JOIN artists a ON a.channel_id = c.id
        LEFT JOIN songs s ON s.artist_id = a.id
        WHERE LOWER(TRIM(c.name)) = LOWER(TRIM(%s))
    """
    params: List[Any] = [name]

    if email:
        sql += " AND c.email = %s"
        params.append(email)

    if exclude_channel_id is not None:
        sql += " AND c.id <> %s"
        params.append(exclude_channel_id)

    sql += """
        GROUP BY c.id, c.name, c.email, c.vermuk, c.notes, c.created_at, c.updated_at
        LIMIT 1
    """

    with get_dict_cursor() as (cursor, _):
        cursor.execute(sql, params)
        row = cursor.fetchone()
        return dict(row) if row else None


def find_duplicate_channel_by_id(
    channel_id: int,
) -> Optional[Dict[str, Any]]:
    """
    Find duplicate channels for a specific channel.
    
    Args:
        channel_id: Channel ID
        
    Returns:
        Duplicate channel or None
    """
    with get_dict_cursor() as (cursor, _):
        # Get channel details
        cursor.execute("""
            SELECT name, email
            FROM channels
            WHERE id = %s
        """, (channel_id,))
        channel = cursor.fetchone()
        
        if not channel:
            return None
        
        # Find duplicate by name
        return find_duplicate_channel(
            name=channel['name'],
            email=channel.get('email'),
            exclude_channel_id=channel_id,
        )


# ==========================================================
# FIND DUPLICATES LIST
# ==========================================================

def find_duplicates(
    min_count: int = 2,
    include_details: bool = False,
) -> List[Dict[str, Any]]:
    """
    Return all duplicate channels grouped by name.
    
    Args:
        min_count: Minimum count to include
        include_details: Include duplicate details
        
    Returns:
        List of duplicate groups
    """
    sql = """
        SELECT
            LOWER(TRIM(c.name)) AS normalized_name,
            STRING_AGG(c.id::text, ', ' ORDER BY c.id) AS channel_ids,
            STRING_AGG(c.name, ', ' ORDER BY c.id) AS channel_names,
            COUNT(*) AS total,
            SUM(artist_counts.artist_count) AS total_artists,
            SUM(song_counts.song_count) AS total_songs,
            MIN(c.created_at) AS oldest,
            MAX(c.created_at) AS newest,
            BOOL_OR(c.vermuk) AS has_vermuk
        FROM channels c
        LEFT JOIN (
            SELECT channel_id, COUNT(*) AS artist_count
            FROM artists
            GROUP BY channel_id
        ) artist_counts ON artist_counts.channel_id = c.id
        LEFT JOIN (
            SELECT a.channel_id, COUNT(s.id) AS song_count
            FROM artists a
            LEFT JOIN songs s ON s.artist_id = a.id
            GROUP BY a.channel_id
        ) song_counts ON song_counts.channel_id = c.id
        GROUP BY LOWER(TRIM(c.name))
        HAVING COUNT(*) >= %s
        ORDER BY total DESC, normalized_name
    """
    params: List[Any] = [min_count]

    with get_dict_cursor() as (cursor, _):
        cursor.execute(sql, params)
        duplicates = [dict(row) for row in cursor.fetchall()]
        
        if include_details and duplicates:
            for dup in duplicates:
                channel_ids = [int(id) for id in dup['channel_ids'].split(', ')]
                dup['channels'] = get_channels_by_ids(channel_ids)
        
        return duplicates


def find_duplicates_by_name(
    name: str,
) -> List[Dict[str, Any]]:
    """
    Find duplicates for a specific name.
    
    Args:
        name: Channel name
        
    Returns:
        List of duplicate channels
    """
    with get_dict_cursor() as (cursor, _):
        cursor.execute("""
            SELECT
                c.id,
                c.name,
                c.email,
                c.vermuk,
                c.notes,
                COUNT(DISTINCT a.id) AS artist_count,
                COUNT(DISTINCT s.id) AS song_count,
                c.created_at,
                c.updated_at
            FROM channels c
            LEFT JOIN artists a ON a.channel_id = c.id
            LEFT JOIN songs s ON s.artist_id = a.id
            WHERE LOWER(TRIM(c.name)) = LOWER(TRIM(%s))
            GROUP BY c.id, c.name, c.email, c.vermuk, c.notes, c.created_at, c.updated_at
            ORDER BY c.id
        """, (name,))
        return [dict(row) for row in cursor.fetchall()]


def find_duplicates_by_email(
    email: str,
) -> List[Dict[str, Any]]:
    """
    Find duplicates for a specific email.
    
    Args:
        email: Channel email
        
    Returns:
        List of duplicate channels
    """
    with get_dict_cursor() as (cursor, _):
        cursor.execute("""
            SELECT
                c.id,
                c.name,
                c.email,
                c.vermuk,
                c.notes,
                COUNT(DISTINCT a.id) AS artist_count,
                COUNT(DISTINCT s.id) AS song_count,
                c.created_at,
                c.updated_at
            FROM channels c
            LEFT JOIN artists a ON a.channel_id = c.id
            LEFT JOIN songs s ON s.artist_id = a.id
            WHERE c.email = %s
            GROUP BY c.id, c.name, c.email, c.vermuk, c.notes, c.created_at, c.updated_at
            ORDER BY c.id
        """, (email,))
        return [dict(row) for row in cursor.fetchall()]


# ==========================================================
# GET CHANNELS BY IDS
# ==========================================================

def get_channels_by_ids(
    channel_ids: List[int],
) -> List[Dict[str, Any]]:
    """
    Get channels by list of IDs with stats.
    
    Args:
        channel_ids: List of channel IDs
        
    Returns:
        List of channels
    """
    if not channel_ids:
        return []

    with get_dict_cursor() as (cursor, _):
        cursor.execute("""
            SELECT
                c.id,
                c.name,
                c.email,
                c.vermuk,
                c.notes,
                COUNT(DISTINCT a.id) AS artist_count,
                COUNT(DISTINCT s.id) AS song_count,
                c.created_at,
                c.updated_at
            FROM channels c
            LEFT JOIN artists a ON a.channel_id = c.id
            LEFT JOIN songs s ON s.artist_id = a.id
            WHERE c.id = ANY(%s)
            GROUP BY c.id, c.name, c.email, c.vermuk, c.notes, c.created_at, c.updated_at
            ORDER BY c.id
        """, (channel_ids,))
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
        # Total duplicate groups by name
        cursor.execute("""
            SELECT
                COUNT(*) AS total_duplicate_groups,
                SUM(count) AS total_duplicate_channels
            FROM (
                SELECT
                    LOWER(TRIM(name)) AS normalized_name,
                    COUNT(*) AS count
                FROM channels
                GROUP BY LOWER(TRIM(name))
                HAVING COUNT(*) > 1
            ) duplicates
        """)
        stats = dict(cursor.fetchone())
        
        # Duplicate groups by email
        cursor.execute("""
            SELECT
                COUNT(*) AS email_duplicate_groups,
                SUM(count) AS email_duplicate_channels
            FROM (
                SELECT
                    email,
                    COUNT(*) AS count
                FROM channels
                WHERE email IS NOT NULL
                GROUP BY email
                HAVING COUNT(*) > 1
            ) duplicates
        """)
        email_stats = cursor.fetchone()
        stats['email_duplicate_groups'] = email_stats['email_duplicate_groups'] or 0
        stats['email_duplicate_channels'] = email_stats['email_duplicate_channels'] or 0
        
        # Duplicates with artists/songs
        cursor.execute("""
            SELECT
                COUNT(*) AS duplicates_with_artists
            FROM (
                SELECT
                    LOWER(TRIM(c.name)) AS normalized_name,
                    COUNT(*) AS count
                FROM channels c
                WHERE EXISTS (SELECT 1 FROM artists a WHERE a.channel_id = c.id)
                GROUP BY LOWER(TRIM(c.name))
                HAVING COUNT(*) > 1
            ) duplicates
        """)
        stats['duplicates_with_artists'] = cursor.fetchone()['duplicates_with_artists'] or 0
        
        # Duplicates with songs
        cursor.execute("""
            SELECT
                COUNT(*) AS duplicates_with_songs
            FROM (
                SELECT
                    LOWER(TRIM(c.name)) AS normalized_name,
                    COUNT(*) AS count
                FROM channels c
                WHERE EXISTS (
                    SELECT 1 FROM artists a
                    JOIN songs s ON s.artist_id = a.id
                    WHERE a.channel_id = c.id
                )
                GROUP BY LOWER(TRIM(c.name))
                HAVING COUNT(*) > 1
            ) duplicates
        """)
        stats['duplicates_with_songs'] = cursor.fetchone()['duplicates_with_songs'] or 0
        
        return stats


# ==========================================================
# RESOLVE DUPLICATES
# ==========================================================

def resolve_duplicate(
    keep_channel_id: int,
    delete_channel_ids: List[int],
    merge_artists: bool = True,
    merge_songs: bool = True,
) -> Dict[str, Any]:
    """
    Resolve duplicates by keeping one and deleting others.
    
    Args:
        keep_channel_id: ID to keep
        delete_channel_ids: IDs to delete
        merge_artists: Move artists from deleted channels to kept channel
        merge_songs: Move songs from deleted channels to kept channel
        
    Returns:
        Resolution result
    """
    if not delete_channel_ids:
        return {
            'success': True,
            'kept': keep_channel_id,
            'deleted': [],
            'merged_artists': 0,
            'merged_songs': 0,
            'message': 'No duplicates to delete',
        }
    
    with get_dict_cursor_with_commit() as (cursor, conn):
        # Check keep channel exists
        cursor.execute("SELECT EXISTS(SELECT 1 FROM channels WHERE id = %s)", (keep_channel_id,))
        if not cursor.fetchone()['exists']:
            return {
                'success': False,
                'error': f'Channel {keep_channel_id} not found',
            }
        
        merged_artists = 0
        merged_songs = 0
        
        # Merge artists if requested
        if merge_artists:
            cursor.execute("""
                UPDATE artists
                SET channel_id = %s
                WHERE channel_id = ANY(%s)
                RETURNING id
            """, (keep_channel_id, delete_channel_ids))
            merged_artists = cursor.rowcount
        
        # Merge songs if requested (indirectly through artists)
        if merge_songs and merge_artists:
            # Songs are already moved with artists
            pass
        elif merge_songs and not merge_artists:
            # Need to move songs directly (via artists)
            cursor.execute("""
                UPDATE songs
                SET artist_id = (
                    SELECT id FROM artists WHERE channel_id = %s LIMIT 1
                )
                WHERE artist_id IN (
                    SELECT id FROM artists WHERE channel_id = ANY(%s)
                )
            """, (keep_channel_id, delete_channel_ids))
            merged_songs = cursor.rowcount
        
        # Delete duplicates
        cursor.execute("""
            DELETE FROM channels
            WHERE id = ANY(%s) AND id != %s
            RETURNING id, name
        """, (delete_channel_ids, keep_channel_id))
        
        deleted = [dict(row) for row in cursor.fetchall()]
        
        return {
            'success': True,
            'kept': keep_channel_id,
            'deleted': deleted,
            'merged_artists': merged_artists,
            'merged_songs': merged_songs,
            'message': f'Deleted {len(deleted)} duplicates, merged {merged_artists} artists and {merged_songs} songs',
        }


def merge_channels(
    keep_channel_id: int,
    delete_channel_ids: List[int],
    merge_data: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Merge duplicate channels into one.
    
    Args:
        keep_channel_id: ID to keep
        delete_channel_ids: IDs to delete
        merge_data: Additional data to merge (name, email, notes, vermuk)
        
    Returns:
        Merge result
    """
    with get_dict_cursor_with_commit() as (cursor, conn):
        # Get keep channel
        cursor.execute("SELECT * FROM channels WHERE id = %s", (keep_channel_id,))
        keep_channel = cursor.fetchone()
        if not keep_channel:
            return {'success': False, 'error': f'Channel {keep_channel_id} not found'}
        
        # Update keep channel with merge data if provided
        if merge_data:
            set_clauses = []
            params = []
            for key, value in merge_data.items():
                if key in ['name', 'email', 'notes', 'vermuk']:
                    set_clauses.append(f"{key} = %s")
                    params.append(value)
            
            if set_clauses:
                set_clauses.append("updated_at = NOW()")
                params.append(keep_channel_id)
                cursor.execute(f"""
                    UPDATE channels
                    SET {', '.join(set_clauses)}
                    WHERE id = %s
                """, params)
        
        # Move artists from deleted channels to keep channel
        cursor.execute("""
            UPDATE artists
            SET channel_id = %s
            WHERE channel_id = ANY(%s)
            RETURNING id
        """, (keep_channel_id, delete_channel_ids))
        merged_artists = cursor.rowcount
        
        # Delete duplicates
        cursor.execute("""
            DELETE FROM channels
            WHERE id = ANY(%s) AND id != %s
            RETURNING id, name
        """, (delete_channel_ids, keep_channel_id))
        
        deleted = [dict(row) for row in cursor.fetchall()]
        
        return {
            'success': True,
            'kept': keep_channel_id,
            'deleted': deleted,
            'merged_artists': merged_artists,
            'message': f'Merged {len(deleted)} duplicates into channel {keep_channel_id}, moved {merged_artists} artists',
        }


# ==========================================================
# DUPLICATE CHECK BULK
# ==========================================================

def check_duplicates_bulk(
    channels: List[Dict[str, Any]],
) -> List[ChannelDuplicateCheck]:
    """
    Check duplicates for multiple channels.
    
    Args:
        channels: List of channel dicts with name and email
        
    Returns:
        List of duplicate check results
    """
    results = []
    
    with get_dict_cursor() as (cursor, _):
        for channel in channels:
            name = channel.get('name')
            email = channel.get('email')
            
            if not name:
                results.append({
                    'is_duplicate': False,
                    'existing_id': None,
                    'existing_name': None,
                    'name': '',
                    'email': email,
                    'error': 'Missing name',
                })
                continue
            
            # Check by name
            cursor.execute("""
                SELECT
                    id,
                    name,
                    email
                FROM channels
                WHERE LOWER(TRIM(name)) = LOWER(TRIM(%s))
                LIMIT 1
            """, (name,))
            
            existing = cursor.fetchone()
            
            # If not found by name and email provided, check by email
            if not existing and email:
                cursor.execute("""
                    SELECT
                        id,
                        name,
                        email
                    FROM channels
                    WHERE email = %s
                    LIMIT 1
                """, (email,))
                existing = cursor.fetchone()
            
            results.append({
                'is_duplicate': existing is not None,
                'existing_id': existing['id'] if existing else None,
                'existing_name': existing['name'] if existing else None,
                'name': name,
                'email': email,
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
    name_duplicates = find_duplicates(min_count=2)
    email_duplicates = find_duplicates_by_email_duplicates()
    
    total_name_groups = len(name_duplicates)
    total_name_channels = sum(d.get('total', 0) for d in name_duplicates)
    total_email_groups = len(email_duplicates)
    total_email_channels = sum(d.get('total', 0) for d in email_duplicates)
    
    return {
        'name_duplicates': {
            'total_groups': total_name_groups,
            'total_channels': total_name_channels,
            'groups': name_duplicates,
        },
        'email_duplicates': {
            'total_groups': total_email_groups,
            'total_channels': total_email_channels,
            'groups': email_duplicates,
        },
        'has_duplicates': total_name_groups > 0 or total_email_groups > 0,
    }


def find_duplicates_by_email_duplicates() -> List[Dict[str, Any]]:
    """
    Find channels with duplicate emails.
    
    Returns:
        List of email duplicate groups
    """
    with get_dict_cursor() as (cursor, _):
        cursor.execute("""
            SELECT
                email,
                STRING_AGG(id::text, ', ' ORDER BY id) AS channel_ids,
                STRING_AGG(name, ', ' ORDER BY id) AS channel_names,
                COUNT(*) AS total,
                MIN(created_at) AS oldest,
                MAX(created_at) AS newest
            FROM channels
            WHERE email IS NOT NULL
            GROUP BY email
            HAVING COUNT(*) > 1
            ORDER BY total DESC, email
        """)
        return [dict(row) for row in cursor.fetchall()]


# ==========================================================
# FIND POTENTIAL DUPLICATES
# ==========================================================

def find_potential_duplicates(
    similarity_threshold: float = 0.8,
) -> List[Dict[str, Any]]:
    """
    Find potential duplicates using similarity matching.
    
    Args:
        similarity_threshold: Similarity threshold (0-1)
        
    Returns:
        List of potential duplicate pairs
    """
    # Note: This uses PostgreSQL trigram similarity
    # Requires pg_trgm extension
    with get_dict_cursor() as (cursor, _):
        cursor.execute("""
            SELECT
                c1.id AS id1,
                c1.name AS name1,
                c2.id AS id2,
                c2.name AS name2,
                SIMILARITY(c1.name, c2.name) AS similarity,
                COUNT(DISTINCT a1.id) AS artists1,
                COUNT(DISTINCT a2.id) AS artists2,
                COUNT(DISTINCT s1.id) AS songs1,
                COUNT(DISTINCT s2.id) AS songs2
            FROM channels c1
            JOIN channels c2 ON c1.id < c2.id
            LEFT JOIN artists a1 ON a1.channel_id = c1.id
            LEFT JOIN artists a2 ON a2.channel_id = c2.id
            LEFT JOIN songs s1 ON s1.artist_id = a1.id
            LEFT JOIN songs s2 ON s2.artist_id = a2.id
            WHERE SIMILARITY(c1.name, c2.name) > %s
              AND c1.id != c2.id
            GROUP BY c1.id, c1.name, c2.id, c2.name
            ORDER BY similarity DESC
            LIMIT 50
        """, (similarity_threshold,))
        return [dict(row) for row in cursor.fetchall()]


# ==========================================================
# EXPORT
# ==========================================================

__all__ = [
    # Check
    'find_duplicate_name',
    'find_duplicate_name_case_insensitive',
    'find_duplicate_email',
    'find_duplicate_channel',
    'find_duplicate_channel_by_id',
    
    # List
    'find_duplicates',
    'find_duplicates_by_name',
    'find_duplicates_by_email',
    'get_channels_by_ids',
    
    # Statistics
    'get_duplicate_statistics',
    'get_duplicate_summary',
    
    # Resolution
    'resolve_duplicate',
    'merge_channels',
    
    # Bulk
    'check_duplicates_bulk',
    
    # Potential
    'find_potential_duplicates',
    
    # Internal
    'find_duplicates_by_email_duplicates',
]