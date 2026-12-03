"""Tests never start the background research job (it downloads two years of candles)."""

import os

os.environ["GREENMTM_RESEARCH"] = "0"
