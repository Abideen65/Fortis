from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field, field_validator

SeverityLevel = Literal["Critical", "High", "Medium", "Low", "Informational"]
_ALLOWED_FRAMEWORKS = (
    "NIST_CSF", "OWASP_TOP10", "CIS_CONTROLS", "MITRE_ATTACK",
    "MITRE_ATTACK_TECHNIQUES", "CVE_KNOWN", "CIS_BENCHMARKS",
    "ISO_27001", "PCI_DSS", "SOC_2", "GDPR", "HIPAA",
    "NIST_800-53", "CWE_TOP25",
)


def _norm_framework(x: str) -> str:
    # MITRE's trademark spelling "ATT&CK" uses "&" for the "A" — normalise it so
    # "MITRE ATT&CK" maps to MITRE_ATTACK.
    return (x.strip().upper().replace("&", "A")
            .replace("-", "_").replace(" ", "_").replace("/", "_"))


_ALLOWED_NORM = {_norm_framework(a): a for a in _ALLOWED_FRAMEWORKS}

FrameworkName = Literal[
    "NIST_CSF", "OWASP_TOP10", "CIS_CONTROLS", "MITRE_ATTACK",
    "MITRE_ATTACK_TECHNIQUES", "CVE_KNOWN", "CIS_BENCHMARKS",
    "ISO_27001", "PCI_DSS", "SOC_2", "GDPR", "HIPAA",
    "NIST_800-53", "CWE_TOP25",
]


class Finding(BaseModel):
    title: str
    severity: SeverityLevel
    description: str
    evidence: str = Field(description="Quoted or paraphrased evidence from the source document")
    source_file: Optional[str] = None
    framework: Optional[FrameworkName] = None
    control_id: Optional[str] = None
    remediation: str

    @field_validator("framework", mode="before")
    @classmethod
    def _normalize_framework(cls, v):
        if v is None:
            return None
        s = _norm_framework(str(v))
        if s in _ALLOWED_NORM:
            return _ALLOWED_NORM[s]
        for norm, orig in _ALLOWED_NORM.items():
            if norm in s or s in norm:
                return orig
        return None


class SecurityReport(BaseModel):
    title: str
    client_context: str = Field(description="One-paragraph summary of what was reviewed")
    scope: str
    executive_summary: str
    findings: List[Finding]
    overall_risk_rating: SeverityLevel
    recommendations_summary: List[str]
    diagram: Optional[str] = Field(default=None, description="Optional mermaid flowchart source describing the client architecture or data flow")

SEVERITY_ORDER = ["Critical", "High", "Medium", "Low", "Informational"]


def severity_counts(report: SecurityReport) -> Dict[str, int]:
    counts = {sev: 0 for sev in SEVERITY_ORDER}
    for finding in report.findings:
        if finding.severity in counts:
            counts[finding.severity] += 1
    return counts


def framework_counts(report: SecurityReport) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for finding in report.findings:
        if finding.framework:
            counts[finding.framework] = counts.get(finding.framework, 0) + 1
    return counts
