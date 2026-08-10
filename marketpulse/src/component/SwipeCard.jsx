import React from "react";
import { motion, useMotionValue, useTransform } from "framer-motion";
import { useI18n } from "@/lib/i18n";
import { getCategoryConfig, SENTIMENT_STYLES } from "@/lib/constants";
import { TrendingUp, TrendingDown, Minus, Sparkles, ChevronRight, BadgeCheck } from "lucide-react";
import PriceSparkline from "@/components/marketpulse/PriceSparkline";

const sentimentIcons = { TrendingUp, TrendingDown, Minus };

function hashNum(str, max = 10000) {
  let h = 0;
  for (let i = 0; i < str.length; i++) {
    h = (h << 5) - h + str.charCodeAt(i);
    h |= 0;
  }
  return Math.abs(h) % max;
}

export default function SwipeCard({ article, isTop, stackIndex, exitDir, onSwipe }) {
  const { t } = useI18n();
  const x = useMotionValue(0);
  const rotate = useTransform(x, [-220, 220], [-14, 14]);
  const likeOpacity = useTransform(x, [40, 140], [0, 1]);
  const nopeOpacity = useTransform(x, [-140, -40], [1, 0]);

  const cat = getCategoryConfig(article.category);
  const sentiment = SENTIMENT_STYLES[article.sentiment] || SENTIMENT_STYLES.neutral;
  const SentimentIcon = sentimentIcons[sentiment.icon] || Minus;

  const price = (hashNum(article.id, 89000) + 120).toLocaleString(undefined, { maximumFractionDigits: 2 });
  const changePct = hashNum(article.id + "x", 2000) / 100 - 10;
  const up = changePct >= 0;
  const initials = article.source?.slice(0, 2).toUpperCase() || "MP";

  const handleDragEnd = (e, info) => {
    if (info.offset.x > 120) onSwipe("right");
    else if (info.offset.x < -120) onSwipe("left");
  };

  const exitX = exitDir === "right" ? 320 : -320;
  const exitRotate = exitDir === "right" ? 18 : -18;

  return (
    <motion.div
      drag={isTop ? "x" : false}
      dragConstraints={{ left: 0, right: 0 }}
      dragElastic={0.8}
      style={{ x, rotate, scale: stackIndex === 0 ? 1 : 0.94, y: stackIndex * 14 }}
      onDragEnd={handleDragEnd}
      exit={{ x: exitX, opacity: 0, rotate: exitRotate, transition: { duration: 0.28, ease: "easeOut" } }}
      className="absolute inset-0 bg-card border border-border rounded-2xl overflow-hidden flex flex-col shadow-2xl shadow-black/40"
    >
      {article.image_url && (
        <div className="w-full h-36 bg-background relative flex-shrink-0">
          <img src={article.image_url} alt="" className="w-full h-full object-cover opacity-85" />
          <div className="absolute inset-0 bg-gradient-to-t from-card via-card/20 to-transparent" />
        </div>
      )}

      <div className="flex-1 p-4 flex flex-col">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-full bg-primary/10 flex items-center justify-center text-primary text-[11px] font-bold">
              {initials}
            </div>
            <div className="leading-none">
              <div className="text-[13px] font-semibold text-foreground flex items-center gap-1">
                {article.source}
                <BadgeCheck className="w-3 h-3 text-accent" />
                <SentimentIcon className="w-3.5 h-3.5 text-primary" />
              </div>
              <div className="text-[10px] text-muted-foreground mt-1">{t(cat.labelKey)}</div>
            </div>
          </div>
          <span className="px-2.5 py-1 rounded-lg bg-accent text-accent-foreground text-[11px] font-bold">
            {t(`sentiment.${article.sentiment}`)}
          </span>
        </div>

        <h3 className="text-[15px] font-bold text-foreground leading-tight mb-1.5">{article.title}</h3>
        <p className="text-[12px] text-muted-foreground leading-relaxed line-clamp-3">{article.summary}</p>

        <div className="mt-auto pt-3 border-t border-border flex items-end justify-between">
          <PriceSparkline article={article} />
          <div className="flex gap-4 text-right">
            <div>
              <div className="text-[9px] text-muted-foreground uppercase tracking-wide">{t("discover.price")}</div>
              <div className="text-[12px] font-bold text-foreground tabular-nums">${price}</div>
            </div>
            <div>
              <div className="text-[9px] text-muted-foreground uppercase tracking-wide">{t("discover.change")}</div>
              <div className={`text-[12px] font-bold tabular-nums ${up ? "text-primary" : "text-destructive"}`}>
                {up ? "+" : ""}{changePct.toFixed(2)}%
              </div>
            </div>
          </div>
        </div>

        <div className="-mx-4 -mb-4 mt-3 px-4 py-2.5 bg-background/60 flex items-center justify-between">
          <span className="text-[11px] text-muted-foreground flex items-center gap-1.5">
            <Sparkles className="w-3 h-3 text-primary" />
            Pulse AI · {t("discover.aiInsight")}
          </span>
          <ChevronRight className="w-3.5 h-3.5 text-muted-foreground" />
        </div>
      </div>

      <motion.div
        style={{ opacity: likeOpacity }}
        className="absolute top-6 right-6 border-2 border-primary text-primary px-3 py-1 rounded-xl font-bold text-sm rotate-12"
      >
        {t("discover.save")} ✓
      </motion.div>
      <motion.div
        style={{ opacity: nopeOpacity }}
        className="absolute top-6 left-6 border-2 border-destructive text-destructive px-3 py-1 rounded-xl font-bold text-sm -rotate-12"
      >
        {t("discover.skip")} ✗
      </motion.div>
    </motion.div>
  );
}
