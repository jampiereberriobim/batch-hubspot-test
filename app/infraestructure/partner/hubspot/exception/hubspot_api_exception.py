class HubspotApiException(Exception):
    def __init__(self, http_status: int, error: dict):
        super().__init__(f"HubSpot API error {http_status}: {error}")
        self.http_status = http_status
        self.error = error
