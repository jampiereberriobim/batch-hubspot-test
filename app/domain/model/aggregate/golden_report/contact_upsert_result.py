from dataclasses import dataclass


@dataclass
class ContactUpsertResult:
    hs_object_id: str
    hash_id: str
    is_new: bool
