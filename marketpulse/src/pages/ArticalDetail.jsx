import React, { useState, useEffect } from "react";
import { marketApi } from "@/Api/marketApi";
import { useParams, useNavigate } from "react-router-dom";
import { useI18n } from "@/lib/i18n";
import { getCategoryConfig, PRIORITY_STYLES, SENTIMENT_STYLES } from "@/lib/constants";
import { ArrowLeft, Bookmark, BookmarkCheck, ExternalLink, Clock, TrendingUp, TrendingDown, Minus, Loader2 } from "lucide-react";
import { motion } from "framer-motion";
import moment from "moment";

const sentimentIcons = { TrendingUp, TrendingDown, Minus };

export default function ArticleDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { t } = useI18n();
  const [article, setArticle] = useState(null);
  const [loading, setLoading] = useState(true);
  const [isBookmarked, setIsBookmarked] = useState(false);
  const [bookmarkRecord, setBookmarkRecord] = useState(null);

  useEffect(() => {
    const load = async () => {
      setLoading(true);
      try {
        const [art, bks] = await Promise.all([
          marketApi.entities.NewsArticle.get(id),
          marketApi.entities.Bookmark.filter({ article_id: id }),
        ]);
        setArticle(art);
        if (bks.length > 0) {
          setIsBookmarked(true);
          setBookmarkRecord(bks[0]);
        }
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, [id]);

  const toggleBookmark = async () => {
    if (isBookmarked && bookmarkRecord) {
      await marketApi.entities.Bookmark.delete(bookmarkRecord.id);
      setIsBookmarked(false);
      setBookmarkRecord(null);
    } else {
      const created = await marketApi.entities.Bookmark.create({ article_id: id });
      setIsBookmarked(true);
      setBookmarkRecord(created);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <Loader2 className="w-6 h-6 text-primary animate-spin" />
      </div>
    );
  }

  if (!article) {
    return (
      <div className="min-h-screen bg-background flex flex-col items-center justify-center text-muted-foreground">
        <p className="text-sm">{t("article.notFound")}</p>
        <button onClick={() => navigate("/")} className="mt-4 text-xs text-foreground underline">{t("article.back")}</button>
      </div>
    );
  }

  const cat = getCategoryConfig(article.category);
  const priority = PRIORITY_STYLES[article.priority] || PRIORITY_STYLES.normal;
  const sentiment = SENTIMENT_STYLES[article.sentiment] || SENTIMENT_STYLES.neutral;
  const SentimentIcon = sentimentIcons[sentiment.icon] || Minus;
  const priorityLabel = article.priority !== "normal" ? t(`priority.${article.priority}`) : "";

  return (
    <div className="min-h-screen bg-background text-foreground">
      <div className="max-w-lg mx-auto">
        <div className="sticky top-0 z-10 bg-background/95 backdrop-blur-xl border-b border-border px-4 py-3 flex items-center justify-between">
          <button onClick={() => navigate(-1)} className="p-2 -ml-2 rounded-xl hover:bg-muted transition-colors">
            <ArrowLeft className="w-5 h-5" />
          </button>
          <div className="flex items-center gap-2">
            <button onClick={toggleBookmark} className="p-2 rounded-xl hover:bg-muted transition-colors">
              {isBookmarked ? <BookmarkCheck className="w-5 h-5 text-accent" /> : <Bookmark className="w-5 h-5 text-muted-foreground" />}
            </button>
            {article.source_url && (
              <a href={article.source_url} target="_blank" rel="noopener noreferrer" className="p-2 rounded-xl hover:bg-muted transition-colors">
                <ExternalLink className="w-5 h-5 text-muted-foreground" />
              </a>
            )}
          </div>
        </div>

        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4 }}
          className="px-4 py-6"
        >
          {article.image_url && (
            <div className="w-full h-48 rounded-2xl overflow-hidden mb-6 bg-muted border border-border">
              <img src={article.image_url} alt="" className="w-full h-full object-cover" />
            </div>
          )}

          <div className="flex items-center gap-2 mb-4 flex-wrap">
            <span className={`inline-flex items-center px-2.5 py-1 rounded-lg text-xs font-semibold uppercase tracking-wider ${cat.badge}`}>
              {t(cat.labelKey)}
            </span>
            {priorityLabel && (
              <span className={`inline-flex items-center px-2.5 py-1 rounded-lg text-xs font-semibold uppercase tracking-wider border ${priority.class}`}>
                {priorityLabel}
              </span>
            )}
            <span className={`inline-flex items-center gap-1 text-xs font-medium ${sentiment.class}`}>
              <SentimentIcon className="w-3.5 h-3.5" />
              {t(`sentiment.${article.sentiment}`)}
            </span>
          </div>

          <h1 className="text-xl font-bold leading-tight mb-4">{article.title}</h1>

          <div className="flex items-center gap-3 text-xs text-muted-foreground mb-6 pb-6 border-b border-border">
            <span className="font-medium text-foreground/80">{article.source}</span>
            <span className="flex items-center gap-1">
              <Clock className="w-3 h-3" />
              {moment(article.created_date).format("DD/MM/YYYY HH:mm")}
            </span>
            <span className="text-muted-foreground">•</span>
            <span>{moment(article.created_date).fromNow()}</span>
          </div>

          <div className="mb-6">
            <h2 className="text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-3">{t("article.aiSummary")}</h2>
            <div className="bg-card border border-border rounded-2xl p-5">
              <p className="text-[15px] text-foreground leading-relaxed whitespace-pre-line">{article.summary}</p>
            </div>
          </div>

          {article.tags?.length > 0 && (
            <div>
              <h2 className="text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-3">{t("article.tags")}</h2>
              <div className="flex flex-wrap gap-2">
                {article.tags.map((tag) => (
                  <span key={tag} className="px-3 py-1.5 rounded-lg bg-muted border border-border text-xs text-muted-foreground font-medium">
                    #{tag}
                  </span>
                ))}
              </div>
            </div>
          )}
        </motion.div>
      </div>
    </div>
  );
}
