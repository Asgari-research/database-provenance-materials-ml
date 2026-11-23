"""Fast checks for the final local-only comparator policy."""
from pathlib import Path
import importlib.util
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("dbi", ROOT / "database_imprint_pipeline.py")
mod = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = mod
SPEC.loader.exec_module(mod)

cfg = mod.Config(data_root=ROOT, output_root=ROOT / "_smoke", save_mode="thorough", ram_mode="light", comprehensive_level="publication", n_jobs=1)
models = mod._v29_budget_models(cfg, 7)
local, tag = mod._final_target_only_model("extra_trees", models["extra_trees"], cfg, 7, 25, 192)
assert tag == "destination_only_extra_trees_v1"

rng = np.random.default_rng(4)
X = pd.DataFrame(rng.normal(size=(25, 192)), columns=[f"cfid_{i}" for i in range(192)])
y = pd.Series(rng.normal(size=25))
Xt = pd.DataFrame(rng.normal(loc=8.0, scale=5.0, size=(100, 192)), columns=X.columns)
local.fit(X, y)
pred = np.asarray(local.predict(Xt), float)
assert np.isfinite(pred).all()
assert pred.min() >= y.min() - 1e-10
assert pred.max() <= y.max() + 1e-10

try:
    mod._final_target_only_model("ridge", models["ridge"], cfg, 7, 25, 192)
except ValueError:
    pass
else:
    raise AssertionError("ridge must not be admitted as the publication target-only comparator")

print("PASS: destination-only ExtraTrees comparator is finite and bounded by destination training support")
