import React, { useMemo } from "react";
import { LineChart, Line, YAxis, ResponsiveContainer } from "recharts";

// Generate deterministic 24h price data based on article id + sentiment
function generatePriceData(seed, sentiment, count = 24) {
  let hash = 0;
  for (let i = 0; i < seed.length; i++) {
    hash = (hash << 5) - hash + seed.charCodeAt(i);
    hash |= 0;
  }
  const trendBias = sentiment === "bullish" ? 0.4 : sentiment === "bearish" ? -0.4 : 0;
  let base = 100;
  const points = [];
  for (let i = 0; i < count; i++) {
    hash = (hash * 1103515245 + 12345) & 0x7fffffff;
    const noise = ((hash % 1000) / 1000 - 0.5) * 3;
    base += noise + trendBias;
    points.push({ i, v: base });
  }
  return points;
}

export default function PriceSparkline({ article }) {
  const data = useMemo(
    () => generatePriceData(article.id, article.sentiment),
    [article.id, article.sentiment]
  );

  const first = data[0].v;
  const last = data[data.length - 1].v;
  const changePct = ((last - first) / first) * 100;
  const isUp = changePct >= 0;
  const lineColor = isUp ? "#16a34a" : "#dc2626";

  return (
    <div className="flex-shrink-0 w-[84px] flex flex-col items-end gap-0.5">
      <div className="w-[84px] h-[30px]">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data} margin={{ top: 2, right: 0, bottom: 2, left: 0 }}>
            <YAxis domain={["dataMin", "dataMax"]} hide />
            <Line
              type="monotone"
              dataKey="v"
              stroke={lineColor}
              strokeWidth={1.8}
              dot={false}
              isAnimationActive={false}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
      <span className="text-[9px] text-muted-foreground font-semibold uppercase tracking-wider">24h</span>
    </div>
  );
}