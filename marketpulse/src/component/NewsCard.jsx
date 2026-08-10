import React from "react";
import { getCategoryConfig, PRIORITY_STYLES, SENTIMENT_STYLES } from "@/lib/constants";
import { useI18n } from "@/lib/i18n";
import { TrendingUp, TrendingDown, Minus, Bookmark, BookmarkCheck, Clock } from "lucide-react";
import { motion } from "framer-motion";
import moment from "moment";
import PriceSparkline from "@/components/marketpulse/PriceSparkline";

const sentimentIcons = { TrendingUp, TrendingDown, Minus };

export default function NewsCard({ article, isBookmarked, onBookmark, onClick }) {
  const { t } = useI18n();
  const cat = getCategoryConfig(article.category);
  const priority = PRIORITY_STYLES[article.priority] || PRIORITY_STYLES.normal;
  const sentiment = SENTIMENT_STYLES[article.sentiment] || SENTIMENT_STYLES.neutral;
  const SentimentIcon = sentimentIcons[sentiment.icon] || Minus;
  const priorityLabel = article.priority !== "normal" ? t(`priority.${article.priority}`) : "";

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      onClick={onClick}
      className="group relative bg-card border border-border rounded-2xl p-4 cursor-pointer hover:border-foreground/20 hover:shadow-sm transition-all duration-300"
    >
      {article.priority === "breaking" && (
        <div className="absolute top-0 left-6 right-6 h-px bg-gradient-to-r from-transparent via-red-500 to-transparent" />
      )}

      <div className="flex items-start justify-between gap-3">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-2 flex-wrap">
            <span className={`inline-flex items-center px-2 py-0.5 rounded-md text-[11px] font-semibold uppercase tracking-wider ${cat.badge}`}>
              {t(cat.labelKey)}
            </span>
            {priorityLabel && (
              <span className={`inline-flex items-center px-2 py-0.5 rounded-md text-[11px] font-semibold uppercase tracking-wider border ${priority.class}`}>
                {priorityLabel}
              </span>
            )}
            <span className={`inline-flex items-center gap-1 text-[11px] font-medium ${sentiment.class}`}>
              <SentimentIcon className="w-3 h-3" />
              {t(`sentiment.${article.sentiment}`)}
            </span>
          </div>

          <h3 className="text-[15px] font-semibold text-foreground leading-snug mb-2 line-clamp-2 group-hover:text-foreground transition-colors">
            {article.title}
          </h3>

          <p className="text-[13px] text-muted-foreground leading-relaxed line-clamp-3 mb-3">
            {article.summary}
          </p>

          <div className="flex items-center gap-3 text-[11px] text-muted-foreground">
            <span className="font-medium text-foreground/80">{article.source}</span>
            <span className="flex items-center gap-1">
              <Clock className="w-3 h-3" />
              {moment(article.created_date).fromNow()}
            </span>
            <button
              onClick={(e) => { e.stopPropagation(); onBookmark(article.id); }}
              className="ml-auto p-1 rounded-md hover:bg-muted transition-colors"
            >
              {isBookmarked ? (
                <BookmarkCheck className="w-3.5 h-3.5 text-accent" />
              ) : (
                <Bookmark className="w-3.5 h-3.5 text-muted-foreground group-hover:text-foreground transition-colors" />
              )}
            </button>
          </div>
        </div>

        <div className="flex-shrink-0 flex flex-col items-end gap-1">
          <PriceSparkline article={article} />
          {article.image_url && (
            <div className="w-20 h-14 rounded-xl overflow-hidden bg-muted">
              <img src={article.image_url} alt="" className="w-full h-full object-cover" />
            </div>
          )}
        </div>
      </div>

      {article.tags?.length > 0 && (
        <div className="flex gap-1.5 mt-3 flex-wrap">
          {article.tags.slice(0, 3).map((tag) => (
            <span key={tag} className="px-2 py-0.5 rounded-md bg-muted text-[10px] text-muted-foreground font-medium">
              #{tag}
            </span>
          ))}
        </div>
      )}
    </motion.div>
  );
}
