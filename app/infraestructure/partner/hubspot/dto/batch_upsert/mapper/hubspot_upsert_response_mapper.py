from domain.model.aggregate.golden_report.batch_sync_outcome import BatchSyncOutcome
from domain.model.aggregate.golden_report.contact_upsert_result import ContactUpsertResult
from domain.model.aggregate.golden_report.contact_upsert_error import ContactUpsertError
from infraestructure.partner.hubspot.dto.batch_upsert.response.hubspot_upsert_response import HubspotUpsertResponse


class HubspotUpsertResponseMapper:

    def to_domain(self, response: HubspotUpsertResponse) -> BatchSyncOutcome:
        results = [
            ContactUpsertResult(
                hs_object_id=r.properties.hs_object_id if r.properties else None,
                hash_id=r.properties.hash_id if r.properties else None,
                is_new=r.is_new,
            )
            for r in (response.results or [])
        ]
        errors = [
            ContactUpsertError(
                id=e.id,
                status=e.status,
                category=e.category,
                message=e.message,
            )
            for e in (response.errors or [])
        ]
        return BatchSyncOutcome(
            status=response.status,
            started_at=response.started_at,
            completed_at=response.completed_at,
            num_errors=response.num_errors,
            results=results,
            errors=errors,
        )
