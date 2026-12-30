from typing import List

from domain.model.aggregate.golden_report.contact_upsert_result import ContactUpsertResult
from infraestructure.partner.hubspot.dto.search_contacts.response.hubspot_contact_response import HubspotContactResponse


class HubspotSearchContactResponseMapper:

    def to_domain(self, response: HubspotContactResponse) -> List[ContactUpsertResult]:
        return [
            ContactUpsertResult(
                hs_object_id=r.id,
                hash_id=r.properties.hashId if r.properties else None,
                is_new=False,
            )
            for r in (response.results or [])
        ]
