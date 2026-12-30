from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class HubspotContactResponse:
    total: int = 0
    results: List[HubspotContactResult] = field(default_factory=list)

    @staticmethod
    def from_dict(data: dict) -> HubspotContactResponse:
        results = [
            HubspotContactResult(
                id=r.get("id"),
                properties=HubspotContactResultProperties(
                    createDate=r.get("properties", {}).get("createdate"),
                    hashId=r.get("properties", {}).get("hash_id"),
                    hsObjectId=r.get("properties", {}).get("hs_object_id"),
                    lastModifiedDate=r.get("properties", {}).get("lastmodifieddate"),
                ),
                createdAt=r.get("createdAt"),
                updatedAt=r.get("updatedAt"),
                archived=r.get("archived", False),
                url=r.get("url"),
            )
            for r in data.get("results", [])
        ]
        return HubspotContactResponse(
            total=data.get("total"),
            results=results
        )


@dataclass
class HubspotContactResultProperties:
    createDate: Optional[str] = None
    hashId: Optional[str] = None
    hsObjectId: Optional[str] = None
    lastModifiedDate: Optional[str] = None


@dataclass
class HubspotContactResult:
    id: Optional[str] = None
    properties: Optional[HubspotContactResultProperties] = None
    createdAt: Optional[str] = None
    updatedAt: Optional[str] = None
    archived: bool = False
    url: Optional[str] = None


