from domain.model.aggregate.golden_report.contact_record import ContactRecord
from infraestructure.partner.hubspot.dto.batch_upsert.request.hubspot_contact_input import HubspotContactInput
from infraestructure.partner.hubspot.dto.batch_upsert.request.hubspot_contact_properties import HubspotContactProperties


class ContactRecordMapper:

    def to_hubspot_input(self, record: ContactRecord) -> HubspotContactInput:
        return HubspotContactInput(
            id_property="hash_id",
            id=record.hash_id,
            properties=HubspotContactProperties(
                hash_id=record.hash_id,
                firstname=record.first_name,
                dob=str(record.dob) if record.dob else None,
                state=record.state_region,
                city=record.city,
                district=record.district,
                indigitall_push_token=record.indigitall_push_token,
                profile_type=record.profile_type,
                account_level=record.account_level,
                registered_at=str(int(record.registered_at.timestamp() * 1000)) if record.registered_at else None,
                disbursement=record.disbursement,
                credit_payment=record.credit_payment,
                without_compartamos_cash_out=record.without_compartamos_cash_out,
                without_compartamos_cash_in=record.without_compartamos_cash_in,
                last_top_up_date=str(record.last_top_up_date) if record.last_top_up_date else None,
                top_up_operator=record.top_up_operator,
                last_qr_date=str(record.last_qr_date) if record.last_qr_date else None,
                last_p2p_date=str(record.last_p2p_date) if record.last_p2p_date else None,
                last_interop_date=str(record.last_interop_date) if record.last_interop_date else None,
                last_service_date=str(record.last_service_date) if record.last_service_date else None,
                service_name=record.service_name,
                number_of_transactions=record.number_of_transactions,
                transaction_usability=record.transaction_usability,
                balance=record.balance,
                accepted_promotions=record.accepted_promotions,
                accepted_legal_terms=record.accepted_legal_terms,
                accepted_terms_and_conditions=record.accepted_terms_and_conditions,
                last_login_date=str(record.last_login_date) if record.last_login_date else None,
                user_level=record.user_level,
                accumulated_points=record.accumulated_points,
            ),
        )
