import io
import logging
from datetime import date

import pyarrow.parquet as pq

from domain.model.aggregate.execution_log.execution_log import ExecutionLog
from domain.port.out.execution_log_port import ExecutionLogPort
from infraestructure.config.application import AwsS3Config
from infraestructure.partner.s3.mapper.s3_execution_log_mapper import S3ExecutionLogMapper

logger = logging.getLogger(__name__)


class S3ExecutionLogAdapter(ExecutionLogPort):

    def __init__(self, s3_client, mapper: S3ExecutionLogMapper):
        self.s3_client   = s3_client
        self.mapper      = mapper
        self.log_bucket  = AwsS3Config.log_bucket
        self.parquet_prefix = AwsS3Config.parquet_prefix

    def save(self, exec_log: ExecutionLog) -> None:
        table = self.mapper.to_s3_record(exec_log)

        buffer = io.BytesIO()
        pq.write_table(table, buffer)
        buffer.seek(0)

        key = self._build_prefix(exec_log)
        self.s3_client.put_object(
            Bucket=self.log_bucket,
            Key=key,
            Body=buffer.read(),
            ContentType="application/octet-stream",
        )

        logger.info(f"Execution log saved to s3://{self.log_bucket}/{key}")

    def _build_prefix(self, log: ExecutionLog) -> str:
        fecha = date.fromisoformat(log.processed_date)
        return (f"{self.parquet_prefix}/"
                f"year={fecha.year}/month={fecha.month}/day={fecha.day}/"
                f"HUBSPOT_HD_USER_CAMPAING_{log.execution_id}.parquet")
