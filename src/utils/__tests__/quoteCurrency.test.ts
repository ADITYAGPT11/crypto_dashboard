import { describe, expect, it } from "vite-plus/test";
import { fundingUnitsVerified, quoteCurrency } from "../symbolUtils";

describe("quote currency", () => {
  it("knows Delta is USD-quoted and its funding units are unverified", () => {
    expect(quoteCurrency("DELTA")).toBe("USD");
    expect(quoteCurrency("BINANCE")).toBe("USDT");
    expect(fundingUnitsVerified("DELTA")).toBe(false);
    expect(fundingUnitsVerified("OKX")).toBe(true);
  });
});
