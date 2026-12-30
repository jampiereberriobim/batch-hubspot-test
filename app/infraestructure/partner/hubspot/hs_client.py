import logging
import time

import requests

from infraestructure.config.application import HubspotConfig
from infraestructure.config.secrets_manager_config import get_hubspot_credentials, save_hubspot_credentials
from infraestructure.partner.hubspot.exception.hubspot_api_exception import HubspotApiException
from infraestructure.partner.hubspot.dto.batch_upsert.request.hubspot_upsert_request import HubspotUpsertRequest
from infraestructure.partner.hubspot.dto.delete_contacts.request.hubspot_delete_request import HubspotDeleteRequest
from infraestructure.partner.hubspot.dto.search_contacts.request.hubspot_search_contact_request import HubspotSearchContactRequest
from infraestructure.partner.hubspot.dto.search_contacts.response.hubspot_contact_response import HubspotContactResponse
from infraestructure.partner.hubspot.dto.batch_upsert.response.hubspot_upsert_response import HubspotUpsertResponse

logger = logging.getLogger(__name__)

BATCH_URL             = HubspotConfig.batch_upsert_url
GET_CONTACTS_URL      = HubspotConfig.get_contacts_url
DELETE_CONTACTS_URL   = HubspotConfig.delete_contacts_url
HUBSPOT_TOKEN_URL     = HubspotConfig.token_url
EXPIRY_BUFFER_SECONDS = 60
MAX_RETRIES           = HubspotConfig.max_retries
BASE_RETRY_DELAY      = HubspotConfig.retry_delay_secs


class HSClient:

    def __init__(self):
        self._credentials: dict = get_hubspot_credentials()
        self._apply_token()

    def _apply_token(self) -> None:
        self.headers = {
            "Authorization": f"Bearer {self._credentials['access_token']}",
            "Content-Type": "application/json",
        }

    def _is_token_valid(self) -> bool:
        expires_at = self._credentials.get("expires_at")
        if not expires_at:
            return False
        return time.time() < (float(expires_at) - EXPIRY_BUFFER_SECONDS)

    def _refresh_token(self) -> None:
        logger.info("HubSpot access_token expired, refreshing...")

        resp = requests.post(
            HUBSPOT_TOKEN_URL,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            data={
                "grant_type":    "refresh_token",
                "refresh_token": self._credentials["refresh_token"],
                "client_id":     self._credentials["client_id"],
                "client_secret": self._credentials["client_secret"],
            },
            timeout=15,
        )

        if resp.status_code != 200:
            raise RuntimeError(f"HubSpot token refresh failed [{resp.status_code}]: {resp.text}")

        data = resp.json()

        self._credentials = {
            **self._credentials,
            "access_token":  data["access_token"],
            "expires_at":    time.time() + data["expires_in"],
            "refresh_token": data.get("refresh_token", self._credentials["refresh_token"]),
        }

        save_hubspot_credentials(self._credentials)
        self._apply_token()
        logger.info("HubSpot access_token refreshed y saved.")

    def _ensure_valid_token(self) -> None:
        if not self._is_token_valid():
            self._refresh_token()

    def _post_with_retry(self, url: str, payload: dict, operation: str) -> requests.Response:
        """POST with retry logic: handles 401 token refresh, 429 rate limit, and 5xx errors."""
        for attempt in range(MAX_RETRIES):
            try:
                resp = requests.post(url, headers=self.headers, json=payload, timeout=30)

                if resp.status_code == 401:
                    logger.warning("HubSpot 401 inesperado, forzando refresco de token...")
                    self._refresh_token()
                    resp = requests.post(url, headers=self.headers, json=payload, timeout=30)

                if resp.status_code == 429:
                    retry_after = int(resp.headers.get("Retry-After", BASE_RETRY_DELAY * (2 ** attempt)))
                    logger.warning(f"HubSpot 429 rate limit (attempt {attempt + 1}). Sleeping {retry_after}s")
                    time.sleep(retry_after)
                    continue

                if resp.status_code >= 500:
                    delay = 2 ** attempt
                    logger.warning(f"HubSpot 5xx (attempt {attempt + 1}): {resp.status_code}. Sleeping {delay}s")
                    time.sleep(delay)
                    continue

                if resp.status_code >= 400:
                    raise HubspotApiException(resp.status_code, resp.json())

                return resp

            except HubspotApiException:
                raise
            except requests.RequestException as e:
                delay = 2 ** attempt
                logger.warning(f"HubSpot request error (attempt {attempt + 1}): {e}. Sleeping {delay}s")
                time.sleep(delay)

        raise RuntimeError(f"HubSpot {operation} failed after {MAX_RETRIES} attempts")

    def sync_contacts(self, request: HubspotUpsertRequest) -> HubspotUpsertResponse:
        self._ensure_valid_token()
        resp = self._post_with_retry(BATCH_URL, request.to_dict(), "sync")
        return HubspotUpsertResponse.from_dict(resp.json())

    def delete_contacts(self, request: HubspotDeleteRequest) -> None:
        self._ensure_valid_token()
        self._post_with_retry(DELETE_CONTACTS_URL, request.to_dict(), "delete")

    def get_contacts(self, request: HubspotSearchContactRequest) -> HubspotContactResponse:
        self._ensure_valid_token()
        resp = self._post_with_retry(GET_CONTACTS_URL, request.to_dict(), "get_contacts")
        return HubspotContactResponse.from_dict(resp.json())