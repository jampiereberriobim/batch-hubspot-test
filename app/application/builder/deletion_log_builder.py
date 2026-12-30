from datetime import date, datetime, timezone
from typing import Optional

from domain.model.aggregate.deletion_log.deletion_log import DeletionLog
from domain.model.aggregate.deletion_log.deletion_processing import DeletionProcessing
from domain.model.aggregate.golden_report.source import Source


class DeletionLogBuilder:

    def build(self, execution_id: str, started_at: datetime, fecha: date,
              pipeline_name: str, source: Source,
              first_hubspot_request_at: Optional[str],
              contacts_found: int, contacts_deleted: int) -> DeletionLog:
        completed_at     = datetime.now(tz=timezone.utc).isoformat()
        duration_seconds = int((datetime.now(tz=timezone.utc) - started_at).total_seconds())
        return DeletionLog(
            execution_id=execution_id,
            pipeline_name=pipeline_name,
            processed_date=str(fecha),
            started_at=started_at.isoformat(),
            first_hubspot_request_at=first_hubspot_request_at,
            completed_at=completed_at,
            duration_seconds=duration_seconds,
            status="OK",
            source=source,
            processing=DeletionProcessing(
                contacts_found=contacts_found,
                contacts_deleted=contacts_deleted,
                contacts_not_deleted=contacts_found - contacts_deleted,
            ),
            error=None,
        )

    def build_error(self, execution_id: str, started_at: datetime,
                    fecha: date, ex: Exception) -> DeletionLog:
        duration_seconds = int((datetime.now(tz=timezone.utc) - started_at).total_seconds())
        return DeletionLog(
            execution_id=execution_id,
            pipeline_name="UNKNOWN",
            processed_date=str(fecha),
            started_at=started_at.isoformat(),
            first_hubspot_request_at=None,
            completed_at=datetime.now(tz=timezone.utc).isoformat(),
            duration_seconds=duration_seconds,
            status="ERROR",
            source=Source(s3_path=None, file_name=None, file_size_mb=0.0, sha256=None),
            processing=DeletionProcessing(
                contacts_found=0,
                contacts_deleted=0,
                contacts_not_deleted=0,
            ),
            error=f"{type(ex).__name__}: {ex}",
        )
