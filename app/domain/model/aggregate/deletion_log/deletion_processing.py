from dataclasses import dataclass


@dataclass
class DeletionProcessing:
    contacts_found:       int
    contacts_deleted:     int
    contacts_not_deleted: int
