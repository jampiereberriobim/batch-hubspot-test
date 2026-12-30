import logging

from domain.exception.golden_report_validation_exception import GoldenReportValidationException
from domain.model.aggregate.golden_report.contact_record import ContactRecord
from infraestructure.partner.s3.model.golden_report_record import GoldenReportRecord

logger = logging.getLogger(__name__)


class GoldenReportMapper:

    def to_domain(self, record: GoldenReportRecord) -> ContactRecord:
        try:
            return ContactRecord(
                hash_id=record.hash_id,
                first_name=record.first_name,
                dob=record.dob,
                state_region=record.state_region,
                city=record.city,
                district=record.district,
                indigitall_push_token=record.indigitall_push_token,
                profile_type=record.profile_type,
                account_level=record.account_level,
                registered_at=record.registered_at,
                disbursement=record.disbursement,
                credit_payment=record.credit_payment,
                without_compartamos_cash_out=record.without_compartamos_cash_out,
                without_compartamos_cash_in=record.without_compartamos_cash_in,
                last_top_up_date=record.last_top_up_date,
                top_up_operator=record.top_up_operator,
                last_qr_date=record.last_qr_date,
                last_p2p_date=record.last_p2p_date,
                last_interop_date=record.last_interop_date,
                last_service_date=record.last_service_date,
                service_name=record.service_name,
                number_of_transactions=record.number_of_transactions,
                transaction_usability=record.transaction_usability,
                balance=record.balance,
                accepted_promotions=record.accepted_promotions,
                accepted_legal_terms=record.accepted_legal_terms,
                accepted_terms_and_conditions=record.accepted_terms_and_conditions,
                last_login_date=record.last_login_date,
                user_level=record.user_level,
                accumulated_points=record.accumulated_points,
            )
        except GoldenReportValidationException as e:
            logger.warning(f"Validation failed for record hash_id={record.hash_id}: {e}")
            raise
