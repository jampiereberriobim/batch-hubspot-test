import pyarrow as pa

from domain.model.aggregate.deletion_log.deletion_log import DeletionLog

PROCESSING_SCHEMA = pa.struct([
    pa.field("CONTACTS_FOUND",       pa.int32()),
    pa.field("CONTACTS_DELETED",     pa.int32()),
    pa.field("CONTACTS_NOT_DELETED", pa.int32()),
])

SOURCE_SCHEMA = pa.struct([
    pa.field("S3_PATH",      pa.string()),
    pa.field("FILE_NAME",    pa.string()),
    pa.field("FILE_SIZE_MB", pa.float64()),
    pa.field("SHA256",       pa.string()),
])

DELETION_LOG_SCHEMA = pa.schema([
    pa.field("EXECUTION_ID",             pa.string()),
    pa.field("PIPELINE_NAME",            pa.string()),
    pa.field("PROCESSED_DATE",           pa.string()),
    pa.field("STARTED_AT",               pa.string()),
    pa.field("FIRST_HUBSPOT_REQUEST_AT", pa.string()),
    pa.field("COMPLETED_AT",             pa.string()),
    pa.field("DURATION_SECONDS",         pa.int64()),
    pa.field("STATUS",                   pa.string()),
    pa.field("SOURCE",                   SOURCE_SCHEMA),
    pa.field("PROCESSING",               PROCESSING_SCHEMA),
    pa.field("ERROR",                    pa.string()),
])


class S3DeletionLogMapper:

    def to_s3_record(self, log: DeletionLog) -> pa.Table:
        p   = log.processing
        src = log.source

        return pa.table({
            "EXECUTION_ID":             [log.execution_id],
            "PIPELINE_NAME":            [log.pipeline_name],
            "PROCESSED_DATE":           [log.processed_date],
            "STARTED_AT":               [log.started_at],
            "FIRST_HUBSPOT_REQUEST_AT": [log.first_hubspot_request_at],
            "COMPLETED_AT":             [log.completed_at],
            "DURATION_SECONDS":         [log.duration_seconds],
            "STATUS":                   [log.status],
            "SOURCE": pa.array([{
                "S3_PATH":      src.s3_path,
                "FILE_NAME":    src.file_name,
                "FILE_SIZE_MB": src.file_size_mb,
                "SHA256":       src.sha256,
            }], type=SOURCE_SCHEMA),
            "PROCESSING": pa.array([{
                "CONTACTS_FOUND":       p.contacts_found,
                "CONTACTS_DELETED":     p.contacts_deleted,
                "CONTACTS_NOT_DELETED": p.contacts_not_deleted,
            }], type=PROCESSING_SCHEMA),
            "ERROR": [log.error],
        }, schema=DELETION_LOG_SCHEMA)
