from typing import List

from domain.model.aggregate.golden_report.contact_upsert_result import ContactUpsertResult
from infraestructure.partner.hubspot.dto.delete_contacts.request.Hubspot_objectid_input import HubspotObjectIdInput
from infraestructure.partner.hubspot.dto.delete_contacts.request.hubspot_delete_request import HubspotDeleteRequest


class HubspotDeleteContactsRequestMapper:

    def to_hubspot_request(self, contacts: List[ContactUpsertResult]) -> HubspotDeleteRequest:
        return HubspotDeleteRequest(
            inputs=[HubspotObjectIdInput(id=c.hs_object_id) for c in contacts if c.hs_object_id]
        )
