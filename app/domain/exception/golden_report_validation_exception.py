from typing import List


class GoldenReportValidationException(Exception):
    def __init__(self, errors: List[str]):
        super().__init__(", ".join(errors))
        self.errors = errors
