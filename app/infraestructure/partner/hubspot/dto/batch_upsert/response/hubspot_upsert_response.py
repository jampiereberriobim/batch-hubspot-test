from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class HubspotContactResultProperties:
    hs_object_id: Optional[str] = None
    hash_id: Optional[str] = None


@dataclass
class HubspotContactResult:
    id: Optional[str] = None
    properties: Optional[HubspotContactResultProperties] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    archived: bool = False
    is_new: bool = False


@dataclass
class HubspotBatchError:
    category: Optional[str] = None
    message: Optional[str] = None
    status: Optional[str] = None
    id: Optional[str] = None


@dataclass
class HubspotUpsertResponse:
    completed_at: Optional[str] = None
    status: Optional[str] = None
    started_at: Optional[str] = None
    results: List[HubspotContactResult] = field(default_factory=list)
    errors: List[HubspotBatchError] = field(default_factory=list)
    num_errors: int = 0

    @staticmethod
    def from_dict(data: dict) -> "HubspotUpsertResponse":
        results = [
            HubspotContactResult(
                id=r.get("id"),
                properties=HubspotContactResultProperties(
                    hs_object_id=r.get("properties", {}).get("hs_object_id"),
                    hash_id=r.get("properties", {}).get("hash_id"),
                ),
                created_at=r.get("createdAt"),
                updated_at=r.get("updatedAt"),
                archived=r.get("archived", False),
                is_new=r.get("new", False),
            )
            for r in data.get("results", [])
        ]
        errors = [
            HubspotBatchError(
                category=e.get("category"),
                message=e.get("message"),
                status=e.get("status"),
                id=e.get("id"),
            )
            for e in data.get("errors", [])
        ]
        return HubspotUpsertResponse(
            completed_at=data.get("completedAt"),
            status=data.get("status"),
            started_at=data.get("startedAt"),
            results=results,
            errors=errors,
            num_errors=data.get("numErrors", 0),
        )
