import boto3

from application.builder.deletion_log_builder import DeletionLogBuilder
from application.builder.execution_log_builder import ExecutionLogBuilder
from application.service.contact_service_impl import ContactServiceImpl
from infraestructure.controller.contact_controller import ContactController
from infraestructure.partner.hubspot.adapter.hubspot_adapter import HubspotAdapter
from infraestructure.partner.hubspot.dto.batch_upsert.mapper.contact_record_mapper import ContactRecordMapper
from infraestructure.partner.hubspot.dto.batch_upsert.mapper.hubspot_upsert_response_mapper import HubspotUpsertResponseMapper
from infraestructure.partner.hubspot.dto.delete_contacts.mapper.hubspot_delete_contacts_request_mapper import HubspotDeleteContactsRequestMapper
from infraestructure.partner.hubspot.dto.search_contacts.mapper.hubspot_search_contact_response_mapper import HubspotSearchContactResponseMapper
from infraestructure.partner.hubspot.hs_client import HSClient
from infraestructure.partner.s3.helper.report_file_mapper import ReportFileMapper
from infraestructure.partner.s3.mapper.deletion_candidate_record_mapper import DeletionCandidateRecordMapper
from infraestructure.partner.s3.mapper.deletion_candidate_report_mapper import DeletionCandidateReportMapper
from infraestructure.partner.s3.mapper.golden_record_mapper import GoldenRecordMapper
from infraestructure.partner.s3.mapper.golden_report_mapper import GoldenReportMapper
from infraestructure.partner.s3.mapper.s3_deletion_log_mapper import S3DeletionLogMapper
from infraestructure.partner.s3.mapper.s3_execution_log_mapper import S3ExecutionLogMapper
from infraestructure.partner.s3.s3_deletion_candidate_adapter import S3DeletionCandidateAdapter
from infraestructure.partner.s3.s3_deletion_log_adapter import S3DeletionLogAdapter
from infraestructure.partner.s3.s3_execution_log_adapter import S3ExecutionLogAdapter
from infraestructure.partner.s3.s3_golden_report_adapter import S3GoldenReportAdapter
from infraestructure.partner.s3.s3_deletion_json_adapter import S3DeletionJsonAdapter
from infraestructure.partner.s3.s3_json_adapter import S3JsonAdapter
from infraestructure.partner.s3.s3_parquet_reader import S3ParquetReader


def build_controller() -> ContactController:
    s3_client = boto3.client("s3")

    s3_parquet_reader = S3ParquetReader(s3_client)
    golden_report_port = S3GoldenReportAdapter(s3_parquet_reader, GoldenRecordMapper(), GoldenReportMapper(), ReportFileMapper())
    deletion_candidates_port = S3DeletionCandidateAdapter(s3_parquet_reader, DeletionCandidateRecordMapper(), DeletionCandidateReportMapper())
    deletion_log_port = S3DeletionLogAdapter(s3_client, S3DeletionLogMapper())
    execution_log_port = S3ExecutionLogAdapter(s3_client, S3ExecutionLogMapper())
    json_adapter          = S3JsonAdapter(s3_client)
    deletion_json_adapter = S3DeletionJsonAdapter(s3_client)


    sync_port = HubspotAdapter(
        HSClient(),
        ContactRecordMapper(),
        HubspotUpsertResponseMapper(),
        HubspotSearchContactResponseMapper(),
        HubspotDeleteContactsRequestMapper(),
    )

    service = ContactServiceImpl(
        golden_report_port=golden_report_port,
        hubspot_port=sync_port,
        execution_log_port=execution_log_port,
        execution_log_builder=ExecutionLogBuilder(),
        deletion_candidates_port=deletion_candidates_port,
        deletion_log_port=deletion_log_port,
        deletion_log_builder=DeletionLogBuilder(),
        input_update_port=json_adapter,
        deletion_input_update_port=deletion_json_adapter
    )

    return ContactController(service, json_adapter)
