"""The feature registry and the per-market feature cache.

Each feature type is a pure function of a candle series (and of other features it names), so the
cache key is the type, every argument and the timeframe it runs on, never the feature's name in a
spec: two specs (or two configurations) asking for EMA 21 share one array. Freqtrade's documented
failure, a parameter used in a precomputed indicator silently stuck at its first value, cannot
happen here because every argument is in the key.

Features are computed on the market as it is for the long side and on the mirrored market for
the short side (``common.series.mirror``); a higher-timeframe feature (``on``) is computed on
whole higher candles and each base candle sees the last one that had *closed* by its own close.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

from greenmtm.analysis import ema_cross
from greenmtm.analysis import indicators as ind
from greenmtm.common.series import FloatArray, Series, mirror
from greenmtm.optimize.data import OPT_TF_MS, resample
from greenmtm.strategy.spec import PRICES, FeatureSpec, SpecError, canonical

MAX_LENGTH = 1000
SOURCES = ("close", "open", "high", "low", "hl2", "hlc3", "volume")

Dep = Callable[[str], FloatArray]
Compute = Callable[[Series, dict[str, Any], Dep], dict[str, FloatArray]]


@dataclass(frozen=True, slots=True)
class Arg:
    kind: str  # "int" | "float" | "source" | "feature"
    default: float | str | None = None
    lo: float = 1
    hi: float = MAX_LENGTH


@dataclass(frozen=True, slots=True)
class FeatureType:
    name: str
    label: str
    args: dict[str, Arg]
    outputs: tuple[str, ...]
    compute: Compute
    #: Price-like (moves with price: EMA, bands); else an oscillator or a magnitude.
    price: bool = False


def source(s: Series, name: str) -> FloatArray:
    if name == "hl2":
        return (s.high + s.low) / 2
    if name == "hlc3":
        return (s.high + s.low + s.close) / 3
    return {"close": s.close, "open": s.open, "high": s.high, "low": s.low, "volume": s.volume}[
        name
    ]


def _nan(n: int) -> FloatArray:
    return np.full(n, np.nan)


def _window(x: FloatArray, length: int) -> FloatArray | None:
    return sliding_window_view(x, length) if x.shape[0] >= length else None


def rolling_std(x: FloatArray, length: int) -> FloatArray:
    out = _nan(x.shape[0])
    w = _window(x, length)
    if w is not None:
        out[length - 1 :] = w.std(axis=1)
    return out


def _ema(s: Series, a: dict[str, Any], _: Dep) -> dict[str, FloatArray]:
    return {"value": ind.ema(source(s, a["source"]), int(a["length"]))}


def _sma(s: Series, a: dict[str, Any], _: Dep) -> dict[str, FloatArray]:
    return {"value": ind.sma(source(s, a["source"]), int(a["length"]))}


def _atr(s: Series, a: dict[str, Any], _: Dep) -> dict[str, FloatArray]:
    return {"value": ind.atr(s, int(a["length"]))}


def _rsi(s: Series, a: dict[str, Any], _: Dep) -> dict[str, FloatArray]:
    return {"value": ind.rsi(source(s, a["source"]), int(a["length"]))}


def _bbands(s: Series, a: dict[str, Any], _: Dep) -> dict[str, FloatArray]:
    x = source(s, a["source"])
    n = int(a["length"])
    mid = ind.sma(x, n)
    sd = rolling_std(x, n)
    k = float(a["mult"])
    return {"mid": mid, "upper": mid + k * sd, "lower": mid - k * sd}


def _donchian(s: Series, a: dict[str, Any], _: Dep) -> dict[str, FloatArray]:
    """Highest high / lowest low of the ``length`` candles ending ``offset`` candles ago (offset 1:
    the channel before this candle, so a close can break out of it)."""
    n, off = int(a["length"]), int(a["offset"])
    up, lo = _nan(len(s)), _nan(len(s))
    wh, wl = _window(s.high, n), _window(s.low, n)
    if wh is not None and wl is not None:
        up[n - 1 :] = wh.max(axis=1)
        lo[n - 1 :] = wl.min(axis=1)
    if off:
        up = np.concatenate([_nan(off), up[:-off]])[: len(s)]
        lo = np.concatenate([_nan(off), lo[:-off]])[: len(s)]
    return {"upper": up, "lower": lo, "mid": (up + lo) / 2}


def _zscore(s: Series, a: dict[str, Any], _: Dep) -> dict[str, FloatArray]:
    x = source(s, a["source"])
    n = int(a["length"])
    sd = rolling_std(x, n)
    with np.errstate(invalid="ignore", divide="ignore"):
        z = (x - ind.sma(x, n)) / sd
    return {"value": np.where(np.isfinite(z), z, np.nan)}


def _angle(_s: Series, a: dict[str, Any], dep: Dep) -> dict[str, FloatArray]:
    """Slope of another feature in degrees, ATR-normalised (one ATR per candle = 45 degrees)."""
    return {"value": ema_cross.angle(dep(a["of"]), dep(a["atr"]), int(a["lookback"]))}


def _roc(s: Series, a: dict[str, Any], _: Dep) -> dict[str, FloatArray]:
    x = source(s, a["source"])
    n = int(a["length"])
    out = _nan(x.shape[0])
    if x.shape[0] > n:
        with np.errstate(invalid="ignore", divide="ignore"):
            out[n:] = (x[n:] / x[:-n] - 1) * 100
    return {"value": out}


def _rvol(s: Series, a: dict[str, Any], _: Dep) -> dict[str, FloatArray]:
    """Standard deviation of log returns over ``length`` candles, in % (sign-free)."""
    c = np.abs(s.close)
    with np.errstate(invalid="ignore", divide="ignore"):
        r = np.concatenate([[np.nan], np.diff(np.log(c))])
    return {"value": rolling_std(r, int(a["length"])) * 100}


def _rank(_s: Series, a: dict[str, Any], dep: Dep) -> dict[str, FloatArray]:
    """Percentile (0-100) of a feature's current value among its last ``length`` values."""
    x = dep(a["of"])
    n = int(a["length"])
    out = _nan(x.shape[0])
    w = _window(x, n)
    if w is not None:
        last = w[:, -1:]
        with np.errstate(invalid="ignore"):
            below = (w < last).sum(axis=1)
            ok = np.isfinite(w).all(axis=1)
        out[n - 1 :] = np.where(ok, below / max(n - 1, 1) * 100, np.nan)
    return {"value": out}


