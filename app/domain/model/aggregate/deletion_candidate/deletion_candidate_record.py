from dataclasses import dataclass
from datetime import date


@dataclass
class DeletionCandidateRecord:
    hashId: str
    fechaProceso: date
