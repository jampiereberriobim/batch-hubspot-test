import logging
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List

from domain.exception.contact_deletion_exception import ContactDeletionException
from domain.exception.contact_search_exception import ContactSearchException
from domain.exception.contact_sync_exception import ContactSyncException
from domain.model.aggregate.deletion_candidate.deletion_candidate_content import DeletionCandidateContent
from domain.model.aggregate.golden_report.golden_report_content import GoldenReportContent
from domain.model.aggregate.golden_report.contact_record import ContactRecord
from domain.model.aggregate.golden_report.batch_sync_outcome import BatchSyncOutcome
from domain.model.aggregate.golden_report.contact_upsert_result import ContactUpsertResult
from domain.port.out.hubspot_port import HubspotPort
from infraestructure.partner.hubspot.dto.batch_upsert.mapper.contact_record_mapper import ContactRecordMapper
from infraestructure.partner.hubspot.dto.batch_upsert.mapper.hubspot_upsert_response_mapper import HubspotUpsertResponseMapper
from infraestructure.partner.hubspot.dto.batch_upsert.request.hubspot_upsert_request import HubspotUpsertRequest
from infraestructure.partner.hubspot.dto.delete_contacts.mapper.hubspot_delete_contacts_request_mapper import HubspotDeleteContactsRequestMapper
from infraestructure.partner.hubspot.dto.search_contacts.mapper.hubspot_search_contact_response_mapper import HubspotSearchContactResponseMapper
from infraestructure.partner.hubspot.dto.search_contacts.request.hubspot_filter_group_input import HubspotFilterGroupInput
from infraestructure.partner.hubspot.dto.search_contacts.request.hubspot_filter_input import HubspotFilterInput
from infraestructure.partner.hubspot.dto.search_contacts.request.hubspot_search_contact_request import HubspotSearchContactRequest
from infraestructure.config.application import HubspotConfig
from infraestructure.partner.hubspot.hs_client import HSClient

logger = logging.getLogger(__name__)

HUBSPOT_BATCH_SIZE  = 100
MAX_WORKERS         = HubspotConfig.max_workers
SEARCH_DELAY_SECS   = HubspotConfig.search_delay_secs

