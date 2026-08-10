import React, { useEffect, useState } from "react";
import { useI18n } from "@/lib/i18n";
import { Link } from "react-router-dom";
import { TrendingUp, TrendingDown, Sparkles, LineChart, MessageCircle, Bookmark } from "lucide-react";
import AreaChart from "@/components/marketpulse/AreaChart";

function useCountUp(target, duration = 1000) {
  const [val, setVal] = useState(0);
  useEffect(() => {
    let raf;
    const start = performance.now();
    const tick = (now) => {
      const p = Math.min(1, (now - start) / duration);
      const eased = 1 - Math.pow(1 - p, 3);
      setVal(target * eased);
      if (p < 1) raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [target, duration]);
  return val;
}

export default function PulseIndex({ articles }) {
  const { t, lang } = useI18n();
  const bull = articles.filter((a) => a.sentiment === "bullish").length;
  const bear = articles.filter((a) => a.sentiment === "bearish").length;
  const total = articles.length || 1;
  const score = Math.round(50 + ((bull - bear) / total) * 50);
  const change = ((bull - bear) / total) * 100;
  const up = change >= 0;
  const display = useCountUp(score);

  const trend = Array.from({ length: 14 }, (_, i) => {
    const v = 50 + Math.sin(i / 2.2) * 12 + (i / 14) * (score - 50);
    return { i, v };
  });

  const quick = [
    { to: "/", icon: Sparkles, label: t("quick.discover") },
    { to: "/market", icon: LineChart, label: t("quick.market") },
    { to: "/chat", icon: MessageCircle, label: t("quick.chat") },
    { to: "/bookmarks", icon: Bookmark, label: t("quick.bookmarks") },
  ];

  const moodLabel = up ? t("pulse.bullish") : t("pulse.bearish");
  const lineColor = up ? "#16a34a" : "#dc2626";

  return (
    <section>
      <div className="px-1 mb-2 flex items-center justify-between">
        <span className="text-[11px] font-bold text-foreground/70 uppercase tracking-[0.18em]">
          {t("pulse.title")}
        </span>
        <span className="text-[10px] text-muted-foreground">
          {new Date().toLocaleDateString(lang === "vi" ? "vi-VN" : "en-US", { day: "2-digit", month: "short" })}
        </span>
      </div>

      <div className="rounded-[28px] bg-card border border-border p-5 shadow-sm">
        <div className="flex items-start justify-between">
          <div>
            <div className="text-[11px] text-muted-foreground mb-1.5 font-medium">{t("pulse.score")}</div>
            <div className="flex items-baseline gap-1.5">
              <span className="text-[46px] leading-none font-bold text-foreground tabular-nums tracking-tight font-heading">
                {Math.round(display)}
              </span>
              <span className="text-sm text-muted-foreground font-semibold">/100</span>
            </div>
            <div className="mt-2 flex items-center gap-1.5">
              <span className={`w-2 h-2 rounded-full ${up ? "bg-emerald-500" : "bg-red-500"}`} />
              <span className={`text-xs font-bold ${up ? "text-emerald-600" : "text-red-600"}`}>{moodLabel}</span>
            </div>
          </div>
          <div
            className={`flex items-center gap-1 px-2.5 py-1.5 rounded-full text-xs font-bold tabular-nums ${
              up ? "text-emerald-700 bg-emerald-500/15" : "text-red-700 bg-red-500/15"
            }`}
          >
            {up ? <TrendingUp className="w-3.5 h-3.5" /> : <TrendingDown className="w-3.5 h-3.5" />}
            {up ? "+" : ""}
            {change.toFixed(1)}%
          </div>
        </div>

        <div className="h-16 mt-4 -mx-1">
          <AreaChart data={trend} color={lineColor} />
        </div>
      </div>

      <div className="grid grid-cols-4 gap-2 mt-3">
        {quick.map(({ to, icon: Icon, label }) => (
          <Link
            key={to}
            to={to}
            className="flex flex-col items-center gap-1.5 py-3.5 rounded-2xl bg-foreground text-background hover:opacity-90 transition-opacity"
          >
            <Icon className="w-4 h-4" />
            <span className="text-[10px] font-semibold text-center leading-tight">{label}</span>
          </Link>
        ))}
      </div>
    </section>
  );
}