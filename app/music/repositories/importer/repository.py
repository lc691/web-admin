from .insert import bulk_insert
from .update import bulk_update


class ImportRepository:
    bulk_insert = staticmethod(bulk_insert)
    bulk_update = staticmethod(bulk_update)

    @classmethod
    def bulk_upsert(cls, cursor, insert_items, update_items):
        inserted = cls.bulk_insert(cursor, insert_items)
        updated = cls.bulk_update(cursor, update_items)
        return inserted, updated
