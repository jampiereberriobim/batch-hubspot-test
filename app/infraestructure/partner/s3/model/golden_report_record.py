from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional


@dataclass
class GoldenReportRecord:
    hash_id: Optional[str]
    first_name: Optional[str]
    dob: Optional[date]
    state_region: Optional[str]
    city: Optional[str]
    district: Optional[str]
    indigitall_push_token: Optional[str]
    profile_type: Optional[str]
    account_level: Optional[str]
    registered_at: Optional[datetime]
    disbursement: Optional[str]
    credit_payment: Optional[str]
    without_compartamos_cash_out: Optional[str]
    without_compartamos_cash_in: Optional[str]
    last_top_up_date: Optional[date]
    top_up_operator: Optional[str]
    last_qr_date: Optional[date]
    last_p2p_date: Optional[date]
    last_interop_date: Optional[date]
    last_service_date: Optional[date]
    service_name: Optional[str]
    number_of_transactions: Optional[float]
    transaction_usability: Optional[str]
    balance: Optional[str]
    accepted_promotions: int
    accepted_legal_terms: int
    accepted_terms_and_conditions: int
    last_login_date: Optional[date]
    user_level: Optional[str]
    accumulated_points: int
