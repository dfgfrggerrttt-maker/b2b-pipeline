"""Compliance service"""

from sqlalchemy.orm import Session
from typing import Optional, Dict, Any
from datetime import datetime, timezone

from app.models.suppression import SuppressionEntry
from app.models.consent import ConsentRecord
from app.core.exceptions import NotFoundException, BadRequestException
from app.core.logging import get_logger

logger = get_logger(__name__)


class ComplianceService:
    def __init__(self, db: Session):
        self.db = db
    
    def check_compliance(
        self, contact_value: str, channel: str, company_id: Optional[int] = None
    ) -> Dict[str, Any]:
        result = {"is_allowed": True, "reasons": [], "suppression_entry": None, "consent_record": None}
        
        suppression = self._check_suppression(contact_value, channel)
        if suppression:
            result["is_allowed"] = False
            result["reasons"].append(f"Contact is suppressed: {suppression.reason}")
            result["suppression_entry"] = {"id": suppression.id, "reason": suppression.reason, "is_permanent": suppression.is_permanent}
            return result
        
        if company_id:
            consent = self._check_consent(company_id, contact_value, channel)
            if consent:
                result["consent_record"] = {
                    "id": consent.id, "consent_type": consent.consent_type,
                    "consent_date": consent.consent_date.isoformat(), "is_valid": consent.is_valid()
                }
                if not consent.is_valid():
                    result["is_allowed"] = False
                    result["reasons"].append("Consent has been withdrawn")
        
        return result
    
    def _check_suppression(self, contact_value: str, channel: str) -> Optional[SuppressionEntry]:
        entries = self.db.query(SuppressionEntry).filter(
            SuppressionEntry.contact_value == contact_value,
            (SuppressionEntry.channel == channel) | (SuppressionEntry.channel == "all")
        ).all()
        for entry in entries:
            if entry.is_active():
                return entry
        return None
    
    def _check_consent(self, company_id: int, contact_value: str, channel: str) -> Optional[ConsentRecord]:
        return self.db.query(ConsentRecord).filter(
            ConsentRecord.company_id == company_id,
            ConsentRecord.contact_value == contact_value,
            ConsentRecord.channel == channel
        ).order_by(ConsentRecord.consent_date.desc()).first()
    
    def add_to_suppression(
        self, contact_value: str, contact_type: str, channel: str, reason: str,
        details: Optional[str] = None, company_id: Optional[int] = None,
        lead_id: Optional[int] = None, added_by_id: Optional[int] = None,
        is_permanent: bool = True, expires_at: Optional[Any] = None
    ) -> SuppressionEntry:
        entry = SuppressionEntry(
            contact_value=contact_value, contact_type=contact_type,
            channel=channel, reason=reason, details=details,
            company_id=company_id, lead_id=lead_id, added_by_id=added_by_id,
            is_permanent=is_permanent, expires_at=expires_at
        )
        self.db.add(entry)
        self.db.commit()
        self.db.refresh(entry)
        return entry
    
    def remove_from_suppression(self, entry_id: int) -> bool:
        entry = self.db.query(SuppressionEntry).filter(SuppressionEntry.id == entry_id).first()
        if not entry:
            return False
        self.db.delete(entry)
        self.db.commit()
        return True
    
    def record_consent(
        self, company_id: int, contact_value: str, contact_type: str,
        channel: str, consent_type: str, consent_date: Any,
        legal_basis_description: Optional[str] = None,
        evidence_url: Optional[str] = None, evidence_notes: Optional[str] = None
    ) -> ConsentRecord:
        consent = ConsentRecord(
            company_id=company_id, contact_value=contact_value,
            contact_type=contact_type, channel=channel,
            consent_type=consent_type, consent_given=True,
            consent_date=consent_date,
            legal_basis_description=legal_basis_description,
            evidence_url=evidence_url, evidence_notes=evidence_notes
        )
        self.db.add(consent)
        self.db.commit()
        self.db.refresh(consent)
        return consent
    
    def withdraw_consent(self, consent_id: int, reason: Optional[str] = None) -> bool:
        consent = self.db.query(ConsentRecord).filter(ConsentRecord.id == consent_id).first()
        if not consent:
            return False
        consent.withdrawn = True
        consent.withdrawn_at = datetime.now(timezone.utc)
        consent.withdrawal_reason = reason
        self.db.commit()
        return True
