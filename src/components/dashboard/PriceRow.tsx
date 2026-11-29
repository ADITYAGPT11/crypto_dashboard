import React, { memo } from "react";
import { Link } from "react-router-dom";
import PriceCell from "./PriceCell";

interface Props {
  symbol: string;
  type: string;
  exchanges: string[];
  removeSymbol: (symbol: string) => void;
}

const PriceRow: React.FC<Props> = ({ symbol, type, exchanges, removeSymbol }) => {
  return (
    <tr>
      <td>
        <div className="symbol">
          <Link to={`/chart/${symbol}`}>
            {symbol} · {type === "FUT" ? "Perp" : "Spot"}
          </Link>
          <button className="remove-button" onClick={() => removeSymbol(symbol)}>
            ✕
          </button>
        </div>
      </td>

      {exchanges.map((exchange) => (
        <td key={exchange}>
          <PriceCell exchange={exchange} symbol={symbol} type={type} />
        </td>
      ))}
    </tr>
  );
};

export default memo(PriceRow);
