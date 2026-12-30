from dataclasses import dataclass
from typing import Optional


@dataclass
class Source:
    s3_path: Optional[str]
    file_name: Optional[str]
    file_size_mb: float
    sha256: Optional[str]
