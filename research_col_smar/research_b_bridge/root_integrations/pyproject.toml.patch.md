# Root pyproject.toml — drop the research_col_smar ruff exclusion

The review's point 8: `research_col_smar` is excluded from ruff in the
root pyproject, so the module is never linted and its checks run only
manually. The fix is one deleted line:

```diff
 extend-exclude = [
     # ... the existing entries ...
-    "research_col_smar",
 ]
```

Keep the other exclusions. After the change:

    ruff check research_col_smar/research_b_bridge

is enforced by the CI workflow in this folder (non-blocking until you
clean the findings or add a per-module ruff config).
