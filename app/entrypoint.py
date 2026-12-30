import logging
import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(__file__))

from infraestructure.config.container import build_controller

logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger(__name__)


if __name__ == "__main__":
    result = build_controller().process_contacts()
    logger.info(f"Batch job finished: {result}")
