from dataclasses import dataclass

from infraestructure.partner.hubspot.dto.delete_contacts.request.Hubspot_objectid_input import HubspotObjectIdInput


@dataclass
class HubspotDeleteRequest:
    inputs: list[HubspotObjectIdInput]

    def to_dict(self) -> dict:
        return {
            "inputs": [{"id": i.id} for i in self.inputs]
        }