"""Forward record (Phase 4): every double confirmation logged as it happens, never edited.

``store.py`` (append-only SQLite tables), ``watch.py`` (what is new, how it ended, how the
forward record compares with the pooled backtest), ``alerts.py`` (server-side Telegram) and
``job.py`` (the loop inside the API process).
"""