def _vwap(s: Series, a: dict[str, Any], _: Dep) -> dict[str, FloatArray]:
    return {"value": ind.rolling_vwap(s, int(a["length"]))}


_LEN = Arg("int", 20, 1, MAX_LENGTH)
_SRC = Arg("source", "close")

REGISTRY: dict[str, FeatureType] = {
    f.name: f
    for f in (
        FeatureType("ema", "EMA", {"length": _LEN, "source": _SRC}, ("value",), _ema, True),
        FeatureType("sma", "SMA", {"length": _LEN, "source": _SRC}, ("value",), _sma, True),
        FeatureType("atr", "ATR", {"length": Arg("int", 14, 2, 500)}, ("value",), _atr),
        FeatureType(
            "rsi", "RSI", {"length": Arg("int", 14, 2, 500), "source": _SRC}, ("value",), _rsi
        ),
        FeatureType(
            "bbands",
            "Bollinger bands",
            {"length": _LEN, "mult": Arg("float", 2.0, 0.1, 10), "source": _SRC},
            ("mid", "upper", "lower"),
            _bbands,
            True,
        ),
        FeatureType(
            "donchian",
            "Donchian channel",
            {"length": _LEN, "offset": Arg("int", 1, 0, 50)},
            ("upper", "lower", "mid"),
            _donchian,
            True,
        ),
        FeatureType("zscore", "Z-score", {"length": _LEN, "source": _SRC}, ("value",), _zscore),
        FeatureType(
            "angle",
            "Slope angle (ATR-normalised)",
            {"of": Arg("feature"), "lookback": Arg("int", 3, 1, 50), "atr": Arg("feature", "atr")},
            ("value",),
            _angle,
        ),
        FeatureType("roc", "Rate of change %", {"length": _LEN, "source": _SRC}, ("value",), _roc),
        FeatureType("rvol", "Realised volatility %", {"length": _LEN}, ("value",), _rvol),
        FeatureType(
            "rank",
            "Percentile rank",
            {"of": Arg("feature"), "length": Arg("int", 100, 2, 500)},
            ("value",),
            _rank,
        ),
        FeatureType("vwap", "Rolling VWAP", {"length": _LEN}, ("value",), _vwap, True),
    )
}


def args_of(f: FeatureSpec) -> dict[str, Any]:
    """The feature's arguments with defaults filled in and checked (resolved specs only)."""
    t = REGISTRY.get(f.type)
    if t is None:
        raise SpecError(f"unknown feature type {f.type!r} (known: {', '.join(REGISTRY)})")
    extra = set(f.args) - set(t.args)
    if extra:
        raise SpecError(f"{f.type}: unknown argument {sorted(extra)[0]!r}")
    out: dict[str, Any] = {}
    for name, arg in t.args.items():
        v = f.args.get(name, arg.default)
        if v is None:
            raise SpecError(f"{f.type}: argument {name!r} is required")
        if isinstance(v, str) and v.startswith("$"):
            out[name] = v  # unresolved (static check)
            continue
        if arg.kind in ("int", "float"):
            if not isinstance(v, (int, float)):
                raise SpecError(f"{f.type}.{name}: a number")
            if not arg.lo <= float(v) <= arg.hi:
                raise SpecError(f"{f.type}.{name}: {arg.lo:g} to {arg.hi:g}")
            if arg.kind == "int" and float(v) != int(v):
                raise SpecError(f"{f.type}.{name}: a whole number")
            out[name] = int(v) if arg.kind == "int" else float(v)
        elif arg.kind == "source":
            if v not in SOURCES:
                raise SpecError(f"{f.type}.{name}: one of {', '.join(SOURCES)}")
            out[name] = v
        else:
            if not isinstance(v, str):
                raise SpecError(f"{f.type}.{name}: the name of another feature")
            out[name] = v
    return out


