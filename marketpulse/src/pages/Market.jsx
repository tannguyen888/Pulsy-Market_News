import React, { useState, useEffect, useMemo } from "react";
import { marketApi } from "@/Api/marketApi";
import { useI18n } from "@/lib/i18n";
import MarketHeader from "@/components/marketpulse/MarketHeader";
import BottomNav from "@/components/marketpulse/BottomNav";
import AreaChart from "@/components/marketpulse/AreaChart";
import SignalList from "@/components/marketpulse/SignalList";
import { Loader2, RefreshCw, TrendingUp, TrendingDown } from "lucide-react";

function mapSnapshotToAssets(snapshot) {
  const result = [];
  const yahoo = snapshot?.yahoo || {};
  const binance = snapshot?.binance || {};

  Object.entries(yahoo).forEach(([symbol, item]) => {
    let group = "index";
    if (symbol === "GC=F" || symbol === "XAUUSD") group = "commodity";
    if (symbol.endsWith("=X")) group = "index";

    result.push({
      symbol,
      name: symbol,
      price: Number(item?.price ?? 0),
      change_pct: Number(item?.change_percent ?? 0),
      group,
    });
  });

  Object.entries(binance).forEach(([symbol, item]) => {
    result.push({
      symbol,
      name: symbol,
      price: Number(item?.last_price ?? 0),
      change_pct: Number(item?.price_change_percent ?? 0),
      group: "crypto",
    });
  });

  return result.filter((asset) => Number.isFinite(asset.price) && asset.price > 0);
}


export default function Market() {
  const { t, lang } = useI18n();
  const [stocks, setStocks] = useState([]);
  const [loading, setLoading] = useState(true);

  const groupLabels = useMemo(
    () => ({
      vi: { stock: "Cổ phiếu", crypto: "Tiền số", index: "Chỉ số", commodity: "Hàng hóa" },
      en: { stock: "Stocks", crypto: "Crypto", index: "Indices", commodity: "Commodities" },
    }),
    []
  );

  const load = async () => {
    setLoading(true);
    try {
      const snapshot = await marketApi.integrations.Market.getSnapshot();
      const assets = mapSnapshotToAssets(snapshot);
      setStocks(assets);
    } catch (e) {
      console.error(e);
      setStocks([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  const featured = stocks.find((s) => s.group === "crypto") || stocks[0];
  const groups = ["crypto", "stock", "index", "commodity"];

  const featuredTrend = useMemo(() => {
    if (!featured) return [];
    const bias = (featured.change_pct || 0) / 8;
    return Array.from({ length: 24 }, (_, i) => ({
      i,
      v: 100 + Math.sin(i / 3) * 4 + i * bias + (Math.random() - 0.5) * 1.5,
    }));
  }, [featured]);

  return (
    <div className="min-h-screen bg-background text-foreground">
      <div className="max-w-lg mx-auto px-4 pb-28">
        <MarketHeader />

        <div className="flex items-center justify-between mt-4 mb-4">
          <div>
            <h1 className="text-lg font-bold text-foreground">{t("market.title")}</h1>
            <p className="text-xs text-muted-foreground mt-0.5">{t("market.subtitle")}</p>
          </div>
          <button
            onClick={load}
            disabled={loading}
            className="p-2 rounded-xl bg-card border border-border hover:border-primary/40 transition-colors"
          >
            <RefreshCw className={`w-4 h-4 text-primary ${loading ? "animate-spin" : ""}`} />
          </button>
        </div>

        {loading ? (
          <div className="flex flex-col items-center justify-center py-20 text-muted-foreground">
            <Loader2 className="w-6 h-6 animate-spin mb-3 text-primary" />
            <p className="text-sm">{t("market.loading")}</p>
          </div>
        ) : (
          <>
            {featured && (
              <section className="rounded-2xl bg-card border border-border p-5 mb-6">
                <div className="flex items-start justify-between mb-1">
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="text-base font-bold text-foreground">{featured.symbol}</span>
                      <span className="text-[11px] text-muted-foreground">{featured.name}</span>
                    </div>
                    <div className="mt-1.5 text-2xl font-bold text-foreground tabular-nums tracking-tight">
                      ${featured.price?.toLocaleString(undefined, { maximumFractionDigits: 2 })}
                    </div>
                  </div>
                  <div
                    className={`flex items-center gap-1 px-2.5 py-1.5 rounded-lg text-xs font-semibold tabular-nums ${
                      featured.change_pct >= 0
                        ? "text-primary bg-primary/10"
                        : "text-destructive bg-destructive/10"
                    }`}
                  >
                    {featured.change_pct >= 0 ? (
                      <TrendingUp className="w-3.5 h-3.5" />
                    ) : (
                      <TrendingDown className="w-3.5 h-3.5" />
                    )}
                    {featured.change_pct >= 0 ? "+" : ""}
                    {featured.change_pct?.toFixed(2)}%
                  </div>
                </div>
                <div className="h-20 mt-3 -mx-1">
                  <AreaChart
                    data={featuredTrend}
                    color={featured.change_pct >= 0 ? "hsl(var(--primary))" : "hsl(var(--destructive))"}
                  />
                </div>
              </section>
            )}

            <SignalList stocks={stocks} />

            <div className="flex flex-col gap-6">
              {groups.map((g) => {
                const items = stocks.filter((s) => s.group === g);
                if (items.length === 0) return null;
                return (
                  <div key={g}>
                    <h2 className="text-[11px] font-semibold text-muted-foreground uppercase tracking-[0.14em] mb-2 px-1">
                      {groupLabels[lang][g]}
                    </h2>
                    <div className="bg-card border border-border rounded-2xl overflow-hidden">
                      {items.map((s, idx) => {
                        const up = (s.change_pct || 0) >= 0;
                        return (
                          <div
                            key={s.symbol}
                            className={`flex items-center justify-between px-4 py-3.5 ${
                              idx !== items.length - 1 ? "border-b border-border" : ""
                            }`}
                          >
                            <div>
                              <div className="text-sm font-bold text-foreground">{s.symbol}</div>
                              <div className="text-[11px] text-muted-foreground">{s.name}</div>
                            </div>
                            <div className="text-right flex items-center gap-3">
                              <div className="text-sm font-semibold text-foreground tabular-nums">
                                {s.price?.toLocaleString(undefined, { maximumFractionDigits: 2 })}
                              </div>
                              <div
                                className={`flex items-center gap-0.5 text-xs font-semibold tabular-nums px-2 py-1 rounded-md ${
                                  up ? "text-primary bg-primary/10" : "text-destructive bg-destructive/10"
                                }`}
                              >
                                {up ? (
                                  <TrendingUp className="w-3.5 h-3.5" />
                                ) : (
                                  <TrendingDown className="w-3.5 h-3.5" />
                                )}
                                {up ? "+" : ""}
                                {s.change_pct?.toFixed(2)}%
                              </div>
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                );
              })}
            </div>
          </>
        )}
      </div>
      <BottomNav />
    </div>
  );
}
