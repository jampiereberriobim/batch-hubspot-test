from dataclasses import dataclass
from typing import Optional


@dataclass
class HubspotContactProperties:
    hash_id: Optional[str]
    firstname: Optional[str]
    dob: Optional[str]
    state: Optional[str]
    city: Optional[str]
    district: Optional[str]
    indigitall_push_token: Optional[str]
    profile_type: Optional[str]
    account_level: Optional[str]
    registered_at: Optional[str]
    disbursement: Optional[str]
    credit_payment: Optional[str]
    without_compartamos_cash_out: Optional[str]
    without_compartamos_cash_in: Optional[str]
    last_top_up_date: Optional[str]
    top_up_operator: Optional[str]
    last_qr_date: Optional[str]
    last_p2p_date: Optional[str]
    last_interop_date: Optional[str]
    last_service_date: Optional[str]
    service_name: Optional[str]
    number_of_transactions: Optional[float]
    transaction_usability: Optional[str]
    balance: Optional[str]
    accepted_promotions: Optional[int]
    accepted_legal_terms: Optional[int]
    accepted_terms_and_conditions: Optional[int]
    last_login_date: Optional[str]
    user_level: Optional[str]
    accumulated_points: Optional[int]

    def to_dict(self) -> dict:
        return {k: v for k, v in {
            "hash_id":                       self.hash_id,
            "firstname":                     self.firstname,
            "dob":                           self.dob,
            "state":                         self.state,
            "city":                          self.city,
            "district":                      self.district,
            "indigitall_push_token":         self.indigitall_push_token,
            "profile_type":                  self.profile_type,
            "account_level":                 self.account_level,
            "registered_at":                 self.registered_at,
            "disbursement":                  self.disbursement,
            "credit_payment":                self.credit_payment,
            "without_compartamos_cash_out":  self.without_compartamos_cash_out,
            "without_compartamos_cash_in":   self.without_compartamos_cash_in,
            "last_top_up_date":              self.last_top_up_date,
            "top_up_operator":               self.top_up_operator,
            "last_qr_date":                  self.last_qr_date,
            "last_p2p_date":                 self.last_p2p_date,
            "last_interop_date":             self.last_interop_date,
            "last_service_date":             self.last_service_date,
            "service_name":                  self.service_name,
            "number_of_transactions":        self.number_of_transactions,
            "transaction_usability":         self.transaction_usability,
            "balance":                       self.balance,
            "accepted_promotions":           self.accepted_promotions,
            "accepted_legal_terms":          self.accepted_legal_terms,
            "accepted_terms_and_conditions": self.accepted_terms_and_conditions,
            "last_login_date":               self.last_login_date,
            "user_level":                    self.user_level,
            "accumulated_points":            self.accumulated_points,
        }.items() if v is not None}
