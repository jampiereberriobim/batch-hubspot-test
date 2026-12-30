import json
import logging
from datetime import date

from botocore.exceptions import ClientError
from domain.port.out.input_update_port import InputUpdatePort
from infraestructure.config.application import AwsS3Config

logger = logging.getLogger(__name__)


class S3JsonAdapter(InputUpdatePort):

    def __init__(self, s3_client):
        self.s3_client   = s3_client
        self.json_bucket = AwsS3Config.json_bucket
        self.json_key    = AwsS3Config.json_key

    def get_execution_date(self) -> date:
        try:
            response = self.s3_client.get_object(Bucket=self.json_bucket, Key=self.json_key)
            payload  = json.loads(response["Body"].read())
            return date.fromisoformat(payload["fecha"])
        except ClientError as e:
            if e.response["Error"]["Code"] == "NoSuchKey":
                raise FileNotFoundError(f"Config JSON not found: s3://{self.json_bucket}/{self.json_key}")
            raise

    def update_execution_date(self, fecha: date) -> None:
        payload = {
            "process_name": "HUBSPOT_HD_USER_CAMPAING",
            "type": "APIS_EXTERNAS",
            "fecha": fecha.isoformat()
        }
        self.s3_client.put_object(
            Bucket=self.json_bucket,
            Key=self.json_key,
            Body=json.dumps(payload),
            ContentType="application/json"
        )
        logger.info(f"Input updated in S3 with fecha: {fecha}")
