"""Bybit and Coinbase book sync against messages captured from the live feeds (2026-11-30)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from greenmtm.depth.books import (
    BybitBookMsg,
    BybitBookSync,
    CoinbaseBookMsg,
    CoinbaseBookSync,
    parse_bybit_book,
    parse_coinbase_book,
)

BOOKS: dict[str, list[Any]] = json.loads(
    (Path(__file__).parent / "fixtures" / "feeds" / "books.json").read_text()
)


def test_bybit_snapshot_then_consecutive_deltas() -> None:
    sync = BybitBookSync()
    msgs = [parse_bybit_book(m) for m in BOOKS["bybit"]]
    assert all(msgs)
    assert [sync.handle(m) for m in msgs if m] == ["applied", "applied", "applied"]
    snap = BOOKS["bybit"][0]["data"]
    best = max(float(p) for p, _ in snap["b"])
    bid = sync.book.best_bid()
    assert bid is not None and bid <= best + 1e-9
    assert not sync.book.crossed()


def test_bybit_gap_means_resync_and_deltas_wait_for_a_snapshot() -> None:
    sync = BybitBookSync()
    d = BybitBookMsg("delta", 5, [(99.0, 1.0)], [])
    assert sync.handle(d) == "skipped"
    assert sync.handle(BybitBookMsg("snapshot", 10, [(99.0, 1.0)], [(101.0, 1.0)])) == "applied"
    assert sync.handle(BybitBookMsg("delta", 12, [], [])) == "resync"
    assert sync.handle(BybitBookMsg("delta", 11, [(99.0, 0.0)], [])) == "applied"
    assert 99.0 not in sync.book.bids
    # A service restart sends a new snapshot (u = 1): it replaces the book.
    assert sync.handle(BybitBookMsg("snapshot", 1, [(98.0, 2.0)], [(102.0, 2.0)])) == "applied"
    assert sync.book.bids == {98.0: 2.0}


def test_coinbase_snapshot_then_changes() -> None:
    sync = CoinbaseBookSync()
    msgs = [parse_coinbase_book(m) for m in BOOKS["coinbase"]]
    assert all(msgs) and msgs[0] and msgs[0].action == "snapshot"
    for m in msgs:
        assert m and sync.handle(m) == "applied"
    assert sync.book.bids and sync.book.asks and not sync.book.crossed()


def test_coinbase_changes_set_and_remove_levels() -> None:
    sync = CoinbaseBookSync()
    assert sync.handle(CoinbaseBookMsg("update", [(1.0, 1.0)], [])) == "skipped"
    assert not sync.book.bids
    snap = parse_coinbase_book({"type": "snapshot", "bids": [["99", "1"]], "asks": [["101", "2"]]})
    upd = parse_coinbase_book(
        {
            "type": "l2update",
            "changes": [["buy", "99", "0"], ["buy", "98", "3"], ["sell", "102", "1"]],
        }
    )
    assert snap and upd
    sync.handle(snap)
    sync.handle(upd)
    assert sync.book.bids == {98.0: 3.0}
    assert sync.book.asks == {101.0: 2.0, 102.0: 1.0}


def test_junk_is_ignored() -> None:
    for junk in [None, {}, {"type": "heartbeat"}, {"topic": "orderbook.1"}, "pong", 3]:
        assert parse_coinbase_book(junk) is None
        assert parse_bybit_book(junk) is None
