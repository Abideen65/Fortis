"""Report-schema fix — Finding.framework accepts the full 14-framework corpus and normalises model output."""
from core.reports.schema import Finding


def _f(**kw):
    return Finding(
        title="t",
        severity="High",
        description="d",
        evidence="e",
        remediation="r",
        **kw,
    )


def test_framework_accepts_full_corpus():
    corpus = (
        "NIST_CSF", "OWASP_TOP10", "CIS_CONTROLS", "MITRE_ATTACK",
        "MITRE_ATTACK_TECHNIQUES", "CVE_KNOWN", "CIS_BENCHMARKS",
        "ISO_27001", "PCI_DSS", "SOC_2", "GDPR", "HIPAA",
        "NIST_800-53", "CWE_TOP25",
    )
    for fw in corpus:
        f = _f(framework=fw)
        assert f.framework == fw, (fw, f.framework)


def test_framework_normalises_model_output():
    cases = (
        ("PCI-DSS", "PCI_DSS"),
        ("pci_dss", "PCI_DSS"),
        ("iso 27001", "ISO_27001"),
        ("nist-800-53", "NIST_800-53"),
        ("MITRE ATT&CK", "MITRE_ATTACK"),
        ("CIS Controls", "CIS_CONTROLS"),
    )
    for raw, expected in cases:
        f = _f(framework=raw)
        assert f.framework == expected, (raw, f.framework)


def test_framework_unknown_does_not_fail():
    f = _f(framework="SOME_RANDOM_FRAMEWORK")
    assert f.framework is None
    f2 = _f(framework=None)
    assert f2.framework is None


def test_framework_omitted_is_none():
    f = _f()
    assert f.framework is None