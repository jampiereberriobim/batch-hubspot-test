import io
import logging
from datetime import date

import pyarrow.parquet as pq

from domain.model.aggregate.deletion_log.deletion_log import DeletionLog
from domain.port.out.deletion_log_port import DeletionLogPort
from infraestructure.config.application import AwsS3Config
from infraestructure.partner.s3.mapper.s3_deletion_log_mapper import S3DeletionLogMapper

logger = logging.getLogger(__name__)


class S3DeletionLogAdapter(DeletionLogPort):

    def __init__(self, s3_client, mapper: S3DeletionLogMapper):
        self.s3_client          = s3_client
        self.mapper             = mapper
        self.log_bucket         = AwsS3Config.log_bucket
        self.deletion_log_prefix = AwsS3Config.deletion_log_prefix

    def save(self, deletion_log: DeletionLog) -> None:
        table = self.mapper.to_s3_record(deletion_log)

        buffer = io.BytesIO()
        pq.write_table(table, buffer)
        buffer.seek(0)

        key = self._build_key(deletion_log)
        self.s3_client.put_object(
            Bucket=self.log_bucket,
            Key=key,
            Body=buffer.read(),
            ContentType="application/octet-stream",
        )

        logger.info(f"Deletion log saved to s3://{self.log_bucket}/{key}")

    def _build_key(self, log: DeletionLog) -> str:
        fecha = date.fromisoformat(log.processed_date)
        return (f"{self.deletion_log_prefix}/"
                f"year={fecha.year}/month={fecha.month}/day={fecha.day}/"
                f"HUBSPOT_DELETION_{log.execution_id}.parquet")