def operand_ok(name: str, features: dict[str, FeatureSpec]) -> bool:
    if name in PRICES:
        return True
    base, _, out = name.partition(".")
    f = features.get(base)
    if f is None or f.type not in REGISTRY:
        return False
    return not out or out in REGISTRY[f.type].outputs


def tf_ms(tf: str) -> int:
    ms = OPT_TF_MS.get(tf)  # type: ignore[call-overload]
    if ms is None:
        raise SpecError(f"timeframe {tf}: use one of {', '.join(OPT_TF_MS)}")
    return int(ms)


class FeatureBook:
    """One market's features, for one side (the mirrored market for shorts), cached by key."""

    def __init__(self, s: Series, base_tf: str, side: int) -> None:
        self.s = s if side > 0 else mirror(s)
        self.base_ms = tf_ms(base_tf)
        self.side = side
        self.n = len(s)
        self._cache: dict[str, dict[str, FloatArray]] = {}
        self._frames: dict[int, Series] = {}

    def price(self, name: str) -> FloatArray:
        return source(self.s, name)

    def operand(self, name: str, features: dict[str, FeatureSpec]) -> FloatArray:
        """A price field or ``feature[.output]`` on the base timeframe."""
        if name in PRICES:
            return self.price(name)
        base, _, out = name.partition(".")
        f = features.get(base)
        if f is None:
            raise SpecError(f"{name!r} is neither a price field nor a feature")
        return self.feature(base, features)[out or REGISTRY[f.type].outputs[0]]

    def feature(self, name: str, features: dict[str, FeatureSpec]) -> dict[str, FloatArray]:
        """``name`` on its own timeframe (``on``), mapped to the base candles."""
        on = features[name].on
        key = "base|" + self.key(name, features, on)
        got = self._cache.get(key)
        if got is None:
            got = {k: self._to_base(v, on) for k, v in self._raw(name, features, on).items()}
            self._put(key, got)
        return got

    def _raw(
        self, name: str, features: dict[str, FeatureSpec], on: str | None
    ) -> dict[str, FloatArray]:
        """``name`` on the candles of ``on`` (its dependencies on the same candles)."""
        key = self.key(name, features, on)
        got = self._cache.get(key)
        if got is not None:
            return got
        f = features[name]
        t = REGISTRY[f.type]

        def dep(other: str) -> FloatArray:
            if other not in features:
                raise SpecError(f"{f.type}: no feature named {other!r}")
            d = features[other]
            return self._raw(other, features, on)[REGISTRY[d.type].outputs[0]]

        got = t.compute(self._frame(on), args_of(f), dep)
        self._put(key, got)
        return got

    def _put(self, key: str, v: dict[str, FloatArray]) -> None:
        if len(self._cache) > 512:
            self._cache.clear()
        self._cache[key] = v

    def key(self, name: str, features: dict[str, FeatureSpec], on: str | None) -> str:
        f = features[name]
        a = args_of(f)
        t = REGISTRY[f.type]
        deps = {
            k: self.key(str(a[k]), features, on)
            for k, arg in t.args.items()
            if arg.kind == "feature"
        }
        return canonical([f.type, {k: v for k, v in a.items() if k not in deps}, deps, on])

    def _frame(self, on: str | None) -> Series:
        if on is None:
            return self.s
        ms = tf_ms(on)
        got = self._frames.get(ms)
        if got is None:
            if ms <= self.base_ms or ms % self.base_ms:
                raise SpecError(f"'on: {on}' must be a whole multiple of the strategy's timeframe")
            got = resample(self.s, ms, ms // self.base_ms)
            self._frames[ms] = got
        return got

    def _to_base(self, v: FloatArray, on: str | None) -> FloatArray:
        if on is None:
            return v
        hs = self._frame(on)
        ms = tf_ms(on)
        if len(hs) == 0:
            return _nan(self.n)
        # A higher candle is known once it closed: open + ms <= this candle's close.
        done = np.searchsorted(hs.open_time + ms, self.s.open_time + self.base_ms, side="right") - 1
        return np.where(done >= 0, v[np.clip(done, 0, None)], np.nan)


def feature_lengths(f: FeatureSpec) -> list[float]:
    """Numbers among a feature's arguments (for the warm-up estimate)."""
    return [float(v) for v in f.args.values() if isinstance(v, (int, float))]
