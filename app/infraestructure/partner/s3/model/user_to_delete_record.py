from dataclasses import dataclass
from typing import Optional
from datetime import date

@dataclass
class UserToDeleteRecord:
    hashId: str
    fechaProceso: Optional[date]