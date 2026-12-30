import os


class AwsS3Config:
    golden_bucket    = os.environ["GOLDEN_BUCKET"]
    golden_prefix    = os.environ["GOLDEN_PREFIX"]
    log_bucket            = os.environ["LOG_BUCKET"]
    log_prefix            = os.environ["LOG_PREFIX"]
    parquet_prefix        = os.environ["PARQUET_PREFIX"]
    deletion_log_prefix   = os.environ["DELETION_LOG_PREFIX"]
    json_bucket              = os.environ["JSON_BUCKET"]
    json_key                 = os.environ["JSON_KEY"]
    deletion_json_key        = os.environ["DELETION_JSON_KEY"]
    deletion_prefix  = os.environ["DELETION_PREFIX"]


class AwsSecretsManagerConfig:
    secret_name = os.environ["SECRET_NAME"]


class HubspotConfig:
    base_url         = os.environ["HUBSPOT_BASE_URL"]
    batch_base_url   = os.environ["HUBSPOT_BATCH_BASE_URL"]
    batch_upsert_url = os.environ["HUBSPOT_BATCH_UPSERT_URL"]
    get_contacts_url    = os.environ["HUBSPOT_GET_CONTACTS_URL"]
    delete_contacts_url = os.environ["HUBSPOT_DELETE_CONTACTS_URL"]
    token_url           = os.environ["HUBSPOT_TOKEN_URL"]
    max_retries         = int(os.environ.get("HUBSPOT_MAX_RETRIES",        "5"))
    retry_delay_secs    = int(os.environ.get("HUBSPOT_RETRY_DELAY",        "10"))
    max_workers         = int(os.environ.get("HUBSPOT_MAX_WORKERS",        "3"))
    search_delay_secs   = float(os.environ.get("HUBSPOT_SEARCH_DELAY",    "0.2"))
