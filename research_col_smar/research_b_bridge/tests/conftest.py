import importlib.util
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for sub in ("engine", "code"):
    sys.path.insert(0, os.path.join(ROOT, sub))

CODE = os.path.join(ROOT, "code")


def _load(name, filename):
    """The same loader the studies use, exposed for the tests."""
    spec = importlib.util.spec_from_file_location(name, os.path.join(CODE, filename))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


m10 = _load("m10", "10_error_budget.py")
m12 = _load("m12", "12_stream_extension.py")
