import { LINE_HELP, SIGNAL_HELP } from "../../utils/orderflowGuide";
import styles from "./Guide.module.scss";

export interface LegendShow {
  levels: boolean;
  extraLevels: boolean;
  signals: boolean;
  model: boolean;
  big: boolean;
  liqs: boolean;
  walls: boolean;
  candles: boolean;
}

/** Always-visible key for what the chart currently draws; hover any item. */
const ChartLegend: React.FC<{ show: LegendShow }> = ({ show }) => (
  <div className={styles.legendBar} aria-label="Chart legend">
    {show.levels && (
      <>
        <span title={LINE_HELP.pPOC}>
          <i className={styles.sw} style={{ borderColor: "#f0a35e" }} />
          pPOC
        </span>
        <span title={`${LINE_HELP.pVAH} ${LINE_HELP.pVAL}`}>
          <i className={styles.sw} style={{ borderColor: "#2962ff", borderTopStyle: "dashed" }} />
          pVAH / pVAL
        </span>
      </>
    )}
    {show.levels && show.extraLevels && (
      <>
        <span title={LINE_HELP.cPOC}>
          <i className={styles.sw} style={{ borderColor: "#a487f2" }} />
          cPOC
        </span>
        <span title={LINE_HELP.nPOC}>
          <i className={styles.sw} style={{ borderColor: "#f0a35e", borderTopStyle: "dashed" }} />
          nPOC
        </span>
        <span title={`${LINE_HELP.IBH} ${LINE_HELP.IBL}`}>
          <i className={styles.sw} style={{ borderColor: "#9598a1", borderTopStyle: "dotted" }} />
          IBH / IBL
        </span>
      </>
    )}
    {show.big && (
      <span title="Big trades: the largest market orders of the day (green = bought, red = sold), sized by quantity.">
        <i
          className={styles.swBox}
          style={{ background: "rgba(8,153,129,0.5)", borderRadius: 7 }}
        />
        Big trade
      </span>
    )}
    {show.liqs && (
      <span title="Liquidations: positions the exchange force-closed (red = longs sold, green = shorts bought), sized by USD. Binance, OKX and Bybit.">
        <i className={styles.swBox} style={{ background: "transparent", color: "#f23645" }}>
          ✕
        </i>
        Liquidation
      </span>
    )}
    {show.walls && (
      <>
        <span title={LINE_HELP.CALL}>
          <i className={styles.sw} style={{ borderColor: "#089981", borderTopStyle: "dashed" }} />
          Call wall
        </span>
        <span title={LINE_HELP.PUT}>
          <i className={styles.sw} style={{ borderColor: "#f23645", borderTopStyle: "dashed" }} />
          Put wall
        </span>
      </>
    )}
    {show.model && (
      <span title="4/4 setup: all four checks passed. White line = entry, dashed red = stop. Its record vs random touches is in the 4/4 tab.">
        <i className={styles.swBox} style={{ background: "#089981" }}>
          ▲
        </i>
        4/4 setup
      </span>
    )}
    {show.signals &&
      Object.entries(SIGNAL_HELP).map(([letter, help]) => (
        <span key={letter} title={help}>
          <i className={styles.swBox} style={{ background: "#4a4f5c" }}>
            {letter}
          </i>
          {help.split(":")[0]}
        </span>
      ))}
    {show.candles && (
      <span title="No tick data for these hours yet: exchange candles only, no footprint, never analysed.">
        <i className={styles.swHatch} />
        Candles only (no footprint)
      </span>
    )}
    <span className={styles.hint}>Hover anything on the chart for what it means.</span>
  </div>
);

export default ChartLegend;
