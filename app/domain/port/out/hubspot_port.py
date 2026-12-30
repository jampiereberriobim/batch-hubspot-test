from abc import ABC, abstractmethod
from typing import List

from domain.model.aggregate.deletion_candidate.deletion_candidate_content import DeletionCandidateContent
from domain.model.aggregate.golden_report.golden_report_content import GoldenReportContent
from domain.model.aggregate.golden_report.batch_sync_outcome import BatchSyncOutcome
from domain.model.aggregate.golden_report.contact_upsert_result import ContactUpsertResult


class HubspotPort(ABC):
    @abstractmethod
    def sync_all(self, report: GoldenReportContent) -> List[BatchSyncOutcome]:
        pass

    @abstractmethod
    def getContacts(self, chunk: DeletionCandidateContent) -> List[ContactUpsertResult]:
        pass

    @abstractmethod
    def deleteContacts(self, contacts: List[ContactUpsertResult]) -> None:
        pass

    @abstractmethod
    def verifyDeletion(self, contacts: List[ContactUpsertResult]) -> List[ContactUpsertResult]:
        pass

