from datetime import date
from typing import Iterator

from domain.model.aggregate.golden_report.golden_report_content import GoldenReportContent
from domain.port.out.golden_report_port import GoldenReportPort
from infraestructure.config.application import AwsS3Config
from infraestructure.partner.s3.mapper.golden_record_mapper import GoldenRecordMapper
from infraestructure.partner.s3.helper.report_file_mapper import ReportFileMapper
from infraestructure.partner.s3.mapper.golden_report_mapper import GoldenReportMapper
from infraestructure.partner.s3.s3_parquet_reader import S3ParquetReader

PARQUET_CHUNK_SIZE = 10_000


class S3GoldenReportAdapter(GoldenReportPort):

    def __init__(self, s3_parquet_reader: S3ParquetReader,
                 golden_record_mapper: GoldenRecordMapper,
                 golden_report_mapper: GoldenReportMapper,
                 golden_report_file_mapper: ReportFileMapper):
        self.s3_parquet_reader         = s3_parquet_reader
        self.golden_record_mapper      = golden_record_mapper
        self.golden_report_mapper      = golden_report_mapper
        self.golden_report_file_mapper = golden_report_file_mapper
        self.golden_bucket = AwsS3Config.golden_bucket
        self.golden_prefix = AwsS3Config.golden_prefix

    def _build_key(self, fecha: date) -> str:
        return f"{self.golden_prefix}/year={fecha.year}/month={fecha.month}/day={fecha.day}/data_0.parquet"

    def read_in_chunks(self, fecha: date) -> Iterator[GoldenReportContent]:
        for metadata, raw_records in self.s3_parquet_reader.stream_in_chunks(self.golden_bucket, self._build_key(fecha), PARQUET_CHUNK_SIZE):
            yield GoldenReportContent(
                pipeline_name=self.golden_prefix,
                records=[self.golden_report_mapper.to_domain(self.golden_record_mapper.to_record(r)) for r in raw_records],
                source=self.golden_report_file_mapper.to_domain(metadata),
            )
