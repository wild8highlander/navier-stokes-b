"""Two renders of the same protocol figure are byte-identical."""
def test_fig12_determinism(tmp_path, monkeypatch):
    import importlib.util, os
    HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    code = os.path.join(HERE, "code")
    spec = importlib.util.spec_from_file_location("mf", os.path.join(code, "make_figures.py"))
    mf = importlib.util.module_from_spec(spec)
    monkeypatch.setattr("sys.argv", ["make_figures.py"])
    spec.loader.exec_module(mf)
    import matplotlib
    matplotlib.use("Agg")
    monkeypatch.setattr(mf, "ASSETS", tmp_path)
    p10 = mf.jload("p10j_error_budget.json")
    mf.fig12(p10, mf.EN)
    out1 = (tmp_path / "fig12_error_budget.png").read_bytes()
    (tmp_path / "fig12_error_budget.png").unlink()
    mf.fig12(p10, mf.EN)
    out2 = (tmp_path / "fig12_error_budget.png").read_bytes()
    assert out1 == out2
