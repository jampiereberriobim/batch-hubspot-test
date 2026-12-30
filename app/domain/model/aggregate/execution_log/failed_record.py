from dataclasses import dataclass
from typing import Optional


@dataclass
class FailedRecord:
    id: Optional[str]
    category: Optional[str]
    message: Optional[str]
