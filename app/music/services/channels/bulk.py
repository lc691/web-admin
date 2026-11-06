"""
Channel Bulk Service - Complete Implementation

Business logic untuk bulk operations Channel:
- Bulk delete
- Bulk update vermuk
- Bulk update label
- Bulk update notes
- Bulk upsert
"""

from typing import List, Dict, Any
import logging

from app.music.repositories.channels.bulk import ChannelBulkRepository
from app.music.repositories.channels.repository import ChannelRepository

from .exceptions import (
    BulkChannelError,
    ChannelsNotFoundError,
    InvalidChannelNotesError,
)
from .validator import ChannelValidator
from .mapper import ChannelMapper

logger = logging.getLogger(__name__)


class ChannelBulkService:
    """
    Service untuk bulk operations Channel.
    """

    MAX_BULK_SIZE = 1000

    @staticmethod
    def bulk_delete(
        cursor,
        ids: List[int],
        validate_existence: bool = True,
    ) -> Dict[str, Any]:
        """
        Delete multiple channels.
        """
        try:
            if not ids:
                return ChannelMapper.to_response(
                    data={'deleted_count': 0, 'message': 'No IDs provided'},
                    status_code=200,
                    message='No channels to delete'
                )

            if len(ids) > ChannelBulkService.MAX_BULK_SIZE:
                return ChannelMapper.to_error_response(
                    error=f"Too many IDs. Maximum: {ChannelBulkService.MAX_BULK_SIZE}",
                    status_code=400,
                    details={'provided': len(ids), 'max': ChannelBulkService.MAX_BULK_SIZE}
                )

            if validate_existence:
                try:
                    ChannelValidator.validate_channels_exist(cursor, ids)
                except ChannelsNotFoundError as e:
                    return ChannelMapper.to_error_response(
                        error=str(e),
                        status_code=400,
                        details=e.details if hasattr(e, 'details') else None
                    )

            result = ChannelBulkRepository.bulk_delete(
                cursor,
                ids,
                validate_exists=validate_existence,
                return_deleted=True,
            )

            logger.warning(
                f"Bulk deleted {result['deleted_count']} channels"
            )

            return ChannelMapper.to_response(
                data=ChannelMapper.format_bulk_result(result, 'deleted'),
                status_code=200,
                message=f"Deleted {result['deleted_count']} channels"
            )

        except Exception as e:
            logger.error(f"Error in bulk delete: {e}")
            raise BulkChannelError(f"Bulk delete failed: {str(e)}")

    @staticmethod
    def bulk_update_vermuk(
        cursor,
        ids: List[int],
        vermuk: bool,
        validate_existence: bool = True,
    ) -> Dict[str, Any]:
        """
        Bulk update vermuk status.
        """
        try:
            if not ids:
                return ChannelMapper.to_response(
                    data={'updated_count': 0, 'message': 'No IDs provided'},
                    status_code=200,
                    message='No channels to update'
                )

            if len(ids) > ChannelBulkService.MAX_BULK_SIZE:
                return ChannelMapper.to_error_response(
                    error=f"Too many IDs. Maximum: {ChannelBulkService.MAX_BULK_SIZE}",
                    status_code=400,
                    details={'provided': len(ids), 'max': ChannelBulkService.MAX_BULK_SIZE}
                )

            result = ChannelBulkRepository.bulk_update_vermuk(
                cursor,
                ids,
                vermuk,
            )

            if validate_existence:
                missing = []
                for channel_id in ids:
                    if not ChannelRepository.exists(channel_id):
                        missing.append(channel_id)

                if missing:
                    result['not_found'] = missing
                    result['not_found_count'] = len(missing)

            logger.info(
                f"Bulk updated vermuk to {vermuk} "
                f"for {result['updated_count']} channels"
            )

            return ChannelMapper.to_response(
                data=ChannelMapper.format_bulk_result(result, 'updated'),
                status_code=200,
                message=f"Updated {result['updated_count']} channels"
            )

        except Exception as e:
            logger.error(f"Error in bulk update vermuk: {e}")
            raise BulkChannelError(f"Bulk update failed: {str(e)}")

    @staticmethod
    def bulk_update_label(
        cursor,
        ids: List[int],
        label: bool,
        validate_existence: bool = True,
    ) -> Dict[str, Any]:
        """
        Bulk update label status.

        Label bersifat independen dari vermuk.
        Mengubah label tidak akan mengubah nilai vermuk.
        """
        try:
            if not ids:
                return ChannelMapper.to_response(
                    data={'updated_count': 0, 'message': 'No IDs provided'},
                    status_code=200,
                    message='No channels to update'
                )

            if len(ids) > ChannelBulkService.MAX_BULK_SIZE:
                return ChannelMapper.to_error_response(
                    error=f"Too many IDs. Maximum: {ChannelBulkService.MAX_BULK_SIZE}",
                    status_code=400,
                    details={
                        'provided': len(ids),
                        'max': ChannelBulkService.MAX_BULK_SIZE
                    }
                )

            result = ChannelBulkRepository.bulk_update_label(
                cursor,
                ids,
                label,
            )

            if validate_existence:
                missing = []
                for channel_id in ids:
                    if not ChannelRepository.exists(channel_id):
                        missing.append(channel_id)

                if missing:
                    result['not_found'] = missing
                    result['not_found_count'] = len(missing)

            logger.info(
                f"Bulk updated label to {label} "
                f"for {result['updated_count']} channels"
            )

            return ChannelMapper.to_response(
                data=ChannelMapper.format_bulk_result(result, 'updated'),
                status_code=200,
                message=f"Updated label for {result['updated_count']} channels"
            )

        except Exception as e:
            logger.error(f"Error in bulk update label: {e}")
            raise BulkChannelError(f"Bulk update label failed: {str(e)}")

    @staticmethod
    def bulk_update_notes(
        cursor,
        updates: Dict[int, str]
    ) -> Dict[str, Any]:
        """
        Bulk update notes for multiple channels.
        """
        try:
            if not updates:
                return ChannelMapper.to_response(
                    data={'updated_count': 0, 'message': 'No updates provided'},
                    status_code=200,
                    message='No channels to update'
                )

            if len(updates) > ChannelBulkService.MAX_BULK_SIZE:
                return ChannelMapper.to_error_response(
                    error=f"Too many updates. Maximum: {ChannelBulkService.MAX_BULK_SIZE}",
                    status_code=400,
                    details={
                        'provided': len(updates),
                        'max': ChannelBulkService.MAX_BULK_SIZE
                    }
                )

            for channel_id, notes in updates.items():
                try:
                    ChannelValidator.validate_notes(notes)
                except InvalidChannelNotesError as e:
                    return ChannelMapper.to_error_response(
                        error=f"Invalid notes for channel {channel_id}: {str(e)}",
                        status_code=400
                    )

            result = ChannelBulkRepository.bulk_update_notes(
                cursor,
                updates
            )

            logger.info(
                f"Bulk updated notes for {result['updated_count']} channels"
            )

            return ChannelMapper.to_response(
                data=ChannelMapper.format_bulk_result(result, 'updated'),
                status_code=200,
                message=f"Updated notes for {result['updated_count']} channels"
            )

        except Exception as e:
            logger.error(f"Error in bulk update notes: {e}")
            raise BulkChannelError(
                f"Bulk update notes failed: {str(e)}"
            )
