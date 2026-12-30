from dataclasses import dataclass
from typing import List

from infraestructure.partner.hubspot.dto.batch_upsert.request.hubspot_contact_input import HubspotContactInput


@dataclass
class HubspotUpsertRequest:
    inputs: List[HubspotContactInput]

    def to_dict(self) -> dict:
        return {"inputs": [i.to_dict() for i in self.inputs]}
