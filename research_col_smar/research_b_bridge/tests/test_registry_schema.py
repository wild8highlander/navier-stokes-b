"""Every protocol validates; every gate passes or its failure is filed."""
import bb_registry


def test_all_studies_present():
    st = bb_registry.state()
    assert st["n_studies"] == 18
    assert all(s["exists"] for s in st["studies"])


def test_no_schema_issues():
    st = bb_registry.state()
    assert not st["issues"], st["issues"][:5]


def test_every_study_passes_or_is_filed():
    st = bb_registry.state()
    assert st["n_studies_pass"] + st["n_filed"] == st["n_studies"]


def test_every_gate_passes_or_is_filed():
    st = bb_registry.state()
    failed = sum(1 for s in st["studies"] if not s.get("all_pass")
                 for g in s["gates"] if not g["pass"])
    assert st["n_gates_pass"] + failed == st["n_gates"]


def test_filed_have_findings():
    st = bb_registry.state()
    for s in st["studies"]:
        if not s.get("all_pass"):
            assert s.get("protocol", {}).get("filed_finding"), s["no"]
