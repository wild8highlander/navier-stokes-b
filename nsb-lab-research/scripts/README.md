Monograph generator (review item 13): rebuilds the RU/EN monograph
bodies from the JSON protocols — summary.json, summary_extension.json,
summary_predictions.json, summary_dns.json, lean_census.json — with the
three epistemic levels (PROVED / NUMERICALLY CONFIRMED / WATER HYPOTHESIS)
separated explicitly. No hand-typed numbers.

    python3 scripts/generate_monograph.py --lang both --format md
