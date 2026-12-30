from dataclasses import dataclass

from infraestructure.partner.hubspot.dto.batch_upsert.request.hubspot_contact_properties import HubspotContactProperties


@dataclass
class HubspotContactInput:
    id_property: str
    id: str
    properties: HubspotContactProperties

    def to_dict(self) -> dict:
        return {
            "idProperty": self.id_property,
            "id":         self.id,
            "properties": self.properties.to_dict(),
        }
