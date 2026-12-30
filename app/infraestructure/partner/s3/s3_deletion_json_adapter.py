import json
import logging
from datetime import date

from domain.port.out.deletion_input_update_port import DeletionInputUpdatePort
from infraestructure.config.application import AwsS3Config

logger = logging.getLogger(__name__)


class S3DeletionJsonAdapter(DeletionInputUpdatePort):

    def __init__(self, s3_client):
        self.s3_client  = s3_client
        self.json_bucket = AwsS3Config.json_bucket
        self.json_key    = AwsS3Config.deletion_json_key

    def update_execution_date(self, fecha: date) -> None:
        payload = {
            "process_name": "HUBSPOT_DELETE_USER_CAMPAING",
            "type":         "APIS_EXTERNAS",
            "fecha":        fecha.isoformat()
        }
        self.s3_client.put_object(
            Bucket=self.json_bucket,
            Key=self.json_key,
            Body=json.dumps(payload),
            ContentType="application/json"
        )
        logger.info(f"Deletion input updated in S3 with fecha: {fecha}")
