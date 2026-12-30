import hashlib
import io
import logging
from typing import Generator, Tuple

import pyarrow.parquet as pq
from botocore.exceptions import ClientError

from domain.exception.golden_report_not_found_exception import GoldenReportNotFoundException
from domain.exception.golden_report_read_exception import GoldenReportReadException
from infraestructure.partner.s3.helper.s3_file_metadata import S3FileMetadata

logger = logging.getLogger(__name__)



class S3ParquetReader:

    def __init__(self, s3_client):
        self.s3_client = s3_client

    def stream_in_chunks(self, bucket: str, key: str, chunk_size: int) -> Generator[Tuple[S3FileMetadata, list], None, None]:
        logger.debug(f"Streaming parquet en chunks desde S3: {bucket}/{key}")
        try:
            response = self.s3_client.get_object(Bucket=bucket, Key=key)
        except ClientError as e:
            if e.response["Error"]["Code"] == "NoSuchKey":
                raise GoldenReportNotFoundException(bucket, key)
            raise GoldenReportReadException(bucket, key, e)

        try:
            body      = response["Body"].read()
            size_mb   = len(body) / (1024.0 * 1024.0)
            sha256    = hashlib.sha256(body).hexdigest()
            s3_path   = f"s3://{bucket}/{key}"
            file_name = key.split("/")[-1]

            metadata = S3FileMetadata(
                s3_path=s3_path,
                file_name=file_name,
                file_size_mb=round(size_mb, 4),
                sha256=sha256,
            )

            parquet_file = pq.ParquetFile(io.BytesIO(body))
            chunk_num    = 0

            for batch in parquet_file.iter_batches(batch_size=chunk_size):
                chunk_num += 1
                rows    = batch.to_pydict()
                columns = batch.schema.names
                records = [
                    {col: rows[col][i] for col in columns}
                    for i in range(batch.num_rows)
                ]
                logger.info(f"Chunk {chunk_num}: {len(records)} records from s3://{bucket}/{key}")
                yield metadata, records

        except (GoldenReportNotFoundException, GoldenReportReadException):
            raise
        except Exception as e:
            raise GoldenReportReadException(bucket, key, e)
