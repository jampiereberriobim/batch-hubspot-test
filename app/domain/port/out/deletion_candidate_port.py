from abc import ABC, abstractmethod
from datetime import date
from typing import Iterator

from domain.model.aggregate.deletion_candidate.deletion_candidate_content import DeletionCandidateContent


class DeletionCandidatePort(ABC):
    @abstractmethod
    def read_in_chunks(self, fecha: date) -> Iterator[DeletionCandidateContent]:
        pass
