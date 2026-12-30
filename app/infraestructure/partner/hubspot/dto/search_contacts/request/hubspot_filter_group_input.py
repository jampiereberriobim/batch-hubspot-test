from dataclasses import dataclass
from typing import List

from infraestructure.partner.hubspot.dto.search_contacts.request.hubspot_filter_input import HubspotFilterInput


@dataclass
class HubspotFilterGroupInput:
    filters: List[HubspotFilterInput]

    def to_dict(self) -> dict:
        return {
            "filters": [i.to_dict() for i in self.filters]
        }
