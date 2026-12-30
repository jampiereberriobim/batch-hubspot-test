import logging
from datetime import date
from typing import Iterator

from domain.model.aggregate.deletion_candidate.deletion_candidate_content import DeletionCandidateContent
from domain.model.aggregate.golden_report.source import Source
from domain.port.out.deletion_candidate_port import DeletionCandidatePort
from infraestructure.config.application import AwsS3Config
from infraestructure.partner.s3.mapper.deletion_candidate_record_mapper import DeletionCandidateRecordMapper
from infraestructure.partner.s3.mapper.deletion_candidate_report_mapper import DeletionCandidateReportMapper
from infraestructure.partner.s3.s3_parquet_reader import S3ParquetReader

logger = logging.getLogger(__name__)
PARQUET_CHUNK_SIZE = 10_000


class S3DeletionCandidateAdapter(DeletionCandidatePort):

    def __init__(self, s3_parquet_reader: S3ParquetReader,
                 deletion_candidate_record_mapper: DeletionCandidateRecordMapper,
                 deletion_candidate_report_mapper: DeletionCandidateReportMapper):
        self.s3_parquet_reader                = s3_parquet_reader
        self.deletion_candidate_record_mapper = deletion_candidate_record_mapper
        self.deletion_candidate_report_mapper = deletion_candidate_report_mapper
        self.deletion_bucket = AwsS3Config.golden_bucket
        self.deletion_prefix = AwsS3Config.deletion_prefix

    def _build_key(self, fecha: date) -> str:
        return f"{self.deletion_prefix}/year={fecha.year}/month={fecha.month}/day={fecha.day}/data_0.parquet"

    def read_in_chunks(self, fecha: date) -> Iterator[DeletionCandidateContent]:
        for metadata, raw_records in self.s3_parquet_reader.stream_in_chunks(self.deletion_bucket, self._build_key(fecha), PARQUET_CHUNK_SIZE):
            yield DeletionCandidateContent(
                pipeline_name="DELETION",
                source=Source(
                    s3_path=metadata.s3_path,
                    file_name=metadata.file_name,
                    file_size_mb=metadata.file_size_mb,
                    sha256=metadata.sha256,
                ),
                records=[self.deletion_candidate_report_mapper.to_domain(self.deletion_candidate_record_mapper.to_record(r)) for r in raw_records],
            )
