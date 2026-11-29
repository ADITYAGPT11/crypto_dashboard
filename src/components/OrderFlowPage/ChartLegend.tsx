import { LINE_HELP, SIGNAL_HELP } from "../../utils/orderflowGuide";
import styles from "./Guide.module.scss";

/** Always-visible key for what the chart draws in the current mode; hover any item. */
const ChartLegend: React.FC<{ pro: boolean; candles: boolean; signals: boolean }> = ({
  pro,
  candles,
  signals,
}) => (
  <div className={styles.legendBar} aria-label="Chart legend">
    <span title={LINE_HELP.pPOC}>
      <i className={styles.sw} style={{ borderColor: "#f0a35e" }} />
      {pro ? "pPOC" : "Yesterday's POC (busiest price)"}
    </span>
    <span title={`${LINE_HELP.pVAH} ${LINE_HELP.pVAL}`}>
      <i className={styles.sw} style={{ borderColor: "#2962ff", borderTopStyle: "dashed" }} />
      {pro ? "pVAH / pVAL" : "Yesterday's value high / low"}
    </span>
    {pro && (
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
    <span title="Confirmed setup: all four steps passed. White line = entry, dashed red = stop. An observation, not advice.">
      <i className={styles.swBox} style={{ background: "#089981" }}>
        ▲
      </i>
      4/4 setup
    </span>
    {pro &&
      signals &&
      Object.entries(SIGNAL_HELP).map(([letter, help]) => (
        <span key={letter} title={help}>
          <i className={styles.swBox} style={{ background: "#4a4f5c" }}>
            {letter}
          </i>
          {help.split(":")[0]}
        </span>
      ))}
    {candles && (
      <span title="No tick data for these hours yet: exchange candles only, no footprint, never analysed.">
        <i className={styles.swHatch} />
        Candles only (no footprint)
      </span>
    )}
    <span className={styles.hint}>Hover any line or letter on the chart for what it means.</span>
  </div>
);

export default ChartLegend;
