import logging

from domain.exception.deletion_candidate_validation_exception import DeletionCandidateValidationException
from domain.model.aggregate.deletion_candidate.deletion_candidate_record import DeletionCandidateRecord
from infraestructure.partner.s3.model.user_to_delete_record import UserToDeleteRecord

logger = logging.getLogger(__name__)

class DeletionCandidateReportMapper:
    def to_domain(self, record: UserToDeleteRecord) -> DeletionCandidateRecord :
        try:
            return DeletionCandidateRecord(
                hashId=record.hashId,
                fechaProceso=record.fechaProceso,
            )
        except DeletionCandidateValidationException as e:
            logger.warning(f"Validation failed for record hash_id={record.hash_id}: {e}")
            raise