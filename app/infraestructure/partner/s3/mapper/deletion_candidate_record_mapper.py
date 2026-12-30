from typing import Optional
from datetime import date
from infraestructure.partner.s3.model.user_to_delete_record import UserToDeleteRecord


class DeletionCandidateRecordMapper:
    def to_record(self, row: dict) -> UserToDeleteRecord:
        return UserToDeleteRecord(
            hashId=self._str(row.get("hash_id")),
            fechaProceso=self._to_date(row.get("fecha_proceso"))
        )

    def _str(self, val) -> Optional[str]:
        return str(val) if val is not None else None

    def _to_date(self, val) -> Optional[date]:
        if val is None:
            return None
        if isinstance(val, date):
            return val
        # epoch days
        return date.fromordinal(date(1970, 1, 1).toordinal() + int(val))




