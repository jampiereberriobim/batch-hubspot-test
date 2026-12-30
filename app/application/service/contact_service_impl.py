import logging
import uuid
from datetime import date, datetime, timezone

from application.builder.deletion_log_builder import DeletionLogBuilder
from application.builder.execution_log_builder import ExecutionLogBuilder
from domain.exception.deletion_candidate_validation_exception import DeletionCandidateValidationException
from domain.exception.golden_report_not_found_exception import GoldenReportNotFoundException
from domain.exception.golden_report_validation_exception import GoldenReportValidationException
from domain.port.out.deletion_candidate_port import DeletionCandidatePort
from domain.port.out.deletion_input_update_port import DeletionInputUpdatePort
from domain.port.out.deletion_log_port import DeletionLogPort
from domain.port.out.input_update_port import InputUpdatePort
from domain.port.out.hubspot_port import HubspotPort
from domain.port.out.execution_log_port import ExecutionLogPort
from domain.port.out.golden_report_port import GoldenReportPort

logger = logging.getLogger(__name__)


class ContactServiceImpl:

    def __init__(self,
                 golden_report_port: GoldenReportPort,
                 hubspot_port: HubspotPort,
                 execution_log_port: ExecutionLogPort,
                 execution_log_builder: ExecutionLogBuilder,
                 deletion_candidates_port: DeletionCandidatePort,
                 deletion_log_port: DeletionLogPort,
                 deletion_log_builder: DeletionLogBuilder,
                 input_update_port: InputUpdatePort,
                 deletion_input_update_port: DeletionInputUpdatePort
                 ):
        self.golden_report_port          = golden_report_port
        self.hubspot_port                = hubspot_port
        self.execution_log_port          = execution_log_port
        self.execution_log_builder       = execution_log_builder
        self.deletion_candidates_port    = deletion_candidates_port
        self.deletion_log_port           = deletion_log_port
        self.deletion_log_builder        = deletion_log_builder
        self.input_update_port           = input_update_port
        self.deletion_input_update_port  = deletion_input_update_port

    def process_golden_report(self, fecha: date) -> None:
        execution_id = str(uuid.uuid4())
        started_at   = datetime.now(tz=timezone.utc)

        logger.info(f"Starting golden report processing. executionId: {execution_id}")

        try:
            deletion_started_at      = datetime.now(tz=timezone.utc)
            contacts_found           = 0
            contacts_deleted         = 0
            deletion_pipeline_name   = None
            deletion_source          = None
            first_hubspot_request_at = None

            try:
                for chunk in self.deletion_candidates_port.read_in_chunks(fecha):
                    if deletion_pipeline_name is None:
                        deletion_pipeline_name = chunk.pipeline_name
                        deletion_source        = chunk.source

                    if first_hubspot_request_at is None:
                        first_hubspot_request_at = datetime.now(tz=timezone.utc).isoformat()

                    contacts = self.hubspot_port.getContacts(chunk)
                    contacts_found += len(contacts)
                    if contacts:
                        self.hubspot_port.deleteContacts(contacts)
                        remaining = self.hubspot_port.verifyDeletion(contacts)
                        actually_deleted = len(contacts) - len(remaining)
                        contacts_deleted += actually_deleted
                        if remaining:
                            logger.warning(
                                f"Deletion verification: {actually_deleted}/{len(contacts)} contacts deleted, "
                                f"{len(remaining)} still present after deletion attempt"
                            )            
            except GoldenReportNotFoundException:
                logger.info(f"No deletion candidates file found for date {fecha}, skipping deletion.")

            try:
                deletion_log = self.deletion_log_builder.build(
                    execution_id, deletion_started_at, fecha,
                    deletion_pipeline_name, deletion_source,
                    first_hubspot_request_at, contacts_found, contacts_deleted
                )
                self.deletion_log_port.save(deletion_log)
            except DeletionCandidateValidationException:
                logger.info(f"No deletion candidates processed for date {fecha}, skipping deletion log.")

            self.deletion_input_update_port.update_execution_date(fecha)

            batch_results = []
            pipeline_name = None
            source        = None
            for chunk in self.golden_report_port.read_in_chunks(fecha):
                if pipeline_name is None:
                    pipeline_name = chunk.pipeline_name
                    source        = chunk.source

                chunk_results = self.hubspot_port.sync_all(chunk)
                batch_results.extend(chunk_results)

            try:
                exec_log = self.execution_log_builder.build(
                    execution_id, started_at, fecha,
                    pipeline_name, source, batch_results
                )
                self.execution_log_port.save(exec_log)
                
            except GoldenReportValidationException:
                logger.info(f"No golden report processed for date {fecha}, skipping execution log.")

            self.input_update_port.update_execution_date(fecha)

            logger.info(f"Processing completed successfully. executionId: {execution_id}")


        except GoldenReportNotFoundException as ex:
            logger.warning(f"No golden report found for date {fecha}: {ex}. Skipping execution.")
        except Exception as ex:
            logger.error(f"Error processing golden report: {ex}", exc_info=True)
            exec_log = self.execution_log_builder.build_error(execution_id, started_at, fecha, ex)
            self.execution_log_port.save(exec_log)

        
