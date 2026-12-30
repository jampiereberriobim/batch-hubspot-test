from dataclasses import dataclass
from typing import Optional


@dataclass
class ContactUpsertError:
    id: Optional[str]
    status: Optional[str]
    category: Optional[str]
    message: Optional[str]
