"""Tests never start the background jobs (research downloads two years of candles; the
forward log downloads every coin) and never see a real Telegram token."""

import os

os.environ["GREENMTM_RESEARCH"] = "0"
os.environ["GREENMTM_FORWARD"] = "0"
os.environ["GREENMTM_OPTIMIZE"] = "0"
os.environ.pop("GREENMTM_TELEGRAM_TOKEN", None)
os.environ.pop("GREENMTM_TELEGRAM_CHAT", None)
