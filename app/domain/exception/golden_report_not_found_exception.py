class GoldenReportNotFoundException(Exception):
    def __init__(self, bucket: str, key: str):
        super().__init__(f"Golden report not found at s3://{bucket}/{key}")
        self.bucket = bucket
        self.key = key
