class GoldenReportReadException(Exception):
    def __init__(self, bucket: str, key: str, cause: Exception):
        super().__init__(f"Failed to read golden report from s3://{bucket}/{key}")
        self.cause = cause