class HubspotAdapter(HubspotPort):

    def __init__(self, hs_client: HSClient,
                 contact_record_mapper: ContactRecordMapper,
                 hubspot_upsert_response_mapper: HubspotUpsertResponseMapper,
                 hubspot_search_contact_response_mapper: HubspotSearchContactResponseMapper,
                 hubspot_delete_contacts_request_mapper: HubspotDeleteContactsRequestMapper):
        self.hs_client                               = hs_client
        self.contact_record_mapper                   = contact_record_mapper
        self.hubspot_upsert_response_mapper          = hubspot_upsert_response_mapper
        self.hubspot_search_contact_response_mapper  = hubspot_search_contact_response_mapper
        self.hubspot_delete_contacts_request_mapper  = hubspot_delete_contacts_request_mapper

    def sync_all(self, report: GoldenReportContent) -> List[BatchSyncOutcome]:
        batches = [report.records[i:i + HUBSPOT_BATCH_SIZE] for i in range(0, len(report.records), HUBSPOT_BATCH_SIZE)]

        def sync(batch, batch_num):
            return [self._sync_batch(batch, batch_num)]

        results, failed = self._execute_batches_with_errors(batches, sync)

        if failed:
            logger.warning(f"sync_all finished with {failed} failed batch(es) out of {len(results) + failed} total")

        return results

    def getContacts(self, chunk: DeletionCandidateContent) -> List[ContactUpsertResult]:
        hash_ids = [r.hashId for r in chunk.records if r.hashId]
        logger.info(f"Searching HubSpot for {len(hash_ids)} deletion candidates")
        return self._search_by_hash_ids(hash_ids)

    def verifyDeletion(self, contacts: List[ContactUpsertResult]) -> List[ContactUpsertResult]:
        hash_ids = [c.hash_id for c in contacts if c.hash_id]
        logger.info(f"Verifying deletion for {len(hash_ids)} contacts")
        return self._search_by_hash_ids(hash_ids)

    def _search_by_hash_ids(self, hash_ids: List[str]) -> List[ContactUpsertResult]:
        all_contacts = []
        try:
            for i in range(0, len(hash_ids), HUBSPOT_BATCH_SIZE):
                batch     = hash_ids[i:i + HUBSPOT_BATCH_SIZE]
                batch_num = i // HUBSPOT_BATCH_SIZE + 1
                if i > 0:
                    time.sleep(SEARCH_DELAY_SECS)
                logger.info(f"Searching HubSpot batch {batch_num} with {len(batch)} IDs")
                request = HubspotSearchContactRequest(
                    filterGroups=[HubspotFilterGroupInput(filters=[
                        HubspotFilterInput(propertyName="hash_id", operator="IN", values=batch)
                    ])],
                    properties=["hash_id", "hs_object_id"],
                    limit=HUBSPOT_BATCH_SIZE,
                )
                response = self.hs_client.get_contacts(request)
                all_contacts.extend(self.hubspot_search_contact_response_mapper.to_domain(response))
        except ContactSearchException:
            raise
        except Exception as e:
            raise ContactSearchException(str(e), e)
        return all_contacts

    def deleteContacts(self, contacts: List[ContactUpsertResult]) -> None:
        logger.info(f"Deleting {len(contacts)} contacts from HubSpot")
        batches = [contacts[i:i + HUBSPOT_BATCH_SIZE] for i in range(0, len(contacts), HUBSPOT_BATCH_SIZE)]

        def delete(batch, batch_num):
            logger.info(f"Deleting HubSpot batch {batch_num} with {len(batch)} contacts")
            request = self.hubspot_delete_contacts_request_mapper.to_hubspot_request(batch)
            self.hs_client.delete_contacts(request)
            return []

        try:
            self._execute_batches(batches, delete)
        except ContactDeletionException:
            raise
        except Exception as e:
            raise ContactDeletionException(str(e), e)

    def _execute_batches(self, batches: list, fn) -> List:
        results = []
        if MAX_WORKERS > 1:
            with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
                futures = {executor.submit(fn, batch, i + 1): i for i, batch in enumerate(batches)}
                for future in as_completed(futures):
                    results.extend(future.result())
        else:
            for i, batch in enumerate(batches):
                results.extend(fn(batch, i + 1))
        return results

    def _execute_batches_with_errors(self, batches: list, fn) -> tuple:
        results = []
        failed  = 0
        if MAX_WORKERS > 1:
            with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
                futures = {executor.submit(fn, batch, i + 1): i for i, batch in enumerate(batches)}
                for future in as_completed(futures):
                    try:
                        results.extend(future.result())
                    except Exception as e:
                        failed += 1
                        logger.error(f"Batch failed, skipping and continuing: {e}")
        else:
            for i, batch in enumerate(batches):
                try:
                    results.extend(fn(batch, i + 1))
                except Exception as e:
                    failed += 1
                    logger.error(f"Batch {i + 1} failed, skipping and continuing: {e}")
        return results, failed

    def _sync_batch(self, records: List[ContactRecord], batch_num: int) -> BatchSyncOutcome:
        logger.info(f"Sending batch {batch_num} of {len(records)} records to HubSpot")
        request = HubspotUpsertRequest(
            inputs=[self.contact_record_mapper.to_hubspot_input(r) for r in records]
        )
        try:
            response = self.hs_client.sync_contacts(request)
            logger.info(f"Batch {batch_num} completed. Status: {response.status}, Errors: {response.num_errors}")
            return self.hubspot_upsert_response_mapper.to_domain(response)
        except ContactSyncException:
            raise
        except Exception as e:
            raise ContactSyncException(str(e), e)


