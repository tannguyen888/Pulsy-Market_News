import React from "react";
import { useI18n } from "@/lib/i18n";
import { getCategoryConfig } from "@/lib/constants";
import { TrendingUp, TrendingDown, Minus, Gem, ArrowLeftRight } from "lucide-react";
import AreaChart from "@/components/marketpulse/AreaChart";

const catIcon = { stocks: TrendingUp, crypto: null, gold: Gem, forex: ArrowLeftRight };
const signalIcons = { buy: TrendingUp, sell: TrendingDown, hold: Minus };

export default function HoldingCard({ holding }) {
  const { t } = useI18n();
  const cat = getCategoryConfig(holding.category);
  const Icon = catIcon[holding.category];
  const SigIcon = signalIcons[holding.signal];
  const up = holding.weeklyPerf >= 0;
  const sigStyle =
    holding.signal === "buy"
      ? "text-primary bg-primary/10"
      : holding.signal === "sell"
      ? "text-destructive bg-destructive/10"
      : "text-muted-foreground bg-muted";

  return (
    <div className="rounded-2xl bg-card border border-border p-4">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-full bg-primary/10 flex items-center justify-center text-primary">
            {Icon ? <Icon className="w-4 h-4" /> : <span className="text-sm font-bold">₿</span>}
          </div>
          <div className="leading-none">
            <div className="text-sm font-bold text-foreground">{t(cat.labelKey)}</div>
            <div className="text-[11px] text-muted-foreground mt-1">
              {holding.count} {t("dashboard.positions")}
            </div>
          </div>
        </div>
        <span className={`flex items-center gap-1 px-2.5 py-1 rounded-lg text-[11px] font-bold ${sigStyle}`}>
          {SigIcon && <SigIcon className="w-3.5 h-3.5" />}
          {t(`signal.${holding.signal}`)}
        </span>
      </div>

      <div className="flex items-end justify-between gap-3">
        <div className="h-12 flex-1 -mx-1">
          <AreaChart data={holding.series} color={up ? "hsl(var(--primary))" : "hsl(var(--destructive))"} />
        </div>
        <div className="text-right">
          <div className="text-[10px] text-muted-foreground uppercase tracking-wide">{t("dashboard.performance")}</div>
          <div className={`text-base font-bold tabular-nums ${up ? "text-primary" : "text-destructive"}`}>
            {up ? "+" : ""}{holding.weeklyPerf.toFixed(1)}%
          </div>
        </div>
      </div>
    </div>
  );
}
