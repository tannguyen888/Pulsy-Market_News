import React, { useState, useEffect, useMemo } from "react";
import { marketApi } from "@/Api/marketApi";
import { useI18n } from "@/lib/i18n";
import { useNavigate } from "react-router-dom";
import MarketHeader from "@/components/marketpulse/MarketHeader";
import BottomNav from "@/components/marketpulse/BottomNav";
import HoldingCard from "@/components/marketpulse/HoldingCard";
import WeeklyBarChart from "@/components/marketpulse/WeeklyBarChart";
import { Loader2, Wallet, ArrowRight } from "lucide-react";

const CATS = ["stocks", "crypto", "gold", "forex"];

function weekSeries(seed, perf) {
  let h = 0;
  for (let i = 0; i < seed.length; i++) {
    h = (h << 5) - h + seed.charCodeAt(i);
    h |= 0;
  }
  return Array.from({ length: 7 }, (_, i) => {
    h = (h * 1103515245 + 12345) & 0x7fffffff;
    const noise = ((h % 1000) / 1000 - 0.5) * 2.5;
    return { i, v: 100 + (perf / 7) * (i + 1) + noise };
  });
}

function signalOf(perf) {
  if (perf >= 2) return "buy";
  if (perf <= -2) return "sell";
  return "hold";
}

export default function Dashboard() {
  const { t } = useI18n();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [articles, setArticles] = useState([]);

  useEffect(() => {
    const load = async () => {
      setLoading(true);
      try {
        const [bks, all] = await Promise.all([
          marketApi.entities.Bookmark.list(),
          marketApi.entities.NewsArticle.list("-created_date", 100),
        ]);
        const ids = new Set(bks.map((b) => b.article_id));
        setArticles(all.filter((a) => ids.has(a.id)));
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  const holdings = useMemo(() => {
    return CATS.map((c) => {
      const arts = articles.filter((a) => a.category === c);
      if (arts.length === 0) return null;
      const bull = arts.filter((a) => a.sentiment === "bullish").length;
      const bear = arts.filter((a) => a.sentiment === "bearish").length;
      const weeklyPerf = ((bull - bear) / arts.length) * 12;
      return {
        category: c,
        count: arts.length,
        weeklyPerf,
        series: weekSeries(c, weeklyPerf),
        value: arts.length * 1000 * (1 + weeklyPerf / 100),
        signal: signalOf(weeklyPerf),
      };
    }).filter(Boolean);
  }, [articles]);

  const totals = useMemo(() => {
    const totalCount = holdings.reduce((s, h) => s + h.count, 0);
    const value = holdings.reduce((s, h) => s + h.value, 0);
    const weekly = totalCount ? holdings.reduce((s, h) => s + h.weeklyPerf * h.count, 0) / totalCount : 0;
    return { totalCount, value, weekly };
  }, [holdings]);

  const chartData = holdings.map((h) => ({ name: t(`cat.${h.category}`), perf: Number(h.weeklyPerf.toFixed(1)) }));

  return (
    <div className="min-h-screen bg-background text-foreground">
      <div className="max-w-lg mx-auto px-4 pb-28">
        <MarketHeader />

        <div className="mt-4 mb-4">
          <h1 className="text-lg font-bold text-foreground">{t("dashboard.title")}</h1>
          <p className="text-xs text-muted-foreground mt-0.5">{t("dashboard.subtitle")}</p>
        </div>

        {loading ? (
          <div className="flex items-center justify-center py-20">
            <Loader2 className="w-6 h-6 text-primary animate-spin" />
          </div>
        ) : holdings.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-20 text-muted-foreground">
            <Wallet className="w-10 h-10 mb-3 text-border" />
            <p className="text-sm font-medium">{t("dashboard.noHoldings")}</p>
            <p className="text-xs text-muted-foreground/70 mt-1">{t("dashboard.noHoldingsHint")}</p>
            <button
              onClick={() => navigate("/")}
              className="mt-4 flex items-center gap-2 px-4 py-2 rounded-xl bg-primary text-primary-foreground text-sm font-semibold"
            >
              {t("nav.discover")} <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        ) : (
          <>
            <div className="grid grid-cols-3 gap-2 mb-6">
              <div className="rounded-2xl bg-card border border-border p-3">
                <div className="text-[10px] text-muted-foreground uppercase tracking-wide">{t("dashboard.totalTracked")}</div>
                <div className="text-lg font-bold text-foreground tabular-nums mt-1">{holdings.length}</div>
              </div>
              <div className="rounded-2xl bg-card border border-border p-3">
                <div className="text-[10px] text-muted-foreground uppercase tracking-wide">{t("dashboard.totalValue")}</div>
                <div className="text-lg font-bold text-foreground tabular-nums mt-1">
                  ${totals.value.toLocaleString(undefined, { maximumFractionDigits: 0 })}
                </div>
              </div>
              <div className="rounded-2xl bg-card border border-border p-3">
                <div className="text-[10px] text-muted-foreground uppercase tracking-wide">{t("dashboard.weeklyChange")}</div>
                <div className={`text-lg font-bold tabular-nums mt-1 ${totals.weekly >= 0 ? "text-primary" : "text-destructive"}`}>
                  {totals.weekly >= 0 ? "+" : ""}{totals.weekly.toFixed(1)}%
                </div>
              </div>
            </div>

            <section className="mb-6">
              <div className="px-1 mb-2 flex items-center justify-between">
                <h2 className="text-[11px] font-semibold text-muted-foreground uppercase tracking-[0.14em]">
                  {t("dashboard.weeklyComparison")}
                </h2>
                <span className="text-[10px] text-muted-foreground">{t("dashboard.last7days")}</span>
              </div>
              <div className="rounded-2xl bg-card border border-border p-4">
                <WeeklyBarChart data={chartData} />
              </div>
            </section>

            <section>
              <h2 className="text-[11px] font-semibold text-muted-foreground uppercase tracking-[0.14em] mb-2 px-1">
                {t("dashboard.holdings")}
              </h2>
              <div className="flex flex-col gap-2">
                {holdings.map((h) => (
                  <HoldingCard key={h.category} holding={h} />
                ))}
              </div>
            </section>
          </>
        )}
      </div>
      <BottomNav />
    </div>
  );
}
