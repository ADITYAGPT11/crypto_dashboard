"""Research harness: studies re-run with one command (``greenmtm research``), results stored.

- ``stats.py``: exact one-sided binomial test, Benjamini-Hochberg FDR.
- ``pooled.py``: the verification of ``analysis/verify.py`` pooled over the research universe,
  split year 1 / year 2, tested against the after-cost break-even.
- ``store.py``: the latest result per timeframe (SQLite).
- ``job.py``: the background refresh inside the API process.
"""
