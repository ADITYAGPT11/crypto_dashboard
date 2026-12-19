import { NavLink } from "react-router-dom";
import RealTimeClock from "../../common-components/RealTimeClock";
import { useConnectionSummary } from "../../custom-hooks/useConnectionSummary";
import styles from "./TopNav.module.scss";

const LINKS = [
  { to: "/", label: "Dashboard", end: true },
  { to: "/chart", label: "Chart", end: false },
  { to: "/orderflow", label: "Order Flow", end: false },
  { to: "/optimize", label: "Optimizer", end: false },
  { to: "/lab", label: "Strategy Lab", end: false },
];

const TopNav: React.FC = () => {
  const states = Object.values(useConnectionSummary());
  const live = states.filter((s) => s === "live").length;
  return (
    <header className={styles.top}>
      <div className={styles.left}>
        <NavLink to="/" className={styles.brand}>
          <b>
            <span className={styles.lead}>Green</span>MTM
          </b>
        </NavLink>
        <nav className={styles.nav} aria-label="Main">
          {LINKS.map((l) => (
            <NavLink
              key={l.to}
              to={l.to}
              end={l.end}
              className={({ isActive }) => (isActive ? styles.active : undefined)}
            >
              {l.label}
            </NavLink>
          ))}
        </nav>
      </div>
      <div className={styles.right}>
        {states.length > 0 && (
          <span className={live > 0 ? styles.ok : styles.warn}>
            <i aria-hidden="true" />
            {live > 0 ? `Live · ${live} exchange${live === 1 ? "" : "s"}` : "Connecting…"}
          </span>
        )}
        <span className={styles.rule}>Human executes · no auto-trading</span>
        <span className={styles.clock}>
          <RealTimeClock />
        </span>
      </div>
    </header>
  );
};

export default TopNav;
