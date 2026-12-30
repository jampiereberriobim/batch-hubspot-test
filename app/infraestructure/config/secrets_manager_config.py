import json
import logging

import boto3

from infraestructure.config.application import AwsSecretsManagerConfig

logger = logging.getLogger(__name__)


def get_hubspot_credentials() -> dict:
    client = boto3.client("secretsmanager", region_name="us-east-1")
    response = client.get_secret_value(SecretId=AwsSecretsManagerConfig.secret_name)
    return json.loads(response["SecretString"])


def save_hubspot_credentials(credentials: dict) -> None:
    try:
        client = boto3.client("secretsmanager", region_name="us-east-1")
        client.put_secret_value(
            SecretId=AwsSecretsManagerConfig.secret_name,
            SecretString=json.dumps(credentials),
        )
    except Exception as e:
        logger.warning(f"Could not persist HubSpot credentials to Secrets Manager: {e}")