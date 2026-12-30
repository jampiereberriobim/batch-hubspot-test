from domain.model.aggregate.golden_report.source import Source
from infraestructure.partner.s3.helper.s3_file_metadata import S3FileMetadata


class ReportFileMapper:

    def to_domain(self, metadata: S3FileMetadata) -> Source:
        return Source(
            s3_path=metadata.s3_path,
            file_name=metadata.file_name,
            file_size_mb=metadata.file_size_mb,
            sha256=metadata.sha256,
        )
