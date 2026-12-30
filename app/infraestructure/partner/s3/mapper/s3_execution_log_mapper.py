import pyarrow as pa

from domain.model.aggregate.execution_log.execution_log import ExecutionLog

FAILED_RECORD_SCHEMA = pa.struct([
    pa.field("ID",       pa.string()),
    pa.field("CATEGORY", pa.string()),
    pa.field("MESSAGE",  pa.string()),
])

PROCESSING_SCHEMA = pa.struct([
    pa.field("TOTAL_RECORDS",   pa.int32()),
    pa.field("RECORDS_CREATED", pa.int32()),
    pa.field("RECORDS_UPDATED", pa.int32()),
    pa.field("RECORDS_FAILED",  pa.int32()),
    pa.field("BATCHES_SENT",    pa.int32()),
    pa.field("FAILED_RECORDS",  pa.list_(FAILED_RECORD_SCHEMA)),
])

SOURCE_SCHEMA = pa.struct([
    pa.field("S3_PATH",      pa.string()),
    pa.field("FILE_NAME",    pa.string()),
    pa.field("FILE_SIZE_MB", pa.float64()),
    pa.field("SHA256",       pa.string()),
])

EXECUTION_LOG_SCHEMA = pa.schema([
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


class S3ExecutionLogMapper:

    def to_s3_record(self, log: ExecutionLog) -> pa.Table:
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
                "TOTAL_RECORDS":   p.total_records,
                "RECORDS_CREATED": p.records_created,
                "RECORDS_UPDATED": p.records_updated,
                "RECORDS_FAILED":  p.records_failed,
                "BATCHES_SENT":    p.batches_sent,
                "FAILED_RECORDS": [
                    {"ID": r.id, "CATEGORY": r.category, "MESSAGE": r.message}
                    for r in p.failed_records
                ],
            }], type=PROCESSING_SCHEMA),
            "ERROR": [log.error],
        }, schema=EXECUTION_LOG_SCHEMA)
