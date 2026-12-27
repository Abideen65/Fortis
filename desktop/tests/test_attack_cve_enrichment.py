"""Enrichment test — ATT&CK sub-technique + known-CVE corpus."""
import json
import os

from core import frameworks


def test_new_frameworks_registered():
    assert "MITRE_ATTACK_TECHNIQUES" in frameworks._FILES
    assert "CVE_KNOWN" in frameworks._FILES
    assert "MITRE_ATTACK_TECHNIQUES" in frameworks.FRAMEWORK_NAMES
    assert "CVE_KNOWN" in frameworks.FRAMEWORK_NAMES


def test_attack_subtechniques_file():
    path = os.path.join(frameworks._DIR, "mitre_attack_techniques.json")
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    ids = {e["id"] for e in data}
    assert len(data) >= 30
    for required in ("T1059.001", "T1558.003", "T1566.001", "T1078.004", "T1041"):
        assert required in ids
    for entry in data:
        assert set(entry) >= {"id", "title", "text", "version", "source_url"}


def test_cve_known_file():
    path = os.path.join(frameworks._DIR, "cve_known.json")
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    ids = {e["id"] for e in data}
    assert len(data) >= 10
    for cve in ("CVE-2021-44228", "CVE-2023-34362", "CVE-2017-0144"):
        assert cve in ids
    for entry in data:
        assert set(entry) >= {"id", "title", "text", "version", "source_url"}


def test_seed_all_frameworks_reads_new_files(monkeypatch):
    seen = {}

    def fake_seed(framework, entries):
        seen[framework] = len(entries)

    monkeypatch.setattr(frameworks, "seed_framework_chunks", fake_seed)
    frameworks.seed_all_frameworks()
    assert seen.get("MITRE_ATTACK_TECHNIQUES", 0) >= 30
    assert seen.get("CVE_KNOWN", 0) >= 10