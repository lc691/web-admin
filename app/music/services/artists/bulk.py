"""
Artist Bulk Service - Complete Implementation

Business logic untuk bulk operations Artist:
- Bulk delete
- Bulk update channel
- Bulk update names
- Bulk insert
- Bulk upsert
"""

from typing import List, Dict, Any, Optional
import logging

from app.music.repositories.artists.bulk import ArtistBulkRepository
from app.music.repositories.channels.repository import ChannelRepository

from .exceptions import (
    BulkChannelError,
    ArtistsNotFoundError,
    ArtistHasSongsError,
    InvalidChannelError,
    InvalidArtistNameError,
    EmptySelectionError,
    ArtistAlreadyExistsError,
)
from .validator import ArtistValidator
from .mapper import ArtistMapper

logger = logging.getLogger(__name__)


class ArtistBulkService:
    """
    Service untuk bulk operations Artist.
    """
    
    MAX_BULK_SIZE = 1000
    
    # ==========================================================
    # BULK DELETE
    # ==========================================================
    
    @staticmethod
    def bulk_delete(
        cursor,
        artist_ids: List[int],
        force: bool = False,
    ) -> Dict[str, Any]:
        """
        Delete multiple artists.
        
        Args:
            cursor: Database cursor
            artist_ids: List of artist IDs
            force: Force delete even if has songs
            
        Returns:
            Bulk deletion result
        """
        try:
            if not artist_ids:
                return ArtistMapper.to_response(
                    data={'deleted_count': 0, 'message': 'No IDs provided'},
                    status_code=200,
                    message='No artists to delete'
                )
            
            if len(artist_ids) > ArtistBulkService.MAX_BULK_SIZE:
                return ArtistMapper.to_error_response(
                    error=f"Too many IDs. Maximum: {ArtistBulkService.MAX_BULK_SIZE}",
                    status_code=400,
                    details={'provided': len(artist_ids), 'max': ArtistBulkService.MAX_BULK_SIZE}
                )
            
            # Validate
            validation = ArtistValidator.validate_bulk_delete(
                cursor,
                artist_ids,
                allow_with_songs=force,
            )
            
            # Delete
            if force:
                result = ArtistBulkRepository.bulk_delete_force(
                    cursor,
                    validation['existing_ids'],
                )
            else:
                result = ArtistBulkRepository.bulk_delete(
                    cursor,
                    validation['existing_ids'],
                    return_details=True,
                )
            
            logger.warning(f"Bulk deleted {result.get('deleted_count', 0)} artists")
            
            return ArtistMapper.to_response(
                data=ArtistMapper.format_bulk_result(result, 'deleted'),
                status_code=200,
                message=f"Deleted {result.get('deleted_count', 0)} artists"
            )
            
        except (EmptySelectionError, ArtistsNotFoundError, ArtistHasSongsError) as e:
            return ArtistMapper.to_error_response(
                error=str(e),
                status_code=400,
                details=e.details if hasattr(e, 'details') else None
            )
        except Exception as e:
            logger.error(f"Error in bulk delete: {e}")
            raise BulkChannelError(f"Bulk delete failed: {str(e)}")
    
    # ==========================================================
    # BULK UPDATE CHANNEL
    # ==========================================================
    
    @staticmethod
    def bulk_update_channel(
        cursor,
        artist_ids: List[int],
        channel_id: int,
    ) -> Dict[str, Any]:
        """
        Bulk update channel for artists.
        
        Args:
            cursor: Database cursor
            artist_ids: List of artist IDs
            channel_id: New channel ID
            
        Returns:
            Bulk update result
        """
        try:
            if not artist_ids:
                return ArtistMapper.to_response(
                    data={'updated_count': 0, 'message': 'No IDs provided'},
                    status_code=200,
                    message='No artists to update'
                )
            
            if len(artist_ids) > ArtistBulkService.MAX_BULK_SIZE:
                return ArtistMapper.to_error_response(
                    error=f"Too many IDs. Maximum: {ArtistBulkService.MAX_BULK_SIZE}",
                    status_code=400,
                    details={'provided': len(artist_ids), 'max': ArtistBulkService.MAX_BULK_SIZE}
                )
            
            # Validate channel exists
            if not ChannelRepository.exists(cursor, channel_id):
                raise InvalidChannelError(channel_id=channel_id)
            
            # Validate artists exist
            existing_ids = ArtistValidator.validate_artists_exist(cursor, artist_ids)
            
            # Update
            result = ArtistBulkRepository.bulk_update_channel(
                cursor,
                existing_ids,
                channel_id,
            )
            
            logger.info(f"Bulk updated channel to {channel_id} for {result.get('updated_count', 0)} artists")
            
            return ArtistMapper.to_response(
                data=ArtistMapper.format_bulk_result(result, 'updated'),
                status_code=200,
                message=f"Updated {result.get('updated_count', 0)} artists"
            )
            
        except (EmptySelectionError, ArtistsNotFoundError, InvalidChannelError) as e:
            return ArtistMapper.to_error_response(
                error=str(e),
                status_code=400,
                details=e.details if hasattr(e, 'details') else None
            )
        except Exception as e:
            logger.error(f"Error in bulk update channel: {e}")
            raise BulkChannelError(f"Bulk update failed: {str(e)}")
    
    # ==========================================================
    # BULK UPDATE NAMES
    # ==========================================================
    
    @staticmethod
    def bulk_update_names(
        cursor,
        updates: Dict[int, str],
    ) -> Dict[str, Any]:
        """
        Bulk update names for artists.
        
        Args:
            cursor: Database cursor
            updates: Dict mapping artist_id -> new_name
            
        Returns:
            Bulk update result
        """
        try:
            if not updates:
                return ArtistMapper.to_response(
                    data={'updated_count': 0, 'message': 'No updates provided'},
                    status_code=200,
                    message='No artists to update'
                )
            
            if len(updates) > ArtistBulkService.MAX_BULK_SIZE:
                return ArtistMapper.to_error_response(
                    error=f"Too many updates. Maximum: {ArtistBulkService.MAX_BULK_SIZE}",
                    status_code=400,
                    details={'provided': len(updates), 'max': ArtistBulkService.MAX_BULK_SIZE}
                )
            
            # Validate names
            validated_updates = {}
            for artist_id, name in updates.items():
                validated_name = ArtistValidator.validate_name(name)
                validated_updates[artist_id] = validated_name
            
            # Validate artists exist
            artist_ids = list(validated_updates.keys())
            ArtistValidator.validate_artists_exist(cursor, artist_ids)
            
            # Update
            result = ArtistBulkRepository.bulk_update_name(
                cursor,
                validated_updates,
            )
            
            logger.info(f"Bulk updated names for {result.get('updated_count', 0)} artists")
            
            return ArtistMapper.to_response(
                data=ArtistMapper.format_bulk_result(result, 'updated'),
                status_code=200,
                message=f"Updated {result.get('updated_count', 0)} artists"
            )
            
        except (EmptySelectionError, InvalidArtistNameError, ArtistsNotFoundError) as e:
            return ArtistMapper.to_error_response(
                error=str(e),
                status_code=400,
                details=e.details if hasattr(e, 'details') else None
            )
        except Exception as e:
            logger.error(f"Error in bulk update names: {e}")
            raise BulkChannelError(f"Bulk update names failed: {str(e)}")
    
    # ==========================================================
    # BULK INSERT
    # ==========================================================
    
    @staticmethod
    def bulk_insert(
        cursor,
        artists: List[Dict[str, Any]],
        skip_duplicates: bool = True,
    ) -> Dict[str, Any]:
        """
        Bulk insert artists.
        
        Args:
            cursor: Database cursor
            artists: List of artist data
            skip_duplicates: Skip duplicates
            
        Returns:
            Bulk insert result
        """
        try:
            if not artists:
                return ArtistMapper.to_response(
                    data={'inserted_count': 0, 'message': 'No artists provided'},
                    status_code=200,
                    message='No artists to insert'
                )
            
            if len(artists) > ArtistBulkService.MAX_BULK_SIZE:
                return ArtistMapper.to_error_response(
                    error=f"Too many artists. Maximum: {ArtistBulkService.MAX_BULK_SIZE}",
                    status_code=400,
                    details={'provided': len(artists), 'max': ArtistBulkService.MAX_BULK_SIZE}
                )
            
            # Validate
            validation = ArtistValidator.validate_create_bulk(
                cursor,
                artists,
                skip_duplicates=skip_duplicates,
            )
            
            # Insert
            result = ArtistBulkRepository.bulk_insert(
                cursor,
                validation['validated_artists'],
                skip_duplicates=skip_duplicates,
                return_ids=True,
            )
            
            logger.info(f"Bulk inserted {result.get('inserted_count', 0)} artists")
            
            return ArtistMapper.to_response(
                data=ArtistMapper.format_bulk_result(result, 'inserted'),
                status_code=201,
                message=f"Inserted {result.get('inserted_count', 0)} artists"
            )
            
        except (EmptySelectionError, InvalidArtistNameError, InvalidChannelError, ArtistAlreadyExistsError) as e:
            return ArtistMapper.to_error_response(
                error=str(e),
                status_code=400,
                details=e.details if hasattr(e, 'details') else None
            )
        except Exception as e:
            logger.error(f"Error in bulk insert: {e}")
            raise BulkChannelError(f"Bulk insert failed: {str(e)}")
    
    # ==========================================================
    # BULK UPSERT
    # ==========================================================
    
    @staticmethod
    def bulk_upsert(
        cursor,
        artists: List[Dict[str, Any]],
        conflict_column: str = 'name',
    ) -> Dict[str, Any]:
        """
        Bulk upsert artists (insert or update on conflict).
        
        Args:
            cursor: Database cursor
            artists: List of artist data
            conflict_column: Column to check for conflicts ('name' or 'id')
            
        Returns:
            Bulk upsert result
        """
        try:
            if not artists:
                return ArtistMapper.to_response(
                    data={'inserted_count': 0, 'updated_count': 0, 'message': 'No artists provided'},
                    status_code=200,
                    message='No artists to upsert'
                )
            
            if len(artists) > ArtistBulkService.MAX_BULK_SIZE:
                return ArtistMapper.to_error_response(
                    error=f"Too many artists. Maximum: {ArtistBulkService.MAX_BULK_SIZE}",
                    status_code=400,
                    details={'provided': len(artists), 'max': ArtistBulkService.MAX_BULK_SIZE}
                )
            
            # Validate each artist
            validated_artists = []
            errors = []
            
            for idx, artist in enumerate(artists):
                try:
                    channel_id = artist.get('channel_id')
                    name = artist.get('name')
                    
                    if not channel_id or not name:
                        errors.append({
                            'index': idx,
                            'data': artist,
                            'error': 'Missing channel_id or name',
                        })
                        continue
                    
                    # Validate channel exists
                    if not ChannelRepository.exists(cursor, channel_id):
                        errors.append({
                            'index': idx,
                            'data': artist,
                            'error': f'Channel {channel_id} not found',
                        })
                        continue
                    
                    # Validate name
                    validated_name = ArtistValidator.validate_name(name)
                    
                    validated_artists.append({
                        'channel_id': channel_id,
                        'name': validated_name,
                    })
                    
                except Exception as e:
                    errors.append({
                        'index': idx,
                        'data': artist,
                        'error': str(e),
                    })
            
            if not validated_artists:
                return ArtistMapper.to_response(
                    data={'inserted_count': 0, 'updated_count': 0, 'errors': errors},
                    status_code=400,
                    message='No valid artists to upsert'
                )
            
            # Upsert
            result = ArtistBulkRepository.bulk_upsert(
                cursor,
                validated_artists,
                conflict_column=conflict_column,
            )
            
            logger.info(f"Bulk upsert: inserted {result.get('inserted_count', 0)}, updated {result.get('updated_count', 0)}")
            
            return ArtistMapper.to_response(
                data={
                    **result,
                    'errors': errors,
                },
                status_code=200,
                message=f"Upsert complete: {result.get('inserted_count', 0)} inserted, {result.get('updated_count', 0)} updated"
            )
            
        except Exception as e:
            logger.error(f"Error in bulk upsert: {e}")
            raise BulkChannelError(f"Bulk upsert failed: {str(e)}")
    
    # ==========================================================
    # BULK VALIDATE
    # ==========================================================
    
    @staticmethod
    def bulk_validate(
        cursor,
        artist_ids: List[int],
    ) -> Dict[str, Any]:
        """
        Validate multiple artist IDs.
        
        Args:
            cursor: Database cursor
            artist_ids: List of artist IDs
            
        Returns:
            Validation result
        """
        try:
            if not artist_ids:
                return {
                    'valid': False,
                    'existing_ids': [],
                    'not_found': [],
                    'total': 0,
                    'message': 'No artist IDs provided',
                }
            
            result = ArtistBulkRepository.validate_ids(cursor, artist_ids)
            
            return {
                'valid': result.get('valid', False),
                'existing_ids': result.get('existing_ids', []),
                'not_found': result.get('not_found', []),
                'total': len(artist_ids),
                'valid_count': result.get('valid_count', 0),
                'invalid_count': result.get('invalid_count', 0),
            }
            
        except Exception as e:
            logger.error(f"Error in bulk validate: {e}")
            raise BulkChannelError(f"Bulk validate failed: {str(e)}")
    
    # ==========================================================
    # BULK EXISTS
    # ==========================================================
    
    @staticmethod
    def bulk_exists(
        cursor,
        artist_ids: List[int],
    ) -> Dict[str, Any]:
        """
        Check if multiple artist IDs exist.
        
        Args:
            cursor: Database cursor
            artist_ids: List of artist IDs
            
        Returns:
            Existence result
        """
        try:
            if not artist_ids:
                return {
                    'existing_ids': [],
                    'not_found': [],
                    'total': 0,
                }
            
            existing_ids = ArtistBulkRepository.bulk_exists(cursor, artist_ids)
            not_found = [id for id in artist_ids if id not in existing_ids]
            
            return {
                'existing_ids': existing_ids,
                'not_found': not_found,
                'total': len(artist_ids),
                'valid_count': len(existing_ids),
                'invalid_count': len(not_found),
            }
            
        except Exception as e:
            logger.error(f"Error in bulk exists: {e}")
            raise BulkChannelError(f"Bulk exists failed: {str(e)}")
    
    # ==========================================================
    # BULK SUMMARY
    # ==========================================================
    
    @staticmethod
    def bulk_summary(
        cursor,
        artist_ids: List[int],
    ) -> Dict[str, Any]:
        """
        Get summary for multiple artists.
        
        Args:
            cursor: Database cursor
            artist_ids: List of artist IDs
            
        Returns:
            Summary result
        """
        try:
            if not artist_ids:
                return {
                    'artists': 0,
                    'songs': 0,
                    'artists_with_songs': 0,
                    'artists_without_songs': 0,
                    'message': 'No artist IDs provided',
                }
            
            result = ArtistBulkRepository.summary(cursor, artist_ids)
            
            return result
            
        except Exception as e:
            logger.error(f"Error in bulk summary: {e}")
            raise BulkChannelError(f"Bulk summary failed: {str(e)}")
    
    # ==========================================================
    # BULK EXPORT
    # ==========================================================
    
    @staticmethod
    def bulk_export(
        cursor,
        artist_ids: List[int],
        include_songs: bool = True,
    ) -> Dict[str, Any]:
        """
        Export multiple artists.
        
        Args:
            cursor: Database cursor
            artist_ids: List of artist IDs
            include_songs: Include song details
            
        Returns:
            Export result
        """
        try:
            if not artist_ids:
                return ArtistMapper.to_response(
                    data={'artists': [], 'message': 'No artist IDs provided'},
                    status_code=200,
                    message='No artists to export'
                )
            
            # Validate artists exist
            existing_ids = ArtistValidator.validate_artists_exist(cursor, artist_ids)
            
            # Export
            artists = ArtistBulkRepository.export_artists(
                cursor,
                existing_ids,
                include_songs=include_songs,
            )
            
            return ArtistMapper.to_response(
                data=artists,
                count=len(artists),
                status_code=200,
                message=f"Exported {len(artists)} artists"
            )
            
        except (EmptySelectionError, ArtistsNotFoundError) as e:
            return ArtistMapper.to_error_response(
                error=str(e),
                status_code=400,
                details=e.details if hasattr(e, 'details') else None
            )
        except Exception as e:
            logger.error(f"Error in bulk export: {e}")
            raise BulkChannelError(f"Bulk export failed: {str(e)}")


# ==========================================================
# EXPORT
# ==========================================================

__all__ = [
    'ArtistBulkService',
]