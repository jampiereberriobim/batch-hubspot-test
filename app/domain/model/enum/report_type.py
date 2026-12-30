from enum import Enum


class ReportType(str, Enum):
    EXECUTION_LOG  = "execution_log"
    GOLDEN_REPORT  = "golden_report"
