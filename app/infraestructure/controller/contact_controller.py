import logging
from datetime import date
from typing import Optional

from application.service.contact_service_impl import ContactServiceImpl
from infraestructure.partner.s3.s3_json_adapter import S3JsonAdapter

logger = logging.getLogger(__name__)


class ContactController:

    def __init__(self, contact_service: ContactServiceImpl, json_input: S3JsonAdapter):
        self.contact_service = contact_service
        self.json_input = json_input

    def process_contacts(self) -> None:
        try:
            fecha = self.json_input.get_execution_date()
        except FileNotFoundError as ex:
            logger.error(f"Cannot start processing: {ex}")
            return
        logger.info(f"Processing contacts for date: {fecha}")
        self.contact_service.process_golden_report(fecha)
