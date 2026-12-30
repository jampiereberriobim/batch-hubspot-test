from typing import List


class DeletionCandidateValidationException(Exception):
    def __init__(self, errors: List[str]):
        super().__init__(", ".join(errors))
        self.errors = errors
