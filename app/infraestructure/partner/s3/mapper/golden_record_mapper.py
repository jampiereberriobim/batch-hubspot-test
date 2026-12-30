from datetime import date, datetime, timezone
from typing import Optional

from infraestructure.partner.s3.model.golden_report_record import GoldenReportRecord


class GoldenRecordMapper:

    def to_record(self, row: dict) -> GoldenReportRecord:
        return GoldenReportRecord(
            hash_id=self._str(row.get("hash_id")),
            first_name=self._str(row.get("first_name")),
            dob=self._to_date(row.get("dob")),
            state_region=self._str(row.get("state_region")),
            city=self._str(row.get("city")),
            district=self._str(row.get("district")),
            indigitall_push_token=self._str(row.get("indigitall_push_token")),
            profile_type=self._str(row.get("profile_type")),
            account_level=self._str(row.get("account_level")),
            registered_at=self._to_instant(row.get("registered_at")),
            disbursement=self._str(row.get("disbursement")),
            credit_payment=self._str(row.get("credit_payment")),
            without_compartamos_cash_out=self._str(row.get("without_compartamos_cash_out")),
            without_compartamos_cash_in=self._str(row.get("without_compartamos_cash_in")),
            last_top_up_date=self._to_date(row.get("last_top_up_date")),
            top_up_operator=self._str(row.get("top_up_operator")),
            last_qr_date=self._to_date(row.get("last_qr_date")),
            last_p2p_date=self._to_date(row.get("last_p2p_date")),
            last_interop_date=self._to_date(row.get("last_interop_date")),
            last_service_date=self._to_date(row.get("last_service_date")),
            service_name=self._str(row.get("service_name")),
            number_of_transactions=self._float(row.get("number_of_transactions")),
            transaction_usability=self._str(row.get("transaction_usability")),
            balance=self._str(row.get("balance")),
            accepted_promotions=self._int(row.get("accepted_promotions")),
            accepted_legal_terms=self._int(row.get("accepted_legal_terms")),
            accepted_terms_and_conditions=self._int(row.get("accepted_terms_and_conditions")),
            last_login_date=self._to_date(row.get("last_login_date")),
            user_level=self._str(row.get("user_level")),
            accumulated_points=self._int(row.get("accumulated_points")),
        )

    def _str(self, val) -> Optional[str]:
        return str(val) if val is not None else None

    def _to_date(self, val) -> Optional[date]:
        if val is None:
            return None
        if isinstance(val, date):
            return val
        # epoch days
        return date.fromordinal(date(1970, 1, 1).toordinal() + int(val))

    def _to_instant(self, val) -> Optional[datetime]:
        if val is None:
            return None
        if isinstance(val, datetime):
            return val
        # epoch microseconds
        return datetime.fromtimestamp(int(val) / 1_000_000, tz=timezone.utc)

    def _float(self, val) -> Optional[float]:
        return float(val) if val is not None else None

    def _int(self, val) -> int:
        return int(val) if val is not None else 0
