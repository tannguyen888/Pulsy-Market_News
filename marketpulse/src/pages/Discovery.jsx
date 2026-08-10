import React, { useState, useEffect, useCallback } from "react";
import { marketApi } from "@/Api/marketApi";
import { useI18n } from "@/lib/i18n";
import { CATEGORIES } from "@/lib/constants";
import { generateRecommendation } from "@/lib/aiBot";
import MarketHeader from "@/components/marketpulse/MarketHeader";
import BottomNav from "@/components/marketpulse/BottomNav";
import SwipeCard from "@/components/marketpulse/SwipeCard";
import PulseIndex from "@/components/marketpulse/PulseIndex";
import { AnimatePresence } from "framer-motion";
import { X, Heart, RotateCcw, Loader2, Sparkles } from "lucide-react";
import { useToast } from "@/components/ui/use-toast";

const CHIP_STYLES = {
  all: { active: "bg-emerald-500 text-white", soft: "bg-emerald-500/15 text-emerald-700" },
  stocks: { active: "bg-red-500 text-white", soft: "bg-red-500/15 text-red-700" },
  crypto: { active: "bg-amber-500 text-white", soft: "bg-amber-500/15 text-amber-800" },
  gold: { active: "bg-yellow-500 text-white", soft: "bg-yellow-500/15 text-yellow-800" },
  forex: { active: "bg-orange-500 text-white", soft: "bg-orange-500/15 text-orange-800" },
};

export default function Discover() {
  const { t } = useI18n();
  const { toast } = useToast();
  const [queue, setQueue] = useState([]);
  const [allArticles, setAllArticles] = useState([]);
  const [bookmarks, setBookmarks] = useState([]);
  const [category, setCategory] = useState("all");
  const [loading, setLoading] = useState(true);
  const [lastDir, setLastDir] = useState("right");

  const load = useCallback(async (cat = category) => {
    setLoading(true);
    try {
      const [arts, bks] = await Promise.all([
        cat === "all"
          ? marketApi.entities.NewsArticle.list("-created_date", 30)
          : marketApi.entities.NewsArticle.filter({ category: cat }, "-created_date", 30),
        marketApi.entities.Bookmark.list(),
      ]);
      setQueue(arts);
      setAllArticles(arts);
      setBookmarks(bks);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  }, [category]);

  useEffect(() => { load(category); }, [category, load]);

  const handleSwipe = (dir) => {
    setLastDir(dir);
    const [first, ...rest] = queue;
    if (dir === "right") {
      const exists = bookmarks.find((b) => b.article_id === first.id);
      if (!exists) {
        marketApi.entities.Bookmark.create({ article_id: first.id }).then((created) => {
          setBookmarks((prev) => [...prev, created]);
        });
        generateRecommendation(first);
        toast({ title: t("discover.saved"), description: t("discover.recSent") });
      }
    }
    setQueue(rest);
  };

  const visible = queue.slice(0, 3).reverse();

  return (
    <div className="min-h-screen bg-background text-foreground">
      <div className="max-w-lg mx-auto px-4 pb-28">
        <MarketHeader />

        <div className="mt-4">
          <PulseIndex articles={allArticles} />
        </div>

        <div className="mt-8 mb-3">
          <div className="flex items-end justify-between">
            <h2 className="font-heading text-2xl font-bold text-foreground leading-none">{t("discover.title")}</h2>
            <span className="text-[11px] text-muted-foreground">{t("discover.hint")}</span>
          </div>
          <svg viewBox="0 0 200 10" fill="none" className="w-32 h-2.5 mt-1.5 text-accent">
            <path d="M3 6 Q 30 1, 60 5 T 120 5 T 198 4" stroke="currentColor" strokeWidth="3" strokeLinecap="round" />
          </svg>
        </div>

        <div className="flex gap-2 overflow-x-auto pb-3 scrollbar-hide">
          {CATEGORIES.map((cat) => {
            const isActive = category === cat.key;
            const style = CHIP_STYLES[cat.key];
            return (
              <button
                key={cat.key}
                onClick={() => setCategory(cat.key)}
                className={`px-3.5 py-1.5 rounded-full text-xs font-semibold whitespace-nowrap transition-all ${
                  isActive ? style.active : style.soft
                }`}
              >
                {t(cat.labelKey)}
              </button>
            );
          })}
        </div>

        {loading ? (
          <div className="flex items-center justify-center py-20">
            <Loader2 className="w-6 h-6 text-primary animate-spin" />
          </div>
        ) : queue.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-20 text-muted-foreground">
            <Sparkles className="w-10 h-10 mb-3 text-accent/40" />
            <p className="text-sm font-medium">{t("discover.empty")}</p>
            <p className="text-xs text-muted-foreground/70 mt-1">{t("discover.emptyHint")}</p>
            <button
              onClick={() => load(category)}
              className="mt-4 flex items-center gap-2 px-4 py-2 rounded-xl bg-foreground text-background text-sm font-semibold hover:opacity-90 transition-opacity"
            >
              <RotateCcw className="w-4 h-4" /> {t("market.refresh")}
            </button>
          </div>
        ) : (
          <div className="relative h-[520px]">
            <AnimatePresence>
              {visible.map((article, i) => (
                <SwipeCard
                  key={article.id}
                  article={article}
                  isTop={i === visible.length - 1}
                  stackIndex={visible.length - 1 - i}
                  exitDir={lastDir}
                  onSwipe={handleSwipe}
                />
              ))}
            </AnimatePresence>
          </div>
        )}

        {queue.length > 0 && (
          <div className="relative flex flex-col items-center mt-7">
            <div className="flex items-center justify-center gap-8">
              <button
                onClick={() => handleSwipe("left")}
                className="w-13 h-13 p-3.5 rounded-full bg-card border border-border flex items-center justify-center hover:border-red-400 transition-all active:scale-95 shadow-sm"
              >
                <X className="w-5 h-5 text-red-500" />
              </button>
              <button
                onClick={() => handleSwipe("right")}
                className="w-16 h-16 rounded-full bg-[#F39C12] text-white flex items-center justify-center shadow-lg shadow-[#F39C12]/30 transition-all active:scale-95"
              >
                <Heart className="w-6 h-6 fill-white" />
              </button>
            </div>
            <svg viewBox="0 0 220 14" fill="none" className="w-44 h-3.5 mt-3 text-accent/70">
              <path d="M5 9 Q 40 2, 80 8 T 160 8 T 216 7" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" />
            </svg>
          </div>
        )}
      </div>
      <BottomNav />
    </div>
  );
}