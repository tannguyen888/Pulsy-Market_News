import React, { useMemo } from "react";
import { useI18n } from "@/lib/i18n";
import { TrendingUp, TrendingDown, Minus } from "lucide-react";

function deriveSignal(change) {
  const abs = Math.abs(change);
  if (change >= 2.5) return { action: "buy", confidence: Math.min(95, 58 + abs * 7) };
  if (change >= 0.5) return { action: "buy", confidence: Math.min(72, 42 + abs * 9) };
  if (change > -0.5) return { action: "hold", confidence: 50 };
  if (change > -2.5) return { action: "sell", confidence: Math.min(72, 42 + abs * 9) };
  return { action: "sell", confidence: Math.min(95, 58 + abs * 7) };
}

export default function SignalList({ stocks }) {
  const { t, lang } = useI18n();

  const signals = useMemo(
    () =>
      stocks
        .map((s) => ({ ...s, ...deriveSignal(s.change_pct || 0) }))
        .sort((a, b) => b.confidence - a.confidence)
        .slice(0, 6),
    [stocks]
  );

  const rationale = (s) => {
    const pct = `${s.change_pct >= 0 ? "+" : ""}${(s.change_pct || 0).toFixed(2)}%`;
    const mood = s.action === "buy" ? (lang === "vi" ? "tích cực" : "bullish") : s.action === "sell" ? (lang === "vi" ? "tiêu cực" : "bearish") : (lang === "vi" ? "trung tính" : "neutral");
    return lang === "vi"
      ? `${s.symbol} ${pct} — động lượng ${mood}, khớp xu hướng hiện tại.`
      : `${s.symbol} ${pct} — ${mood} momentum, aligns with current trend.`;
  };

  const styles = {
    buy: { icon: TrendingUp, cls: "text-primary bg-primary/10", bar: "bg-primary" },
    sell: { icon: TrendingDown, cls: "text-destructive bg-destructive/10", bar: "bg-destructive" },
    hold: { icon: Minus, cls: "text-muted-foreground bg-muted", bar: "bg-muted-foreground" },
  };

  return (
    <section className="mb-6">
      <div className="px-1 mb-2 flex items-center justify-between">
        <h2 className="text-[11px] font-semibold text-muted-foreground uppercase tracking-[0.14em]">
          {t("signal.title")}
        </h2>
        <span className="text-[10px] text-muted-foreground">{t("signal.subtitle")}</span>
      </div>
      <div className="flex flex-col gap-2">
        {signals.map((s) => {
          const st = styles[s.action];
          const Icon = st.icon;
          return (
            <div key={s.symbol} className="rounded-2xl bg-card border border-border p-4">
              <div className="flex items-center justify-between mb-2">
                <div>
                  <div className="text-sm font-bold text-foreground">{s.symbol}</div>
                  <div className="text-[11px] text-muted-foreground">{s.name}</div>
                </div>
                <span className={`flex items-center gap-1 px-2.5 py-1 rounded-lg text-[11px] font-bold ${st.cls}`}>
                  <Icon className="w-3.5 h-3.5" />
                  {t(`signal.${s.action}`)}
                </span>
              </div>
              <p className="text-[12px] text-muted-foreground mb-2.5 leading-relaxed">{rationale(s)}</p>
              <div>
                <div className="flex items-center justify-between mb-1">
                  <span className="text-[10px] text-muted-foreground uppercase tracking-wide">{t("signal.confidence")}</span>
                  <span className="text-[10px] font-semibold text-foreground tabular-nums">{Math.round(s.confidence)}%</span>
                </div>
                <div className="h-1.5 rounded-full bg-muted overflow-hidden">
                  <div className={`h-full ${st.bar}`} style={{ width: `${s.confidence}%` }} />
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
}
