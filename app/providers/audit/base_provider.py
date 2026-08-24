"""Base audit provider interface"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class AuditFindingData:
    """Data class for audit finding"""
    category: str
    finding: str
    description: Optional[str] = None
    evidence: Optional[str] = None
    evidence_url: Optional[str] = None
    severity: str = "info"  # critical, major, minor, info
    confidence: str = "verified"  # verified, likely, unknown
    business_impact: Optional[str] = None
    estimated_impact_value: Optional[float] = None
    suggested_solution: Optional[str] = None
    recommended_service_code: Optional[str] = None
    implementation_complexity: Optional[str] = None
    estimated_implementation_days: Optional[int] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AuditResult:
    """Result from an audit provider"""
    success: bool
    provider_name: str
    findings: List[AuditFindingData] = field(default_factory=list)
    scores: Dict[str, int] = field(default_factory=dict)
    overall_score: int = 0
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()


class BaseAuditProvider(ABC):
    """Base class for all audit providers"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.name = self.__class__.__name__
    
    @abstractmethod
    def validate_config(self) -> bool:
        """Validate provider configuration"""
        pass
    
    @abstractmethod
    def audit(
        self,
        company_data: Dict[str, Any],
        intelligence_data: Optional[Dict[str, Any]] = None
    ) -> AuditResult:
        """
        Run audit on company
        
        Args:
            company_data: Company information
            intelligence_data: Optional pre-collected intelligence
        
        Returns:
            AuditResult with findings and scores
        """
        pass
    
    @abstractmethod
    def get_provider_info(self) -> Dict[str, Any]:
        """Get provider information"""
        pass
    
    def calculate_score(self, findings: List[AuditFindingData]) -> int:
        """Calculate score based on findings (0-100)"""
        if not findings:
            return 100
        score = 100
        for finding in findings:
            if finding.severity == "critical": score -= 20
            elif finding.severity == "major": score -= 10
            elif finding.severity == "minor": score -= 3
            elif finding.severity == "info": score -= 1
        return max(0, min(100, score))
