from dataclasses import dataclass

from infraestructure.partner.hubspot.dto.search_contacts.request.hubspot_filter_group_input import \
    HubspotFilterGroupInput


@dataclass
class HubspotSearchContactRequest:
    filterGroups: list[HubspotFilterGroupInput]
    properties: list
    limit: int

    def to_dict(self) -> dict:
        return {
            "filterGroups": [fg.to_dict() for fg in self.filterGroups],
            "properties":   self.properties,
            "limit":        self.limit,
        }