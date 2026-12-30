from dataclasses import dataclass
from typing import Optional

@dataclass
class S3FileMetadata:
    s3_path: str
    file_name: str
    file_size_mb: float
    sha256: Optional[str]

