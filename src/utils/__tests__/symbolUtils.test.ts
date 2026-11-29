/**
 * Unit tests for src/utils/symbolUtils.ts
 *
 * Covers parseOkxSymbol, formatCanonicalSymbol and the
 * documented edge cases: unknown quotes, malformed inputs, hyphenated symbols.
 */
import { describe, expect, it } from "vite-plus/test";
import { parseOkxSymbol, formatCanonicalSymbol } from "../symbolUtils";

describe("symbolUtils", () => {
  describe("parseOkxSymbol", () => {
    it("parses BTC-USDT → { base: 'BTC', quote: 'USDT' }", () => {
      expect(parseOkxSymbol("BTC-USDT")).to.deep.equal({
        base: "BTC",
        quote: "USDT",
      });
    });

    it("parses ETH-USDT", () => {
      expect(parseOkxSymbol("ETH-USDT")).to.deep.equal({
        base: "ETH",
        quote: "USDT",
      });
    });

    it("parses BTC-USD → { base: 'BTC', quote: 'USD' }", () => {
      expect(parseOkxSymbol("BTC-USD")).to.deep.equal({
        base: "BTC",
        quote: "USD",
      });
    });

    it("parses a symbol with a multi-char base", () => {
      expect(parseOkxSymbol("AAAv-USDT")).to.deep.equal({
        base: "AAAv",
        quote: "USDT",
      });
    });

    it("returns a two-element array even when the second part is empty", () => {
      // OKX format uses a single hyphen; "BTC-" is technically valid input to split.
      const result = parseOkxSymbol("BTC-");
      expect(result).to.deep.equal({ base: "BTC", quote: "" });
    });

    it("split(/-/) returns only first two parts: 'A-B-C' → { base: 'A', quote: 'B' }", () => {
      // String.split with destructuring [a, b] only captures the first two elements.
      const result = parseOkxSymbol("A-B-C");
      expect(result).to.deep.equal({ base: "A", quote: "B" });
    });
  });

  describe("formatCanonicalSymbol", () => {
    it("formats { base: 'BTC', quote: 'USDT' } → 'BTC-USDT'", () => {
      expect(formatCanonicalSymbol({ base: "BTC", quote: "USDT" })).to.equal("BTC-USDT");
    });

    it("formats { base: 'ETH', quote: 'USD' } → 'ETH-USD'", () => {
      expect(formatCanonicalSymbol({ base: "ETH", quote: "USD" })).to.equal("ETH-USD");
    });

    it("formats a multi-char base and quote", () => {
      expect(formatCanonicalSymbol({ base: "AAAv", quote: "USDT" })).to.equal("AAAv-USDT");
    });
  });

  describe("round-trip normalization", () => {
    it("OKX symbol BTC-USDT round-trips through parse + format", () => {
      const parsed = parseOkxSymbol("BTC-USDT");
      expect(formatCanonicalSymbol(parsed)).to.equal("BTC-USDT");
    });
  });
});
