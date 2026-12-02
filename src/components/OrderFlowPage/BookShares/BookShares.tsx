import { VENUE_NAME } from "../../../utils/flowFeed";
import { compact } from "../../../utils/orderflowView";
import styles from "./BookShares.module.scss";

/** Where the resting liquidity near price sits: each exchange's bids and asks within ±1% of
 * the mid (USD), as a share bar. Visible orders can be pulled or spoofed. */
const BookShares: React.FC<{ near: Record<string, [number, number]> }> = ({ near }) => {
  const rows = Object.entries(near).sort((a, b) => b[1][0] + b[1][1] - (a[1][0] + a[1][1]));
  const max = Math.max(1e-9, ...rows.map(([, [b, a]]) => Math.max(b, a)));
  if (!rows.length) return null;
  return (
    <table className={styles.shares} aria-label="Resting liquidity within 1% by exchange">
      <caption>Resting within ±1% of price, by exchange</caption>
      <tbody>
        {rows.map(([ex, [bid, ask]]) => (
          <tr key={ex}>
            <td className={styles.num}>${compact(bid)}</td>
            <td className={styles.barL}>
              <i style={{ width: `${(bid / max) * 100}%` }} />
            </td>
            <th>{VENUE_NAME[ex] ?? ex}</th>
            <td className={styles.barR}>
              <i style={{ width: `${(ask / max) * 100}%` }} />
            </td>
            <td className={styles.num}>${compact(ask)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
};

export default BookShares;
